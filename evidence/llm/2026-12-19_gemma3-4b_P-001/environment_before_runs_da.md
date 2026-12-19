# LLM-evaluering 2026-12-19 – miljø og status

Status kl. 10:47 UTC, før kørslen. Begge blokeringer er siden løst med ejerens godkendelse: Ollama 0.40.24 og Python 3.12.10 er installeret. Resultaterne står i RAPPORT_P-001_kørsel_1.md.

## Miljø (målt 2026-12-19)
- GPU: NVIDIA GeForce GTX 980 Ti, 6144 MiB VRAM, driver 582.78 (ikke GTX 1070 8 GB som antaget)
- git: 2.56.1.windows.1
- winget: v1.30.320
- Ollama: ikke installeret
- Python: ikke installeret (kun Microsoft Store-genvejen i WindowsApps)

## Repo
- https://github.com/hanshenrikkopp/PAI-Mozilla-Public, commit 1f3d42c83fefa591ef9a692e8e3fbda6e73a4b01 (2026-12-19 11:44 +0100)
- Klonet til scratch (ikke i PAI-mappen)
- assistant/*.py bruger kun Pythons standardbibliotek – ingen pip-pakker kræves

## Blokeret
1. Installation af Ollama (`winget install --id Ollama.Ollama -e`) blev afvist af Claude Codes automatiske godkendelse og venter på ejerens tilladelse.
2. Python 3.10+ mangler. Briefen tillod kun at installere Ollama, så Python er ikke installeret.

## Modelvalg når det er låst op
6 GB VRAM: en model på ca. 3–4B parametre i Q4 (fx en aktuel Gemma 3 4B eller Qwen 3 4B) passer. Præcis tag og digest noteres fra `ollama list` ved kørslen.
