# Project memory

## UNAS backup monitoring — 2026-12-06

- Native UniFi Drive S3 tasks now run daily (main midnight, personal 01:00 Eastern). Their existing names and S3 prefixes were preserved. The personal task succeeded after the encrypted drive was unlocked; keep encryption enabled.
- The main task includes all 17 shared drives and Connor’s personal drive. The owner’s personal drive has its own task. Its initial catch-up is not yet verified complete.
- NFSv3 mountd could not be reached from a cluster node although rpcbind and NFS responded. UNAS max protocol is now 4.1, with the existing client allowlist preserved. A read-only NFSv4.1 mount of `/content_inbox` succeeded from thinkpad01.
- S3 and source checks are independent six-hour CronJobs. S3 requires every currently nonempty shared-drive prefix, the personal prefix, and UNVR uploads within 48h. Source check compares all content_inbox files older than 48h by key/size. Neither is a universal checksum/completeness check. UniFi emails native backup failures, partial completion and locked-drive events.
- Dec 6 audit: 3,329 mature content_inbox files were missing or size-mismatched in S3; Sony prefixes absent; UNVR latest upload Oct 3 UTC. Keep alerts active until the backlog actually clears.
- One existing small STANDARD S3 object was restored and its SHA-256 matched the NAS source. Deep Archive recovery and full continuous NVR recording coverage remain unverified.
- The main job began uploading October camera backlog on December 6. S3 monitoring also checks recent recording-date folders: a fresh upload of old footage must not hide missing current footage.
- Regression tests: `python3 scripts/test-unas-backup-check.py`; render validation: `make verify`. The test also passed in the pinned AWS CLI image. NFS legacy Retain PV/PVC remain for rollback; do not delete data or claims as routine cleanup.

## Continuous Protect backup — 2026-12-06

The user requested all continuous recordings. `unvr-continuous-backup` runs the separate `continuous.py` entrypoint from unifi-clients without overlapping runs, exporting all main/package streams directly to AWS using existing ExternalSecret credentials. It holds an S3 lease and checkpoints per verified SHA-256 upload; independent live/history cursors allow current footage and retained-history catch-up. `unvr-continuous-check` reads coverage state every ten minutes. Alerts detect the latest failed run and lack of successful runs over 30 minutes. Pending windows remain explicit; do not reset checkpoints to clear failures. Live deployment/restore validation must be recorded after deployment.

Live verification: the recorder was blocked from the Servers zone. A narrow UniFi exception now allows only the six cluster node addresses to recorder HTTPS; all seven current addresses have verified DHCP reservations. No existing policy scopes changed. Do not broaden Servers-to-Default access. Gateway speed test reports 41 Mbps upload, and the native NAS backlog saturates it. Continuous exporter PRs 4–6 fix read-only session storage, overlap three uploads safely, and detect unstarted streams/stalled historical progress. The one-minute Cron schedule with Forbid avoids idle gaps after bounded runs; it does not run concurrent exporters. One actual 106,861,880-byte recording restored from S3 with an exact SHA-256 match. Initial camera coverage and history catch-up remain in validation.

UNAS owner drive decryption completed and the post-decryption personal backup succeeded at 16:05:54 UTC on December 6. The shared-drive native backlog remains in progress with no reported error codes. AWS server-side encryption remains enabled.
