"""Legal agent, exploratory: a blind judge on the direct (C) ViBidLQA answers of MC-114, MC-116 and MC-119
(plan docs/research/legal-direct-judge-2026-12-28/). Not part of any card's registration.

The agent arms already have labels from the passes of 2026-11-28 and 2026-12-01. One unit per item holds the 6 direct
answers (3 models x draws 1-2); 6 anchor items per shard also hold the item's 18 agent answers, to measure whether this
judge grades like the earlier one. The join reports the by-meaning score of the 12 bars of thesis figure 5.1.

--source is a folder that holds the archived all_res/ trees named in jl.SOURCES and MUSE_RUN.

  python -m code_benchmark.judge_legal_direct build --source DIR
  python -m code_benchmark.judge_legal_direct join --source DIR
"""
from __future__ import annotations

import argparse
import glob
import json
import random
import statistics
import sys
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_diagnostic_prospective as adp
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import judge_agent_muse as jam
    from code_benchmark import judge_legal_vibidlqa as jl
    from code_benchmark import judge_reading400 as jr
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_diagnostic_prospective as adp  # type: ignore[no-redef]
    import analyze_router_labels as arl  # type: ignore[no-redef]
    import judge_agent_muse as jam  # type: ignore[no-redef]
    import judge_legal_vibidlqa as jl  # type: ignore[no-redef]
    import judge_reading400 as jr  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/research/legal-direct-judge-2026-12-28"
OUT = ROOT / "all_res/legal_direct_judge_20261228"
MUSE_RUN = "all_res/diagnostic_agent_muse/run/muse-spark-1-3-legal-agent/scores.jsonl"
SEED, SHARDS, ANCHORS_PER_SHARD = 20261228, 8, 6
MODELS, AGENT_ARMS, DRAWS = ("qwen", "mimo", "muse"), ("DSHF", "OMPF", "OMPS"), ("1", "2")
DIRECT = tuple((m, "C", d) for m in MODELS for d in DRAWS)
AGENT = tuple((m, a, d) for m in MODELS for a in AGENT_ARMS for d in DRAWS)
MIN_AGREEMENT, MAX_RATE_GAP = 0.95, 3.0  # the plan's rule for one chart from two judges
Slot = tuple[str, str, str]  # (model, arm, draw)
Cell = tuple[str, str, str, str]  # (model, arm, draw, item id)


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def _pct(value: float) -> float:
    return round(100 * value, 2)


