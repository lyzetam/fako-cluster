# Project memory

## UniFi native-only backups — 2026-12-06

The user explicitly requested one native UniFi-to-AWS backup and no custom backup code. The custom event exporter, continuous-recording exporter, coverage checks, NAS check jobs and their alerts are retired from GitOps. Do not redeploy them without a new explicit request. Their source history and existing S3 objects are preserved. The removed read-only NAS volumes used Retain; no NAS files are deleted.

UniFi Drive's existing S3 task (name: Monthly S3 Offsite Backup; legacy name retained to preserve destination layout) now includes all 17 shared drives and both personal drives, including /mydrive and UNVRBackup. It is scheduled daily at midnight Eastern. The separate personal task is disabled, preserving its successful backup and existing destination objects. The main task's catch-up is still running; complete coverage is not yet verified.

All eight Protect cameras were checked live: connected, actively recording, mode always, recordVideo enabled. NVR recording is globally enabled. Continuous local recording does not by itself prove the coverage of NAS archives or S3; compare actual source and destination before making coverage claims.

The owner chose to decrypt the local personal drive. Decryption completed and its native personal backup succeeded at 16:05:54 UTC on December 6. AWS server-side encryption and versioning remain enabled. Native backup failure, partial-completion and locked-drive email notifications remain configured; notification delivery is not tested.

NFSv4.1 support remains enabled on UNAS with its existing client allowlist. Do not change other applications' NAS access as part of retiring backup jobs. The 41 Mbps measured WAN upload is a catch-up bottleneck. Do not claim full historical backup completion based only on successful sample uploads.
