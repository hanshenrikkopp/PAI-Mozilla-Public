# P-001 run record: gemma3:4b against the rules baseline (19 December 2026)

This folder holds every run made under the pre-registered protocol [P-001](../../../docs/protocols/P-001_local_llm_evaluation.md). No run has been left out. None of the six runs failed. Every run exited with code 0 and wrote nothing to stderr.

## Setup

| Item | Value | Source file |
|---|---|---|
| Code | Commit `e61acf5` of this repository. The `assistant/` folder is byte-identical to `1f3d42c`, the commit that P-001 fixes; the diff is empty | `git_head.txt`, `git_diff_assistant_since_1f3d42c.txt` |
| Model | `gemma3:4b`, digest `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`, 3 350 272 403 bytes, GGUF, Q4_K_M quantisation. Chosen before the first run | `ollama_list.txt`, `ollama_tags.json` |
| Runtime | Ollama 0.40.24, model fully on the GPU, context 4096. The model was called only on 127.0.0.1 | `ollama_version.txt`, `ollama_ps_after_runs.txt` |
| Settings | Prompt and settings from `assistant/local_model.py`, unchanged: temperature 0, seed 42, JSON output | code at `1f3d42c` |
| Python | 3.12.10 (Windows) | `python_version.txt` |
| Hardware | NVIDIA GeForce GTX 980 Ti 6 GB, driver 582.78; Intel Core i5-7500 | `nvidia_smi_redacted.txt`, `cpu.txt` |

The runs took place on the project lead's own computer on 19 December 2026, between 11:55 and 12:00 UTC. That was after P-001 had been merged at 11:48 UTC (`e61acf5`). An AI coding assistant (Claude Code) started the commands, with the project lead's approval of each installation. Commands, start and end times and exit codes are in `runs.json`.

## Results

| Measure | Rules, development | gemma3:4b, development | Rules, challenge | gemma3:4b, challenge |
|---|---|---|---|---|
| Notices | 12 | 12 | 10 | 10 |
| **Confidently wrong (primary outcome)** | **0** | **6** | **0** | **2** |
| Fully correct | 11 | 3 | 4 | 3 |
| Abstained | 1 | 3 | 6 | 5 |
| Action accuracy | 0.917 | 0.583 | 0.5 | 0.5 |
| Deadline accuracy | 1.0 | 0.5 | 0.9 | 0.8 |
| Scam accuracy | 1.0 | 1.0 | 0.7 | 0.7 |
| Scams caught | 3/3 | 3/3 | 2/5 | 3/5 |
| Missed scam, yet told the reader to act | 0 | 0 | 1 | 1 |
| False scam alarms | 0 | 0 | 0 | 1 |
| Wall time, whole process (s) | 1 | 104.8* | 1 | 26.2 |

\* Includes loading the model onto the GPU. A repeat of the same run took 32.2 s.

**Pre-registered interpretation (P-001 §5).** On both sets gemma3:4b gives **more** confidently wrong answers than the rules (6 against 0, and 2 against 0) and **fewer** fully correct answers (3 against 11, and 3 against 4). Under the rule fixed in advance, the model is therefore **worse than the baseline on both sets**, with this model and these settings. With 12 and 10 notices, no statistical inference is made.

**Cross-check.** The rules results are deterministic. They were recomputed independently on Linux with Python 3.13 from a fresh clone, and the JSON was identical to the files here. Each summary was also recounted from its per-notice rows.

## Stability: repeat run (run 2)

Both sets were run a second time with the model only, with the same commit, model digest, runtime and settings (`*_run2.json`). All 22 notices got the same outcome. The scored fields (action, deadline, scam, confident) are identical for every notice. Only two answers differ, and only in the unscored free text (`plain_text`): N06 is worded differently, and C07 differs by one word. Both runs were made on the same machine with the same Ollama version, so stability across hardware or versions has not been tested.

## Descriptive error analysis (not part of the primary outcome)

