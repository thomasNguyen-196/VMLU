"""Blind, AI-assisted review by meaning of ViBidLQA answers, with a second direct draw as the yardstick for CoT.

Plan (fixed before any label): docs/research/semantic-redraw-vibidlqa-2026-12-28/plan.md. Offline; sends no request.
B1 and S1 are the first draws of direct asking and CoT (MC-90), B2 the second direct draw (MC-91).

  .venv/bin/python -m code_benchmark.review_semantic_redraw build --run-dir <MC-90 run dir> --redraw <MC-91 scores.jsonl> --work-dir DIR
  .venv/bin/python -m code_benchmark.review_semantic_redraw aggregate --run-dir ... --redraw ... --work-dir DIR --out PATH
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

try:
    from code_benchmark import analyze_semantic_by_dataset as first_pass
    from code_benchmark import diagnostic_semantic_review as sr
    from code_benchmark import vi_multimodel as v1
except ImportError:  # run from code_benchmark/
    import analyze_semantic_by_dataset as first_pass  # type: ignore[no-redef]
    import diagnostic_semantic_review as sr  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

SEED = 20261228
BATCHES = 3
DRAWS = ("B1", "S1", "B2")
DATASET = "vi-multimodel-v1-bidlqa-test"
ASKS_NUMBER = re.compile(r"(điều|khoản|điểm|mục|chương)\s+(nào|mấy|bao nhiêu|số mấy)|số điều", re.IGNORECASE)


def read_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_items(run_dir: Path, redraw: Path) -> dict[str, dict]:
    """item_key -> stratum, passage and the three answers of every ViBidLQA item."""
    names = {("B", "r1"): "B1", ("S", "r1"): "S1", ("B", "r2"): "B2"}
    answers: dict[str, dict[str, dict]] = defaultdict(dict)
    for row in [*read_rows(run_dir / "scores.jsonl"), *read_rows(redraw)]:
        draw = names.get((row["arm"], str(row["replicate_id"]).rsplit("-", 1)[-1]))
        if row["dataset_id"] == DATASET and draw:
            answers[f"{DATASET}:{row['item_id']}"][draw] = row
    records = first_pass.records_of(run_dir / "scores.jsonl")
    out = {}
    for key, got in answers.items():
        if set(got) != set(DRAWS) or len({r["prompt_sha256"] for d, r in got.items() if d != "S1"}) != 1:
            raise SystemExit(f"Error: {key} lacks a draw, or its two direct prompts differ")
        out[key] = {"stratum": records[key]["stratum"], "passage": got["B1"]["passage_id"], "gold": got["B1"]["gold_answer"],
                    "em": {d: bool(r["em"]) for d, r in got.items()}, "text": {d: str(r["prediction"] or "") for d, r in got.items()}}
    return out


def in_review(items: dict[str, dict], first_key: list[dict]) -> dict[str, dict]:
    """The first review's ViBidLQA items plus every item of stratum C."""
    seen = {k["item_key"] for k in first_key}
    return {key: item for key, item in sorted(items.items()) if key in seen or item["stratum"] == "C"}


def units_of(chosen: dict[str, dict]) -> list[dict]:
    """One unit per distinct inexact answer of an item, with the draws that gave it."""
    units = []
    for key, item in chosen.items():
        groups: dict[str, list[str]] = {}
        for draw in DRAWS:
            if not item["em"][draw]:
                groups.setdefault(v1.normalize_em_answer(item["text"][draw]), []).append(draw)
        units += [{"item_key": key, "draws": draws} for draws in groups.values()]
    return units


