# Project memory

## K3s 1.36 checkpoint — 2026-12-06

All six nodes reached v1.36.7+k3s1 through sequential 1.34.13, 1.35.11 and 1.36.7 passes. Both System Upgrade Controller Plans are paused at concurrency 0. Keep the explicit single-node selector and PDB-respecting drain. Data-bearing emptyDir pods are deliberately excluded; this procedure restarts K3s without rebooting the hosts.

The requested latest 1.37.3 remains held at the compatibility gate: cert-manager 1.21 supports through Kubernetes 1.36, and CloudNativePG 1.30 lists 1.37 as tested but unsupported. Recheck the published matrices before the next minor. CloudNativePG is now 1.30.2 (chart 0.29.2), with PostgreSQL 16.14 unchanged. Primary updates use switchover; restart waited on long-lived clients. External Secrets is 2.13.0, the last release listed as tested on 1.36, but EOL under upstream's latest-minor-only policy. All 94 previously healthy secrets passed fresh synchronization; the same three earlier failures remain.

CI stays enabled: ARC minRunners 0/maxRunners 15, both ThinkPads untainted. The canary and final real CI runs passed, with representative successful test/build jobs verified across all five workers. Requested application pauses and all 19 associated retained PVC identities were preserved.

Final SQLite/token snapshot 20261206-173741 and the matching server binary/configuration archive are encrypted and verified off the NAS. An isolated 1.36.7 API restore recovered all six node records. Temporary probe and restore resources/data were removed. Evidence and recovery copies are local under Documents/Codex/2026-12-05/k3s-upgrade; see upgrade-result.md for the full result and remaining baseline issues.

NFS CSI automatic DeleteVolume omitted the storage class's nfsvers=3,nolock options and failed its cleanup mount. The disposable probe was cleaned by verifying its sentinel, unlinking that file, removing the empty test directory, and deleting the Released PV under Retain. Production mounts and retained-data tests passed. Do not infer that automatic volume deletion is validated.


## UniFi native-only backups — 2026-12-06

The user explicitly requested one native UniFi-to-AWS backup and no custom backup code. The custom event exporter, continuous-recording exporter, coverage checks, NAS check jobs and their alerts are retired from GitOps. Do not redeploy them without a new explicit request. Their source history and existing S3 objects are preserved. The removed read-only NAS volumes used Retain; no NAS files are deleted.

UniFi Drive's existing S3 task (name: Monthly S3 Offsite Backup; legacy name retained to preserve destination layout) now includes all 17 shared drives and both personal drives, including /mydrive and UNVRBackup. It is scheduled daily at midnight Eastern. The separate personal task is disabled, preserving its successful backup and existing destination objects. The main task's catch-up is still running; complete coverage is not yet verified.

All eight Protect cameras were checked live: connected, actively recording, mode always, recordVideo enabled. NVR recording is globally enabled. Continuous local recording does not by itself prove the coverage of NAS archives or S3; compare actual source and destination before making coverage claims.

The owner chose to decrypt the local personal drive. Decryption completed and its native personal backup succeeded at 16:05:54 UTC on December 6. AWS server-side encryption and versioning remain enabled. Native backup failure, partial-completion and locked-drive email notifications remain configured; notification delivery is not tested.

NFSv4.1 support remains enabled on UNAS with its existing client allowlist. Do not change other applications' NAS access as part of retiring backup jobs. The 41 Mbps measured WAN upload is a catch-up bottleneck. Do not claim full historical backup completion based only on successful sample uploads.

## Final native configuration and pipeline retirement — 2026-12-06

Verified directly in the owner's Protect UI: off-site destination is the UNAS UNVRBackup share. The native feature is explicitly Event Archiving. Liran Room was excluded; Cameras was changed to All and Detection Types to All, saved, and remained All after navigating away and returning. All eight cameras already had Always recording enabled. This does not establish a full 24/7 recording copy in AWS.

Native Drive UI confirms the main task is scheduled daily at midnight and currently catching up (approximately 1% at inspection); personal-only task has no next run. Its API confirms 19 selected drives and no reported error codes. Complete catch-up is not yet verified.

Live cluster audit found no unifi-clients or unas-backup-check namespaces, no retired pipeline workloads, volumes, RBAC or Prometheus rules. The exporter-only firewall exception was removed previously. Both dedicated IAM users (unifi-clips-s3-writer and unas-backup-check), all their access keys and inline policies were deleted. The checker secret is scheduled for deletion with seven-day recovery. The shared unifi-clients/credentials secret now contains only recorder connection fields; its AWS keys were removed. Native unas-backup IAM user and active key remain unchanged.

The recorder account is shared with the paused ai-content-studio application and was preserved to avoid breaking that separate consumer. This is not an active backup pipeline. The unifi-clients GitHub build workflow is disabled and its repository Docker Hub secrets deleted. Local pipeline test/runtime images and the temporary probe recording/bootstrap dump were removed. Source history, inert registry images and existing S3 backup objects are retained for recovery; no running pipeline remains.
