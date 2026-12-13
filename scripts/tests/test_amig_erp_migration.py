"""Offline: render a previously downloaded pinned chart, then apply Flux patches."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def render():
    release = yaml.safe_load((ROOT / 'apps/base/amig-erp/helm-release.yaml').read_text())
    chart = os.environ['ERPNEXT_CHART_DIR']
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / 'values.yaml').write_text(yaml.safe_dump(release['spec']['values']))
        raw = subprocess.check_output(['helm', 'template', 'amig-erp-erpnext', chart,
            '--namespace', 'amig-erp', '-f', str(folder / 'values.yaml')], text=True)
        (folder / 'rendered.yaml').write_text(raw)
        patches = []
        for renderer in release['spec'].get('postRenderers', []):
            patches.extend(renderer['kustomize'].get('patches', []))
        (folder / 'kustomization.yaml').write_text(yaml.safe_dump({
            'apiVersion': 'kustomize.config.k8s.io/v1beta1', 'kind': 'Kustomization',
            'resources': ['rendered.yaml'], 'patches': patches}))
        result = subprocess.check_output(['kubectl', 'kustomize', str(folder)], text=True)
    return release, [x for x in yaml.safe_load_all(result) if x]


class MigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release, cls.objects = render()
        cls.job = next(x for x in cls.objects if x['kind'] == 'Job' and
                       x['spec']['template']['spec']['containers'][0]['name'] == 'migrate')
        cls.container = cls.job['spec']['template']['spec']['containers'][0]

    def run_migration(self, fail):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            bench = folder / 'bench'
            bench.write_text('#!/bin/bash\necho "$*" >> "$TRACE"\n'
                'case "$*" in\n *" $FAIL_STEP") exit 42;;\nesac\nexit 0\n')
            bench.chmod(0o755)
            env = dict(os.environ, PATH=str(folder) + ':' + os.environ['PATH'],
                       TRACE=str(folder / 'trace'), FAIL_STEP=fail, SITE_NAME='test.invalid')
            # Kubernetes expands $(SITE_NAME) in args before the container starts.
            args = [s.replace('$(SITE_NAME)', 'test.invalid') for s in self.container['args']]
            result = subprocess.run(self.container['command'] + args, env=env,
                                    capture_output=True, text=True, timeout=5)
            return result.returncode, (folder / 'trace').read_text()

    def test_migrate_failure_is_not_masked(self):
        code, trace = self.run_migration('migrate')
        self.assertEqual(code, 42)
        self.assertNotIn('set-maintenance-mode off', trace)

    def test_maintenance_on_failure_stops_migration(self):
        code, trace = self.run_migration('on')
        self.assertEqual(code, 42)
        self.assertNotIn(' migrate', trace)

    def test_maintenance_off_failure_fails_job(self):
        self.assertEqual(self.run_migration('off')[0], 42)

    def test_success_orders_maintenance_and_migration(self):
        code, trace = self.run_migration('never-matches')
        self.assertEqual(code, 0)
        self.assertEqual(trace.splitlines(), ['--site test.invalid set-maintenance-mode on',
            '--site test.invalid migrate', '--site test.invalid set-maintenance-mode off'])

    def test_all_application_deployments_wait_for_matching_job(self):
        tag = self.container['image'].split(':')[-1]
        self.assertIn(tag.replace('.', '-'), self.job['metadata']['name'])
        rbac = list(yaml.safe_load_all((ROOT / 'apps/base/amig-erp/migration-gate-rbac.yaml').read_text()))
        self.assertEqual(rbac[0]['rules'], [{'apiGroups': ['batch'], 'resources': ['jobs'],
            'resourceNames': [self.job['metadata']['name']], 'verbs': ['get']}])
        deployments = [x for x in self.objects if x['kind'] == 'Deployment' and x['spec']['template']['spec']['containers'][0]['image'] == self.container['image']]
        self.assertEqual(len(deployments), 7)
        for deployment in deployments:
            with self.subTest(deployment=deployment['metadata']['name']):
                pod = deployment['spec']['template']['spec']
                self.assertEqual(pod['serviceAccountName'], rbac[1]['subjects'][0]['name'])
                gate = next(x for x in pod.get('initContainers', []) if x['name'] == 'wait-for-migration')
                env = {x['name']: x.get('value') for x in gate['env']}
                self.assertEqual(env['MIGRATION_JOB'], self.job['metadata']['name'])
                self.assertEqual(env['MIGRATION_IMAGE'], self.container['image'])
                self.assertEqual(gate['image'], self.container['image'])


class GateTests(unittest.TestCase):
    def test_only_matching_successful_job_opens_gate(self):
        import runpy
        gate = runpy.run_path(str(ROOT / 'apps/base/amig-erp/migration-gate.py'))
        image = 'frappe/erpnext:test'
        job = {'spec': {'template': {'spec': {'containers': [{'name': 'migrate', 'image': image}]}}},
               'status': {'conditions': [{'type': 'Complete', 'status': 'True'}]}}
        self.assertTrue(gate['migration_complete'](job, image))
        self.assertFalse(gate['migration_complete'](job, image + '-other'))
        job['status'] = {}
        self.assertFalse(gate['migration_complete'](job, image))
        job['status'] = {'conditions': [{'type': 'Failed', 'status': 'True'}]}
        self.assertFalse(gate['migration_complete'](job, image))
        self.assertFalse(gate['migration_complete']({}, image))

    def test_api_errors_and_pending_jobs_time_out_closed(self):
        import runpy
        gate = runpy.run_path(str(ROOT / 'apps/base/amig-erp/migration-gate.py'))
        def missing():
            raise OSError('unavailable')
        for fetch in (missing, lambda: {}):
            now = [0]
            def sleep(seconds):
                now[0] += seconds
            with self.assertRaises(SystemExit):
                gate['wait_for_migration'](fetch, 'image', timeout=10,
                    clock=lambda: now[0], sleep=sleep)
            self.assertEqual(now[0], 10)

    def test_pending_then_complete_unblocks_without_real_network(self):
        import runpy
        gate = runpy.run_path(str(ROOT / 'apps/base/amig-erp/migration-gate.py'))
        complete = {'spec': {'template': {'spec': {'containers': [{'name': 'migrate', 'image': 'image'}]}}},
                    'status': {'conditions': [{'type': 'Complete', 'status': 'True'}]}}
        replies = iter([{}, complete])
        gate['wait_for_migration'](lambda: next(replies), 'image', clock=lambda: 0, sleep=lambda _: None)


if __name__ == '__main__':
    unittest.main()
