import numpy as np
import pandas as pd

from analysis.by_group import gap, spans_at_best_policy


def fake(n=200, seed=1):
    """Every turn has one 0.6 s pause and a real ending. The model wrongly fires on every 'mixed' pause."""
    rows, tags = [], {}
    for i in range(n):
        tag = "mixed" if i % 2 else "none"
        tags[f"t{i}"] = tag
        for k, (label, dur) in enumerate([("hold", 0.6), ("eot", 1.0)]):
            p = 0.9 if label == "eot" or tag == "mixed" else 0.1
            for s in np.arange(0, dur + 1e-9, 0.1):
                rows.append(dict(id=f"t{i}", span_index=k, timestamp=s + 5 * k, silence_dur=round(s, 6), p_eot=p, label=label))
    return pd.DataFrame(rows), pd.Series(tags)


def test_detects_a_built_in_gap():
    pred, tags = fake()
    r = gap(spans_at_best_policy(pred, None), tags)
    assert r["rate_a"] == 100 and r["rate_b"] == 0 and r["lo"] > 50


def test_shuffled_tags_show_no_clear_gap():
    pred, tags = fake()
    shuffled = pd.Series(np.random.default_rng(3).permutation(tags.values), index=tags.index)
    r = gap(spans_at_best_policy(pred, None), shuffled)
    assert r["lo"] < 0 < r["hi"]