def build(run_dir: Path, redraw: Path, work: Path) -> dict:
    items = load_items(run_dir, redraw)
    first_key = json.loads((run_dir / "semantic_review" / "key.json").read_text(encoding="utf-8"))
    chosen = in_review(items, first_key)
    questions = {f"{DATASET}:{i.item_id}": i.question for i in v1.rebuild_items("main").values() if i.dataset_id == DATASET}
    units = units_of(chosen)
    random.Random(SEED).shuffle(units)
    packet = []
    for number, unit in enumerate(units, 1):
        unit["unit_id"] = f"U{number:04d}"
        item = chosen[unit["item_key"]]
        packet.append({"unit_id": unit["unit_id"], "task_type": sr.TASK_TYPES["bidlqa"], "question": questions[unit["item_key"]],
                       "reference_answer": item["gold"], "candidate_answer": sr.candidate_text(item["text"][unit["draws"][0]])})
    (work / "packets").mkdir(parents=True, exist_ok=False)
    (work / "key").mkdir()
    size = math.ceil(len(packet) / BATCHES)
    for number in range(BATCHES):
        sr.write_jsonl(work / "packets" / f"batch_{number + 1}.jsonl", packet[number * size:(number + 1) * size])
    (work / "packets" / "instructions.md").write_text(sr.REVIEWER_INSTRUCTIONS, encoding="utf-8")
    sr.write_jsonl(work / "key" / "packet.jsonl", packet)
    meta = [{**u, "asks_number": bool(ASKS_NUMBER.search(unicodedata.normalize("NFC", questions[u["item_key"]])))} for u in units]
    (work / "key" / "key.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    numbers = sorted(k for k in chosen if ASKS_NUMBER.search(unicodedata.normalize("NFC", questions[k])))
    (work / "key" / "asks_number.json").write_text(json.dumps(numbers, indent=1) + "\n", encoding="utf-8")
    return {"items": len(chosen), "units": len(units), "batch_size": size}


def weighted_total(rows: list[dict], value, population: int) -> dict:
    """Weighted total scaled to `population` items, with the passage-clustered interval of the plan and the
    sampling-only (finite-population) interval of Hình 4.3 beside it."""
    weight = sum(r["w"] for r in rows)
    mean = sum(r["w"] * value(r) for r in rows) / weight
    clusters: dict[str, float] = defaultdict(float)
    cells: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        clusters[r["passage"]] += r["w"] * (value(r) - mean)
        cells[r["stratum"]].append(value(r))
    g = len(clusters)
    half = 1.96 * math.sqrt(g / (g - 1) * sum(t * t for t in clusters.values())) / weight * population
    sampling = 0.0
    for name, got in cells.items():
        n, w = len(got), next(r["w"] for r in rows if r["stratum"] == name)
        if w > 1 and n > 1:
            m = sum(got) / n
            sampling += (n * w) ** 2 * (1 - 1 / w) * sum((v - m) ** 2 for v in got) / (n - 1) / n
    half_sampling = 1.96 * math.sqrt(sampling) / weight * population
    total = mean * population
    return {"items": round(total, 2), "ci95": [round(total - half, 2), round(total + half, 2)],
            "ci95_sampling_only": [round(total - half_sampling, 2), round(total + half_sampling, 2)]}


VALUES = {
    "broken_cot": lambda r: r["B1"] * (1 - r["S1"]), "broken_reask": lambda r: r["B1"] * (1 - r["B2"]),
    "broken_cot_minus_reask": lambda r: r["B1"] * (r["B2"] - r["S1"]),
    "fixed_cot": lambda r: (1 - r["B1"]) * r["S1"], "fixed_reask": lambda r: (1 - r["B1"]) * r["B2"],
    "fixed_cot_minus_reask": lambda r: (1 - r["B1"]) * (r["S1"] - r["B2"]),
    "right_B1": lambda r: r["B1"], "right_S1": lambda r: r["S1"], "right_B2": lambda r: r["B2"],
}


def summarise(rows: list[dict]) -> dict:
    population = round(sum(r["w"] for r in rows))
    out = {name: weighted_total(rows, value, population) for name, value in VALUES.items()}
    return {"population": population, "reviewed_items": len(rows), "raw_broken_cot": sum(VALUES["broken_cot"](r) for r in rows),
            "raw_broken_reask": sum(VALUES["broken_reask"](r) for r in rows), **out}


def to_rows(items: dict[str, dict], chosen: dict[str, dict], label_of, right=("correct",)) -> list[dict]:
    size: dict[str, int] = defaultdict(int)
    got: dict[str, int] = defaultdict(int)
    for item in items.values():
        size[item["stratum"]] += 1
    for item in chosen.values():
        got[item["stratum"]] += 1
    return [{"item_key": key, "stratum": item["stratum"], "passage": item["passage"], "w": size[item["stratum"]] / got[item["stratum"]],
             **{d: int(item["em"][d] or label_of(key, d) in right) for d in DRAWS}} for key, item in chosen.items()]


def aggregate(run_dir: Path, redraw: Path, work: Path) -> dict:
    items = load_items(run_dir, redraw)
    old_dir = run_dir / "semantic_review"
    old_key = json.loads((old_dir / "key.json").read_text(encoding="utf-8"))
    old_units = {k["unit_id"] for k in old_key}
    old_final = sr.consensus(*(sr.read_labels(old_dir / f"{n}.jsonl", old_units) for n in ("labels_A", "labels_B", "adjudicated")), old_key)
    old = {(k["item_key"], f"{k['arm']}1"): old_final[k["unit_id"]] for k in old_key}
    chosen = in_review(items, old_key)
    key = json.loads((work / "key" / "key.json").read_text(encoding="utf-8"))
    if sorted((u["item_key"], u["draws"]) for u in key) != sorted((u["item_key"], u["draws"]) for u in units_of(chosen)):
        raise SystemExit("Error: the key does not match the answers")
    units = {k["unit_id"] for k in key}
    a, b, c = (sr.read_labels(work / "labels" / f"{n}.jsonl", units) for n in ("reviewer_a", "reviewer_b", "adjudicated"))
    final = sr.consensus(a, b, c, key)

    def lookup(labels: dict[str, str]) -> dict[tuple[str, str], str]:
        return {(u["item_key"], d): labels[u["unit_id"]] for u in key for d in u["draws"]}

    new, by_a, by_b = lookup(final), lookup(a), lookup(b)
    numbers = set(json.loads((work / "key" / "asks_number.json").read_text(encoding="utf-8")))
    rows = to_rows(items, chosen, lambda k, d: new[(k, d)])
    shared = [(old[x], new[x]) for x in old if x in new]
    return {
        "schema_version": 1, "plan": "docs/research/semantic-redraw-vibidlqa-2026-12-28/plan.md", "model": "Qwen3.5-9B",
        "ai_assisted_not_human": True, "units": len(units), "agreement": sr.agreement(a, b, key),
        "strict": summarise(rows),
        "partial_counted_right": summarise(to_rows(items, chosen, lambda k, d: new[(k, d)], ("correct", "partial"))),
        "first_review_labels_for_draw_1": summarise(to_rows(items, chosen, lambda k, d: new[(k, d)] if d == "B2" else old[(k, d)])),
        "reviewer_a_only": summarise(to_rows(items, chosen, lambda k, d: by_a[(k, d)])),
        "reviewer_b_only": summarise(to_rows(items, chosen, lambda k, d: by_b[(k, d)])),
        "asks_number": summarise([r for r in rows if r["item_key"] in numbers]),
        "other_questions": summarise([r for r in rows if r["item_key"] not in numbers]),
        "first_review_vs_this": {"answers": len(shared), "same_strict": sum((x == "correct") == (y == "correct") for x, y in shared),
                                 "only_first_correct": sum(x == "correct" != y for x, y in shared),
                                 "only_this_correct": sum(y == "correct" != x for x, y in shared)},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("command", choices=("build", "aggregate"))
    parser.add_argument("--run-dir", type=Path, default=sr.DEFAULT_RUN_DIR)
    parser.add_argument("--redraw", type=Path, required=True)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if args.command == "build":
        print(json.dumps(build(args.run_dir, args.redraw, args.work_dir)))
        return 0
    report = aggregate(args.run_dir, args.redraw, args.work_dir)
    if args.out:
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
