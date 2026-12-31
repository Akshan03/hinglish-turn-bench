"""Do models interrupt more on turns with more English?

Each model keeps ONE setting for everyone: its best at a 300 ms average delay over all turns,
as a deployed agent would. We then count interruptions within each group. Error ranges come
from resampling whole turns, because pauses in one turn are not independent.

The dataset gives no speaker IDs, so ranges may be somewhat too narrow.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from eot_harness.metrics import (EPS, _first_crossing_times, compute_metrics_from_predictions,
                                 official_score_table, span_table_from_predictions)

from analysis.score import BUDGET_S, published_models

GROUPS = {"none": "hindi", "few": "few", "mixed": "mixed", "english": "english"}


def spans_at_best_policy(pred: pd.DataFrame, score_point: float | None) -> pd.DataFrame | None:
    """One row per pause: was it cut off, and how long was the reply delay at true turn ends."""
    sweep, _ = compute_metrics_from_predictions(pred, score_point_s=score_point)
    ok = sweep[(sweep["policy_type"] == "model") & (sweep["mean_latency"] <= BUDGET_S + 1e-9)]
    if ok.empty:
        return None
    best = ok.sort_values(["cutoff_rate", "mean_latency"], kind="stable").iloc[0]
    if score_point is None:
        spans = span_table_from_predictions(pred)
        cross = _first_crossing_times(pred, threshold=best.threshold)
        fire = spans[["id", "span_index"]].merge(cross, how="left", on=["id", "span_index"])["fire_time"]
        fire = pd.to_numeric(fire).fillna(np.inf).to_numpy(float)
    else:
        spans = official_score_table(pred, score_point_s=score_point)
        fire = np.where(spans["p_eot"].fillna(-1) > best.threshold, spans["score_time"].fillna(np.inf), np.inf)
    fire = np.minimum(np.maximum(best.action_delay, fire), best.timeout)
    spans = spans.assign(cut=(spans["span_dur"] > fire + EPS), delay=fire)
    assert abs(spans.loc[spans.label == "hold", "cut"].mean() - best.cutoff_rate) < 1e-9
    return spans


def gap(spans: pd.DataFrame, tags: pd.Series, a="mixed", b="none", draws=4000, seed=0):
    """Interruption rate in group a minus group b, in points, with a 95% range."""
    hold = spans[spans.label == "hold"].assign(tag=lambda d: d["id"].map(tags))
    rng, sums = np.random.default_rng(seed), []
    for g in (a, b):
        per_turn = hold[hold.tag == g].groupby("id")["cut"].agg(["sum", "count"]).to_numpy(float)
        if not len(per_turn):
            return None
        pick = rng.integers(0, len(per_turn), (draws, len(per_turn)))
        s = per_turn[pick].sum(1)
        sums.append((per_turn[:, 0].sum() / per_turn[:, 1].sum(), s[:, 0] / s[:, 1], int(per_turn[:, 1].sum())))
    (pa, ba, na), (pb, bb, nb) = sums
    lo, hi = np.percentile(ba - bb, [2.5, 97.5])
    return dict(rate_a=pa * 100, rate_b=pb * 100, gap=(pa - pb) * 100, lo=lo * 100, hi=hi * 100, n_a=na, n_b=nb)


def all_models():
    models = published_models()
    for f in sorted(Path("data/ours_hi").glob("*.parquet")):
        models[f.stem] = (pd.read_parquet(f), None)
    return models


if __name__ == "__main__":
    tags = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/tags.csv").set_index("id")["tag"]
    print("Turns per tag:", tags.value_counts().to_dict())
    rows = []
    for name, (pred, point) in all_models().items():
        spans = spans_at_best_policy(pred, point)
        if spans is None:
            continue
        r = gap(spans, tags)
        if r:
            overall = spans.loc[spans.label == "hold", "cut"].mean() * 100
            rows.append({"model": name, "overall": overall, "hindi": r["rate_b"], "mixed": r["rate_a"], "gap": r["gap"],
                         "95% low": r["lo"], "95% high": r["hi"], "pauses hindi/mixed": f'{r["n_b"]}/{r["n_a"]}'})
    print(pd.DataFrame(rows).sort_values("overall").round(1).to_string(index=False))
