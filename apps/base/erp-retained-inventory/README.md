# Retained ERP metadata reader — active reconciliation, delivery held

This existing PR is now ONLY the reader prerequisite. Merging it adds an active
namespace, three NEW alias PV/PVC pairs, deny-all NetworkPolicy resource controls and suspended Job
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

1. Gate reviews this exact foundation head with Probe and normal CI. The Job
   has `suspend: true`; the namespace, policies and alias bindings are active
   reconciliation, but there must be no reader pod or retained-file access.
   No ERP delta, original binding change, new PR/reservation or hold waiver.
2. After Gate explicitly admits **foundation delivery**, merge through normal
   Git/Flux. Observe the applied revision, restricted namespace label, deny-all
   NetworkPolicy, ResourceQuota and LimitRange, three correctly prebound alias
   PVCs, and Job `spec.suspend=true` with zero pods. Compare the original three
   PV bindings to the preserved receipt. Flux Ready alone is not acceptance.
   The apps Flux Kustomization has no wait/Job health check; the suspended Job
   must not be mistaken for a completed inventory.
3. With that namespace now present, run exact rendered PVC/policy/suspended-Job
   server dry-runs and an **unsuspended candidate** server dry-run without
   persistence. Validate its Pod template separately with server dry-run too:
   Job admission does not establish Pod Security or quota admission for a pod.
   Use a non-persisted Pod carrying the exact template, namespace and labels.
   Confirm quota headroom and actual CNI enforcement evidence from existing
   controller configuration/receipts; policy existence is not enforcement proof.
   Missing enforcement evidence blocks execution, not foundation creation.
4. Kubo records these receipts for Gate. A separately reviewed forward Git
   change may enable execution only after exact-head Probe/Gate and normal CI
   admit it; do not imperatively unsuspend or start a diagnostic reader. Keep
   all execution holds until that decision. This separates namespace admission
   from runtime proof without requiring an uncreated namespace to pass a check.
5. After admitted execution, require actual read-only mount flags, effective UID
   access and sanitized Job status/events/logs, Complete plus INVENTORY_COMPLETE.
   The present script does not emit mount flags: the execution change must add
   a fail-closed, metadata-only mount/identity preflight and its tests before
   any retained file traversal. Do not attempt writes to prove read-only state.
   UID/GID 1000 and image provenance findings remain open for explicit review;
   do not switch to root, chown files or waive registry policy. Preserve failure
   evidence and repair forward; no retry loop or permission relaxation.
6. Inventory alone cannot match April NFS DBs to sites used through May. Locate
   final local-path data or matching backup; then separately reviewed isolated-copy
   restore with existing approved scratch, no external sends/production writers.

Recovery is forward-only. Keep Retain/prune-disabled aliases and original data;
a failed reader does not authorize deleting volumes, relaxing permissions or
activating ERP. Any removal/cleanup needs a separately reviewed non-destructive
plan. There is no TTL or automatic cleanup.

## Immutable Job replacement — execution remains held

The current suspended v1 Job has an immutable Pod template. Adding mount/identity
preflight is not an in-place edit, and the namespace permits only one Job and one
Pod. Kubo must use these separately reviewed forward Git stages; do not combine
them into a single reconciliation or use Flux force replacement:

1. Before retirement, record the applied foundation revision, v1 UID, suspension,
   zero Pods, quota usage, three alias bindings and unchanged original bindings.
   Preserve any unexpected status/events/logs and stop if any Pod or execution
   exists. Prepare and review the complete v2 preflight/template and tests before
   retiring v1; retain the v1 manifest in Git history.
2. A retirement Git change removes ONLY the v1 Job document from deployed manifests
   in reader.yaml, alongside the phase-specific test changes required below.
   Keep the namespace, NetworkPolicy, quota, LimitRange and every PV/PVC unchanged.
   The apps Flux Kustomization has prune=true; v1 has no prune-disable annotation,
   so normal Flux garbage collection retires that Job. No kubectl delete, forced
   replacement, namespace removal, PVC/PV cleanup or quota increase is permitted.
   Verify the retirement revision reconciled, v1 NotFound, zero Pods and
   count/jobs.batch=0 before advancing. If pruning stalls, stop and repair forward.
