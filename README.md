# hinglish-turn-bench

**Do voice agents interrupt people more when they mix Hindi and English — and can training fix it?**

**Status (31 Dec 2026):** week 1. The benchmark, model adapters, local scoring and tagging page are ready, and four local models have been scored on the 400 real Hindi turns. The Hinglish answer is waiting on hand-tagging those turns by how much English they contain. No Hinglish result yet.

## Results so far

Everything below is **false cutoffs at a 300 ms average reply delay** on the 400 real Hindi turns in eot-bench. Lower is better: it is how many mid-sentence pauses, out of 100, the agent talks over.

### Local models we ran on CPU

| Model | Audio input | False cutoffs | Notes |
|---|---|---:|---|
| Indic Smart Turn, base fp32 | 8 s log-mel | **15.9%** | Matches the 15.9% its author reports |
| Indic Smart Turn, tiny int8 | 8 s log-mel | 35.5% | Smaller, quantised version |
| Smart Turn Hinglish by codewithmoin (8 s) | 8 s raw audio | 48.2% | Built for Hinglish |
| Hinglish turn detector by deveshu, int8 | 8 s log-mel | 49.5% | Built for Hinglish |

These are our own runs, scored with eot-bench's code. They are not on the official leaderboard. Regenerate them with `adapters.local_models` and `analysis.by_group`; the raw per-pause predictions go to `data/ours_hi/`, which is not committed.

The two models built specifically for Hinglish do worse on real Hindi turns than Indic Smart Turn does. Moin's model card says it trained mostly on synthetic speech, which may not prepare a model for real recordings. This is a warning sign, not proof about real Hinglish.

### Published eot-bench Hindi scores (reference)

| System | False cutoffs at 300 ms |
|---|---:|
| LiveKit Turn Detector v1.1 | **6.9%** |
| ISSEN-EOT (streaming) | 8.5% |
| Smallest AI Controller v1 | 12.1% |
| LiveKit Turn Detector v1.1-mini | 16.8% |
| Deepgram Flux | 19.2% |
| Inworld SAVA | 36.8% |
| ultraVAD | 39.1% |
| SmartTurn v3.2 | 42.6% |
| Gradium | 49.5% |
| VAP (silent agent) | 49.5% |
| VAD baseline | 49.5% |
| Soniox | – |
| Cartesia Ink 2 | – |
| OpenAI GPT Realtime 2 | – |

`–` means the published run has no operating point within the 300 ms budget. `analysis.check_published` recomputes the 13 system rows from their published predictions and confirms every one matches LiveKit's report.

### What is not measured yet

- **No breakdown by how much English is mixed in.** Neither table says anything about mixed versus Hindi-only turns. That is the week 1 question, and it needs the hand tags.
- **No real Hinglish recordings yet.** The 400 turns are real Hindi; the recordings in week 2 are what will test actual Hinglish speech.
- **No training yet.** Whether adding mixed-language data helps is week 3.

## The question

A voice agent has to decide, at every pause, whether the speaker has finished. If it decides too early during a mid-sentence pause, it talks over the speaker and acts on half a sentence ("mujhe ek table chahiye... for four people"). That is especially risky in Hinglish, where speakers switch between Hindi and English mid-sentence and often pause at the switch.

On real Hindi turns, systems differ enormously: the best interrupts about 7% of the time at a 300 ms budget, others about 40–50%. Nobody has published how any of them do on turns that mix Hindi and English. Hinglish is how a very large group of people actually talk to voice assistants, so a Hindi-only benchmark can hide the failure mode that matters most.

The project asks two things in order:

1. **Does the problem exist?** Are models clearly worse on mixed turns than on Hindi-only turns? (Week 1.)
2. **Can training fix it?** If yes, does adding mixed-language clips to the training data reduce interruptions on real Hinglish speech? (Weeks 2–4.)

The full four-week plan, risks and split of work are in [`PLAN.md`](PLAN.md).

## The main metric: false cutoffs at 300 ms

