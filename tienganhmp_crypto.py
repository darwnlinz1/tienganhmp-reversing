"""
tienganhmp - Reverse-engineered field encryption.

The target web application encrypts a field value with DES in ECB mode, using a
key derived from an MD5 hash of the user's email and the value itself. This is a
standalone Python module that reproduces that logic for security-research
purposes only.
"""

import base64
import hashlib

from Crypto.Cipher import DES


def pkcs7_pad(data: bytes, block_size: int = 8) -> bytes:
    """Pad data to a multiple of the DES block size (8 bytes) using PKCS#7."""
    pad = block_size - len(data) % block_size
    return data + bytes([pad]) * pad


def encrypt_field(email: str, value: str) -> str:
    """
    Reproduce the target's field encryption.

    Steps (as reverse-engineered):
      1. seed    = lower(email) + "." + value
      2. key     = first 8 bytes of MD5(seed) as a hex string
      3. cipher  = DES / ECB
      4. output  = Base64( cipher.encrypt( PKCS7(value) ) )
    """
    seed = (email.lower() + "." + value).encode()
    md5_hex = hashlib.md5(seed).hexdigest()
    key = md5_hex.encode()[:8]

    cipher = DES.new(key, DES.MODE_ECB)
    ciphertext = cipher.encrypt(pkcs7_pad(value.encode()))
    return base64.b64encode(ciphertext).decode()


if __name__ == "__main__":
    sample_email = "demo@example.com"
    sample_value = "1234567890"

    print(f"[*] Email : {sample_email}")
    print(f"[*] Value : {sample_value}")
    print(f"[+] Encrypted (B64): {encrypt_field(sample_email, sample_value)}")
