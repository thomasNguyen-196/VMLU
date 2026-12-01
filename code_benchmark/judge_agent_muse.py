"""MC-119, exploratory: a blind judge on Muse's agent answers (plan docs/research/muse-agent-judge-2026-12-01/).
Not part of MC-119's registration.

Per part (legal = ViBidLQA Part S, reading = Reading-400): one unit per item holds Muse's 6 answers (DSHF/OMPF/OMPS
× draws 1-2); 50 anchor items (seed 7) also hold the item's 12 Qwen and MiMo answers that the earlier pass judged,
for a reliability figure. Answers appear in a seeded order with no model, arm, draw or score. 8 shards per part, one
Opus 5.5 instance each, under the earlier pass's rubric. The join computes Muse's arm means and harness gaps on judge
labels, the same for Qwen and MiMo from the earlier labels, Muse's gaps minus theirs, each metric's bias against the
judge per model and arm, and the agreement on the anchors.

  python -m code_benchmark.judge_agent_muse build --part legal|reading
  python -m code_benchmark.judge_agent_muse join --part legal|reading
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_diagnostic_prospective as adp
    from code_benchmark import analyze_reading_agent as an
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import diagnostic_reading_agent as ra
    from code_benchmark import judge_legal_vibidlqa as jl
    from code_benchmark import judge_reading400 as jr
    from code_benchmark import judge_reading_agent_full as jf
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_diagnostic_prospective as adp  # type: ignore[no-redef]
    import analyze_reading_agent as an  # type: ignore[no-redef]
    import analyze_router_labels as arl  # type: ignore[no-redef]
    import diagnostic_reading_agent as ra  # type: ignore[no-redef]
    import judge_legal_vibidlqa as jl  # type: ignore[no-redef]
    import judge_reading400 as jr  # type: ignore[no-redef]
    import judge_reading_agent_full as jf  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/research/muse-agent-judge-2026-12-01/plan.md"
OUT = ROOT / "all_res/diagnostic_agent_muse/judge"
RUNS = {"legal": ROOT / "all_res/diagnostic_agent_muse/run/muse-spark-1-3-legal-agent/scores.jsonl",
        "reading": ROOT / "all_res/diagnostic_agent_muse/run/muse-spark-1-3-reading-agent/scores.jsonl"}
SEED, SHARDS, ANCHORS = 7, 8, 50
ARMS, DRAWS, MODELS = ("DSHF", "OMPF", "OMPS"), ("1", "2"), ("qwen", "mimo", "muse")
MUSE = tuple(("muse", a, d) for a in ARMS for d in DRAWS)
OTHERS = tuple((m, a, d) for m in ("qwen", "mimo") for a in ARMS for d in DRAWS)
Cell = tuple[str, str, str, str]  # (model, arm, draw, item key)


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def _pct(value: float) -> float:
    return round(100 * value, 2)


def muse_cells(part: str) -> dict[Cell, dict[str, Any]]:
    """Muse's DSHF/OMPF/OMPS rows, draws 1-2, keyed like the earlier pass of the part."""
    out: dict[Cell, dict[str, Any]] = {}
    for line in open(RUNS[part], encoding="utf-8"):
        row = json.loads(line)
        if part == "legal" and row.get("part") != "S":
            continue
        arm, draw = str(row["replicate_id"]).split("-r")
        if arm in ARMS and draw in DRAWS:
            key = str(row["item_id"]) if part == "legal" else f"{row['dataset_id']}:{row['item_id']}"
            if ("muse", arm, draw, key) in out:
                raise _fail(f"{part}: {arm}-r{draw} {key} appears twice")
            out[("muse", arm, draw, key)] = row
    keys = {c[3] for c in out}
    if len(keys) != 400 or len(out) != 400 * len(MUSE):
        raise _fail(f"{part}: {len(keys)} items and {len(out)} Muse answers, expected 400 and {400 * len(MUSE)}")
    return out


def other_cells(part: str) -> dict[Cell, dict[str, Any]]:
    """Qwen's and MiMo's rows that the earlier pass judged."""
    if part == "legal":
        return jl.load_cells()
    rows, _ = an.load_rows(ra.load_protocol())
    return jf.by_cell(rows)


def earlier_labels(part: str) -> dict[Cell, dict[str, Any]]:
    """The earlier pass's label per (model, arm, draw, item key)."""
    if part == "legal":
        return jl.judged_labels()
    key_file = json.loads((jf.OUT / "key.json").read_text(encoding="utf-8"))
    labels = {k: jr.read_labels(jf.OUT / "labels" / f"shard_{k:02d}.csv", len(jf.CELLS)) for k in range(jf.SHARDS)}
    return {(m, a, d, unit["key"]): labels[unit["shard"]][(unit["jid"], slot)]
            for unit in key_file["units"] for slot, (m, a, d) in enumerate(unit["slots"], 1)}


