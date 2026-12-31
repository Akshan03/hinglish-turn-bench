# hinglish-turn-bench

**Do voice agents interrupt people more when they mix Hindi and English?**

**Answer: not the strongest models, on the 400 real Hindi turns in eot-bench.** The two primary models did not interrupt more on turns mixing in English; one interrupted less, the other was about level. Under the decision rule written before tagging, that result ends the project at its first stage.

## Result

Everything here is **false cutoffs at a 300 ms average reply delay** on the 400 real Hindi turns: out of 100 mid-turn pauses, how many the agent talks over. Lower is better. "None" is turns with no English words; "Mixed" is turns with 3 or more English words that are still mainly Hindi. Gap and range are in percentage points.

| Primary model | None | Mixed | Gap (Mixed − None) | 95% range |
|---|---:|---:|---:|---|
| **LiveKit Turn Detector v1.1** | 12.5% | 4.2% | **−8.3** | [−16.0, −1.5] |
| **Indic Smart Turn, base fp32** | 18.2% | 13.6% | **−4.6** | [−15.4, +4.1] |

- **LiveKit Turn Detector v1.1** did better on mixed turns: it cut off 4.2% of mixed pauses versus 12.5% of Hindi-only pauses. The whole 95% range is below zero, so this is not noise in the direction of harm.
- **Indic Smart Turn base fp32** was slightly better on mixed turns too. The range crosses zero, so the honest reading is "no meaningful difference", not proof of improvement.
- Neither primary model came close to being clearly worse on mixed turns.

### All models

The two primary models were named before seeing any data. The rest are shown for context and were not part of the decision.

| Model | Source | Overall | None | Mixed | Gap | 95% range | Pauses None/Mixed |
|---|---|---:|---:|---:|---:|---|---|
| LiveKit Turn Detector v1.1 | eot-bench | 6.9 | 12.5 | 4.2 | −8.3 | [−16.0, −1.5] | 88/287 |
| ISSEN-EOT (streaming) | eot-bench | 8.5 | 5.7 | 7.3 | +1.6 | [−5.1, 6.7] | 88/287 |
| Smallest AI Controller v1 | eot-bench | 12.1 | 12.5 | 9.8 | −2.7 | [−13.2, 5.3] | 88/287 |
| Indic Smart Turn, base fp32 | our run | 15.9 | 18.2 | 13.6 | −4.6 | [−15.4, 4.1] | 88/287 |
| LiveKit Turn Detector v1.1-mini | eot-bench | 16.8 | 15.9 | 17.1 | +1.2 | [−9.6, 10.1] | 88/287 |
| Deepgram Flux | eot-bench | 19.2 | 19.3 | 16.0 | −3.3 | [−14.7, 6.8] | 88/287 |
| Indic Smart Turn, tiny int8 | our run | 35.5 | 27.3 | 36.9 | +9.7 | [−2.6, 20.3] | 88/287 |
| Inworld SAVA | eot-bench | 36.8 | 26.1 | 36.2 | +10.1 | [−2.7, 21.2] | 88/287 |
| ultraVAD | eot-bench | 39.1 | 40.9 | 35.5 | −5.4 | [−19.9, 8.3] | 88/287 |
| SmartTurn v3.2 | eot-bench | 42.6 | 31.8 | 45.6 | **+13.8** | [+2.1, 24.6] | 88/287 |
| Moin Hinglish (smart_turn_8s) | our run | 48.2 | 31.8 | 55.1 | **+23.2** | [+12.2, 33.6] | 88/287 |
| Gradium | eot-bench | 49.5 | 38.6 | 53.0 | **+14.3** | [+1.8, 26.6] | 88/287 |
| VAP (silent agent) | eot-bench | 49.5 | 38.6 | 53.0 | **+14.3** | [+1.8, 26.6] | 88/287 |
| Deveshu Hinglish, int8 | our run | 49.5 | 38.6 | 53.0 | **+14.3** | [+1.8, 26.6] | 88/287 |

