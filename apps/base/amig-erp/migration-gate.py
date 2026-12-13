"""Start no application process until the matching migration Job completes."""
import json
import os
from pathlib import Path
import ssl
import time
import urllib.error
import urllib.request


def migration_complete(job, image):
    containers = job.get('spec', {}).get('template', {}).get('spec', {}).get('containers', [])
    matching = any(c.get('name') == 'migrate' and c.get('image') == image for c in containers)
    conditions = job.get('status', {}).get('conditions', [])
    failed = any(c.get('type') == 'Failed' and c.get('status') == 'True' for c in conditions)
    complete = any(c.get('type') == 'Complete' and c.get('status') == 'True' for c in conditions)
    return matching and complete and not failed and not job.get('metadata', {}).get('deletionTimestamp')


def wait_for_migration(fetch, image, timeout=600, clock=time.monotonic, sleep=time.sleep):
    deadline = clock() + timeout
    while clock() < deadline:
        try:
            if migration_complete(fetch(), image):
                return
        except (OSError, ValueError):
            # Missing Job, denied access, API outage and malformed replies all fail closed.
            pass
        sleep(5)
    raise SystemExit('Migration completion not verified; application remains blocked')


def main():
    account = Path('/var/run/secrets/kubernetes.io/serviceaccount')
    namespace = (account / 'namespace').read_text().strip()
    context = ssl.create_default_context(cafile=str(account / 'ca.crt'))
    url = ('https://kubernetes.default.svc/apis/batch/v1/namespaces/' + namespace
           + '/jobs/' + os.environ['MIGRATION_JOB'])

    def fetch():
        # Re-read projected token on each attempt so token rotation is harmless.
        request = urllib.request.Request(url, headers={
            'Authorization': 'Bearer ' + (account / 'token').read_text().strip()})
        with urllib.request.urlopen(request, context=context, timeout=10) as response:
            return json.load(response)

    wait_for_migration(fetch, os.environ['MIGRATION_IMAGE'])


if __name__ == '__main__':
    main()