def item_texts(part: str, keys: list[str], muse: dict[Cell, dict[str, Any]],
               others: dict[Cell, dict[str, Any]]) -> dict[str, tuple[str, str, str, str]]:
    """{key: (passage heading, passage, question, gold)}, the gold checked against every row of the item."""
    out = {}
    if part == "legal":
        ctx = jl.contexts()
        for key in keys:
            context, question = ctx[key]
            out[key] = ("PASSAGE (the law text that holds the gold):", context, question,
                        str(muse[("muse", "DSHF", "1", key)]["gold_answer"]))
    else:
        items = {f"{i.dataset_id}:{i.item_id}": i for i in ra.base_items()}
        passages = {v1.sha256_bytes(k.encode("utf-8")): e["text"] for k, e in ra.load_passages().items()}
        for key in keys:
            item = items[key]
            out[key] = ("PASSAGE:", passages[item.passage_id], item.question, item.gold_answer)
    for cells in (muse, others):
        for (*_, key), row in cells.items():
            if key in out and " ".join(str(row["gold_answer"]).split()) != " ".join(out[key][3].split()):
                raise _fail(f"{part} {key}: gold differs between rows")
    return out


def build(part: str, out: Path = OUT) -> dict[str, Any]:
    muse, others = muse_cells(part), other_cells(part)
    keys = sorted({c[3] for c in muse})
    anchors = set(random.Random(f"{SEED}:muse-judge-anchor:{part}").sample(keys, ANCHORS))
    missing = [(m, a, d, k) for k in anchors for (m, a, d) in OTHERS if (m, a, d, k) not in others]
    if missing:
        raise _fail(f"{part}: anchor answers missing {missing[:4]}")
    texts = item_texts(part, keys, muse, others)
    random.Random(f"{SEED}:muse-judge-order:{part}").shuffle(keys)
    folder = out / part
    (folder / "shards").mkdir(parents=True, exist_ok=True)
    (folder / "labels").mkdir(parents=True, exist_ok=True)
    key_file: dict[str, Any] = {"plan_sha256": v1.sha256_file(PLAN), "part": part, "shards": SHARDS,
                                "anchors": sorted(anchors), "units": []}
    for k in range(SHARDS):
        blocks = []
        for key in keys[k::SHARDS]:
            order = list(MUSE + (OTHERS if key in anchors else ()))
            random.Random(f"{SEED}:muse-judge:{part}:{key}").shuffle(order)
            heading, passage, question, gold = texts[key]
            jid = v1.sha256_bytes(key.encode())[:8]
            lines = [f"=== ITEM {jid} ({len(order)} answers) ===", heading, passage.strip(), "",
                     f"QUESTION: {question.strip()}", f"GOLD: {gold.strip()}"]
            for number, (m, a, d) in enumerate(order, 1):
                row = (muse if m == "muse" else others)[(m, a, d, key)]
                lines += [f"--- ANSWER {number} ---", str(row.get("raw_response") or "").strip() or "(empty)"]
            blocks.append("\n".join(lines) + "\n")
            key_file["units"].append({"key": key, "jid": jid, "shard": k, "slots": [list(c) for c in order]})
        (folder / "shards" / f"shard_{k:02d}.txt").write_text("\n".join(blocks), encoding="utf-8")
    (folder / "key.json").write_text(json.dumps(key_file, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return key_file


def judged(part: str, out: Path = OUT) -> tuple[dict[Cell, dict[str, Any]], dict[str, Any]]:
    key_file = json.loads((out / part / "key.json").read_text(encoding="utf-8"))
    if key_file["plan_sha256"] != v1.sha256_file(PLAN):
        raise _fail("the plan changed after the shards were built")
    labels = {k: jr.read_labels(out / part / "labels" / f"shard_{k:02d}.csv", len(MUSE) + len(OTHERS))
              for k in range(key_file["shards"])}
    result: dict[Cell, dict[str, Any]] = {}
    for unit in key_file["units"]:
        for slot, (m, a, d) in enumerate(unit["slots"], 1):
            label = labels[unit["shard"]].get((unit["jid"], slot))
            if label is None:
                raise _fail(f"{part} shard {unit['shard']} has no label for {unit['jid']} answer {slot}")
            result[(m, a, d, unit["key"])] = label
    extra = sum(len(v) for v in labels.values()) - len(result)
    if extra:
        raise _fail(f"{part}: {extra} label rows match no answer slot")
    return result, key_file


def join(part: str, out: Path = OUT) -> dict[str, Any]:
    new, key_file = judged(part, out)
    muse, others = muse_cells(part), other_cells(part)
    rows = {**muse, **others}
    old = earlier_labels(part)
    # the judge label per answer: Muse's from this pass, Qwen's and MiMo's from the earlier pass
    label = {**{c: v for c, v in old.items() if c[0] != "muse"}, **{c: v for c, v in new.items() if c[0] == "muse"}}
    keys = sorted({c[3] for c in muse})

    def value(model: str, arm: str, draw: str, key: str, metric: str) -> float:
        if metric == "judge":
            return float(label[(model, arm, draw, key)]["label"])
        return float(rows[(model, arm, draw, key)].get(metric) or 0.0)

    def item_scores(model: str, arm: str, metric: str) -> list[float]:
        return [statistics.fmean(value(model, arm, d, k, metric) for d in DRAWS) for k in keys]

    def gap(model: str, left: str, right: str, metric: str) -> list[float]:
        return [a - b for a, b in zip(item_scores(model, left, metric), item_scores(model, right, metric), strict=True)]

    def block(diffs: list[float]) -> dict[str, Any]:
        b = arl.difference_block(diffs, [0.0] * len(diffs))
        return {"mean_points": b["mean_points"], "ci95_points": b["ci95_points"], "p": b["sign_flip_p"]}

    gaps = {"OMPF_minus_DSHF": ("OMPF", "DSHF"), "OMPS_minus_OMPF": ("OMPS", "OMPF")}
    report: dict[str, Any] = {"plan_sha256": key_file["plan_sha256"], "part": part,
                              "status": "exploratory, not registered", "items": len(keys),
                              "muse_answers_judged": sum(c[0] == "muse" for c in new), "metrics": {}}
    for metric in ("judge", "token_recall", "token_f1"):
        tests = {name: block(gap("muse", left, right, metric)) for name, (left, right) in gaps.items()}
        holm = adp.holm_adjust({name: t["p"] for name, t in tests.items()})
        for name in tests:
            tests[name]["p_holm"] = round(holm[name], 6)
        report["metrics"][metric] = {
            "arm_means_points": {m: {a: _pct(statistics.fmean(item_scores(m, a, metric))) for a in ARMS} for m in MODELS},
            "muse_tests": tests,
            "gaps_by_model": {m: {name: block(gap(m, left, right, metric)) for name, (left, right) in gaps.items()}
                              for m in ("qwen", "mimo")},
            "muse_gap_minus_other": {m: {name: block([a - b for a, b in zip(gap("muse", left, right, metric),
                                                                              gap(m, left, right, metric), strict=True)])
                                         for name, (left, right) in gaps.items()} for m in ("qwen", "mimo")}}
    per_cell = {}
    for m in MODELS:
        for a in ARMS:
            triples = [(value(m, a, d, k, "token_recall"), value(m, a, d, k, "token_f1"), value(m, a, d, k, "judge"))
                       for d in DRAWS for k in keys]
            per_cell[f"{m}:{a}"] = {"judge_points": _pct(statistics.fmean(j for *_, j in triples)),
                                    "recall_bias_points": _pct(statistics.fmean(r - j for r, _, j in triples)),
                                    "f1_bias_points": _pct(statistics.fmean(f - j for _, f, j in triples)),
                                    "r_ge_05": jr.confusion([(r >= 0.5, j == 1.0) for r, _, j in triples])}
    report["per_cell"] = per_cell
    pairs = [(old[c]["label"], v["label"]) for c, v in new.items() if c[0] != "muse"]
    report["anchor_agreement"] = {"answers": len(pairs), "items": len(key_file["anchors"]),
                                  "agreement": round(sum(a == b for a, b in pairs) / len(pairs), 4) if pairs else None,
                                  "kappa": jr.confusion(pairs)["kappa"] if pairs else None,
                                  "earlier_correct_points": _pct(statistics.fmean(a for a, _ in pairs)) if pairs else None,
                                  "now_correct_points": _pct(statistics.fmean(b for _, b in pairs)) if pairs else None}
    muse_labels = [v for c, v in new.items() if c[0] == "muse"]
    report["flags_muse"] = {"gold_suspect": sum(v["gold_suspect"] for v in muse_labels),
                            "hedge": sum(v["hedge"] for v in muse_labels)}
    path = out / part / "report.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"report sha256 {v1.sha256_file(path)}")
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="MC-119 exploratory judge of Muse's agent answers")
    ap.add_argument("command", choices=("build", "join"))
    ap.add_argument("--part", required=True, choices=tuple(RUNS))
    args = ap.parse_args(argv)
    if args.command == "build":
        key_file = build(args.part)
        sizes = [sum(len(u["slots"]) for u in key_file["units"] if u["shard"] == k) for k in range(SHARDS)]
        print(f"{args.part}: {len(key_file['units'])} items, {sum(sizes)} answers in {SHARDS} shards {sizes}")
        return 0
    report = join(args.part)
    print(json.dumps({k: report[k] for k in ("muse_answers_judged", "anchor_agreement", "flags_muse")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