3. A separate creation Git change adds v2 with its reviewed preflight, still
   suspend=true. Check the exact candidate Job and Pod template with server
   dry-run after retirement. After admitted delivery verify v2 UID, suspension,
   zero Pods and count/jobs.batch=1. Recheck all protected bindings and policies.
   Never create a concurrent successor or reuse v1 with a changed template.
4. Only after registry/identity disposition, namespaced admission, quota/CNI
   evidence and exact-head Probe/Gate/normal CI admit execution, a third Git
   change toggles only v2 suspend to false in deployed manifests, alongside the
   phase-specific test changes below. The first container operations must
   fail closed on unexpected UID/GID or mount flags before traversing retained
   files. No write probes. Runtime evidence remains a post-execution requirement.

Each transition must include reviewed tests for its exact phase in the same PR;
normal CI must pass before that transition is eligible. The current tests are
foundation-only: both select a Job from reader.yaml, and the offline test requires
suspend=true. Do not carry those assumptions unchanged into retirement/execution,
or bypass the tests to make a transition pass:

- Retirement: update scripts/tests/test_erp_retained_inventory.py to require zero
  deployed Jobs and preserve namespace, deny-all policy, quota/LimitRange and all
  three read-only Retain aliases. Keep the reviewed reader template as an explicit
  non-deployed fixture, outside the Kustomize resource graph; update both test
  scripts to exercise its script/image/security invariants. Keep shell failure
  and pinned-image permission cases in the existing CI workflow, not skipped.
  Prove rendered manifests have zero Jobs; a fixture must never recreate v1.
- Suspended v2 creation: retarget both tests to the exact deployed v2 template;
  assert exactly one Job with the reviewed v2 name, suspend=true, embedded-script
  equality, fail-closed preflight and all existing read-only/NAS/UID protections.
  Add preflight failure cases; old image receipts alone do not cover new script.
- Execution: change the offline phase assertion to require the exact reviewed v2
  name and suspend=false, with a comparison proving the deployed-manifest delta
  from admitted v2 is suspend-only. Retain every preflight, failure-injection,
  quota, policy, identity and read-only assertion in both suites. No permissive
  assertion accepting either suspension value or missing Job is allowed.

Kubo owns these test updates; Probe/Gate must review them with each exact-head
transition and normal CI. This procedure does not implement or admit those future
phases; today's foundation tests continue to require the suspended v1 Job.

No retirement, v2 creation or execution is part of this foundation PR. A failed
future v2 retains evidence and data; any further replacement follows the same
separated retirement/creation review, never an automatic retry or volume removal.

## Registry disposition — unresolved, concrete next action

KSV-0125 remains open. The unchanged alpine/k8s digest has synthetic behavior
receipts; those do not establish publisher provenance or registry approval.
The repository scan supplies no custom trusted-registry list. The upstream
[KSV-0125 rule](https://github.com/aquasecurity/trivy-checks/blob/main/checks/kubernetes/uses_untrusted_registry.rego)
uses GCR/ECR/Azure defaults, excluding Docker Hub. No allowlist, suppression or
policy relaxation is introduced by this PR.

On December 13, a read-only HTTPS manifest HEAD against mirror.gcr.io returned
200 and the exact existing digest. This is NOT a suitable permanent replacement:
[Google's cache documentation](https://docs.cloud.google.com/artifact-registry/docs/pull-cached-dockerhub-images)
says cached availability is not guaranteed, directs use through daemon mirror
configuration, and does not attest upstream image safety. No manifest is changed
to that cache and no daemon/image/container configuration was touched.

The kubo AWS profile's ecr:DescribeRepositories request in us-east-1 was denied.
Conduit is the access owner for the next bounded action: use existing authorized
access to identify an already approved durable registry/repository and its
publisher/provenance requirements, or establish that none exists. Do not widen
Kubo's own login, create resources, spend, rotate credentials or copy images as
part of that read-only discovery. If an approved destination exists, Kubo must
record source publisher/build provenance and registry-owner admission, then use
an authorized remote copy of the exact OCI index and referenced manifests/blobs;
verify destination digests before proposing an image-reference-only correction.
Changed bytes require new tests; unchanged bytes reuse the existing synthetic
receipts. If no approved destination exists, report the exact proposed resource,
owner and price for Landry's decision before creating it. No registry clearance
or foundation merge is claimed until the normal finding disposition is evidenced.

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
