# Third-party test vectors

These files are copied unchanged (the Ed25519 file is cut to its first 32 lines) from the Python package
`cryptography_vectors` 51.0.1, downloaded from PyPI on 19 December 2026. The package's metadata states the
licence `Apache-2.0 OR BSD-3-Clause`; it is maintained by the Python Cryptographic Authority (pyca/cryptography).
The origin of each file, as stated in the package or the file itself, is given below. Those origins were not
checked against the original documents.

| File here | Path in the package | Stated origin | SHA-256 of the file here |
|---|---|---|---|
| `ed25519_sign_first32.input` | `asymmetric/Ed25519/sign.input` (lines 1–32) | Ed25519 `sign.input` test set (format: secret‖public : public : message : signature‖message :) | `1f8de7c3dab2359add4f148f52e684c8f2cad3a262d4ef699f9dc0054f3e90c4` |
| `x25519_rfc7748.txt` | `asymmetric/X25519/rfc7748.txt` | "From https://tools.ietf.org/html/rfc7748#section-5.2" (file header) | `2b1c6889b004730be0a8aa2fbf4975dd2c44636eacc4115356376eb31236f94f` |
| `chacha20poly1305_openssl.txt` | `ciphers/ChaCha20Poly1305/openssl.txt` | "Vectors from OpenSSL's test/evpciph.txt" (file header) | `2248b712a09cfd1925cc4b7cfe4d0a5efb6f231845fb6a2e736c81b9f0ccd28b` |
