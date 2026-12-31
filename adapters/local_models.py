"""Run local turn-detection models over the Hindi turns, the way a live agent would.

The agent asks once a pause reaches 0.2 s, then every 0.1 s while silence lasts.
Each answer uses only audio heard so far (last 8 s, padded with silence in front).
"""
from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

RATE, WINDOW, FIRST_ASK, STEP = 16000, 8 * 16000, 0.2, 0.1
DATASET = "data/validation-00000-of-00001.parquet"

# kind: how the model wants its audio. "norm" = loudness-normalised log-mel (Smart Turn
# family), "mel" = plain Whisper log-mel, "wave" = raw audio.
MODELS = {
    "indic-base-fp32": ("models/indic-base-fp32.onnx", "norm", False),
    "indic-tiny-int8": ("models/indic-tiny-int8.onnx", "norm", False),
    "moin-hinglish": ("models/moin-8s.onnx", "wave", False),
    "deveshu-hinglish": ("models/deveshu-int8.onnx", "mel", True),  # returns a logit
}


def ask_times(spans) -> list[float]:
    out = []
    for s in spans:
        start, length = float(s["start"]), float(s["end"]) - float(s["start"])
        if length >= FIRST_ASK - 1e-9:
            out += [round(start + FIRST_ASK + k * STEP, 6) for k in range(int((length - FIRST_ASK) / STEP + 1e-6) + 1)]
    return out


def window(audio: np.ndarray, t: float) -> np.ndarray:
    heard = audio[: int(round(t * RATE))][-WINDOW:]
    return np.pad(heard, (WINDOW - len(heard), 0)).astype(np.float32)


def make_scorer(name: str):
    import onnxruntime as ort
    from transformers import WhisperFeatureExtractor

    path, kind, is_logit = MODELS[name]
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    session = ort.InferenceSession(path, opts, providers=["CPUExecutionProvider"])
    key = session.get_inputs()[0].name
    extract = WhisperFeatureExtractor(chunk_length=8)

    def score(x: np.ndarray) -> float:
        if kind == "wave":
            feed = x[None]
        else:
            feed = extract(x, sampling_rate=RATE, return_tensors="np", padding="max_length", max_length=WINDOW,
                           truncation=True, do_normalize=kind == "norm").input_features.astype(np.float32)
        y = float(session.run(None, {key: feed})[0].reshape(-1)[0])
        return float(1 / (1 + np.exp(-y))) if is_logit else y

    return score


def run_shard(job) -> list[dict]:
    import pandas as pd
    from eot_harness.io import decode_audio
    from eot_harness.streaming_stt import build_event_prediction_rows

    name, shard, shards = job
    score, rows = make_scorer(name), []
    for row in pd.read_parquet(DATASET).iloc[shard::shards].to_dict("records"):
        audio, sr = decode_audio(row["audio"])
        assert sr == RATE
        audio = np.asarray(audio, dtype=np.float32)
        events = [{"timestamp": t, "p_eot": score(window(audio, t))} for t in ask_times(row["silence_spans"])]
        rows += build_event_prediction_rows(row, events)
    return rows


def main() -> None:
    import pandas as pd

    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="*", default=list(MODELS))
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    out = Path("data/ours_hi")
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(args.workers) as pool:
        for name in args.models:
            t0 = time.time()
            rows = [r for part in pool.map(run_shard, [(name, i, args.workers) for i in range(args.workers)]) for r in part]
            pd.DataFrame(rows).to_parquet(out / f"{name}.parquet")
            print(json.dumps({"model": name, "rows": len(rows), "seconds": round(time.time() - t0)}), flush=True)


if __name__ == "__main__":
    main()
