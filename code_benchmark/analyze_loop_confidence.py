#!/usr/bin/env python3
"""Does the loop's "sure enough" signal separate right answers from wrong ones, and does step-by-step reasoning help
only where the loop uses it?

Exploratory and offline: it reads the logged answers of MC-104 (603 new questions) and MC-105 (the familiar sets) and
splits the multiple-choice items by the loop's own first step. Qwen is sure when the probability of its letter is at
least the frozen threshold; MiMo is sure when its two direct answers are equal and not empty.

    python -m code_benchmark.analyze_loop_confidence --source DIR   # DIR holds diagnostic_router_loop/
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "data/diagnostic_router_loop/self_loop_v1.json"
OUT = ROOT / "docs/research/loop-confidence-2026-12-29.json"
STUDENTS = {"qwen": "qwen3-5-9b-65k-prospective", "mimo": "mimo-v2-6-flash"}
RUNS = {"new_603": "self_loop", "familiar_sets": "table_loop"}
Item = dict[str, dict[str, Any]]  # replicate id -> scored row


def load(path: Path) -> dict[tuple[str, str], Item]:
    items: dict[tuple[str, str], Item] = defaultdict(dict)
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if "correct" in row:  # only multiple-choice rows are scored right or wrong by their letter
            items[(row["dataset_id"], row["item_id"])][row["replicate_id"]] = row
    return items


def is_sure(student: str, item: Item, threshold: float) -> bool:
    if student == "qwen":
        confidence = item.get("B-r1", {}).get("confidence")
        return confidence is not None and confidence >= threshold
    first, second = (item.get(draw, {}).get("prediction") for draw in ("B-r1", "B-r2"))
    return bool(first) and first == second


def right(item: Item, draw: str) -> int:
    """A draw the provider never answered is wrong and stays in the denominator, as in the registered analyses."""
    return int(item.get(draw, {}).get("correct", 0))


def split(student: str, items: dict[Any, Item], threshold: float) -> dict[str, dict[str, float]]:
    """Items, direct accuracy and step-by-step accuracy (first draws) of the sure and the unsure group."""
    groups: dict[str, list[tuple[int, int]]] = {"sure": [], "unsure": []}
    for item in items.values():
        pair = (right(item, "B-r1"), right(item, "S-r1"))
        groups["sure" if is_sure(student, item, threshold) else "unsure"].append(pair)
    return {name: {"n": len(rows), "direct_right": sum(b for b, _ in rows), "cot_right": sum(s for _, s in rows),
                   "direct": round(100 * sum(b for b, _ in rows) / len(rows), 1),
                   "cot": round(100 * sum(s for _, s in rows) / len(rows), 1)}
            for name, rows in groups.items() if rows}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Direct and step-by-step accuracy, sure against unsure (exploratory).")
    ap.add_argument("--source", type=Path, required=True, help="folder that holds diagnostic_router_loop/")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    threshold = config["loop"]["qwen"]["threshold"]
    report: dict[str, Any] = {"status": "exploratory, not registered; computed after the results were known",
                              "threshold": threshold, "threshold_rule": config["threshold_rule"]["result"]}
    for run, folder in RUNS.items():
        for student, profile in STUDENTS.items():
            items = load(args.source / "diagnostic_router_loop" / folder / profile / "scores.jsonl")
            block = {"all": split(student, items, threshold)}
            for dataset in sorted({d for d, _ in items}):
                block[dataset] = split(student, {k: v for k, v in items.items() if k[0] == dataset}, threshold)
            report.setdefault(run, {})[student] = block
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({run: {s: b["all"] for s, b in report[run].items()} for run in RUNS}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
