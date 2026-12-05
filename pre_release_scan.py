#!/usr/bin/env python3
"""Scan source files, directories, ZIP and TAR.GZ. No matched secret is printed.
Exit 0: no blockers (review warnings); 1: findings/incomplete; 2: usage error.
Use --denylist FILE or STACKCHAN_LEAK_STRINGS for optional exact secret matching.
"""
import argparse
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import zipfile

MAX_FILE = 32 * 1024 * 1024
MAX_TOTAL = 128 * 1024 * 1024
ASSIGNMENT = re.compile(r'''(?i)[a-z0-9_]*(?:api[_-]?key|secret|token|password|passwd|pwd|auth|access[_-]?key|private[_-]?key|ssid)[a-z0-9_]*\s*[:=]\s*["'](?P<value>[^"'\r\n]+)["']''')
PLACEHOLDER = re.compile(r'(?:<[^<>]+>|\{\{[^{}]+\}\}|replace-with-long-random-device-token|your_ssid|your_password|changeme|placeholder|example|dummy|TODO)', re.I)
RULES = [
    (r'Bearer[ \t]+[A-Za-z0-9._~+/-]{20,}', 'bearer credential', True),
    (r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----', 'private key marker', True),
    (r'https?://[^\s/:]+:[^\s/@]+@[^\s/]+', 'URL credentials', True),
    (r'\b(?:AKIA|ASIA)[0-9A-Z]{16}\b', 'AWS credential id', True),
    (r'\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b', 'GitHub credential', True),
    (r'\bsk-[A-Za-z0-9_-]{20,}\b', 'API credential', True),
    (r'\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b', 'JWT', True),
    (r'\b[0-9a-f]{64}\b', '64-hex value (may be a checksum)', False),
    (r'\b(?:\d{1,3}\.){3}\d{1,3}\b', 'IP address', False),
    (r'(?:[A-Za-z]:\\Users\\|/Users/|/home/)[^\s]+', 'user directory', False),
]
RULES = [(re.compile(p, re.I), label, block) for p, label, block in RULES]
FORBIDDEN = re.compile(r'\.(?:bin|elf|map|hex|a|o|pyc)$|^(?:sdkconfig(?:\.old|\.defaults\.local)?|local_denylist\.txt|\.env(?:\..*)?)$', re.I)
ARCHIVE = re.compile(r'\.(?:zip|tar|tar\.gz|tgz|gz)$', re.I)
# Documentation screenshots are intentional assets, not build output.
ASSET = re.compile(r'\.(?:png|jpe?g|webp|gif)$', re.I)


class Scanner:
    def __init__(self, known=()):
        self.known = tuple(known)
        self.blockers = self.warnings = self.total = self.members = 0

    def emit(self, label, location, blocker=True):
        if blocker:
            self.blockers += 1
        else:
            self.warnings += 1
        print(f"{'BLOCK' if blocker else 'WARN'} {ascii(str(location))}: {label}")

    def data(self, data, location, binary=False):
        self.total += len(data)
        if len(data) > MAX_FILE or self.total > MAX_TOTAL:
            raise ValueError('size limit')
        for secret in self.known:
            if secret.encode('utf-8') in data:
                self.emit('exact local denylist match', location)
        text = data.decode('utf-8', errors='replace')
        for num, line in enumerate(text.splitlines(), 1):
            loc = f'{location}:{num}'
            for match in ASSIGNMENT.finditer(line):
                if not PLACEHOLDER.fullmatch(match['value']):
                    self.emit('credential-like assignment (review)', loc)
            for pattern, label, blocker in RULES:
                for match in pattern.finditer(line):
                    self.emit(label, loc, blocker)
        if not binary and b'\0' in data:
            self.emit('binary content in source release', location)

    def member(self, name, size):
        self.members += 1
        path = PurePosixPath(name.replace('\\', '/'))
        if path.is_absolute() or '..' in path.parts or ':' in name or '\\' in name:
            raise ValueError('unsafe archive path')
        if self.members > 10000 or size > MAX_FILE or self.total + size > MAX_TOTAL:
            raise ValueError('size/member limit')
        if FORBIDDEN.search(path.name):
            self.emit('private configuration or build artifact', name)
        if any(p in {'.git', '__pycache__'} for p in path.parts):
            self.emit('repository/cache metadata in release', name)
        return path

    def payload(self, data, name):
        if ARCHIVE.search(name) or data.startswith((b'PK\x03\x04', b'\x1f\x8b')) or data[257:262] == b'ustar':
            self.emit('nested archive: scan separately; not accepted in source package', name)
        asset = bool(ASSET.search(name))
        if asset:
            self.emit('image asset included (review metadata/EXIF)', name, False)
        self.data(data, name, asset)

    def archive(self, path):
        seen = set()
        def check(name, size):
            canonical = str(self.member(name, size)).casefold()
            if canonical in seen:
                raise ValueError('duplicate archive path')
            seen.add(canonical)
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as archive:
                if archive.comment:
                    self.data(archive.comment, 'archive comment')
                for entry in archive.infolist():
                    check(entry.filename, entry.file_size)
                    if stat.S_ISLNK(entry.external_attr >> 16):
                        raise ValueError('archive symlink')
                    if entry.is_dir():
                        continue
                    if entry.flag_bits & 1:
                        raise ValueError('encrypted member')
                    if entry.comment:
                        self.data(entry.comment, 'member comment')
                    if entry.extra:
                        self.emit('ZIP extra metadata requires review', entry.filename, False)
                    self.payload(archive.read(entry), entry.filename)
        else:
            with tarfile.open(path, 'r:*') as archive:
                for entry in archive:
                    check(entry.name, entry.size)
                    if entry.isdir():
                        continue
                    if not entry.isfile():
                        raise ValueError('non-regular TAR member')
                    if entry.pax_headers:
                        self.emit('TAR extended metadata requires review', entry.name, False)
                        self.data(str(entry.pax_headers).encode(), 'TAR metadata')
                    if entry.uname not in ('', 'root') or entry.gname not in ('', 'root'):
                        self.emit('TAR owner identity requires review', entry.name, False)
                    with archive.extractfile(entry) as handle:
                        self.payload(handle.read(MAX_FILE + 1), entry.name)

    def file(self, path, location=None, binary=False):
        if path.is_symlink() or not path.is_file():
            raise ValueError('missing or non-regular file')
        location = location or path.name
        asset = bool(ASSET.search(path.name))
        if not binary and not asset and (ARCHIVE.search(path.name) or zipfile.is_zipfile(path)):
            self.archive(path)
            return
        if path.stat().st_size > MAX_FILE:
            raise ValueError('file size limit')
        if not binary:
            self.member(location, path.stat().st_size)
        if asset:
            self.emit('image asset included (review metadata/EXIF)', location, False)
        self.data(path.read_bytes(), location, binary or asset)

    def target(self, path):
        if path.is_symlink():
            raise ValueError('symlink target')
        if not path.is_dir():
            self.file(path)
            return
        def walk_error(error):
            raise error
        for current, dirs, files in os.walk(path, onerror=walk_error, followlinks=False):
            for name in dirs:
                if Path(current, name).is_symlink():
                    self.emit('directory symlink not scanned', name)
            for name in sorted(files):
                full = Path(current, name)
                self.file(full, full.relative_to(path).as_posix())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', default='.')
    parser.add_argument('--bin', dest='binary')
    parser.add_argument('--denylist')
    args = parser.parse_args(argv)
    scanner = Scanner()
    try:
        known = [s.strip() for s in os.getenv('STACKCHAN_LEAK_STRINGS', '').split(',') if s.strip()]
        denylist = Path(args.denylist) if args.denylist else Path(__file__).with_name('local_denylist.txt')
        if args.denylist or denylist.exists():
            known.extend(s.strip() for s in denylist.read_text(encoding='utf-8').splitlines()
                         if s.strip() and not s.lstrip().startswith('#'))
        scanner.known = tuple(known)
        print('Exact denylist: ' + ('configured' if known else 'not supplied; generic checks only'))
        scanner.target(Path(args.path))
        if args.binary:
            scanner.file(Path(args.binary), binary=True)
    except (OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile, tarfile.TarError):
        scanner.emit('scan incomplete: check target, permissions, archive and size limits', 'input')
    print(f'{scanner.blockers} blocker(s), {scanner.warnings} warning(s). '
          'Review warnings and licenses; this is not a publication approval.')
    return 1 if scanner.blockers else 0


if __name__ == '__main__':
    sys.exit(main())
