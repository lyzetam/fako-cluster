# Retained ERP metadata reader — active reconciliation, delivery held

This existing PR is now ONLY the reader prerequisite. Merging it adds an active
namespace, three NEW alias PV/PVC pairs, deny-all NetworkPolicy and bounded Job
through apps/staging (production). It does not activate ERP or alter the original
Released PV bindings. Gate must independently approve reader deployment before
merge/delivery; old ERP upgrade reviews do not apply.

## Preserved upgrade work — OPEN, not superseded

Exact original head: `cd88eba6eea6d91ff405aaf891db5611474b6c87`.
[Remote archive](https://github.com/lyzetam/fako-cluster/tree/archive/pr457-upgrade-cd88eba6-20261213)
was verified before scope replacement. A complete-history bundle was verified and
cloned into a separate bare repository, which recovered the exact archive head.
Bundle SHA256: `d7c1841453126efaf605fb2c3975a793beb37bfb8380178ad9d14c5893a246fa`.
[Tracker preservation/owners/unfinished criteria](https://linear.app/lztechnology/issue/LZT-439/burn-down-open-prs-and-enforce-the-five-pr-limit-at-factory-intake#comment-1ae1ca29)
remain open; this PR must not close that ticket. The original
[UPGRADE.md](https://github.com/lyzetam/fako-cluster/blob/cd88eba6eea6d91ff405aaf891db5611474b6c87/apps/base/amig-erp/UPGRADE.md)
and all migration code/tests are preserved there, not deleted from history.

Kubo retains actual site/app/version and matching-generation inventory, final
local-path/backup discovery, coherent DB plus public/private files and protected
configuration, isolated verified copies and actual matched-data restore before
upgrade merge. Forge retains version-path/fresh-install ordering, fail-closed
per-site migration and matching new-pod Job/image/RBAC gates. Kubo retains writer
quiescence, scheduler/traffic stop, queue/in-flight drain, final consistent backup,
migration/schema/apps/files/login/scheduler/worker/queue and tunnel acceptance.
Gate retains upgrade operational holds and exact-head review/CI. Original data
and failed logs must survive; failures retain maintenance/writer stop and require
reviewed forward repair/new Job revision, never schema downgrade. Inventory is
NOT restore proof; no fresh-site choice or ERP activation is authorized here.

## Scope and privacy

The existing `ugnas.landryzetam.net` DNS name was privately resolved against all
three retained PV server records. This is the concrete DNS mechanism permitted by
repository policy, not an unresolved placeholder or public private-address value.
Recheck resolution privately before merge; a mismatch blocks delivery.
Only the three exact subdirectories in reader.yaml are mounted. No parent-share
mount, original claimRef mutation, fsGroup/chown, secret/token, hostPath, service,
privilege or writable volume. New aliases use Retain and Flux prune disabled;
namespace/PVC prune is disabled too. Never delete original or alias volumes.

ReadOnlyMany + CSI readOnly + mount ro/nosuid/nodev/noexec + volume and container
readOnly are independent safeguards. Node CSI performs the mount; pod deny-all
network policy does not govern that node traffic. Verify CNI enforcement and
actual mount read-only behavior; YAML alone is not that proof. UID/GID 1000 may
lack historical file access: preserve errors, do not add root or chmod/chown.

The 300-second no-retry Job performs bounded-depth stat metadata. Only apps.txt,
MariaDB/MySQL version markers and xtrabackup_checkpoints are hash candidates.
site_config.json and common_site_config.json are NEVER hashed or read; stat is
metadata-only. No database or arbitrary file content is printed. No symlinks are
followed. Stat/hash failures are collected separately from output; batched find
propagates child-shell errors. Any failed operation exits nonzero and suppresses
INVENTORY_COMPLETE. Partial output is not a completion receipt. Permission or
traversal errors do not mean empty data. Preserve sanitized logs privately.

## Reader-specific acceptance, Kubo executes / Gate admits

1. Fresh final-head Probe/Gate deployment review and normal CI; six failure/success
   cases, secret-config non-read regression, full five-root renders, diff check.
   Verify no ERP image/migration/config delta against current main.
2. Verify retained names/paths/server and original bindings unchanged, no alias
   collision, CSI installed, node mount availability, UID access and worker
   capacity (25m CPU / 32Mi request; 100m / 128Mi limit). No new paid resources.
3. Validate schema/admission without persisting objects. A not-yet-existing
   namespace may block namespaced server dry-runs; disclose that rather than
   creating it imperatively. Confirm restricted Pod Security and deny-all policy.
4. After Gate admits delivery through Git/Flux, verify alias PV/PVC binding only,
   Job mount restrictions and bounded execution, Complete plus INVENTORY_COMPLETE.
   Use status/events/logs only. Never read raw secret/config values. A failed Job
   keeps evidence and all ERP holds; fix forward in reviewed Git, no restart loop.
5. Inventory alone cannot match April NFS DBs to sites used through May. Locate
   final local-path data or matching backup; then separately reviewed isolated-copy
   restore with existing approved scratch, no external sends/production writers.

Recovery is forward-only. Keep Retain/prune-disabled aliases and original data;
a failed reader does not authorize deleting volumes, relaxing permissions or
activating ERP. Any removal/cleanup needs a separately reviewed non-destructive
plan. There is no TTL or automatic cleanup.

## Automation ownership

Kubo owns this existing branch. PR #457 carries `stop-updating` (Renovate's
[documented stop label](https://docs.renovatebot.com/configuration-options/#stopupdatinglabel))
and `merge-hold`, no auto-merge. Do not request Renovate rebase/retry or remove
that label. Future ERP upgrades require their preserved operational criteria and
normal reservation admission; do not resurrect image changes on this reader PR.

## December 13 predeployment receipts

Verified locally: six injected shell cases plus secret-config non-read assertions;
seven cases in the exact pinned container image (success, stat, hash, child exit125,
traversal, missing root, actual unreadable hash target). Pinned-image fixtures use
only synthetic files on ephemeral tmpfs, UID1000, no network/capabilities, read-only
root and host input; no retained-data access. Initial host-mounted mode000 fixture
failed due to Docker file-sharing behavior; Linux tmpfs permission fixture replaced
that invalid test setup. Runtime NFS behavior is not established by these tests.

All three original PVs remain Released; new aliases and namespace do not exist.
NFS CSI driver is installed. Worker allocated requests leave capacity for this Job
and the separately reviewed single-connector tunnel surge; this is a point-in-time
capacity check, not a future reservation. Namespace and all three alias PVs passed
server dry-run admission with no persistence. Exact namespaced PVC/NetworkPolicy/Job
server dry-runs returned Namespace NotFound. Kubo/Gate must account for that
remaining validation limit in independent deployment review, not call it a pass.

No reader is deployed. No live mount, UID readability, CNI enforcement, generation
matching, isolated matched-data restore or ERP activation has been verified.
