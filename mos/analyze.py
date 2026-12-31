#!/usr/bin/env python3
"""Aggregate EVTrans MOS ratings.

Inputs: any mix of
  * CSV exported from the Google Sheet (apps_script.gs), or
  * mos_*.csv / mos_*.json files downloaded by participants, or
  * directories containing such files.

Usage:
  python mos/analyze.py ratings.csv downloads/ [--min-time 3000] [--latex]

Reports MOS ± 95% CI (t-distribution) per model and criterion, per clip,
and a paired Wilcoxon test between models (per participant×clip).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics as st
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

CRITERIA = ["lipsync", "natural", "identity", "overall"]
MODEL_NAMES = {
    "nolip": "Không đồng bộ môi",
    "latentsync_16": "LatentSync 1.6",
    "iplap_classic": "IP-LAP",
    "loratalk_paa": "LoRA-Talk",
}


def read_file(p: Path) -> list[dict]:
    if p.suffix == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
        return data.get("rows", [])
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def collect(paths: list[str]) -> list[dict]:
    rows: list[dict] = []
    for raw in paths:
        p = Path(raw)
        files = sorted(p.glob("**/*.csv")) + sorted(p.glob("**/*.json")) if p.is_dir() else [p]
        for f in files:
            rows.extend(read_file(f))
    # de-duplicate by (participant, stimulus): the same session may arrive by sheet and by file
    uniq: dict[tuple, dict] = {}
    for r in rows:
        uniq[(r["participant_id"], r["stimulus"])] = r
    return list(uniq.values())


def t95(n: int) -> float:
    table = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306,
             9: 2.262, 10: 2.228, 15: 2.131, 20: 2.086, 30: 2.042, 60: 2.000}
    if n <= 0:
        return float("nan")
    for k in sorted(table):
        if n <= k:
            return table[k]
    return 1.96


def mos(vals: list[float]) -> tuple[float, float, int]:
    n = len(vals)
    if n == 0:
        return float("nan"), float("nan"), 0
    m = st.fmean(vals)
    ci = t95(n - 1) * st.stdev(vals) / math.sqrt(n) if n > 1 else float("nan")
    return m, ci, n


def wilcoxon(x: list[float], y: list[float]) -> float | None:
    try:
        from scipy.stats import wilcoxon as w
    except ImportError:
        return None
    d = [a - b for a, b in zip(x, y)]
    if all(v == 0 for v in d) or len(d) < 6:
        return None
    return float(w(x, y, zero_method="wilcox").pvalue)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--min-time", type=int, default=0, help="drop ratings answered faster than this (ms)")
    ap.add_argument("--native-only", action="store_true", help="keep only native Vietnamese raters")
    ap.add_argument("--latex", action="store_true", help="also print a LaTeX table")
    args = ap.parse_args()

    rows = collect(args.inputs)
    clean = []
    for r in rows:
        try:
            scores = {c: float(r[c]) for c in CRITERIA}
        except (KeyError, ValueError):
            continue
        if args.native_only and r.get("native_vi") != "yes":
            continue
        if args.min_time and float(r.get("time_ms") or 0) < args.min_time:
            continue
        clean.append({**r, **scores})
    if not clean:
        sys.exit("No valid ratings found.")

    raters = {r["participant_id"] for r in clean}
    models = [m for m in MODEL_NAMES if any(r["model"] == m for r in clean)]
    print(f"Ratings: {len(clean)}  |  Raters: {len(raters)}  |  Stimuli: {len({r['stimulus'] for r in clean})}\n")

    by_model = defaultdict(lambda: defaultdict(list))
    for r in clean:
        for c in CRITERIA:
            by_model[r["model"]][c].append(r[c])

    hdr = f"{'Model':<16}" + "".join(f"{c:>18}" for c in CRITERIA) + f"{'n':>6}"
    print("MOS ± 95% CI\n" + hdr + "\n" + "-" * len(hdr))
    summary = {}
    for m in models:
        cells = []
        for c in CRITERIA:
            mu, ci, n = mos(by_model[m][c])
            summary[(m, c)] = (mu, ci)
            cells.append(f"{mu:.2f} ± {ci:.2f}")
        print(f"{MODEL_NAMES[m]:<16}" + "".join(f"{x:>18}" for x in cells) + f"{n:>6}")

    print("\nPer clip (overall MOS)")
    clips = sorted({r["clip"] for r in clean})
    print(f"{'Clip':<14}" + "".join(f"{MODEL_NAMES[m]:>16}" for m in models))
    for cl in clips:
        line = f"{cl:<14}"
        for m in models:
            mu, _, _ = mos([r["overall"] for r in clean if r["clip"] == cl and r["model"] == m])
            line += f"{mu:>16.2f}"
        print(line)

    print("\nPaired Wilcoxon signed-rank p-values (pairs = rater × clip)")
    idx = {(r["participant_id"], r["clip"], r["model"]): r for r in clean}
    for c in CRITERIA:
        for a, b in combinations(models, 2):
            keys = [(p, cl) for (p, cl, m) in idx if m == a and (p, cl, b) in idx]
            x = [idx[(p, cl, a)][c] for p, cl in keys]
            y = [idx[(p, cl, b)][c] for p, cl in keys]
            pv = wilcoxon(x, y)
            ptxt = "n/a (install scipy or too few pairs)" if pv is None else f"{pv:.4f}"
            print(f"  {c:<8} {MODEL_NAMES[a]} vs {MODEL_NAMES[b]}: n={len(x)}  p={ptxt}")

    if args.latex:
        print("\n% LaTeX")
        print("\\begin{tabular}{l" + "c" * (len(CRITERIA) + 1) + "}\n\\toprule")
        print("Method & L1 Lip-sync & L2 Naturalness & L3 Identity & L4 Overall & Avg \\\\\n\\midrule")
        for m in models:
            cells = [f"{summary[(m, c)][0]:.2f} $\\pm$ {summary[(m, c)][1]:.2f}" for c in CRITERIA]
            avg = st.fmean(summary[(m, c)][0] for c in CRITERIA)
            print(f"{MODEL_NAMES[m]} & " + " & ".join(cells) + f" & {avg:.2f} \\\\")
        print("\\bottomrule\n\\end{tabular}")


if __name__ == "__main__":
    main()