eot-bench labels every silence pause of at least 100 ms inside a user turn as either:

- **`hold`** — the speaker is still talking (a mid-sentence pause), or
- **`eot`** — the speaker has finished the turn.

A **false cutoff** is a `hold` pause during which the agent starts replying: it talks over the speaker. The headline number is the share of `hold` pauses that get cut off, as a percentage.

**Average reply delay** is the mean time from the start of the true `eot` pause until the agent starts replying, averaged over the turns.

For each model, eot-bench's scorer sweeps the model's settings (threshold, action delay, timeout) and keeps the setting with the fewest false cutoffs whose average reply delay is at most **300 ms**. That one setting is then used for everyone, as a deployed agent would: it is not tuned per speaker, per pause or per language group. This is eot-bench's own scoring code (`vendor/eot-bench`), not a reimplementation.

## Decision rule

Written on 30 Dec 2026, before any turn was tagged, and not changed after seeing results:

- **Comparison:** turns with 3 or more English words that are still mainly Hindi (**`mixed`**) minus turns with no English words (**`none`**).
- **Primary models:** LiveKit Turn Detector v1.1 (best overall) and Indic Smart Turn base fp32 (best open Hindi model we run). All other models are background only.
- **Continue** if mixed is worse and the 95% range is above zero for either primary model.
- **Stop** if the 95% range is below +5 points for both.
- **Unclear** otherwise, or with fewer than 60 pauses in either group: record a 60-clip pilot first.

The rule is deliberately blunt so the project can end early if the answer is "no meaningful difference".

## How week 1 works

### 1. The data

