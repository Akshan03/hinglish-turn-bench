"""Main number: false cutoffs at a 300 ms average reply delay, computed by eot-bench's own code.

A "false cutoff" is a mid-sentence pause the agent talks over. For each model we
pick the settings that interrupt least while still replying within the budget.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from eot_harness.metrics import compute_metrics_from_predictions

BUDGET_S = 0.3
PUBLISHED = Path("data/published_hi")


def false_cutoffs(predictions: pd.DataFrame, score_point: float | None, budget: float = BUDGET_S) -> float | None:
    tradeoff, _ = compute_metrics_from_predictions(predictions, score_point_s=score_point)
    if "policy_type" in tradeoff:
        tradeoff = tradeoff[tradeoff["policy_type"] == "model"]  # drop the silence-only fallback
    ok = tradeoff[tradeoff["mean_latency"] <= budget + 1e-9]
    return None if ok.empty else float(ok["cutoff_rate"].min())


def published_models() -> dict[str, tuple[pd.DataFrame, float | None]]:
    out = {}
    for manifest in sorted(PUBLISHED.glob("*/manifest.json")):
        m = json.loads(manifest.read_text(encoding="utf8"))
        nested = m["model"] if isinstance(m.get("model"), dict) else {}
        name = m.get("display_name") or nested.get("display_name") or manifest.parent.name
        point = m.get("score_point", nested.get("score_point"))
        out[name] = (pd.read_parquet(manifest.parent / "predictions.parquet"), point)
    return out
