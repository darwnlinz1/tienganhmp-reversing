# tienganhmp — Client-Side DES Crypto (Reverse Engineered)

A standalone Python module that reproduces the client-side field-encryption logic
used by the tienganhmp web application. The project is a **security research
exercise**: it documents how the application derives a key and encrypts a value
before sending it to the server, and evaluates the design against modern
cryptographic best practices.

> Full technical breakdown: see [`SECURITY_ANALYSIS.md`](./SECURITY_ANALYSIS.md).

## Mechanism

1. A seed string is built from the user's email and the value:
   `seed = lower(email) + "." + value`.
2. A key is derived as the **first 8 bytes of `MD5(seed)`** (taken from its hex
   string).
3. The value is encrypted with **DES in ECB mode** using **PKCS#7 padding**.
4. The ciphertext is Base64-encoded and sent to the server.

## Requirements

- Python 3.8+
- [`pycryptodome`](https://pypi.org/project/pycryptodome/)

## Installation

```bash
git clone https://github.com/darwnlinz1/tienganhmp-reversing.git
cd tienganhmp-reversing
pip install -r requirements.txt
```

## Usage

Run directly for a quick test using **dummy** values:

```bash
python tienganhmp_crypto.py
```

Use as a module:

```python
from tienganhmp_crypto import encrypt_field

encrypted_b64 = encrypt_field("demo@example.com", "1234567890")
print(encrypted_b64)
```

## Security Notes

The scheme relies on broken/outdated primitives (DES, ECB mode, MD5) and derives
its key entirely from values that are known or recoverable, so it functions as
obfuscation rather than real encryption. Recommended fixes — AES-256-GCM, a proper
key-derivation function, and never deriving a key from the plaintext — are detailed
in [`SECURITY_ANALYSIS.md`](./SECURITY_ANALYSIS.md).

## Disclaimer

This project is intended for **educational and security research purposes only**.
It contains no real credentials and no exploit code. The author is not responsible
for any misuse of this code.