400 real Hindi user turns from [`livekit/eot-bench-data`](https://huggingface.co/datasets/livekit/eot-bench-data), pinned at commit `ae834af9e9bddf73d1f550c190aaeb99bf31f523` (CC BY 4.0). It is the validation split for Hindi, about 69 minutes of audio in 100 MB, with 1,074 labelled pauses: 674 `hold` and 400 `eot`. Pauses shorter than 200 ms are never long enough for the local policy below to answer.

The turns are test data only and are never used for training. `collect/download.py` fetches the pinned file.

### 2. Scores from systems we don't run

LiveKit publishes per-pause predictions for 13 systems on this Hindi split. Those files are checked into [`data/published_hi/`](data/published_hi/) (4.4 MB, from eot-bench, Apache-2.0) so the comparisons run without API keys or paid services. `analysis.check_published` recomputes each system's false-cutoff rate from those predictions and compares it with LiveKit's published report.

### 3. Scores from local models

`adapters/local_models.py` runs each ONNX model the way a live agent would:

- The agent gets only audio heard so far. On each pause it asks the model once the pause reaches 200 ms, then every 100 ms while silence lasts.
- Each answer sees the last 8 seconds of audio heard so far, zero-padded at the front if the turn is shorter.
- `indic-base-fp32` and `indic-tiny-int8` get loudness-normalised log-mel features; `deveshu-hinglish` gets Whisper log-mel without normalisation; `moin-hinglish` gets raw 16 kHz audio. Input formats follow each model's documentation.
- ONNX Runtime runs on CPU with one thread per worker; six worker processes split the turns. Predictions are written in eot-bench's event format to `data/ours_hi/<model>.parquet`, and then scored by the same eot-bench code as everything else.

Model files are pinned to exact Hugging Face revisions and downloaded by `collect/download.py`.

### 4. Tagging how much English a turn contains

`collect/make_tagging_page.py` builds a local page (`data/tagging/index.html`) with one audio player per turn:

- Turns are shuffled with a fixed seed (2026), so the first N tagged turns are a fair sample.
- No transcript and no model score is shown, so the tag does not depend on what a model thought.
- The page asks: *How much English is in this turn?* Count the English words the speaker says, skip names of people and places, count everyday words like "table" or "booking" as English.
- Five tags: `none` (no English words), `few` (1–2 English words), `mixed` (3+ English words, still mainly Hindi), `english` (mostly or fully English), `unclear` (can't tell, or not Hindi/English).
- Tags are kept in the browser's `localStorage`. **Download tags** exports a CSV; **Load tags** restores it on another laptop. Save the download as `data/tags.csv`.

The supplied transcripts are too inaccurate to tag from text, so the 400 turns are tagged by ear. The `few`, `english` and `unclear` tags are recorded but sit outside the main comparison.

### 5. Comparing groups

`analysis/by_group.py` puts the tags and scores together:

- Each model keeps **one** setting for all turns: the threshold it would ship with at a 300 ms budget over the whole Hindi split. It is not re-tuned per tag group.
- For every model it reports the interruption rate overall and within each group, and the `mixed` minus `none` gap in percentage points.
- The 95% range comes from a cluster bootstrap: whole turns are resampled 4,000 times (seed 0), and pauses are summed within each resampled turn. Pauses inside one turn are correlated, so resampling pauses individually would make the range look too narrow.
- **Caveat:** the public dataset has no speaker IDs, so turns from the same speaker are not grouped. If speakers differ a lot, the real range may be wider than reported.

## Setup (Windows, Python 3.12)

Needs 64-bit Windows (Intel or AMD), about 2 GB free disk, internet, and **Python 3.12**. Tested on Python 3.12.8 with the exact library versions in `requirements.lock.txt`.

Python 3.13 does not work: eot-bench needs NumPy below version 2. We use plain `venv` rather than `uv`, because Windows blocked `uv`'s unsigned files on the original setup machine.

1. Check that Python 3.12 is installed with `py -0`. If it is not listed, install the official build:

   ```powershell
   winget install --id Python.Python.3.12 --exact --source winget
   ```

   It can sit alongside other Python versions. If `py` is not available, use the full path to `python.exe` from Python 3.12 instead of `py -3.12`.

2. Open PowerShell in the repository folder and run, one at a time:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
   .\.venv\Scripts\python.exe collect\download.py
   .\.venv\Scripts\python.exe collect\make_tagging_page.py
   .\.venv\Scripts\python.exe -m pytest -q
   .\.venv\Scripts\python.exe -m analysis.check_published
   ```

   Expected: `6 passed`; then one `ok` line for each of the 13 published systems. `download.py` fetches the Hindi audio (101 MB) and four ONNX models (about 130 MB); it skips files that already exist. Messages about PyTorch not being installed are harmless — nothing here needs PyTorch on the laptop. Libraries stay inside `.venv` in this folder.

3. Run the four local models on CPU (a few minutes each; pass model names to run only some, and `--workers N` to change parallelism):

   ```powershell
   .\.venv\Scripts\python.exe -m adapters.local_models
   .\.venv\Scripts\python.exe -m adapters.local_models indic-base-fp32   # or any one model
   ```

   Each model prints a JSON line with its row count and runtime and saves `data/ours_hi/<model>.parquet` when it finishes. Expected false cutoffs at 300 ms: 15.9, 35.5, 48.2 and 49.5.

What is not downloaded: nothing here calls a paid API or needs an API key, and there is no LLM, RAG, vector database or Kubernetes involved. The model takes audio in and returns one probability out.

## Commands

Run all commands from the repository folder with `.venv` present.

| Command | What it does |
|---|---|
| `.\.venv\Scripts\python.exe -m pytest -q` | Run the 6 tests: ask schedule, causal audio window, gap detection, shuffled-tag null. |
| `.\.venv\Scripts\python.exe -m analysis.check_published` | Recompute the 13 published Hindi scores from `data/published_hi`; exits non-zero if any differs from LiveKit's report by more than 0.1 points. |
| `.\.venv\Scripts\python.exe -m adapters.local_models [names...] [--workers N]` | Run local ONNX models over the 400 Hindi turns and save per-pause predictions to `data/ours_hi`. |
| `.\.venv\Scripts\python.exe collect\make_tagging_page.py` | Rebuild `data/tagging/index.html` and write the 400 wav files. |
| `.\.venv\Scripts\python.exe -m analysis.by_group data\tags.csv` | After tagging: print the main table with overall, `hindi` (`none` group), `mixed`, the gap, its 95% range, and pauses per group. |

### Tagging

Open `data\tagging\index.html` in Chrome (on the laptop you will tag on). Tags are saved in that browser as you go. To begin, click **Load tags** with your banked `data\tags.csv`; when finished, click **Download tags** and save the file as `data\tags.csv` in the repository folder, then run `analysis.by_group data\tags.csv`.

- Keys `1`–`5` tag the current turn and move on; `Space` replays; `←` goes back. There is also **Next untagged**.
- If you move to another laptop or browser, download the tags first and load them there; `localStorage` is per browser, not in the repository.

## Reproducing the main table

```powershell
.\.venv\Scripts\python.exe collect\download.py
.\.venv\Scripts\python.exe -m adapters.local_models
.\.venv\Scripts\python.exe -m analysis.by_group data\tags.csv
```

The last command prints:

| Column | Meaning |
|---|---|
| `model` | Published system name or local model file name. |
| `overall` | False cutoffs across all 400 turns, in percent. |
| `hindi` | False cutoffs on turns tagged `none` (no English words), in percent. |
| `mixed` | False cutoffs on turns tagged `mixed`, in percent. |
| `gap` | `mixed` minus `hindi`, in percentage points. Positive means more interruptions on mixed turns. |
| `95% low`, `95% high` | 95% range for the gap from resampling whole turns. |
| `pauses hindi/mixed` | Number of mid-turn pauses in each group. Fewer than 60 in either group triggers the pilot rule. |

## Project layout

```text
adapters/local_models.py        streaming ONNX runners and ask schedule
analysis/score.py               false cutoffs at a 300 ms budget, using eot-bench
analysis/check_published.py     verify LiveKit's published Hindi scores
analysis/by_group.py            per-tag rates, mixed-minus-none gap, 95% range
collect/download.py             pinned dataset and model download
collect/make_tagging_page.py    local tagging page builder
data/published_hi/              LiveKit's published Hindi predictions and report (tracked)
data/                           generated files: audio, tagging page, tags, ours_hi (ignored)
models/                         ONNX model files (ignored; fetched by download.py)
vendor/eot-bench/               unmodified eot_harness at 40ecb136 (Apache-2.0; vendored for Windows path limits)
tests/                          pytest suite
PLAN.md                         four-week plan, risks, split of work
HANDOFF.md                      moving to another laptop, step by step
```

## Status and roadmap

### Week 1 — does the problem exist?

- [x] Project setup, Python 3.12 environment, pinned downloads, tests.
- [x] Scoring via eot-bench; all 13 published Hindi scores reproduced exactly.
- [x] Adapters for Indic Smart Turn (base fp32, tiny int8), Moin Hinglish and Deveshu Hinglish; all four run on CPU.
- [x] Tagging page built and tested; no transcripts or model scores shown.
- [ ] Tag the 400 turns by ear (`none` / `few` / `mixed` / `english` / `unclear`), about 2–3 hours.
- [ ] Run `analysis.by_group data\tags.csv` and apply the decision rule.

### If the decision rule says continue (or the pilot says yes)

- **Week 2 — collect real speech.** About 20 adults, 15 clips each (roughly 300 clips) on their own phones. Open questions ("plan a trip", "describe a bad delivery"), asked once in Hindi and once in Hinglish. Written consent to publish audio; speaker IDs instead of names; delete on request. Silero VAD finds pauses; two people label each pause `finished` / `still talking` without seeing model scores; report inter-labeller agreement and settle disagreements together. Save in eot-bench's format so the same scoring works unchanged. No OneNDF calls, prompts or data.
- **Week 3 — score, then train.** Record the metric and comparison before looking at the new results; score every local model on the new clips. Fine-tune from Whisper Tiny using Indic Smart Turn's open recipe. Run A: existing Hindi and English data. Run B: same, plus more mixed-language clips — only that changes. Three random seeds each. Never train on our recordings or eot-bench. Find mixed clips in the CC BY 4.0 Hindi training data from transcripts, spot-check 100 by ear. Export to ONNX, shrink to int8, re-check accuracy and CPU speed.
- **Week 4 — publish.** Release code, model and the recordings people agreed to share; add a command that reproduces the main table, with tests on every push; build the Pipecat demo with pretend `check_table` and `book_table` tools and film a 30-second old-versus-new comparison; write up what worked and what did not; open a pull request adding the model to eot-bench.

If training does not help, we publish the measured gap and drop any "improved" claim.

## Limitations and honest notes

- **400 turns, one language slice, one listener.** Week 1 tags come from one person's ear with no second labeller, so they are a signal, not a gold standard.
- **No speaker IDs in the public data.** Confidence ranges resample whole turns, but turns from the same speaker are not grouped, so ranges may be too narrow.
- **Operating points are chosen on the same 400 turns** that are being scored, for published and local models alike. This follows the leaderboard's methodology; there is no separate held-out split for the local runs.
- **Small local runs.** Each local model was run once on CPU. Quantised int8 models are sensitive to runtime and threading; treat 35.5% and 49.5% as that artifact on that day, with the pinned versions above.
- **Hinglish models underperformed on Hindi.** The two Hinglish-specific models score 48.2% and 49.5%, versus 15.9% for Indic Smart Turn base. One possible reason is synthetic training speech (codewithmoin's model card says it trained mostly on synthetic TTS), which is part of why week 2 collects real recordings. This is a hypothesis, not a measured cause.
- **Task-oriented data.** The 400 turns are user turns from task-oriented conversations in eot-bench, not open-ended chat. Results may not carry over to other domains.
- **Training is blocked on the week 1 gate.** Nothing from week 2 onwards is built yet. Building the collection page before the gate is deliberately deferred.

## Data, licences and credits

- **Hindi turns:** [`livekit/eot-bench-data`](https://huggingface.co/datasets/livekit/eot-bench-data) at `ae834af9e9bddf73d1f550c190aaeb99bf31f523`, CC BY 4.0. Test only, never for training.
- **Published predictions and report:** [`data/published_hi/`](data/published_hi/) from eot-bench (Apache-2.0), checked in so comparisons need no paid APIs.
- **Scoring code:** [`vendor/eot-bench`](vendor/eot-bench), an unmodified copy of `eot_harness` from [livekit/eot-bench](https://github.com/livekit/eot-bench) at `40ecb13606bab9f284b71ae7ab04b6fa2345ceca`, Apache-2.0. Vendored because the full repository has paths too long for Windows. See `vendor/eot-bench/VENDORED.md`.
- **Local models:**
  - [`adimyth/indic-smart-turn`](https://huggingface.co/adimyth/indic-smart-turn) at `caced04159b8396d4e04aba04f46a19e5befa83b`, BSD-2-Clause — `indic-smart-turn-base-fp32.onnx`, `indic-smart-turn-tiny-int8.onnx`.
  - [`codewithmoin/smart-turn-hinglish`](https://huggingface.co/codewithmoin/smart-turn-hinglish) at `240cf262e5e2f63f329a015182549d65feca1eff`, BSD-2-Clause — `smart_turn_8s.onnx`.
  - [`deveshu/hinglish-turn-detector`](https://huggingface.co/deveshu/hinglish-turn-detector) at `e752654a4826039f76df85bb63c74294b68ffa13`, MIT — `model_int8.onnx`.
- **Planned training data (not used yet):** [`adimyth/indic-smart-turn-data`](https://huggingface.co/datasets/adimyth/indic-smart-turn-data), CC BY 4.0.
- **Excluded from Git on purpose:** the 100 MB Hindi audio, ONNX weights, `.venv`, tagging output and generated predictions. `collect/download.py` fetches the pinned inputs; everything else is rebuilt by the commands above.
- **Licence for this project's own code:** not chosen yet; pick one before making the repository public.
