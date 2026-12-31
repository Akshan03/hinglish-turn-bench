"""Recompute LiveKit's published Hindi numbers. Fails if any differs by more than 0.1 points."""
import re
import sys
from concurrent.futures import ProcessPoolExecutor

from analysis.score import PUBLISHED, false_cutoffs, published_models

if __name__ == "__main__":
    report = (PUBLISHED / "comparison/report.md").read_text(encoding="utf8").split("## Best Latency")[0]
    want = {m: v for m, v in re.findall(r"^\| ([^|]+?) \| \**([\d.]+%|-)\** \|", report, re.M)}
    models = published_models()
    with ProcessPoolExecutor(6) as pool:
        got = dict(zip(models, pool.map(false_cutoffs, *zip(*models.values()))))
    bad = 0
    for name, value in sorted(got.items(), key=lambda kv: (kv[1] is None, kv[1])):
        mine = "-" if value is None else f"{value:.1%}"
        w = want.get(name, "missing")
        ok = mine == w or (value is not None and w.endswith("%") and abs(value * 100 - float(w[:-1])) <= 0.1001)
        bad += not ok
        print(f"{name:32} ours {mine:>6}  published {w:>6}  {'ok' if ok else 'DIFFERENT'}")
    sys.exit(bool(bad))
