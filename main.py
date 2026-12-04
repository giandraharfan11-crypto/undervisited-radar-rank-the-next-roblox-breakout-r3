#!/usr/bin/env python3
"""Undervisited Radar: rank the next Roblox breakout.

Reads one snapshot ({"snapshot_date": ..., "games": [...]}) per input file
and writes {"ranked": [...]} with at most 10 eligible game ids (visits
< 25,000), likeliest breakout first. A breakout is an eligible game whose
visits reach 100,000 within 30 days after the snapshot.

Method (fitted on the kit's 12 public practice snapshots, 68 breakouts):
a logistic score over recent level, growth, favorites share, session
length, age, spike-ness and recent trend. Games released 60+ days ago
never broke out in practice (0/870), so they are excluded. The list
length follows the expected number of breakouts (sum of probabilities),
so quiet weeks get short lists and viral weeks long ones; when the
platform is drifting down and no game looks plausible, the answer is
empty (a no-breakout week scores 1 only on an empty list).

Python 3.13, standard library only, deterministic, no network.
"""
import json
import math
import os
import statistics
import sys

INPUT_DIR = os.environ.get("INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/output")

# Logistic weights fitted on the 12 practice snapshots (all eligible games).
# Each feature is standardised with the (mean, sd) it was fitted with.
INTERCEPT = -4.414
W = {
    "log_l3":    (0.284, 4.712, 1.546),
    "log_last":  (0.693, 4.728, 1.571),
    "log_growth": (0.506, 0.241, 0.715),
    "fav":       (0.368, 0.052, 0.030),
    "sess":      (0.206, 13.899, 7.748),
    "log_days":  (-0.255, 3.573, 1.582),
    "spike":     (-0.878, 2.810, 3.117),
    "recency":   (-0.019, 0.634, 0.215),
    "slope_n":   (0.802, 0.084, 0.224),
}

MAX_AGE_DAYS = 59
MAX_PICKS = 10


def sigmoid(z):
    if z > 30.0:
        return 1.0
    if z < -30.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def game_features(g):
    d = g.get("daily_visits") or []
    v = g.get("visits") or 0
    n = len(d)
    if n == 0:
        return None
    last = d[-1]
    l3 = sum(d[-3:]) / float(min(3, n))
    w7 = d[-7:] if n >= 7 else d
    l7 = sum(w7) / float(len(w7))
    f7 = sum(d[:7]) / float(min(7, n))
    med7 = statistics.median(w7)
    if f7 > 0:
        growth = l7 / f7
    else:
        nz = [x for x in d if x > 0]
        growth = (l3 / nz[0]) if nz else 1.0
    growth = min(max(growth, 0.2), 12.0)
    tot = sum(d)
    recency = (sum(w7) / tot) if tot > 0 else 0.0
    # Normalised slope of the last 7 daily counts.
    seg = w7
    m = len(seg)
    mx = (m - 1) / 2.0
    my = sum(seg) / float(m)
    den = sum((i - mx) ** 2 for i in range(m))
    slope = sum((i - mx) * (y - my) for i, y in enumerate(seg)) / den if den else 0.0
    slope_n = slope / (my + 1.0)
    slope_n = max(min(slope_n, 1.0), -1.0)
    return {
        "log_l3": math.log(l3 + 1.0),
        "log_last": math.log(last + 1.0),
        "log_growth": math.log(growth),
        "fav": (g.get("favorites") or 0) / v if v else 0.0,
        "sess": float(g.get("avg_session_min") or 0.0),
        "log_days": math.log(max(g.get("days_since_release") or 1, 1)),
        "spike": min(max(w7) / (med7 + 1.0), 10.0),
        "recency": recency,
        "slope_n": slope_n,
    }


def score_game(g):
    f = game_features(g)
    if f is None:
        return 0.0
    z = INTERCEPT
    for name, (w, mu, sd) in W.items():
        z += w * (f[name] - mu) / sd
    return sigmoid(z)


def rank_snapshot(snap):
    games = snap.get("games") or []
    # Platform drift from established games (>= 25k visits): second half
    # of each game's daily visits vs its first half. (The brief example
    # has 7 daily counts, so halves, not fixed 7-day windows.)
    est = [g for g in games if (g.get("visits") or 0) >= 25000]
    first = 0
    last = 0
    for g in est:
        d = g.get("daily_visits") or []
        h = len(d) // 2
        if h == 0:
            continue
        first += sum(d[:h])
        last += sum(d[h:])
    drift = (last / first) if first > 0 else 1.0

    scored = []
    for g in games:
        visits = g.get("visits") or 0
        if visits >= 25000:
            continue
        if (g.get("days_since_release") or 0) > MAX_AGE_DAYS:
            continue
        p = score_game(g)
        scored.append((p, g["id"]))
    if not scored:
        return []
    scored.sort(key=lambda t: (-t[0], t[1]))
    top_p = scored[0][0]
    # No-breakout week gate: platform shrinking and nothing plausible.
    if drift < 0.90 and top_p < 0.5:
        return []
    if top_p < 0.10:
        return []
    expected = sum(p for p, _ in scored)
    k = int(round(expected))
    k = max(1, min(MAX_PICKS, k))
    return [gid for _, gid in scored[:k]]


def main():
    in_dir = INPUT_DIR
    out_dir = OUTPUT_DIR
    # Optional explicit input files: main.py /input/a.in /input/b.in
    # (writes /output/<same id>.out). Otherwise process every *.in file.
    inputs = []
    for arg in sys.argv[1:]:
        if arg.endswith(".in"):
            inputs.append(arg)
    if not inputs:
        try:
            names = sorted(os.listdir(in_dir))
        except OSError:
            names = []
        inputs = [os.path.join(in_dir, name) for name in names if name.endswith(".in")]
    os.makedirs(out_dir, exist_ok=True)
    for path in inputs:
        base = os.path.basename(path)
        cid = base[:-3] if base.endswith(".in") else base
        ranked = []
        try:
            with open(path, "r", encoding="utf-8-sig") as fh:
                snap = json.load(fh)
            ranked = rank_snapshot(snap)
        except Exception:
            ranked = []
        out_path = os.path.join(out_dir, cid + ".out")
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump({"ranked": ranked}, fh)
            fh.write("\n")


if __name__ == "__main__":
    main()
