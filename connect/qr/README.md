# Capsule as QR code (protocol P-007, test T1 software part)

This folder tests whether PAI's signed messages can travel as QR codes, without any radio: on a printed notice, on a help point's screen, or from one phone's screen to another phone's camera. The protocol is [P-007](../../docs/protocols/P-007_capsule_as_qr.md).

Unlike the capsule and trust code, this folder uses third-party libraries, all free and open source and pinned in [requirements-p007.txt](requirements-p007.txt):
- segno (BSD-3-Clause) encodes;
- zxing-cpp (Apache-2.0) decodes;
- NumPy and Pillow handle the images.

Base45 ([RFC 9285](https://www.rfc-editor.org/rfc/rfc9285)) is implemented in [base45.py](base45.py) with the standard library only.

```
python -m pip install -r connect/qr/requirements-p007.txt
python -m unittest discover -s connect/qr -v       # checks of P-007 section 5
python connect/qr/run_p007.py OUTPUT_DIR            # the full grid, 15,360 decode attempts
```

The images are synthetic. Real phones, cameras and prints are not tested here.
