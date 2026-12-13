# ERPNext migration safety

The pinned chart's default shell masks a failed migration if maintenance-off succeeds.
The HelmRelease patches that shell to `bash -ec`: maintenance-on or migration failure
stops execution, preserves its status and never executes maintenance-off. A failed
maintenance-off also fails the Job. No `--skip-failing` is enabled.

Every new ERPNext Deployment pod (web, nginx, scheduler, socketio and all three
workers) waits for the named migration Job's `Complete=True`, matching image, and
absence of failure/deletion. Missing Job, denied API access and timeout keep the
application blocked. The namespace Role permits only `get` on that one Job.
Valkey and MariaDB are deliberately not gated: the migration needs them.

The Job name is versioned (`amig-erp-migrate-v16-63-0-r1`). For a later image or
forward repair, update its name/revision, gate image/expected image, gate Job name
and Role resourceNames together; regression checks catch version/permission drift.
Never reuse a successful Job name for changed migration behavior. Preserve failed
Job evidence. Do not delete a successful Job while current application pods still
need it to pass their init gate. No TTL is configured.

## Operational acceptance — still required before merge/upgrade

This source change gates **new** pods only. It cannot stop already-running writers.
Operations must quiesce traffic and scheduler, drain queued/in-flight work, and
prove all old web/worker/socketio writers are stopped before starting the upgrade.
Do not use maintenance mode alone as evidence that queued workers are drained.
Confirm actual site inventory matches the configured migration site. Fresh install
ordering (site creation/configuration) is not established by this upgrade repair.

Prove an isolated restore from a matching MariaDB backup plus public/private site
files, protected site/common configuration and installed-app inventory. Shared
Postgres backups are not ERPNext backups. Do not include backup contents or secrets
in PR evidence. Kubo supplies operational evidence; Gate checks all holds before
merge. Source tests do not waive these requirements or any sibling PR hold.

On migration failure: keep maintenance and writers stopped, retain Job logs and
original data, diagnose and repair forward using a new Job revision after review.
Never downgrade application code against a migrated schema. Upgrade remediation
is explicitly disabled to avoid automatically rolling back after a partial migration.

## Offline verification

Download chart 8.0.89 once with `helm pull erpnext --repo https://helm.erpnext.com
--version 8.0.89 --untar --untardir /your/scratch` (one command). Then run:

```sh
ERPNEXT_CHART_DIR=/your/scratch/erpnext python3 scripts/tests/test_amig_erp_migration.py
make verify
```

Tests render the real pinned chart and apply the same Kustomize patches as Flux.
All bench calls and Kubernetes API responses used by tests are fake; no cluster
credentials or connection, real database, migration, or restore is used.
