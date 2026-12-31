# Hinglish turn detection: detailed plan

**Question:** do voice agents interrupt people more when they mix Hindi and English, and can training fix it?
**Main number:** false cutoffs, meaning how many mid-sentence pauses (out of 100) the agent talks over, at a 300 ms average reply delay.
**Where things stand on real Hindi:** LiveKit v1.1 scores 6.9, Smart Turn v3.2 scores 42.6 ([eot-bench](https://github.com/livekit/eot-bench)). Indic Smart Turn's author reports 15.9 ([model](https://huggingface.co/adimyth/indic-smart-turn)). I found no public Hinglish breakdown.

## Tech stack
- **Language and setup:** Python 3.12 with `uv`. Your 3.13 is too new for eot-bench, which needs NumPy below version 2.
- **Benchmark:** LiveKit `eot-bench`, reused rather than writing our own scoring.
- **Running models:** ONNX Runtime on your CPU, with `transformers` for audio features.
- **Audio:** `soundfile`, `librosa`, and Silero VAD to find the pauses.
- **Data and analysis:** Hugging Face `datasets`, pandas, matplotlib.
- **Recording and labelling:** a small Gradio page that works on phones, and Label Studio for marking pauses.
- **Training:** PyTorch and `transformers` on a free Kaggle or Colab GPU, because your laptop has none.
- **Live demo:** Pipecat, which can load these models directly.
- **Quality:** pytest and GitHub Actions.
- **Not needed:** LangGraph, RAG, a vector database, Kubernetes or a paid LLM.

## Tool calls
- **The model itself makes none.** Audio goes in, and a probability of "finished speaking" comes out.
- **Only the optional demo agent uses them:** two pretend tools, `check_table(date, people)` and `book_table(name, date, people)`. They show why this matters: an agent that cuts in early books the wrong details.

## Project layout: `C:\Projects\hinglish-turn-bench`
- `adapters/` connects each model to eot-bench; `analysis/` holds scoring and charts.
- `collect/` holds the recording page and labelling setup; `train/` holds the GPU notebook.
- `demo/`, `tests/`, and a README with the results at the top.

## Week 1: does the problem exist?
- Set up the project and download the 400 real Hindi turns (about 100 MB).
- Reuse the predictions eot-bench already publishes for 13 systems, so no paid APIs are needed.
- Write adapters for Indic Smart Turn and two Hinglish models, then run them on your CPU.
- **You listen to the 400 turns and tag each** as Hindi, mixed or mostly English (roughly 3 hours). The supplied transcripts are too inaccurate to do this automatically.
- Compare error rates for each group, with error ranges.
- **Continue if** a strong model is clearly worse on mixed turns. **Stop if** it clearly isn't. **If unclear,** record a 60-clip pilot before deciding.

## Week 2: collect real speech
- 20 adults, 15 clips each: about 300 clips on their own phones.
- Ask open questions ("plan a trip", "describe a bad delivery"), once in Hindi and once in Hinglish.
- Get written consent to publish the audio, use speaker IDs instead of names, and delete clips on request.
- Silero finds the pauses; two people label each "finished" or "still talking" without seeing model scores.
- Report how often the labellers agree, and settle disagreements together.
- Save in eot-bench's format so the same scoring works unchanged.
- No OneNDF calls, prompts or data. Check your contract's side-project clause first.

## Week 3: score, then train
- Write down the metric and comparison before seeing any results, then score every local model on your clips.
- Train from Whisper Tiny using Indic Smart Turn's [open recipe](https://github.com/adimyth/indic-smart-turn). Its published models are ONNX files, which can't easily be trained further.
- Run A: its existing Hindi and English data. Run B: the same, with more mixed-language clips. Only that one thing changes, so the comparison is fair.
- Find mixed clips in its [Hindi data](https://huggingface.co/datasets/adimyth/indic-smart-turn-data) (CC BY 4.0) from the transcripts, then spot-check 100 by ear.
- Repeat each run with 3 random seeds. Never train on your recordings or eot-bench.
- Export to ONNX, shrink to int8, and check accuracy and CPU speed again.

## Week 4: publish
- Release the code, model, and the recordings people agreed to share.
- Add a command that reproduces the main table, with tests running on every push.
- Build the Pipecat demo and record 30 seconds of the old and new models side by side.
- Write up what worked and what didn't, then open a pull request adding your model to eot-bench.

## Main risks
- **Someone gets there first:** this area moves weekly, so publish week 1 findings early.
- **LiveKit v1.1 stays ahead:** likely. Aim to beat the small open models that run on a CPU, and say so plainly.
- **Few speakers:** results from 20 people are a signal, not proof. Report the range, not just the average.
- **Training doesn't help:** publish the measured gap and drop the "improved" claim.

## Costs and split of work
- Expected cost is close to zero on free GPU limits; a rented GPU is the fallback, and I'd check with you first.
- **You:** tagging, recruiting, consent, labelling, and starting the GPU runs from your account.
- **Me:** adapters, scoring, recording page, training notebook, tests and a draft write-up. I'll explain each part so you can defend it in an interview.

## Questions for you
- Can you get about 20 people to record, and one person to help label?
- Do you have a Kaggle or Colab account and a Hugging Face account?
