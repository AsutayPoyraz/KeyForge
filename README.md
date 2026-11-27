# 🔐 KeyForge

**KeyForge** is a modern, dark-themed desktop password manager with a fully local, on-device, **encrypted** vault.

## Features

- 🎨 **Modern dark UI** built with `tkinter`
- 🌐 **Bilingual** — Turkish and English interface, switchable at runtime
- 🔑 **Five password generation modes**: Easy, Medium, Hard, Ultra, and Diceware (memorable word-based passphrases)
- 📊 **Live strength meter & entropy estimation** — keyspace-based entropy calculation with estimated crack time
- 🔒 **Encrypted vault** — all data is encrypted at rest with a key derived from your master password (PBKDF2-HMAC-SHA256 + Fernet/AES); nothing is stored in plain text
- 🙈 **Masked password list** — passwords are hidden by default in the table and only revealed via the copy action
- 📋 **One-click copy** to clipboard, with automatic clipboard clearing after 30 seconds
- 🗑️ **Manage saved accounts** — add, view, and delete entries from a table view
- 🛡️ **Automatic backup** of incompatible/legacy vault files on format changes
- 📍 **Fully local** — `vault.json` never leaves your device, no network calls

## Requirements

- Python 3.x
- [`cryptography`](https://pypi.org/project/cryptography/) — used for vault encryption

```bash
pip install cryptography
```

## Usage

```bash
python main.py
```

On first run, you'll be asked to create a **master password** (minimum 8 characters) — this is used to encrypt your vault. On later runs, you'll need to enter it to unlock the vault.

⚠️ **If you forget your master password, your vault data cannot be recovered.**

The vault file (`vault.json`) will be created automatically in the same directory, encrypted, with restrictive file permissions (owner-only read/write on POSIX systems).

## Password Generation Modes

| Mode | Length | Character Set |
|------|--------|----------------|
| Easy | 8 | lowercase + digits |
| Medium | 12 | upper/lowercase + digits |
| Hard | 16 | upper/lowercase + digits + standard symbols |
| Ultra | 24 | upper/lowercase + digits + full punctuation |
| Diceware | 4 words | randomly combined dictionary words |

## Security Notes

- Passwords are generated using Python's `secrets` module (cryptographically secure randomness).
- The vault is encrypted at rest using a key derived from your master password via PBKDF2-HMAC-SHA256 (390,000 iterations) and Fernet (AES-128-CBC + HMAC).
- No data ever leaves your device; there is no network functionality.
- The built-in Diceware wordlist is small (~200 words) for demonstration purposes. For real-world use, swap in a larger wordlist such as the [EFF large wordlist](https://www.eff.org/dice) (7,776 words) for stronger passphrases.
- This project is intended for learning/personal use. It has not undergone a professional security audit — evaluate it yourself before relying on it for highly sensitive credentials.

## License

Feel free to use, modify, and distribute this project as you like.
