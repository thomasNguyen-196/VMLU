"""The registered analysis of the whole-set oracle test (plan diagnostic-legal-oracle-full-v1; card MC-120).

Run once, after the run:
  .venv/bin/python -m code_benchmark.analyze_legal_oracle_full --run-dir <output dir> --mc101-scores <scores.jsonl>

* Item score: the mean correctness of an arm over its two draws (0, 0.5 or 1). An item without a provision takes its
  own B score in arm O: there is no law to hand over, so its difference is 0.
* Primary: O against fresh B over the 134 items, whatever the support label: the mean per-item difference with a
  percentile bootstrap interval (2,000 resamples, seed 7) and a two-sided sign-flip p-value (20,000 resamples, seed 7).
* Reading rule: the provision raises Legal MC accuracy as a whole when O's mean exceeds B's and p < 0.05.
* Description: the same comparison in MC-100's strata and on the 78 new items, and per support label; next to MC-101,
  whose arm K put two BM25 units before the same 134 questions: the per-item gain of O here against the gain of K
  there, each over the fresh B of its own run; the share answering A; mean tokens; evidence length.
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_legal_oracle as alo
    from code_benchmark import analyze_legal_retrieval as alr
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import diagnostic_legal_oracle_full as lof
    from code_benchmark import diagnostic_legal_retrieval as lr
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_legal_oracle as alo
    import analyze_legal_retrieval as alr
    import analyze_router_labels as arl
    import diagnostic_legal_oracle_full as lof
    import diagnostic_legal_retrieval as lr
    import vi_multimodel as v1

PLAN_ID = "diagnostic-legal-oracle-full-v1"
CARD_ID = "MC-120"
Cells = dict[str, dict[str, dict[str, Any]]]


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def _pct(value: float) -> float:
    return round(100 * value, 2)


def _rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def oracle_score(cell: dict[str, dict[str, Any]]) -> float:
    """O's item score, or B's on an item that has no provision."""
    return alo.arm_mean(cell, "O" if "O1" in cell else "B")


def block(item_ids: list[str], cells: Cells) -> dict[str, Any]:
    """O against B on `item_ids`, items without a provision included with a difference of 0."""
    if not item_ids:
        return {"n": 0}
    b = [alo.arm_mean(cells[item], "B") for item in item_ids]
    o = [oracle_score(cells[item]) for item in item_ids]
    return {"n": len(item_ids), "with_provision": sum("O1" in cells[item] for item in item_ids),
            "B": _pct(statistics.fmean(b)), "O": _pct(statistics.fmean(o)),
            "B_correct_items": sum(b), "O_correct_items": sum(o),
            "O_versus_B": arl.difference_block(o, b),
            "clear_rescues": sum(x == 1.0 and y == 0.0 for x, y in zip(o, b, strict=True)),
            "clear_regressions": sum(x == 0.0 and y == 1.0 for x, y in zip(o, b, strict=True))}


def reading_rule(primary: dict[str, Any], alpha: float) -> dict[str, Any]:
    result = primary["O_versus_B"]
    return {"mean_points": result["mean_points"], "sign_flip_p": result["sign_flip_p"], "alpha": alpha,
            "raises_the_whole_set": result["mean_points"] > 0 and result["sign_flip_p"] < alpha}


def against_bm25(pool: list[str], cells: Cells, mc101: Cells) -> dict[str, Any]:
    """Gain of O over this run's B against gain of K over MC-101's B, item by item."""
    o_gain = [oracle_score(cells[item]) - alo.arm_mean(cells[item], "B") for item in pool]
    k_gain = [alo.arm_mean(mc101[item], "K") - alo.arm_mean(mc101[item], "B") for item in pool]
    o_mean, k_mean = statistics.fmean(o_gain), statistics.fmean(k_gain)
    return {"n": len(pool), "O_gain_points": _pct(o_mean), "K_gain_points": _pct(k_mean),
            "O_gain_versus_K_gain": arl.difference_block(o_gain, k_gain),
            "share_of_O_gain_kept_by_K": round(k_mean / o_mean, 4) if o_mean > 0 else None,
            "B_here": _pct(statistics.fmean(alo.arm_mean(cells[item], "B") for item in pool)),
            "B_in_mc101": _pct(statistics.fmean(alo.arm_mean(mc101[item], "B") for item in pool))}


def build_report(run_dir: Path, mc101_scores: Path) -> dict[str, Any]:
    protocol, manifest = lof.load_protocol(), lof.load_frozen_manifest()
    registration = json.loads(lof.REGISTRATION_PATH.read_text(encoding="utf-8"))
    if v1.sha256_file(mc101_scores) != registration["frozen"]["mc101_scores_sha256"]:
        raise _fail(f"{mc101_scores} is not MC-101's registered scores file")
    scores_path = run_dir / "scores.jsonl"
    cells = alo.load_cells(_rows(scores_path), manifest)
    mc101 = alr.load_cells(_rows(mc101_scores), lr.load_frozen_manifest())
    pool, strata, support = manifest["pool"], manifest["strata"], manifest["support"]
    evidence = lof.all_evidence(lof.load_pool(protocol))
    chars = [sum(len(p["text"]) for p in record["provisions"]) for record in evidence.values() if record["provisions"]]
    primary = block(pool, cells)
    return {
        "plan_id": PLAN_ID, "card_id": CARD_ID, "manifest_sha256": manifest["manifest_sha256"],
        "evidence_sha256": manifest["evidence_sha256"], "mc100_evidence_sha256": manifest["mc100_evidence_sha256"],
        "scores_sha256": v1.sha256_file(scores_path), "mc101_scores_sha256": v1.sha256_file(mc101_scores),
        "support_counts": {name: dict(Counter(support[item] for item in items)) for name, items in strata.items()},
        "primary": primary, "reading_rule": reading_rule(primary, protocol["analysis"]["alpha"]),
        "strata": {name: block(items, cells) for name, items in strata.items()},
        "supports_gold": {name: block([item for item in items if support[item] == "supports_gold"], cells)
                          for name, items in {**strata, "all": pool}.items()},
        "other_labels": {label: block([item for item in pool if support[item] == label], cells)
                         for label in ("contradicts_gold", "unclear", "not_found")},
        "against_bm25": against_bm25(pool, cells, mc101),
        "descriptive": {
            "share_answering_A": {arm: alo.letter_share(cells, arm) for arm in lof.ARMS},
            "mean_tokens": {arm: alo.token_means(cells, arm) for arm in lof.ARMS},
            "evidence_chars": {"mean": round(statistics.fmean(chars), 1), "max": max(chars)},
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--mc101-scores", type=Path, required=True, help="MC-101's scores.jsonl (SHA-256 registered)")
    args = ap.parse_args(argv)
    report = build_report(args.run_dir, args.mc101_scores)
    registered = json.loads(lof.REGISTRATION_PATH.read_text(encoding="utf-8"))["analysis"]["report_keys"]
    if list(report) != registered:
        raise _fail(f"report keys {list(report)} differ from the registered {registered}")
    out = args.run_dir / "analysis" / "legal_oracle_full_report.json"
    if out.exists():
        raise _fail(f"{out} exists: the registered analysis runs once")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for name, part in {"pool": report["primary"], **report["strata"]}.items():
        print(f"{name}: n={part['n']} B={part['B']} O={part['O']} O-B={part['O_versus_B']['mean_points']} "
              f"{part['O_versus_B']['ci95_points']} p={part['O_versus_B']['sign_flip_p']:.4f}")
    print(f"reading rule: {report['reading_rule']}")
    print(f"against BM25: {report['against_bm25']}")
    print(f"report -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
