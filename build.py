#!/usr/bin/env python3
"""Encrypt ~/2026-recap into payload.bin for the password-protected GitHub Pages site.

Usage: python build.py [source_dir]
The password is read from ~/.2026-recap-password (never committed).
Archive format (before encryption): 4-byte big-endian manifest length, JSON manifest
[{"p": path, "t": mime, "o": offset, "n": length}], then the concatenated file bytes.
payload.bin = b"RCP1" + salt(16) + iv(12) + AES-256-GCM(ciphertext+tag); key = PBKDF2-SHA256(password, salt, 600000).
"""
import json, mimetypes, os, struct, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

SRC = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/2026-recap')
OUT = os.path.dirname(os.path.abspath(__file__))
ITER = 600_000
pw = open(os.path.expanduser('~/.2026-recap-password')).read().strip()
assert len(pw) >= 8, 'password too short'

mimetypes.add_type('image/webp', '.webp')
entries, blobs, off = [], [], 0
for root, _, files in os.walk(SRC):
    for f in sorted(files):
        if f.startswith('.'):
            continue
        full = os.path.join(root, f)
        rel = os.path.relpath(full, SRC).replace(os.sep, '/')
        data = open(full, 'rb').read()
        mime = mimetypes.guess_type(f)[0] or 'application/octet-stream'
        if mime.startswith('text/') or mime in ('application/json', 'application/javascript'):
            mime += '; charset=utf-8'
        entries.append({'p': rel, 't': mime, 'o': off, 'n': len(data)})
        blobs.append(data)
        off += len(data)
man = json.dumps(entries).encode()
plain = struct.pack('>I', len(man)) + man + b''.join(blobs)

salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode())
ct = AESGCM(key).encrypt(iv, plain, None)
open(os.path.join(OUT, 'payload.bin'), 'wb').write(b'RCP1' + salt + iv + ct)
import hashlib
open(os.path.join(OUT, 'version.txt'), 'w').write(hashlib.sha256(salt + iv).hexdigest()[:16] + '\n')
print(f'{len(entries)} files, {len(plain)/1e6:.1f} MB -> payload.bin')