**Weaker and older systems are a different story.** SmartTurn v3.2, Moin Hinglish, Gradium, VAP and Deveshu all interrupt more on mixed turns, with 95% ranges above zero. The gap is largest for Moin Hinglish (+23.2 points), a model built specifically for Hinglish. These are background findings only: the pre-written rule named the two best models as the test, and they are fine. No correction for multiple comparisons was applied to the background rows, so treat them as leads, not confirmed effects.

Three published systems (Soniox, Cartesia Ink 2, OpenAI GPT Realtime 2) have no operating point within the 300 ms budget and so do not appear in the group table. For reference, eot-bench's VAD baseline scores 49.5% overall at 300 ms. The four "our run" models were run once each on CPU; they are not on the official leaderboard.

### The two Hinglish-specific models did badly on real Hindi

Moin Hinglish (48.2% overall) and Deveshu Hinglish (49.5%) do worse than Indic Smart Turn (15.9%). Both also do worse on mixed turns than on Hindi-only turns, while Indic Smart Turn shows no such gap. Moin's model card says it trained mostly on synthetic speech; Deveshu reports strong accuracy on a synthetic Hinglish test split. Synthetic Hinglish may not prepare a model for real recordings. That is a hypothesis, not a measured cause.

## Why the project stopped here

The project asked two questions in order:

1. **Does the problem exist?** Are the strongest models clearly worse on turns that mix Hindi and English?
2. **If so, can training fix it?** Does adding mixed-language clips to the training data reduce interruptions on real Hinglish speech?

The decision rule was written on 30 Dec 2026, before any turn was tagged, and was not changed after seeing results:

- **Comparison:** turns tagged `mixed` (3 or more English words, still mainly Hindi) minus turns tagged `none` (no English words).
- **Primary models:** LiveKit Turn Detector v1.1 (best overall) and Indic Smart Turn base fp32 (best open Hindi model we run). Every other model is background only.
- **Continue** if mixed is worse and the 95% range is above zero for either primary model.
- **Stop** if the 95% range is below +5 points for both primary models.
- **Unclear** otherwise, or with fewer than 60 pauses in either group: record a 60-clip pilot first.

**Outcome: Stop.**

- **Continue?** Not met. Neither primary model is worse on mixed turns: gaps are −8.3 and −4.6 points, and neither range is above zero.
- **Stop?** Met. The top of the 95% range is **−1.5** for LiveKit and **+4.1** for Indic Smart Turn, both below +5 points.
- **Unclear or too few pauses?** Not triggered. There are 88 pauses in the `none` group and 287 in the `mixed` group, both above 60. The Indic upper bound of +4.1 is the closest call, so the bootstrap was repeated with 20 other seeds as a stability check; its upper bound stayed between +4.1 and +4.7, still below +5.

Because the first stage said stop, no recordings were collected and no model was trained. The second question — can training fix it? — was not tested. That is the rule working as intended: it was written to let the project end early if the best models did not show the problem, instead of spending time and money on data collection and training. The original staged plan, including the parts not run, is kept in [`PLAN.md`](PLAN.md) for the record.

## The main metric: false cutoffs at 300 ms

eot-bench labels every silence pause of at least 100 ms inside a user turn as either:

- **`hold`** — the speaker is still talking (a mid-sentence pause), or
- **`eot`** — the speaker has finished the turn.

A **false cutoff** is a `hold` pause during which the agent starts replying: it talks over the speaker. The headline number is the share of `hold` pauses that get cut off, as a percentage.

**Average reply delay** is the mean time from the start of the true `eot` pause until the agent starts replying, averaged over the turns.

For each model, eot-bench's scorer sweeps the model's settings (threshold, action delay, timeout) and keeps the setting with the fewest false cutoffs whose average reply delay is at most **300 ms**. That one setting is then used for everyone, as a deployed agent would: it is not tuned per speaker, per pause or per language group. This is eot-bench's own scoring code (`vendor/eot-bench`), not a reimplementation.

## How the comparison works

### 1. The data

