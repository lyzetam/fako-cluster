"""Offline shell failure injection; no cluster access or real ERP data."""
import os
from pathlib import Path
import subprocess
import tempfile
import yaml

base = Path(__file__).resolve().parents[2] / 'apps/base/erp-retained-inventory'
script = (base / 'inventory.sh').read_text()
docs = list(yaml.safe_load_all((base / 'reader.yaml').read_text()))
job = next(d for d in docs if d['kind'] == 'Job')
assert job['spec']['template']['spec']['containers'][0]['command'][2] == script
assert job['spec']['suspend'] is True, 'Foundation must never execute the reader'
quota = next(d for d in docs if d['kind'] == 'ResourceQuota')
limit_range = next(d for d in docs if d['kind'] == 'LimitRange')
assert quota['metadata']['namespace'] == job['metadata']['namespace']
assert limit_range['metadata']['namespace'] == job['metadata']['namespace']
hard = quota['spec']['hard']
assert hard['pods'] == '1' and hard['count/jobs.batch'] == '1'
assert hard['persistentvolumeclaims'] == '3' and hard['requests.storage'] == '3Gi'
container_resources = job['spec']['template']['spec']['containers'][0]['resources']
for resource in ('cpu', 'memory'):
    for bound in ('requests', 'limits'):
        assert hard[f'{bound}.{resource}'] == container_resources[bound][resource]
limits = limit_range['spec']['limits'][0]
assert limits['defaultRequest'] == container_resources['requests']
assert limits['default'] == limits['max'] == container_resources['limits']
policy = next(d for d in docs if d['kind'] == 'NetworkPolicy')
assert policy['spec'] == dict(podSelector={}, policyTypes=['Ingress', 'Egress'], ingress=[], egress=[])
pvs = [d for d in docs if d['kind'] == 'PersistentVolume']
assert len(pvs) == 3
for pv in pvs:
    assert pv['spec']['csi']['readOnly'] and 'ro' in pv['spec']['mountOptions']
    assert pv['spec']['csi']['volumeAttributes']['server'] == 'ugnas.landryzetam.net'
    assert pv['spec']['persistentVolumeReclaimPolicy'] == 'Retain'
pod = job['spec']['template']['spec']
assert pod['automountServiceAccountToken'] is False
assert 'fsGroup' not in pod['securityContext']
assert all(v['persistentVolumeClaim']['readOnly'] for v in pod['volumes'])
assert all(v['readOnly'] for v in pod['containers'][0]['volumeMounts'])
subprocess.run(['sh', '-n'], input=script, text=True, check=True)
with tempfile.TemporaryDirectory(prefix='erp-reader-fixture-') as tmp:
    root = Path(tmp)
    for name in ('sites', 'db-a', 'db-b'):
        directory = root / 'inventory' / name
        directory.mkdir(parents=True)
        (directory / 'site_config.json').write_text('SYNTHETIC_CONTENT_MUST_NOT_PRINT')
        (directory / 'common_site_config.json').write_text('SYNTHETIC_SECRET_MUST_NOT_READ')
        (directory / 'apps.txt').write_text('frappe')
        (directory / 'ordinary file').touch()
    bindir = root / 'bin'
    bindir.mkdir()
    for name, failure in [('stat', 'STAT'), ('sha256sum', 'HASH')]:
        executable = bindir / name
        executable.write_text(f'#!/bin/sh\n[ "${{FAIL_MODE:-}}" != "{failure}" ] || exit 1\nprintf "%s\\n" SYNTHETIC_METADATA\n')
        executable.chmod(0o755)
    hash_exe = bindir / 'sha256sum'
    hash_exe.write_text(hash_exe.read_text().replace('#!/bin/sh\n', '#!/bin/sh\ncase "$1" in *site_config.json) printf BAD_SECRET_READ >> "$SECRET_TRACE"; exit 1;; esac\n'))
    runnable = script.replace('/inventory/', str(root / 'inventory') + '/')
    env = dict(os.environ, PATH=str(bindir) + ':' + os.environ['PATH'], SECRET_TRACE=str(root / 'secret-read'))
    for mode in ('SUCCESS', 'STAT', 'HASH', 'CHILD_SHELL', 'TRAVERSAL', 'MISSING_ROOT'):
        if mode == 'CHILD_SHELL':
            executable = bindir / 'sh'
            executable.write_text('#!/bin/sh\nexit 125\n')
            executable.chmod(0o755)
        if mode == 'TRAVERSAL':
            (bindir / 'sh').unlink()
            executable = bindir / 'find'
            executable.write_text('#!/bin/sh\nexit 1\n')
            executable.chmod(0o755)
        if mode == 'MISSING_ROOT':
            (bindir / 'find').unlink()
            (root / 'inventory' / 'db-b').rename(root / 'missing-db-b')
        result = subprocess.run(['/bin/sh', '-c', runnable], env=dict(env, FAIL_MODE=mode), text=True, capture_output=True)
        assert not (root / 'secret-read').exists(), 'Secret-bearing config was read for hashing'
        assert 'SYNTHETIC_CONTENT_MUST_NOT_PRINT' not in result.stdout
        if mode == 'SUCCESS':
            assert result.returncode == 0 and 'INVENTORY_COMPLETE' in result.stdout
        else:
            assert result.returncode != 0 and 'INVENTORY_COMPLETE' not in result.stdout, (mode, result)
        print(f'PASS {mode}')
print('PASS embedded-script equality, shell syntax and read-only invariants')
