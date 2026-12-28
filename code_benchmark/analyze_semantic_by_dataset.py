"""Reading accuracy by meaning, per dataset, for direct asking (B) and CoT (S) on the design set (MC-90, draw 1).

Descriptive and offline. It re-uses the labels of the AI-assisted review in `diagnostic_semantic_review` (two blind AI
reviewers, disagreements adjudicated) and sends no request. That report gives one figure for all 967 reading items;
this one splits it by dataset for thesis Hình 4.3.

Rules, fixed on 27/12/2026 before any per-dataset number was computed:
* Strict reading, as in the thesis: only the label "correct" counts, "partial" does not.
* An answer that matches the gold exactly is taken as right by meaning, as in the review's design.
* Strata C, R, G and the high-F1 W strata belong to known datasets. The low-F1 stratum W_lo was sampled over all three
  datasets, so it is post-stratified: each dataset's own sample rate times its own number of W_lo items. Vi-SQuAD has 6 W_lo items and none was sampled (seen on the first run, before any
  number): such a cell takes the rate of the whole W_lo sample, and `pooled_items` counts the items this touches.
* 95% intervals are normal, with finite-population-corrected variance from the sampled strata only.
* The sum over datasets is compared with the review's overall estimate; the check fails beyond 1 point.

Usage (repo root): .venv/bin/python -m code_benchmark.analyze_semantic_by_dataset --run-dir <MC-90 run dir> [--out PATH]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

try:
    from code_benchmark import diagnostic_semantic_review as sr
except ImportError:  # run from code_benchmark/
    import diagnostic_semantic_review as sr  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "research" / "semantic-accuracy-design-set-2026-12-27.json"
MAX_GAP = 1.0  # points, post-stratified sum against the review's overall estimate


def records_of(scores: Path) -> dict[str, dict]:
    """item_key -> dataset, exact match and token-F1 of the first draw of B and S."""
    first = {}
    for line in scores.read_text(encoding="utf-8").splitlines():
        r = json.loads(line) if line.strip() else {}
        if "em" in r and str(r["replicate_id"]).endswith("-r1") and r["arm"] in ("B", "S"):
            first[(r["arm"], r["dataset_id"], r["item_id"])] = r
    out = {}
    for dataset, item in {(d, i) for _, d, i in first}:
        b, s = first[("B", dataset, item)], first[("S", dataset, item)]
        rec = {"dataset": sr.short_dataset(dataset), "b_em": bool(b["em"]), "s_em": bool(s["em"]),
               "b_f1": float(b["token_f1"]), "s_f1": float(s["token_f1"])}
        out[f"{dataset}:{item}"] = {**rec, "stratum": sr.stratum_of(rec)}
    return out


def right_pair(key: str, r: dict, labels: dict[tuple[str, str], str]) -> tuple[int, int]:
    b, s = (int(r[em] or labels[(key, arm)] == "correct") for arm, em in (("B", "b_em"), ("S", "s_em")))
    return b, s


def estimate(records: dict[str, dict], labels: dict[tuple[str, str], str], value, pooled: list[tuple[int, int]]
             ) -> tuple[float, float]:
    """(total, variance) of value(b, s) over the items; strata are (dataset, stratum) cells. `pooled` holds the pairs
    of the whole W_lo sample, for a W_lo cell without a reviewed item."""
    cells: dict[tuple[str, str], list] = defaultdict(list)
    size: dict[tuple[str, str], int] = defaultdict(int)
    for key, r in records.items():
        cell = (r["dataset"], r["stratum"])
        size[cell] += 1
        if r["stratum"] == "C":
            cells[cell].append(value(1, 1))
        elif any((key, arm) in labels for arm in "BS"):
            cells[cell].append(value(*right_pair(key, r, labels)))
    total = variance = 0.0
    for cell, count in size.items():
        got = cells.get(cell) or ([value(b, s) for b, s in pooled] if cell[1] == "W_lo" else None)
        if not got:
            raise SystemExit(f"Error: no reviewed answer in {cell} ({count} items)")
        n, mean = len(got), sum(got) / len(got)
        total += count * mean
        if cell not in cells:  # borrowed rate: no finite-population correction
            variance += count ** 2 * sum((v - mean) ** 2 for v in got) / (n - 1) / n
        elif n < count:
            if n < 2:
                raise SystemExit(f"Error: one reviewed answer in {cell}, no variance")
            variance += count ** 2 * (1 - n / count) * sum((v - mean) ** 2 for v in got) / (n - 1) / n
    return total, variance


def analyse(run_dir: Path) -> dict:
    review = run_dir / "semantic_review"
    key = json.loads((review / "key.json").read_text(encoding="utf-8"))
    units = {k["unit_id"] for k in key}
    final = sr.consensus(*(sr.read_labels(review / f"{n}.jsonl", units) for n in ("labels_A", "labels_B", "adjudicated")), key)
    labels = {(k["item_key"], k["arm"]): final[k["unit_id"]] for k in key}
    records = records_of(run_dir / "scores.jsonl")
    if any(records[k["item_key"]]["stratum"] != k["stratum"] for k in key):
        raise SystemExit("Error: a reviewed item's stratum differs from the scores")
    pooled = [right_pair(k, r, labels) for k, r in records.items() if r["stratum"] == "W_lo" and (k, "B") in labels]
    report = json.loads((review / "report.json").read_text(encoding="utf-8"))["estimates"]["strict"]
    out = {}
    for name in ("squad", "drop", "bidlqa", "all"):
        part = {k: r for k, r in records.items() if name in ("all", r["dataset"])}
        n, row = len(part), {"n": len(part), "reviewed_items": len({k for k, _ in labels if k in part})}
        for stat, value in (("b", lambda b, s: b), ("s", lambda b, s: s), ("s_minus_b", lambda b, s: s - b)):
            total, var = estimate(part, labels, value, pooled)
            half = 1.96 * math.sqrt(var)
            row[f"{stat}_meaning"] = {"pct": round(100 * total / n, 1),
                                      "ci95": [round(100 * (total + sign * half) / n, 1) for sign in (-1, 1)]}
        for stat, value in (("rescued", lambda b, s: int(s > b)), ("broken", lambda b, s: int(b > s))):
            total, var = estimate(part, labels, value, pooled)
            row[f"{stat}_meaning"] = {"items": round(total, 1), "ci95": [round(total + z * math.sqrt(var), 1) for z in (-1.96, 1.96)]}
        row["b_em"] = round(100 * sum(r["b_em"] for r in part.values()) / n, 1)
        row["s_em"] = round(100 * sum(r["s_em"] for r in part.values()) / n, 1)
        row["rescued_em"] = sum(r["stratum"] == "R" for r in part.values())
        row["broken_em"] = sum(r["stratum"] == "G" for r in part.values())
        row["w_lo_items"] = sum(r["stratum"] == "W_lo" for r in part.values())
        lo = [k for k, r in part.items() if r["stratum"] == "W_lo"]
        row["w_lo_reviewed"] = sum((k, "B") in labels for k in lo)
        row["pooled_items"] = 0 if row["w_lo_reviewed"] or name == "all" else len(lo)
        out[name] = row
    for arm in "bs":
        gap = abs(out["all"][f"{arm}_meaning"]["pct"] - 100 * report["semantic_accuracy"][arm])
        if gap > MAX_GAP:
            raise SystemExit(f"Error: {arm}: post-stratified total is {gap:.2f} points from the review's estimate")
    return {"schema_version": 1, "source": "MC-90 draw 1, semantic_review (AI-assisted, strict)", "model": "Qwen3.5-9B",
            "review_overall": {a: round(100 * report["semantic_accuracy"][a], 1) for a in "bs"}, "datasets": out,
            "inputs_sha256": {str(p.relative_to(run_dir)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in (run_dir / "scores.jsonl", *(review / f for f in (
                                  "key.json", "labels_A.jsonl", "labels_B.jsonl", "adjudicated.jsonl", "report.json")))}}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--run-dir", type=Path, default=sr.DEFAULT_RUN_DIR)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    result = analyse(args.run_dir)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, r in result["datasets"].items():
        print(f"{name:7} n {r['n']:4} reviewed {r['reviewed_items']:4} W_lo {r['w_lo_items']:3}/{r['w_lo_reviewed']:2} | EM B {r['b_em']} S {r['s_em']} | meaning B "
              f"{r['b_meaning']['pct']} {r['b_meaning']['ci95']} S {r['s_meaning']['pct']} {r['s_meaning']['ci95']} S-B "
              f"{r['s_minus_b_meaning']['pct']} {r['s_minus_b_meaning']['ci95']} | rescued {r['rescued_em']} -> "
              f"{r['rescued_meaning']['items']} broken {r['broken_em']} -> {r['broken_meaning']['items']}")
    print("review overall", result["review_overall"], "| wrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
