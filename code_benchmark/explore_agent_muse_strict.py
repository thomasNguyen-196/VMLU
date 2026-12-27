"""Exploratory follow-up to MC-119 (not registered; written after the registered legal report 93302d20... was read).

Question: does the strict reading of the MC answer format change MC-119's Part M picture, as it changed MC-117's?
The MC prompt asks for the letter only ("Chỉ đưa ra chữ cái đứng trước câu trả lời đúng"). The registered scorer
(the frozen V1 extractor) reads a letter out of any answer. Here an answer is right only when it is one letter A-E
(markdown, brackets and a full stop allowed) equal to gold: MC-117's follow-up rule
(`explore_legal_agent_omp_prompt.lone_letter`), unchanged.

Per model (Muse, Qwen, MiMo) and arm (DSHF, OMPF, OMPS, B), draws 1-2 of the same 246 Part M items: the share of
answers that are a lone letter, the accuracy among them and among the rest (registered extractor), strict and
registered accuracy. Then, item means over the two draws, per model OMPF - DSHF, OMPS - OMPF and DSHF - B, and Muse's
OMPF - DSHF minus each other model's, under the registered, strict and lone readings: mean, 95% bootstrap CI over
items (2,000, seed 7) and a two-sided sign-flip p (20,000, seed 7), with no multiplicity correction (exploratory).

    .venv/bin/python -m code_benchmark.explore_agent_muse_strict
"""
from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_agent_muse as aam
    from code_benchmark import analyze_legal_agent_v2 as alv2
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import diagnostic_agent_muse as am
    from code_benchmark import explore_legal_agent_omp_prompt as eop
    from code_benchmark import run_agent_muse as rm
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_agent_muse as aam  # type: ignore[no-redef]
    import analyze_legal_agent_v2 as alv2  # type: ignore[no-redef]
    import analyze_router_labels as arl  # type: ignore[no-redef]
    import diagnostic_agent_muse as am  # type: ignore[no-redef]
    import explore_legal_agent_omp_prompt as eop  # type: ignore[no-redef]
    import run_agent_muse as rm  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

REPORT = rm.OUTPUT_ROOT / rm.PROFILE_IDS["legal"] / "analysis" / "agent_muse_legal_report.json"
REPORT_SHA256 = "93302d201e2aad00530946e1e49b4e3e9da2303c1c88ffb89f15a797e188bb4a"
OUT = am.WORK_ROOT / "explore" / "strict_letter_part_m.json"
ARMS = ("DSHF", "OMPF", "OMPS", "B")
DRAWS = ("1", "2")
READINGS = ("registered", "strict", "lone")


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def _pct(value: float) -> float:
    return round(100 * value, 2)


def reading(row: dict[str, Any], name: str) -> float:
    """1/0 of one attempt under a reading: the registered `correct`, strict (lone letter equal to gold), or lone
    (the answer is a lone letter at all)."""
    if name == "registered":
        return float(row.get("correct") or 0.0)
    letter = eop.lone_letter(str(row.get("raw_response") or ""))
    if name == "lone":
        return float(letter is not None)
    return float(letter is not None and letter == str(row.get("gold_answer") or ""))


def cells_by_model(root: Path = am.ROOT) -> tuple[dict[str, aam.Cells], list[str]]:
    """{"muse", "qwen", "mimo": cells} on Part M, and the Part M item keys, from the score files the registered
    analysis read (Muse's by the registered report's scores_sha256)."""
    if not REPORT.is_file() or v1.sha256_file(REPORT) != REPORT_SHA256:
        raise _fail("the registered legal report differs from 93302d20...")
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    protocol = am.load_protocol()
    manifest = am.load_frozen_manifest("legal")
    scores = rm.OUTPUT_ROOT / rm.PROFILE_IDS["legal"] / "scores.jsonl"
    if v1.sha256_file(scores) != report["scores_sha256"]:
        raise _fail("Muse's legal scores differ from the file the registered report read")
    rows = [json.loads(line) for line in scores.read_text(encoding="utf-8").splitlines() if line.strip()]
    out = {"muse": alv2.load_cells(rows, manifest), **aam.other_cells(protocol, "legal", root)}
    keys = list(manifest["parts"]["M"])
    for model, cells in out.items():
        aam.check_complete(cells, keys, ARMS, model)
    return out, keys


