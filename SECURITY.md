# Security policy

## Scope

This repository contains a research preview. The demonstrator in `demo/` is a synthetic model with no real cryptography, networking or authentication. The PAI Connect code in `connect/capsule/` and `connect/trust/` does contain cryptography, but as reference code for specification and tests: it is slow, **not constant-time** and not reviewed by a cryptographer. Nothing in this repository may be used to protect real data or to send real emergency messages.

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's private reporting instead: [report a vulnerability](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/security/advisories/new).

We also welcome reports of misleading security or safety statements in the documentation.

We aim to acknowledge reports within 14 days. As an unfunded, single-maintainer research project we cannot promise fixed response times.
