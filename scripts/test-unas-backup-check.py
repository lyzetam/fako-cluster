#!/usr/bin/env python3
"""Exercise failure modes without AWS credentials or a mounted production NAS."""
import contextlib
import io
from pathlib import Path
import tempfile
import textwrap
import time
import types
import unittest


source = Path(__file__).resolve().parents[1] / "apps/base/unas-backup-check/configmap-script.yaml"
check = types.ModuleType("check")
exec(textwrap.dedent(source.read_text().split("  check.py: |\n", 1)[1]), check.__dict__)


class BackupChecks(unittest.TestCase):
    def setUp(self):
        self.now = time.time()
        self.quiet = contextlib.redirect_stdout(io.StringIO())
        self.quiet.__enter__()
        self.addCleanup(self.quiet.__exit__, None, None, None)

    def objects(self):
        stamp = check.dt.datetime.fromtimestamp(self.now, check.dt.timezone.utc).isoformat()
        return [{"Key": check.MAIN + name + ("/UniFi/UniFi-Protect_" + stamp[:10] + "/file" if name == "UNVRBackup" else "/file"), "Size": 1, "LastModified": stamp}
                for name in check.EXPECTED]

    def test_unchanged_personal_files_do_not_trigger_age_failure(self):
        self.assertFalse(check.check_cloud(self.objects(), [{"Size": 1, "LastModified": "2020-01-01T00:00:00Z"}], self.now, 172800))

    def test_fresh_other_drive_cannot_hide_stale_cameras(self):
        objects = self.objects()
        next(o for o in objects if "/UNVRBackup/" in o["Key"])["LastModified"] = "2020-01-01T00:00:00Z"
        self.assertTrue(check.check_cloud(objects, [{"Size": 1}], self.now, 172800))

    def test_missing_new_share_and_personal_backup_fail(self):
        self.assertTrue(check.check_cloud(self.objects()[:-1], [{"Size": 1}], self.now, 172800))
        self.assertTrue(check.check_cloud(self.objects(), [], self.now, 172800))

    def test_fresh_upload_of_old_recording_does_not_hide_current_gap(self):
        objects = self.objects()
        next(o for o in objects if "/UNVRBackup/" in o["Key"])["Key"] = check.MAIN + "UNVRBackup/UniFi/UniFi-Protect_2020-01-01/file"
        self.assertTrue(check.check_cloud(objects, [{"Size": 1}], self.now, 172800))

    def test_old_missing_file_not_hidden_by_another_present_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "missing.mov").write_bytes(b"old")
            (root / "present.mov").write_bytes(b"ok")
            objects = [{"Key": check.MAIN + "content_inbox/present.mov", "Size": 2}]
            self.assertTrue(check.check_source(objects, root, self.now + 300000, 172800))
            objects.append({"Key": check.MAIN + "content_inbox/missing.mov", "Size": 3})
            self.assertFalse(check.check_source(objects, root, self.now + 300000, 172800))
            objects[-1]["Size"] = 4
            self.assertTrue(check.check_source(objects, root, self.now + 300000, 172800))

    def test_new_files_get_upload_grace_but_empty_mount_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(OSError):
                check.check_source([], root, self.now, 172800)
            (root / "new.mov").write_bytes(b"new")
            self.assertFalse(check.check_source([], root, self.now, 172800))
        with self.assertRaises(OSError):
            check.check_source([], root, self.now, 172800)


if __name__ == "__main__":
    unittest.main()