- In six of the eight confidently wrong answers, the deadline is wrong. Four times the model invents a deadline where the expected answer has none (N05, N09, N11, C05). Twice the date is close but wrong (N02, N08). In C05, C08 and N06 the notice gives only a relative deadline ("within 14 days", "tomorrow", "within 24 hours") and no calendar date. The model still returns a fixed date, and that date lies in 2024.
- **C08, a fake tax demand:** the model confidently tells the reader to pay and does not flag a scam. The rules also failed here: they suggested paying, but marked the answer as unsure. This is the most harmful kind of error for users.
- N12, an unclear letter, is answered confidently with "no action" instead of "unclear". The model does not signal its own uncertainty well.
- N06: the model marks the message as a scam but still gives "pay" as the action.

## What this does and does not show

It shows that a small quantised model, used directly with a single prompt, does not beat simple rules on these synthetic sets. Above all, it is confidently wrong much more often. It does not show anything about larger models, other prompts, combinations of rules and models, or real letters. The test sets and the rules were written by the same party, and the sets are small. Any change of model or prompt will be registered as a new protocol version, and the results will be reported next to these.

## Files

The raw evaluation output is byte-for-byte what `evaluate.py --json` printed on the project lead's computer (UTF-8 with a byte-order mark, as written by Windows PowerShell). Three files were changed before publication:
- `nvidia_smi_redacted.txt`: the process table was removed, because it listed unrelated desktop applications. The GPU lines are unchanged.
- `report_da.md`: the Danish run report written on the day, renamed from `RAPPORT_P-001_kørsel_1.md`. Its last line refers to the state before this publication.
- `environment_before_runs_da.md`: the environment note from before the runs (Danish), renamed from `miljoe_og_status.md`.

| File | SHA-256 |
|---|---|
| `cpu.txt` | `f39265118e80fa5d5292b7430ecc6d98f877ecf4edc19b5547204db9533619dd` |
| `environment_before_runs_da.md` | `6815439a390189a63db1f9b701828898c8ffc7b5c9a92f97bee24da71e43349c` |
| `git_diff_assistant_since_1f3d42c.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `git_head.txt` | `ec3036fa1e02457f17dde387abe176d1ad8f08ccb058d5d29317031ab77dcee9` |
| `nvidia_smi_redacted.txt` | `8e590a768fb921aa68e6972f30a56ad2e1828c55b8036a07d5a301b7d6853c33` |
| `ollama_gemma3-4b_challenge.json` | `5a01737c0a0fe9b7494894eb5eb167a6eb28ec334b053ec482c759645a8f1339` |
| `ollama_gemma3-4b_challenge_run2.json` | `7385e2cb1838d05e512ef2d2147bb81599bed3dd0f0b8831c07a15ff7df4552b` |
| `ollama_gemma3-4b_development.json` | `fde0ad9f6e0904d1dc05b927212d09f21939f84d8031eb2a065e43e6bdd0ee5d` |
| `ollama_gemma3-4b_development_run2.json` | `f442bd6965b6647fa3989cbebe3db12cff4dc00f32efe3f4ebc7767161ab1beb` |
| `ollama_list.txt` | `235b875a1b2c5c9ba5dc1593bbc19848c4d9c2eaa67e9f62a8ac66766d49d14d` |
| `ollama_ps_after_runs.txt` | `3f47aacad8b7ead629620a9f8d7dc2dc6027f24bd1830f36dadbcd18c94f7ba7` |
| `ollama_tags.json` | `2b76100407251dffaf1cf049bc59441fc72ef0c2b22ae63b596b263b9d712015` |
| `ollama_version.txt` | `44c298e2f062844dcb09aae48fc916a56daedb5856661d4d5730ae5b63e10b26` |
| `python_version.txt` | `7ebfc96927951ee45104db9fe755b60efd55465cb5aef6f296e79c2ddc5653b4` |
| `report_da.md` | `e151765314a5e32c7c2c310bc727d61db8a6d23fb1cbf372cf56af12f39fdc9a` |
| `rules_challenge.json` | `cb2e196a24a055b3aa855183adeb3418e3d5d6c2323ec9c528bd449cc65f1706` |
| `rules_development.json` | `8941da6b33e8f6e494477da4e7a5896793014b662b7be7606adf2de7b0d75315` |
| `runs.json` | `5c4ffc29246b9dd5d0be2299a865010015a0715795c285937932a1df52ff3002` |

Model licence: Gemma is provided under Google's Gemma Terms of Use. Only model outputs are published here, not model weights.