def load_rows(source: Path) -> dict[Cell, dict[str, Any]]:
    """Every scored Part S row of the 24 cells: 400 items x (6 direct + 18 agent answers)."""
    patterns = {**jl.SOURCES, ("qwen", "C"): jl.SOURCES[("qwen", "DSHF")], ("mimo", "C"): jl.SOURCES[("mimo", "DSHF")],
                **{("muse", arm): MUSE_RUN for arm in ("C", *AGENT_ARMS)}}
    out: dict[Cell, dict[str, Any]] = {}
    for (model, arm), pattern in patterns.items():
        paths = glob.glob(str(source / pattern))
        if len(paths) != 1:
            raise _fail(f"{model} {arm}: expected one score file for {pattern}, found {len(paths)}")
        with open(paths[0], encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                row_arm, draw = str(row["replicate_id"]).split("-r")
                if row.get("part") != "S" or row_arm != arm or draw not in DRAWS:
                    continue
                cell = (model, arm, draw, str(row["item_id"]))
                if cell in out:
                    raise _fail(f"{cell} appears twice")
                out[cell] = row
    items = {cell[3] for cell in out}
    if len(items) != 400 or len(out) != 400 * len(DIRECT + AGENT):
        raise _fail(f"{len(items)} items and {len(out)} answers, expected 400 and {400 * len(DIRECT + AGENT)}")
    return out


def earlier_labels(source: Path) -> dict[Cell, bool]:
    """The Opus 5.5 label of every agent answer, from the two earlier passes."""
    first = jl.judged_labels(source / "all_res/diagnostic_legal_agent_omp_prompt/judge_vibidlqa")
    second, _ = jam.judged("legal", source / "all_res/diagnostic_agent_muse/judge")
    out = {cell: bool(row["label"]) for cell, row in first.items()}
    out.update({cell: bool(row["label"]) for cell, row in second.items() if cell[0] == "muse"})
    return out


def unit_text(jid: str, texts: tuple[str, str, str], answers: list[str]) -> str:
    """The block one judge reads for one item; nothing in it names a model, an arm, a draw or a score."""
    context, question, gold = (t.strip() for t in texts)
    lines = [f"=== ITEM {jid} ({len(answers)} answers) ===", "PASSAGE (the law text that holds the gold):", context, "",
             f"QUESTION: {question}", f"GOLD: {gold}"]
    for number, answer in enumerate(answers, 1):
        lines += [f"--- ANSWER {number} ---", answer.strip() or "(empty)"]
    return "\n".join(lines) + "\n"


def assign(items: list[str]) -> list[dict[str, Any]]:
    """Seeded shard, anchor choice and answer order per item."""
    keys = sorted(items)
    random.Random(f"{SEED}:order").shuffle(keys)
    units = []
    for k in range(SHARDS):
        shard = keys[k::SHARDS]
        anchors = set(random.Random(f"{SEED}:anchors:{k}").sample(shard, ANCHORS_PER_SHARD))
        for item in shard:
            slots = list(DIRECT + (AGENT if item in anchors else ()))
            random.Random(f"{SEED}:slots:{item}").shuffle(slots)
            units.append({"item_id": item, "jid": v1.sha256_bytes(item.encode())[:8], "shard": k,
                          "slots": [list(s) for s in slots]})
    return units


def build(source: Path, out: Path = OUT) -> dict[str, Any]:
    rows, contexts = load_rows(source), jl.contexts()
    golds: dict[str, str] = {}
    for (*_, item), row in rows.items():
        gold = " ".join(str(row["gold_answer"]).split())
        if golds.setdefault(item, gold) != gold:
            raise _fail(f"{item}: gold differs between runs")
    units = assign(list(golds))
    (out / "labels").mkdir(parents=True, exist_ok=True)
    (out / "shards").mkdir(parents=True, exist_ok=True)
    if any((out / "labels").iterdir()):
        raise _fail(f"{out / 'labels'} already holds labels")
    for k in range(SHARDS):
        blocks = [unit_text(u["jid"], (*contexts[u["item_id"]], golds[u["item_id"]]),
                            [str(rows[(m, a, d, u["item_id"])].get("raw_response") or "") for m, a, d in u["slots"]])
                  for u in units if u["shard"] == k]
        (out / "shards" / f"shard_{k:02d}.txt").write_text("\n".join(blocks), encoding="utf-8")
    key = {"plan_sha256": v1.sha256_file(DOCS / "plan.md"), "units": units}
    (out / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return key


def collect(units: list[dict[str, Any]], labels: dict[int, dict[tuple[str, int], dict[str, Any]]]
            ) -> dict[Cell, dict[str, Any]]:
    """The new label of every answer slot; a missing or a surplus label row is an error."""
    out: dict[Cell, dict[str, Any]] = {}
    for unit in units:
        for slot, (model, arm, draw) in enumerate(unit["slots"], 1):
            label = labels[unit["shard"]].get((unit["jid"], slot))
            if label is None:
                raise _fail(f"shard {unit['shard']} has no label for {unit['jid']} answer {slot}")
            out[(model, arm, draw, unit["item_id"])] = label
    surplus = sum(len(v) for v in labels.values()) - len(out)
    if surplus:
        raise _fail(f"{surplus} label rows match no answer slot")
    return out


def anchor_check(pairs: list[tuple[str, bool, bool]]) -> dict[str, Any]:
    """(model, earlier label, new label) per anchor answer -> agreement and the plan's one-chart rule."""
    table = jr.confusion([(new, old) for _, old, new in pairs])
    by_model = {}
    for model in MODELS:
        part = [(old, new) for m, old, new in pairs if m == model]
        by_model[model] = {"answers": len(part), "agreement": round(statistics.fmean(o == n for o, n in part), 4),
                           "earlier_correct_points": _pct(statistics.fmean(o for o, _ in part)),
                           "now_correct_points": _pct(statistics.fmean(n for _, n in part))}
    gaps = [abs(b["now_correct_points"] - b["earlier_correct_points"]) for b in by_model.values()]
    return {"answers": len(pairs), "agreement": table["agreement"], "kappa": table["kappa"],
            "earlier_only_correct": table["FN"], "now_only_correct": table["FP"], "by_model": by_model,
            "one_chart_allowed": table["agreement"] >= MIN_AGREEMENT and max(gaps) <= MAX_RATE_GAP}


def join(source: Path, out: Path = OUT) -> dict[str, Any]:
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    if key["plan_sha256"] != v1.sha256_file(DOCS / "plan.md"):
        raise _fail("the plan changed after the shards were built")
    rows, old = load_rows(source), earlier_labels(source)
    new = collect(key["units"], {k: jr.read_labels(out / "labels" / f"shard_{k:02d}.csv", len(DIRECT + AGENT))
                                 for k in range(SHARDS)})
    direct = {cell: row for cell, row in new.items() if cell[1] == "C"}
    label = {**old, **{cell: bool(row["label"]) for cell, row in direct.items()}}
    items = sorted({cell[3] for cell in rows})

    def scores(model: str, arm: str, metric: str) -> list[float]:
        def one(draw: str, item: str) -> float:
            cell = (model, arm, draw, item)
            return float(label[cell]) if metric == "meaning" else float(rows[cell].get("token_f1") or 0.0)
        return [statistics.fmean(one(d, i) for d in DRAWS) for i in items]

    report: dict[str, Any] = {
        "status": "exploratory, not registered", "plan_sha256": key["plan_sha256"], "items": len(items),
        "judges": {"C": "Claude Opus 5.6, 2026-12-28", "DSHF, OMPF, OMPS": "Claude Opus 5.5, 2026-11-28 and 2026-12-01"},
        "anchors": anchor_check([(c[0], old[c], bool(row["label"])) for c, row in new.items() if c[1] != "C"]),
        "arm_means_points": {metric: {m: {a: _pct(statistics.fmean(scores(m, a, metric))) for a in ("C", *AGENT_ARMS)}
                                      for m in MODELS} for metric in ("meaning", "token_f1")},
        "DSHF_minus_C": {}}
    for metric in ("meaning", "token_f1"):
        blocks = {m: arl.difference_block(scores(m, "DSHF", metric), scores(m, "C", metric)) for m in MODELS}
        holm = adp.holm_adjust({m: b["sign_flip_p"] for m, b in blocks.items()})
        report["DSHF_minus_C"][metric] = {m: {"mean_points": b["mean_points"], "ci95_points": b["ci95_points"],
                                              "p": b["sign_flip_p"], "p_holm": round(holm[m], 6)}
                                          for m, b in blocks.items()}
    report["flags_direct"] = {f: sum(row[f] for row in direct.values()) for f in ("gold_suspect", "hedge")}
    report["draws_direct_points"] = {m: {d: _pct(statistics.fmean(label[(m, "C", d, i)] for i in items)) for d in DRAWS}
                                     for m in MODELS}
    (DOCS / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("build", "join"))
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.action == "build":
        key = build(args.source)
        print(f"plan {key['plan_sha256'][:8]}, {len(key['units'])} items, {sum(len(u['slots']) for u in key['units'])} answers")
    else:
        print(json.dumps(join(args.source), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
