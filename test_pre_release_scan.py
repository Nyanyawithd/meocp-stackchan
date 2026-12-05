#!/usr/bin/env python3
"""Synthetic regression checks; no real credentials are used."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec = importlib.util.spec_from_file_location('release_scanner', Path(__file__).with_name('pre_release_scan.py'))
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)


class ReleaseScanTests(unittest.TestCase):
    def run_scan(self, args):
        output = io.StringIO()
        with patch.dict(os.environ, {'STACKCHAN_LEAK_STRINGS': ''}), contextlib.redirect_stdout(output):
            code = scan.main(args)
        return code, output.getvalue()

    def sample(self, content, binary=False, known=()):
        output = io.StringIO()
        scanner = scan.Scanner(known)
        with contextlib.redirect_stdout(output):
            scanner.data(content.encode(), 'fixture', binary)
        return scanner, output.getvalue()

    def test_bearer(self):
        credential = 'A' * 48
        scanner, output = self.sample('Bearer ' + credential)
        self.assertGreater(scanner.blockers, 0)
        self.assertNotIn(credential, output)

    def test_private_key_variants(self):
        for kind in ['', 'RSA ', 'EC ', 'OPENSSH ', 'ENCRYPTED ']:
            scanner, _ = self.sample('-----BEGIN ' + kind + 'PRIVATE' + ' KEY-----')
            self.assertGreater(scanner.blockers, 0)

    def test_url_credentials(self):
        scanner, output = self.sample('https://' + 'fakeuser:fakepassword@demo.invalid/')
        self.assertGreater(scanner.blockers, 0)
        self.assertNotIn('fakepassword', output)

    def test_aws(self):
        scanner, _ = self.sample('AKIA' + 'A' * 16)
        self.assertGreater(scanner.blockers, 0)

    def test_assignment_not_substring_placeholder(self):
        scanner, output = self.sample('device_token = "' + 'abc-example-secret-value' + '"')
        self.assertGreater(scanner.blockers, 0)
        self.assertNotIn('abc-example', output)

    def test_placeholder(self):
        scanner, _ = self.sample('device_token = "' + 'replace-with-long-random-device-token' + '"')
        self.assertEqual(scanner.blockers, 0)

    def test_denylist_redaction(self):
        value = 'synthetic-' + 'private-value'
        scanner, output = self.sample(value, known=[value])
        self.assertEqual(scanner.blockers, 1)
        self.assertNotIn(value, output)

    def test_binary_credential(self):
        value = 'Q' * 48
        scanner, output = self.sample('\0Bearer ' + value + '\0', binary=True)
        self.assertGreater(scanner.blockers, 0)
        self.assertNotIn(value, output)

    def test_missing_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = self.run_scan([str(Path(tmp, 'absent'))])
            self.assertEqual(code, 1)

    def test_own_filename_and_build_not_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'build').mkdir()
            for path in [root / 'pre_release_scan.py', root / 'build' / 'config.txt']:
                path.write_text('Bearer ' + 'B' * 48)
            code, output = self.run_scan([str(root)])
            self.assertEqual(code, 1)
            self.assertIn('2 blocker(s)', output)

    def test_archives_find_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = ('Bearer ' + 'C' * 48).encode()
            zp, tp = root / 'sample.zip', root / 'sample.tar.gz'
            with zipfile.ZipFile(zp, 'w') as archive:
                archive.writestr('sample.txt', payload)
            with tarfile.open(tp, 'w:gz') as archive:
                entry = tarfile.TarInfo('sample.txt')
                entry.size = len(payload)
                archive.addfile(entry, io.BytesIO(payload))
            for path in [zp, tp]:
                code, output = self.run_scan([str(path)])
                self.assertEqual(code, 1)
                self.assertNotIn('C' * 48, output)

    def test_unsafe_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.zip')
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('../escape.txt', 'sample')
            self.assertEqual(self.run_scan([str(path)])[0], 1)
            self.assertFalse(Path(tmp, 'escape.txt').exists())

    def test_tar_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.tar.gz')
            with tarfile.open(path, 'w:gz') as archive:
                entry = tarfile.TarInfo('link')
                entry.type = tarfile.SYMTYPE
                entry.linkname = 'target'
                archive.addfile(entry)
            self.assertEqual(self.run_scan([str(path)])[0], 1)

    def test_duplicate_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.zip')
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('Name.txt', 'sample')
                archive.writestr('name.txt', 'sample')
            self.assertEqual(self.run_scan([str(path)])[0], 1)

    def test_nested_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.zip')
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('nested.zip', 'sample')
            self.assertEqual(self.run_scan([str(path)])[0], 1)

    def test_corrupt_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.zip')
            path.write_bytes(b'not an archive')
            self.assertEqual(self.run_scan([str(path)])[0], 1)

    def test_size_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.zip')
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('large.txt', 'x' * 100)
            with patch.object(scan, 'MAX_FILE', 10):
                self.assertEqual(self.run_scan([str(path)])[0], 1)

    def test_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.zip')
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('firmware.bin', 'sample')
            self.assertEqual(self.run_scan([str(path)])[0], 1)

    def test_image_asset_is_warning_not_blocker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'shot.png').write_bytes(b'\x89PNG\r\n\x1a\n' + b'\0' * 64)
            code, output = self.run_scan([str(root)])
            self.assertEqual(code, 0)
            self.assertIn('image asset included', output)

    def test_image_asset_still_scanned_for_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'shot.png').write_bytes(b'\x89PNG\r\n\x1a\n' + b'Bearer ' + b'D' * 48)
            code, output = self.run_scan([str(root)])
            self.assertEqual(code, 1)
            self.assertNotIn('D' * 48, output)

    def test_binary_non_image_still_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'blob.dat').write_bytes(b'\0' * 64)
            code, output = self.run_scan([str(root)])
            self.assertEqual(code, 1)

    def test_clean_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'sample.zip')
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('readme.txt', 'Hello, source release.')
            self.assertEqual(self.run_scan([str(path)])[0], 0)


if __name__ == '__main__':
    unittest.main()