def item_mean(cells: aam.Cells, key: str, arm: str, name: str) -> float:
    return statistics.fmean(reading(cells[key][f"{arm}{draw}"], name) for draw in DRAWS)


def arm_cell(cells: aam.Cells, keys: list[str], arm: str) -> dict[str, Any]:
    rows = [cells[key][f"{arm}{draw}"] for key in keys for draw in DRAWS]
    lone = [row for row in rows if reading(row, "lone")]
    long = [row for row in rows if not reading(row, "lone")]
    return {"attempts": len(rows), "lone_letter_pct": _pct(len(lone) / len(rows)),
            "registered_pct": _pct(statistics.fmean(reading(r, "registered") for r in rows)),
            "strict_pct": _pct(statistics.fmean(reading(r, "strict") for r in rows)),
            "accuracy_when_lone_pct": _pct(statistics.fmean(reading(r, "registered") for r in lone)) if lone else None,
            "accuracy_when_long_pct": _pct(statistics.fmean(reading(r, "registered") for r in long)) if long else None,
            "empty_pct": _pct(sum(not str(r.get("raw_response") or "").strip() for r in rows) / len(rows))}


def contrast(values_left: list[float], values_right: list[float]) -> dict[str, Any]:
    return arl.difference_block(values_left, values_right)


def build() -> dict[str, Any]:
    models, keys = cells_by_model()
    out: dict[str, Any] = {"analysis": "agent-muse-strict-letter", "preregistered": False,
                           "after_registered_report": REPORT_SHA256, "part": "M", "n_items": len(keys),
                           "draws": list(DRAWS), "rule": "explore_legal_agent_omp_prompt.lone_letter (MC-117 follow-up)",
                           "cells": {}, "within_model": {}, "muse_minus_other": {}}
    for model, cells in models.items():
        out["cells"][model] = {arm: arm_cell(cells, keys, arm) for arm in ARMS}
        out["within_model"][model] = {
            f"{left}-{right}": {name: contrast([item_mean(cells, k, left, name) for k in keys],
                                               [item_mean(cells, k, right, name) for k in keys]) for name in READINGS}
            for left, right in (("OMPF", "DSHF"), ("OMPS", "OMPF"), ("DSHF", "B"))}
    muse = models["muse"]
    for other in ("qwen", "mimo"):
        cells = models[other]
        out["muse_minus_other"][other] = {}
        for left, right in (("OMPF", "DSHF"), ("OMPS", "OMPF")):
            out["muse_minus_other"][other][f"{left}-{right}"] = {
                name: contrast([item_mean(muse, k, left, name) - item_mean(muse, k, right, name) for k in keys],
                               [item_mean(cells, k, left, name) - item_mean(cells, k, right, name) for k in keys])
                for name in READINGS}
    return out


def main() -> int:
    report = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for model, arms in report["cells"].items():
        print(model, {arm: (c["lone_letter_pct"], c["registered_pct"], c["strict_pct"]) for arm, c in arms.items()})
    for model, blocks in report["within_model"].items():
        for name, block in blocks.items():
            print(f"{model} {name}: " + "  ".join(f"{r} {block[r]['mean_points']:+.2f} {block[r]['ci95_points']}"
                                                   for r in READINGS))
    for other, blocks in report["muse_minus_other"].items():
        for name, block in blocks.items():
            print(f"muse-{other} {name}: " + "  ".join(f"{r} {block[r]['mean_points']:+.2f} {block[r]['ci95_points']}"
                                                       for r in READINGS))
    print(f"report -> {OUT} sha256 {v1.sha256_file(OUT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
