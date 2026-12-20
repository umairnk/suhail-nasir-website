# Suhail Nasir website

Password-protected website for Suhail Nasir, speaker, corporate trainer and communication coach.

`index.html` is a lock screen. The whole site (text, styles and photos) is stored inside it encrypted with AES-256-GCM, using a key derived from the password (PBKDF2-SHA256, 600,000 rounds). Visitors without the password can't read any of it, even from the page source.

The readable source is kept outside this repository so it is never published.

## Rebuild after editing the source

    pip install cryptography
    SITE_PASSWORD='the password' python3 tools/build.py path/to/source

## Publish with GitHub Pages
Settings → Pages → Source: "Deploy from a branch", Branch: `main`, folder `/ (root)`.
