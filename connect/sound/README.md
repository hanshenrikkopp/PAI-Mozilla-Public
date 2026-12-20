# Capsule as data over sound (protocol P-008, test T2)

This folder tests whether a signed PAI message survives being sent as short tones through broadcast audio coding. That is the first link in a possible chain: a radio programme carries the tones, and a phone held near the radio checks the signature. The protocol is [P-008](../../docs/protocols/P-008_capsule_over_sound.md).

- The sound modem is ggwave (MIT).
- Audio coding uses ffmpeg: MP2 as in DAB, AAC-LC as a stand-in for DAB+, and Opus.
- The messages and the receiver check are reused from [P-007](../qr/README.md).

Libraries are pinned in [requirements-p008.txt](requirements-p008.txt), and ffmpeg must be installed.

```
python -m pip install -r connect/sound/requirements-p008.txt
python -m unittest discover -s connect/sound -v     # checks of P-008 section 5
python connect/sound/run_p008.py OUTPUT_DIR          # the full grid, 4,320 decode attempts
```

ggwave cuts input longer than 140 bytes **without an error**. The code here refuses such input, and sends the 205-byte authority bundle in two parts.
