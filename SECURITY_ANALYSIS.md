# Security Analysis — tienganhmp Client-Side Encryption

**Document type:** Security research write-up
**Author:** darwnlinz1
**Status:** Public, sensitive material redacted

## 1. Executive Summary

This research analyzes how the tienganhmp web application encrypts a field value
on the client side before sending it to the server. The application uses **DES in
ECB mode with PKCS#7 padding** and derives its key from an **MD5 hash of the
user's email concatenated with the value being encrypted**. Because the key is
derived entirely from data that is known or recoverable, and because DES/ECB/MD5
are all outdated primitives, the scheme functions as **obfuscation rather than
real encryption**. This report documents the analysis method, assesses the risk,
and proposes fixes based on modern best practices.

## 2. Scope & Ethics

- All analysis was performed against a target I have **legitimate access to, on my
  own machine**, for educational and security-research purposes.
- **No systems were attacked.** No unauthorized access was made to any server or
  to anyone's account.
- This report contains **no real credentials and no exploit code**. All emails and
  values shown are `dummy` placeholders for illustration.
- Goal: demonstrate the ability to read and evaluate a closed cryptographic scheme
  and to propose how it should be fixed.

## 3. Methodology

- **Environment:** a personal, isolated machine with no impact on other systems.
- **Approach:**
  1. Observe when and how a field value is transformed before it leaves the
     client.
  2. Analyze the logic to determine the cipher, mode, padding, and key-derivation
     steps.
  3. Independently reproduce the mechanism with a standalone Python module (using
     `pycryptodome`) to verify understanding — runnable with **dummy** inputs.
- **Definition of "understood correctly":** the module reconstructs the exact
  output the original application produces, without reusing its code.

## 4. Technical Findings

**Cipher:** DES in **ECB** mode with **PKCS#7** padding (8-byte block).

**Key derivation:**

1. Build a seed: `seed = lower(email) + "." + value`.
2. Compute `MD5(seed)` and take its 32-character hex string.
3. Use the **first 8 characters** of that hex string (as ASCII bytes) as the DES
   key.

**Data flow:**

```
[email + "." + value]
        │
        ▼
[MD5 → take first 8 hex chars as the DES key]
        │
        ▼
[DES / ECB encryption of PKCS#7-padded value]
        │
        ▼
[Base64 encoding] ──► sent to the server
```

## 5. Security Assessment

- **The key is not secret.** It is derived from the `email` and the `value`. The
  `value` is the very data being encrypted, and the email is known, so anyone who
  knows the inputs can reconstruct the key. This makes the scheme **obfuscation,
  not confidentiality**.
- **DES is broken.** Its effective key length is only 56 bits and it is
  brute-forceable on modern hardware. The standard replacement is AES.
- **ECB mode leaks structure.** Identical plaintext blocks produce identical
  ciphertext blocks (the classic "ECB penguin" problem). A mode with an IV and
  built-in integrity, such as AES-GCM, should be used instead.
- **Low key entropy.** Taking the first 8 characters of an MD5 hex string means
  each key byte is restricted to `[0-9a-f]`, drastically shrinking the key space
  compared with 8 random bytes.
- **MD5 is broken.** MD5 is unsuitable for any security-sensitive use.
- **No integrity/authentication.** DES/ECB provides no guarantee the data was not
  tampered with.
- **Context note:** the transport channel is usually already protected by TLS, so
  this client-side layer is mostly *security theater* — it looks protective
  without meaningfully increasing security.

## 6. Recommendations

If this were my own application, I would:

1. **Replace DES with AES-256**, and **ECB with an authenticated mode
   (AES-256-GCM)**.
2. **Never derive a key from the plaintext.** A key must not be recoverable from
   the data it protects.
3. **Use a proper key-derivation function** (Argon2 or PBKDF2 with a random salt)
   if a key must be derived from a secret — and never from public inputs like an
   email.
4. **Drop MD5** entirely; use SHA-256 or stronger where hashing is required.
5. **Add integrity/authentication** so tampering is detectable (native with
   AES-GCM).
6. **Rely on TLS as the primary transport-security layer**, treating client-side
   encryption as an addition rather than a replacement.

## 7. Conclusion & What I Learned

This exercise built skills in analyzing a symmetric block cipher (DES/ECB),
understanding key-derivation logic, and recognizing why deriving a key from known
inputs turns "encryption" into mere obfuscation. Compared with RSA-based login
schemes, it highlights a different failure class: the algorithm choice and the key
management — not just the padding — are what leave the design insecure.

> *Disclaimer: This document is for educational and security-research purposes
> only. It contains no exploit code and no real credentials.*
