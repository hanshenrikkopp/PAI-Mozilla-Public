# Compute budget for the local-AI evaluation programme

Written 20 December 2026 by an AI assistant (Claude) for the project lead (sprint 01, WP3). **This is a calculation, not a benchmark.** No model was run to produce these numbers.

- `compute_budget.py` estimates memory (weights and KV cache per model, quantisation and context), time per notice per device, and GPU-hours for three evaluation programmes (minimal, realistic, extended), each with a fast, central and slow case. Every input is a recorded measurement, a cited specification or a labelled assumption; see the comments in the script. Standard library only and deterministic: `python research/compute/compute_budget.py --out research/compute/results` reproduces `results/` byte for byte.
- `hf_model_meta_2026-12-20.json`: a snapshot of public model metadata (architecture, licence field) from Hugging Face, taken on 20 December 2026. It is not a licence review; licences must be read in full before any model is downloaded or used.
- `bench_ollama.py`: a script that measures token counts and speeds of a local Ollama model on the v3 *development* notices, on the project lead's PC. **Not yet run.**

## What the numbers rest on
- Calibration is a single measurement: P-001 on the project lead's PC (gemma3:4b, Q4_K_M, GTX 980 Ti 6 GB), mean 2.71 s per notice. The model's central prediction for that case is 3.71 s, about 37 % pessimistic; it is reported, not tuned. The uncertainty is about a factor 2 either way.
- Central case of the realistic programme: about 41 GPU-hours on the local 6 GB card plus about 153 hours on one external 24 GB GPU (range 76–328) for the models that do not fit locally. These are planning numbers to be replaced by `bench_ollama.py` measurements.

## What this does not show
That any model is good enough for PAI. Quality is measured only by the registered evaluations (P-001, P-016, P-019).
