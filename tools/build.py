"""Build the password-protected index.html.

The readable site lives outside this repository (it must not be published).
This script inlines its CSS, JS and images into one page, encrypts that page
with AES-256-GCM using a key derived from the password (PBKDF2-SHA256), and
writes index.html: a small lock screen that decrypts the site in the browser.

Usage:
    SITE_PASSWORD='...' python3 tools/build.py path/to/source
The password is read from the SITE_PASSWORD variable, or asked for if unset.
"""
import base64
import getpass
import json
import mimetypes
import os
import re
import sys
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITERATIONS = 600_000
ROOT = Path(__file__).resolve().parent.parent


def inline(src: Path) -> str:
    html = (src / "index.html").read_text(encoding="utf-8")

    def css(m):
        return "<style>\n" + (src / m.group(1)).read_text(encoding="utf-8") + "\n</style>"

    def js(m):
        code = (src / m.group(1)).read_text(encoding="utf-8")
        return "<script>\n" + code.replace("</script", "<\\/script") + "\n</script>"

    def img(m):
        path = src / m.group(1)
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        return 'src="data:%s;base64,%s"' % (mime, base64.b64encode(path.read_bytes()).decode())

    html = re.sub(r'<link rel="stylesheet" href="([^"]+)">', css, html)
    html = re.sub(r'<script src="([^"]+)"></script>', js, html)
    html = re.sub(r'src="(assets/img/[^"]+)"', img, html)
    html = html.replace('content="assets/img/hero.jpg"', 'content=""')
    return html


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    password = os.environ.get("SITE_PASSWORD") or getpass.getpass("Site password: ")
    page = inline(src).encode("utf-8")

    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITERATIONS).derive(password.encode("utf-8"))
    data = AESGCM(key).encrypt(iv, page, None)

    payload = {
        "iter": ITERATIONS,
        "salt": base64.b64encode(salt).decode(),
        "iv": base64.b64encode(iv).decode(),
        "data": base64.b64encode(data).decode(),
    }
    template = (ROOT / "tools" / "lock-template.html").read_text(encoding="utf-8")
    out = template.replace("/*PAYLOAD*/null", json.dumps(payload))
    (ROOT / "index.html").write_text(out, encoding="utf-8")
    print(f"Wrote index.html ({len(out) // 1024} KB, site {len(page) // 1024} KB encrypted)")


if __name__ == "__main__":
    main()
