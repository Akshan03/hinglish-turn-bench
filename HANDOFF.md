# Continue on another laptop

Needs 64-bit Windows (Intel or AMD), about 2 GB free space, internet and **Python 3.12**.
This zip holds only our code. Python, libraries, audio and models are downloaded in step 1.

## 1. Set up (once)

1. Check for Python 3.12 with `py -0`. If it isn't listed, install the official one:

       winget install --id Python.Python.3.12 --exact --source winget

   It must be 3.12: the benchmark needs NumPy 1, which doesn't support 3.13. It can sit alongside other versions.
2. Unzip so the folder is `C:\Projects\hinglish-turn-bench`. Avoid deep or OneDrive folders: some file names are long.
3. Open a new PowerShell window in that folder and run these one at a time:

       py -3.12 -m venv .venv
       .\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
       .\.venv\Scripts\python.exe collect\download.py
       .\.venv\Scripts\python.exe collect\make_tagging_page.py
       .\.venv\Scripts\python.exe -m pytest -q
       .\.venv\Scripts\python.exe -m analysis.check_published

   Expect `6 passed`, then `ok` on every line. "None of PyTorch..." messages are harmless.
   Libraries go into `.venv` in this folder only, so other projects aren't affected.
   If Windows blocks a file, keep Smart App Control on and note the file name.

## 2. Tag the clips (you, 2-3 hours)

- Open `data\tagging\index.html` in Chrome. Keys 1-5 tag, space replays, left arrow goes back.
- Tags are stored in one browser on one laptop. To move them, click **Download tags** on the old laptop and **Load tags** on the new one.
- When finished, save the download as `data\tags.csv`.

## 3. Run the 3 remaining models (laptop will be busy, probably under 30 minutes)

`indic-base-fp32` is done and included. It scores 15.9, the same as its author reports.

       .\.venv\Scripts\python.exe -m adapters.local_models indic-tiny-int8 moin-hinglish deveshu-hinglish

Results go to `data\ours_hi`. Each model is saved as it finishes.

## 4. Get the week 1 answer

       .\.venv\Scripts\python.exe -m analysis.by_group data\tags.csv

Apply the decision rule in `README.md`. Don't change the rule after seeing results.

## Where things stand (31 Dec 2026)

- Done on this laptop: steps 1 and 3. Python 3.12.8 venv, locked libraries, audio and models downloaded, tagging page built, `6 passed`, and all 13 published scores match (`analysis.check_published`).
- Done: all 4 local models ran on CPU. False cutoffs at 300 ms: Indic Smart Turn base fp32 15.9%, Indic tiny int8 35.5%, Moin Hinglish 48.2%, Deveshu Hinglish 49.5%. Outputs are in `data\ours_hi`.
- Next: **you** tag the 400 turns (step 2), save `data\tags.csv`, then run step 4 (`analysis.by_group`). Nothing else blocks week 1.
- Not done: tagging, everything from week 2 on. See `PLAN.md`.
- `PLAN.md` mentions `uv`. We dropped it because Windows blocked its unsigned files.
- Pushed to the private GitHub repo `https://github.com/Akshan03/hinglish-turn-bench` (`main`). Use the `Akshan03` GitHub account. `data/` (except `data/published_hi/`), `models/` and `.venv/` are ignored by Git on purpose.

## Using Claude Code on the new laptop

Open it in this folder and say: "Read HANDOFF.md, README.md and PLAN.md, then continue from where things stand."
