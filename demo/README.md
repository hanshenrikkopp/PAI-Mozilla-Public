# Synthetic offline scenario demonstrator (candidate 0.2)

This deliberately small dependency-free Python model illustrates requirements, not a working PAI device or an AI model. It has no network calls, real authority verification, credentials, personal data, real messages, radio, cryptography, actual delivery, emergency instructions or private PAI imports. A fixture flag does not verify a signature. A simulated endpoint receipt is stipulated, not measured. The local view uses fixed training text, not an AI model.

## Reproduce
With Python 3.10 or newer (standard library only; recorded run used 3.12.16), from this directory:

    python model.py
    python -m unittest -v test_model

The topology is intentionally abstract. A: independent citizen path. B: independent enterprise path. C: blocked cross-domain traffic. D: explicit opt-in and authorization permits a synthetic public exercise path. An opted-out or unpowered relay fails; private traffic cannot cross. An available path is still pending, not delivered. The tests check stated model behavior only, not real safety.

Test preconditions and assertions are in test_model.py. The log and hashes are in ../evidence/candidate-v0.2-run.md. No accessibility, real AI, real authority trust, network performance, radio data, energy use or usability claims follow from these tests. A proper independently reviewed implementation remains fellowship research.
