"""Pinned-image shell proof on synthetic read-only files; no cluster credentials."""
import pathlib, subprocess, tempfile, os
import yaml
base = pathlib.Path(__file__).resolve().parents[2] / 'apps/base/erp-retained-inventory'
docs = list(yaml.safe_load_all((base/'reader.yaml').read_text()))
c = next(x for x in docs if x['kind']=='Job')['spec']['template']['spec']['containers'][0]
for mode in ['SUCCESS','STAT','HASH','CHILD_SHELL','TRAVERSAL','MISSING_ROOT','UNREADABLE_HASH']:
    with tempfile.TemporaryDirectory(prefix='erp-container-') as tmp:
        p=pathlib.Path(tmp); p.chmod(0o755)
        (p/'bin').mkdir(); (p/'inventory').mkdir()
        for name in ['sites','db-a','db-b']:
            d=p/'inventory'/name; d.mkdir()
            for name2 in ['site_config.json','common_site_config.json']:
                f=d/name2; f.write_text('SYNTHETIC_SECRET_DO_NOT_READ')
            (d/'apps.txt').write_text('frappe\n')
        stub={'STAT':'stat','HASH':'sha256sum','CHILD_SHELL':'sh','TRAVERSAL':'find'}.get(mode)
        if stub:
            f=p/'bin'/stub; f.write_text('#!/bin/sh\nexit 125\n'); f.chmod(0o755)
        if mode=='MISSING_ROOT': (p/'inventory'/'db-b').rename(p/'missing')
        setup='cp -R /fixture/inventory /work/inventory; chmod 000 /work/inventory/*/site_config.json /work/inventory/*/common_site_config.json; '
        if mode=='UNREADABLE_HASH': setup+='chmod 000 /work/inventory/sites/apps.txt; '
        run=subprocess.run(['docker','run','--rm','--pull=never','--network=none','--read-only','--user=1000:1000','--cap-drop=ALL','--security-opt=no-new-privileges','--mount',f'type=bind,source={p},target=/fixture,readonly','--tmpfs','/work:rw,nosuid,nodev,noexec,size=1m,mode=1777','--entrypoint=/bin/sh','-e','PATH=/fixture/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin',c['image'],'-c',setup+c['command'][2].replace('/inventory/', '/work/inventory/')],capture_output=True,text=True)
        if mode=='SUCCESS': assert run.returncode==0 and 'INVENTORY_COMPLETE' in run.stdout,(mode,run.stderr)
        else: assert run.returncode!=0 and 'INVENTORY_COMPLETE' not in run.stdout,(mode,run.stdout)
        assert 'SYNTHETIC_SECRET_DO_NOT_READ' not in run.stdout
        print('PASS pinned image',mode)