400 real Hindi user turns from [`livekit/eot-bench-data`](https://huggingface.co/datasets/livekit/eot-bench-data), pinned at commit `ae834af9e9bddf73d1f550c190aaeb99bf31f523` (CC BY 4.0). It is the validation split for Hindi, about 69 minutes of audio in 100 MB, with 1,074 labelled pauses: 674 `hold` and 400 `eot`. Pauses shorter than 200 ms are never long enough for the local policy below to answer.

The turns are test data only and are never used for training. `collect/download.py` fetches the pinned file.

### 2. Scores from systems we don't run

LiveKit publishes per-pause predictions for 13 systems on this Hindi split. Those files are checked into [`data/published_hi/`](data/published_hi/) (4.4 MB, from eot-bench, Apache-2.0) so the comparisons run without API keys or paid services. `analysis.check_published` recomputes each system's false-cutoff rate from those predictions and confirms every one matches LiveKit's report.

### 3. Scores from local models

`adapters/local_models.py` runs each ONNX model the way a live agent would:

- The agent gets only audio heard so far. On each pause it asks the model once the pause reaches 200 ms, then every 100 ms while silence lasts.
- Each answer sees the last 8 seconds of audio heard so far, zero-padded at the front if the turn is shorter.
- `indic-base-fp32` and `indic-tiny-int8` get loudness-normalised log-mel features; `deveshu-hinglish` gets Whisper log-mel without normalisation; `moin-hinglish` gets raw 16 kHz audio. Input formats follow each model's documentation.
- ONNX Runtime runs on CPU with one thread per worker; six worker processes split the turns. Predictions are written in eot-bench's event format to `data/ours_hi/<model>.parquet`, and then scored by the same eot-bench code as everything else.

Model files are pinned to exact Hugging Face revisions and downloaded by `collect/download.py`.

### 4. How much English each turn contains

All 400 turns were listened to and tagged by ear. The tags are checked in as [`data/tags.csv`](data/tags.csv), so the result can be reproduced without re-listening.

| Tag | Turns | Meaning |
|---|---:|---|
| `none` | 182 | No English words |
| `few` | 114 | 1 or 2 English words |
| `mixed` | 102 | 3 or more English words, still mainly Hindi |
| `english` | 2 | Mostly or fully English |
| `unclear` | 0 | Can't tell, or not Hindi/English |

The tagging rules: count the English words the speaker says; skip names of people and places; count everyday words like "table" or "booking" as English. The supplied transcripts were too inaccurate to tag from text, so this was done by ear from audio.

`collect/make_tagging_page.py` builds the page used for this: turns are shuffled with a fixed seed (2026), and no transcript or model score is shown, so the tags do not depend on what a model thought. Tags are kept in the browser's `localStorage`; **Download tags** exports a CSV and **Load tags** restores it on another laptop.

The main comparison is `mixed` versus `none`. The `few`, `english` and `unclear` tags are recorded and included in the overall figures, but sit outside the gap.

### 5. Comparing groups

`analysis/by_group.py` puts the tags and scores together:

- Each model keeps **one** setting for all turns: the threshold it would ship with at a 300 ms budget over the whole Hindi split. It is not re-tuned per tag group.
- For every model it reports the interruption rate overall and within each group, and the `mixed` minus `none` gap in percentage points.
- The 95% range comes from a cluster bootstrap: whole turns are resampled 4,000 times (seed 0), and pauses are summed within each resampled turn. Pauses inside one turn are correlated, so resampling pauses individually would make the range look too narrow.
- The public dataset has no speaker IDs, so turns from the same speaker are not grouped. If speakers differ a lot, the real range may be wider than reported.

## Setup (Windows, Python 3.12)

Needs 64-bit Windows (Intel or AMD), about 2 GB free disk, internet, and **Python 3.12**. Tested on Python 3.12.8 with the exact library versions in `requirements.lock.txt`.

Python 3.13 does not work: eot-bench needs NumPy below version 2. Plain `venv` is used rather than `uv`, because Windows blocked `uv`'s unsigned files on the setup machine.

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

   Each model prints a JSON line with its row count and runtime and saves `data/ours_hi/<model>.parquet` when it finishes.

Nothing here calls a paid API or needs an API key. The models take audio in and return one probability out. There is no LLM, RAG, vector database or Kubernetes involved.

## Commands

Run all commands from the repository folder with `.venv` present.

| Command | What it does |
|---|---|
| `.\.venv\Scripts\python.exe -m pytest -q` | Run the 6 tests: ask schedule, causal audio window, gap detection, shuffled-tag null. |
| `.\.venv\Scripts\python.exe -m analysis.check_published` | Recompute the 13 published Hindi scores from `data/published_hi`; exits non-zero if any differs from LiveKit's report by more than 0.1 points. |
| `.\.venv\Scripts\python.exe -m adapters.local_models [names...] [--workers N]` | Run local ONNX models over the 400 Hindi turns and save per-pause predictions to `data/ours_hi`. |
| `.\.venv\Scripts\python.exe collect\make_tagging_page.py` | Rebuild `data/tagging/index.html` and write the 400 wav files. |
| `.\.venv\Scripts\python.exe -m analysis.by_group data\tags.csv` | Print the main table: overall, `hindi` (the `none` group), `mixed`, gap, 95% range and pauses per group. |

### Tagging page (optional; the tags are already included)

`data/tags.csv` is the result of tagging and is all the analysis needs. To inspect or redo the tags, open `data/tagging/index.html` in Chrome: keys `1`–`5` tag the current turn and move on, `Space` replays, `←` goes back, and **Next untagged** skips ahead. Click **Download tags** when finished and save as `data/tags.csv`.

## Reproducing the main table

```powershell
.\.venv\Scripts\python.exe collect\download.py
.\.venv\Scripts\python.exe -m adapters.local_models
.\.venv\Scripts\python.exe -m analysis.by_group data\tags.csv
```

The last command prints the all-models table above. Its columns are:

| Column | Meaning |
|---|---|
| `model` | Published system name or local model file name. |
| `overall` | False cutoffs across all 400 turns, in percent. |
| `hindi` | False cutoffs on turns tagged `none` (no English words), in percent. The column is named `hindi` in the output for historical reasons. |
| `mixed` | False cutoffs on turns tagged `mixed`, in percent. |
| `gap` | `mixed` minus `hindi`, in percentage points. Positive means more interruptions on mixed turns. |
| `95% low`, `95% high` | 95% range for the gap from resampling whole turns. |
| `pauses hindi/mixed` | Number of mid-turn pauses in each group. |

Expected outcome: both primary models have a range below +5 points, so the decision rule says stop.

## Project layout

```text
adapters/local_models.py        streaming ONNX runners and ask schedule
analysis/score.py               false cutoffs at a 300 ms budget, using eot-bench
analysis/check_published.py     verify LiveKit's published Hindi scores
analysis/by_group.py            per-tag rates, mixed-minus-none gap, 95% range
collect/download.py             pinned dataset and model download
collect/make_tagging_page.py    local tagging page builder
data/published_hi/              LiveKit's published Hindi predictions and report (tracked)
data/tags.csv                   the 400 hand tags, 102 mixed / 182 none (tracked)
data/                           everything else generated: audio, tagging page, predictions (ignored)
models/                         ONNX model files (ignored; fetched by download.py)
vendor/eot-bench/               unmodified eot_harness at 40ecb136 (Apache-2.0; vendored for Windows path limits)
tests/                          pytest suite
PLAN.md                         original staged plan, risks and split of work (kept for the record)
HANDOFF.md                      moving to another laptop, step by step
```

## Limitations and honest notes

- **Mixed turns are much longer than Hindi-only turns.** Median length is 14.6 s versus 4.2 s, with 3.5 versus 0.6 mid-turn pauses per turn. The comparison weights pauses, not turns, so mixed turns contribute far more pauses (287 versus 88). The gap could partly reflect turn length or speaking style rather than language mixing. The 95% range accounts for pauses clustering within a turn, not for this imbalance. It does not change the pre-written decision, but it is a real confound.
- **400 turns, one dataset, one listener.** Tags come from one person's ear with no second labeller, so they are a judgement, not a gold standard. The turns are task-oriented conversations in eot-bench, not open-ended chat, and only 102 turns were tagged `mixed`. Results may not carry over to other speakers or domains.
- **No speaker IDs in the public data.** Confidence ranges resample whole turns, but turns from the same speaker are not grouped, so ranges may be too narrow.
- **Operating points are chosen on the same 400 turns** that are being scored, for published and local models alike. This follows the leaderboard's methodology; there is no separate held-out split for the local runs.
- **Small local runs.** Each local model was run once on CPU. Quantised int8 models are sensitive to runtime and threading; treat 35.5% and 49.5% as that artifact on that day, with the pinned versions above.
- **Hinglish-specific models underperformed on Hindi.** The two Hinglish models score 48.2% and 49.5%, versus 15.9% for Indic Smart Turn base. Synthetic training data is a plausible reason, not a measured one.
- **Training was not tested.** The pre-written rule said stop after the first stage, so no real Hinglish was collected and no fine-tuning was run. The answer to "can training fix it?" is open, not "no".
- **Background rows are exploratory.** They were not part of the decision rule, and no multiple-comparison correction was applied.

## Data, licences and credits

- **Hindi turns:** [`livekit/eot-bench-data`](https://huggingface.co/datasets/livekit/eot-bench-data) at `ae834af9e9bddf73d1f550c190aaeb99bf31f523`, CC BY 4.0. Test only, never for training.
- **Published predictions and report:** [`data/published_hi/`](data/published_hi/) from eot-bench (Apache-2.0), checked in so comparisons need no paid APIs.
- **Tag labels:** [`data/tags.csv`](data/tags.csv), 400 turns tagged by ear by the project author, included so the result is reproducible without re-tagging. It contains only turn IDs from the public dataset and a tag. Licensed CC BY 4.0; see [`data/tags.LICENSE`](data/tags.LICENSE).
- **Scoring code:** [`vendor/eot-bench`](vendor/eot-bench), an unmodified copy of `eot_harness` from [livekit/eot-bench](https://github.com/livekit/eot-bench) at `40ecb13606bab9f284b71ae7ab04b6fa2345ceca`, Apache-2.0. Vendored because the full repository has paths too long for Windows. See `vendor/eot-bench/VENDORED.md`.
- **Local models:**
  - [`adimyth/indic-smart-turn`](https://huggingface.co/adimyth/indic-smart-turn) at `caced04159b8396d4e04aba04f46a19e5befa83b`, BSD-2-Clause — `indic-smart-turn-base-fp32.onnx`, `indic-smart-turn-tiny-int8.onnx`.
  - [`codewithmoin/smart-turn-hinglish`](https://huggingface.co/codewithmoin/smart-turn-hinglish) at `240cf262e5e2f63f329a015182549d65feca1eff`, BSD-2-Clause — `smart_turn_8s.onnx`.
  - [`deveshu/hinglish-turn-detector`](https://huggingface.co/deveshu/hinglish-turn-detector) at `e752654a4826039f76df85bb63c74294b68ffa13`, MIT — `model_int8.onnx`.
- **Training data considered but not used:** [`adimyth/indic-smart-turn-data`](https://huggingface.co/datasets/adimyth/indic-smart-turn-data), CC BY 4.0.
- **Excluded from Git on purpose:** the 100 MB Hindi audio, ONNX weights, `.venv`, the tagging audio page and generated predictions. `collect/download.py` fetches the pinned inputs; everything else is rebuilt by the commands above.

## Licence

- **Original code and documentation** in this repository: MIT — see [`LICENSE`](LICENSE).
- **Tag labels** ([`data/tags.csv`](data/tags.csv)): CC BY 4.0 — see [`data/tags.LICENSE`](data/tags.LICENSE).
- **Third-party material keeps its own licence:** vendored scoring code and published predictions are Apache-2.0; the Hindi turns are CC BY 4.0; the local models are BSD-2-Clause or MIT, as listed above. The root MIT licence does not override those terms.
