# Amy’s 2026

Password-protected photo recap. `payload.bin` is the site encrypted with AES-256-GCM (key from PBKDF2-SHA256, 600k rounds); `index.html` asks for the password and `sw.js` serves the decrypted copy from the browser cache.

To update: edit `~/2026-recap`, run `python build.py` (needs the `cryptography` package and `~/.2026-recap-password`), then commit and push.
