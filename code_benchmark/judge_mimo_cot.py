"""MiMo on the design set, exploratory: direct asking (B) against chain-of-thought (S) by meaning, for thesis Hình 4.3
(plan docs/research/mimo-cot-judge-2026-12-29/plan.md, fixed before any label). Offline; sends no request.

The units are MiMo's 1,934 draw-1 reading answers (MC-105) and, as anchors, the 502 Qwen answers the first review
labelled (MC-90). Equal answers to one item share a unit. The judge uses that review's guide unchanged.

  python -m code_benchmark.judge_mimo_cot build --mimo SCORES --run-dir MC90_RUN
  python -m code_benchmark.judge_mimo_cot join --mimo SCORES --run-dir MC90_RUN
  python -m code_benchmark.judge_mimo_cot build-redraw --mimo SCORES --run-dir MC90_RUN --redraw MC91_SCORES
  python -m code_benchmark.judge_mimo_cot join-redraw --mimo SCORES --run-dir MC90_RUN --redraw MC91_SCORES
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import textwrap
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_diagnostic_prospective as adp
    from code_benchmark import analyze_semantic_by_dataset as first_pass
    from code_benchmark import diagnostic_semantic_review as sr
    from code_benchmark import review_semantic_redraw as rr
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_diagnostic_prospective as adp  # type: ignore[no-redef]
    import analyze_semantic_by_dataset as first_pass  # type: ignore[no-redef]
    import diagnostic_semantic_review as sr  # type: ignore[no-redef]
    import review_semantic_redraw as rr  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/research/mimo-cot-judge-2026-12-29"
OUT = ROOT / "all_res/mimo_cot_judge_20261229"
REDRAW = ROOT / "all_res/semantic_review_20261228"
SEED, SHARDS, ARMS = 20261229, 10, ("B", "S")
REPEATS, MIN_REPEAT = 62, 0.95  # plan_redraw.md
READING, LEGAL = ("squad", "drop", "bidlqa"), ("legal-mc", "legal-nli")
MIN_AGREEMENT, MAX_GAP = 0.95, 3.0  # the plan's rule for leaving Qwen's bars as they are
Slot = tuple[str, str, str]  # (model, arm, item key)


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def _pct(value: float) -> float:
    return round(100 * value, 3)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def design_rows(mimo: Path, run_dir: Path) -> tuple[dict[Slot, dict[str, Any]], dict[tuple[str, str, str], dict[str, Any]]]:
    """Draw 1 of the reading items for both models, and every MiMo row of the design set by (key, arm, draw)."""
    qwen = [r for r in read_jsonl(run_dir / "scores.jsonl") if str(r["replicate_id"]).endswith("-r1")]
    design = {f"{r['dataset_id']}:{r['item_id']}" for r in qwen}
    every: dict[tuple[str, str, str], dict[str, Any]] = {}
    for row in read_jsonl(mimo):
        arm, draw = str(row["replicate_id"]).split("-r")
        key = f"{row['dataset_id']}:{row['item_id']}"
        if key in design:
            every[(key, arm, draw)] = row
    reading = {("qwen", r["arm"], f"{r['dataset_id']}:{r['item_id']}"): r for r in qwen if "em" in r and r["arm"] in ARMS}
    reading.update({("mimo", arm, key): row for (key, arm, draw), row in every.items()
                    if draw == "1" and arm in ARMS and "em" in row})
    count = Counter(slot[0] for slot in reading)
    if len(design) != 1239 or count != {"qwen": 1934, "mimo": 1934}:
        raise _fail(f"{len(design)} design items and {dict(count)} reading answers, expected 1239 and 1934 each")
    for (model, arm, key), row in reading.items():
        if " ".join(str(row["gold_answer"]).split()) != " ".join(str(reading[("qwen", "B", key)]["gold_answer"]).split()):
            raise _fail(f"{key}: the gold of {model} {arm} differs")
    return reading, every


def plain(text: Any) -> str:
    """A scored prediction on one line, without markdown marks and never cut."""
    return " ".join(str(text or "").replace("*", "").replace("`", "").split())


def units_of(rows: dict[Slot, dict[str, Any]], anchors: set[Slot]) -> list[dict[str, Any]]:
    """One unit per distinct answer of an item, with every slot (model, arm) that gave it, shuffled and sharded."""
    groups: dict[tuple[str, str], list[Slot]] = defaultdict(list)
    for slot in sorted(s for s in rows if s[0] == "mimo" or s in anchors):
        groups[(slot[2], v1.normalize_em_answer(plain(rows[slot]["prediction"])))].append(slot)
    units = [{"item_key": key, "slots": [list(s[:2]) for s in slots]} for (key, _), slots in sorted(groups.items())]
    random.Random(SEED).shuffle(units)
    for number, unit in enumerate(units):
        unit.update(unit_id=f"U{number + 1:04d}", shard=number % SHARDS)
    return units


def block(unit_id: str, task: str, question: str, gold: str, answer: str) -> str:
    lines = "\n  ".join(textwrap.wrap(answer, 1000, break_on_hyphens=False)) or "(empty)"  # the reading tool cuts long lines
    return (f"=== {unit_id} ===\ntask_type: {task}\nquestion: {plain(question)}\nreference_answer: {plain(gold)}\n"
            f"candidate_answer: {lines}\n")


def first_key(run_dir: Path) -> list[dict[str, Any]]:
    return json.loads((run_dir / "semantic_review/key.json").read_text(encoding="utf-8"))


def build(mimo: Path, run_dir: Path, out: Path = OUT) -> dict[str, Any]:
    rows, _ = design_rows(mimo, run_dir)
    anchors = {("qwen", k["arm"], k["item_key"]) for k in first_key(run_dir)}
    questions = {f"{i.dataset_id}:{i.item_id}": i.question for i in v1.rebuild_items("main").values()}
    units = units_of(rows, anchors)
    (out / "shards").mkdir(parents=True, exist_ok=True)
    (out / "labels").mkdir(parents=True, exist_ok=True)
    if any((out / "labels").iterdir()):
        raise _fail(f"{out / 'labels'} already holds labels")
    for k in range(SHARDS):
        text = "\n".join(block(u["unit_id"], sr.TASK_TYPES[sr.short_dataset(u["item_key"])], questions[u["item_key"]],
                               rows[(*u["slots"][0], u["item_key"])]["gold_answer"],
                               plain(rows[(*u["slots"][0], u["item_key"])]["prediction"]))
                         for u in units if u["shard"] == k)
        (out / "shards" / f"shard_{k:02d}.txt").write_text(text, encoding="utf-8")
    (out / "guide.md").write_text(sr.REVIEWER_INSTRUCTIONS, encoding="utf-8")
    key = {"plan_sha256": v1.sha256_file(DOCS / "plan.md"), "units": units}
    (out / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return key


def label_slots(units: list[dict[str, Any]], out: Path) -> dict[Slot, str]:
    """The label of every slot; a missing, surplus or misplaced unit is an error."""
    found: dict[Slot, str] = {}
    for k in range(SHARDS):
        mine = {u["unit_id"]: u for u in units if u["shard"] == k}
        labels = sr.read_labels(out / "labels" / f"shard_{k:02d}.jsonl", set(mine))
        if set(labels) != set(mine):
            raise _fail(f"shard {k} lacks {len(set(mine) - set(labels))} units")
        for unit_id, unit in mine.items():
            found.update({(model, arm, unit["item_key"]): labels[unit_id] for model, arm in unit["slots"]})
    return found


def figure_labels(run_dir: Path) -> dict[Slot, str]:
    """The labels behind Qwen's bars today: first review, and the review of 2026-12-28 for ViBidLQA."""
    review, key = run_dir / "semantic_review", first_key(run_dir)
    ids = {k["unit_id"] for k in key}
    final = sr.consensus(*(sr.read_labels(review / f"{n}.jsonl", ids) for n in ("labels_A", "labels_B", "adjudicated")), key)
    out = {("qwen", k["arm"], k["item_key"]): final[k["unit_id"]] for k in key}
    key2 = json.loads((REDRAW / "key/key.json").read_text(encoding="utf-8"))
    ids2 = {k["unit_id"] for k in key2}
    final2 = sr.consensus(*(sr.read_labels(REDRAW / f"labels/{n}.jsonl", ids2)
                            for n in ("reviewer_a", "reviewer_b", "adjudicated")), key2)
    for unit in key2:
        for draw in unit["draws"]:
            slot = ("qwen", draw[0], unit["item_key"])
            if draw.endswith("1") and slot in out:
                out[slot] = final2[unit["unit_id"]]
    return out


def anchor_check(old: dict[Slot, str], new: dict[Slot, str]) -> dict[str, Any]:
    """Strict agreement with the labels behind Qwen's bars, and the plan's rule."""
    def side(slots: list[Slot]) -> dict[str, Any]:
        a, b = [old[s] == "correct" for s in slots], [new[s] == "correct" for s in slots]
        return {"answers": len(slots), "agreement": round(statistics.fmean(x == y for x, y in zip(a, b, strict=True)), 4),
                "earlier_correct_points": _pct(statistics.fmean(a)), "now_correct_points": _pct(statistics.fmean(b)),
                "earlier_only_correct": sum(x and not y for x, y in zip(a, b, strict=True)),
                "now_only_correct": sum(y and not x for x, y in zip(a, b, strict=True))}
    slots = sorted(old)
    arms = {arm: side([s for s in slots if s[1] == arm]) for arm in ARMS}
    every = side(slots)
    gap = max(abs(a["now_correct_points"] - a["earlier_correct_points"]) for a in arms.values())
    return {"all": every, "by_arm": arms, "by_dataset": {d: side([s for s in slots if d in s[2]]) for d in READING},
            "kappa": round(sr.cohen_kappa([str(old[s] == "correct") for s in slots],
                                          [str(new[s] == "correct") for s in slots]) or 0.0, 4),
            "largest_arm_gap_points": round(gap, 2),
            "qwen_bars_stay": every["agreement"] >= MIN_AGREEMENT and gap <= MAX_GAP}


def clustered(differences: dict[str, list[float]], seed: int = 7) -> dict[str, Any]:
    """Mean per-item difference with a passage bootstrap (2,000) and a passage sign-flip p (20,000)."""
    groups = [(sum(v), len(v)) for _, v in sorted(differences.items())]
    total, n = sum(g[0] for g in groups), sum(g[1] for g in groups)
    rng, means = random.Random(seed), []
    for _ in range(2000):
        draw = rng.choices(groups, k=len(groups))
        means.append(sum(g[0] for g in draw) / sum(g[1] for g in draw))
    means.sort()
    rng, moving, extreme = random.Random(seed), [g[0] for g in groups if g[0]], 0
    for _ in range(20000):
        extreme += abs(sum(g if rng.random() < 0.5 else -g for g in moving)) >= abs(total) - 1e-9
    return {"mean_points": _pct(total / n), "ci95_points": [_pct(means[49]), _pct(means[1949])], "p": (extreme + 1) / 20001,
            "passages": len(groups)}


def compare(keys: list[str], passage: dict[str, str], score: dict[tuple[str, str], float]) -> dict[str, Any]:
    """B, S and S − B on `keys`, with the items S fixes and breaks."""
    by_passage: dict[str, list[float]] = defaultdict(list)
    for key in keys:
        by_passage[passage[key]].append(score[(key, "S")] - score[(key, "B")])
    return {"n": len(keys), **{arm: _pct(statistics.fmean(score[(k, arm)] for k in keys)) for arm in ARMS},
            "fixed": sum(score[(k, "S")] > score[(k, "B")] for k in keys),
            "broken": sum(score[(k, "S")] < score[(k, "B")] for k in keys), "S_minus_B": clustered(by_passage)}


def per_dataset(keys: list[str], passage: dict[str, str], score: dict[tuple[str, str], float]) -> dict[str, Any]:
    out = {d: compare([k for k in keys if d in k], passage, score) for d in READING}
    holm = adp.holm_adjust({d: b["S_minus_B"]["p"] for d, b in out.items()})
    for d, value in holm.items():
        out[d]["S_minus_B"]["p_holm"] = round(value, 6)
    return {**out, "all": compare(keys, passage, score)}


def qwen_estimates(run_dir: Path, labels: dict[Slot, str]) -> dict[str, Any]:
    """Qwen by meaning re-estimated from this judge's labels, by the method behind the figure's first version; the
    intervals cover the sampling of the reviewed answers only."""
    records = first_pass.records_of(run_dir / "scores.jsonl")
    mine = {(key, arm): label for (model, arm, key), label in labels.items() if model == "qwen"}
    pooled = [first_pass.right_pair(k, r, mine) for k, r in records.items() if r["stratum"] == "W_lo" and (k, "B") in mine]
    values = {"B": lambda b, s: b, "S": lambda b, s: s, "S_minus_B": lambda b, s: s - b,
              "fixed": lambda b, s: int(s > b), "broken": lambda b, s: int(b > s)}
    out = {}
    for d in (*READING, "all"):
        part = {k: r for k, r in records.items() if d in ("all", r["dataset"])}
        out[d] = {"n": len(part)}
        for name, value in values.items():
            total, variance = first_pass.estimate(part, mine, value, pooled)
            half, scale = 1.96 * math.sqrt(variance), 1 if name in ("fixed", "broken") else 100 / len(part)
            out[d][name] = round(total * scale, 3)
            out[d][f"{name}_ci95"] = [round((total - half) * scale, 2), round((total + half) * scale, 2)]
    broken = [k for k, r in records.items() if r["stratum"] == "G"]  # exact only for B
    out["em_broken"] = {"items": len(broken), "still_correct_by_meaning": sum(mine[(k, "S")] == "correct" for k in broken)}
    return out


def qwen_clustered(run_dir: Path, labels: dict[Slot, str], rows: dict[Slot, dict[str, Any]]) -> dict[str, Any]:
    """S − B of Qwen by meaning with the passage-clustered interval of the ViBidLQA review, which also covers the chance
    in items. A (dataset, stratum) cell without a reviewed item is left out: 6 low-F1 Vi-SQuAD items."""
    records = first_pass.records_of(run_dir / "scores.jsonl")
    mine = {(key, arm): label for (model, arm, key), label in labels.items() if model == "qwen"}
    pairs = {k: (1, 1) if r["stratum"] == "C" else first_pass.right_pair(k, r, mine) for k, r in records.items()
             if r["stratum"] == "C" or any((k, arm) in mine for arm in ARMS)}
    size = Counter((r["dataset"], r["stratum"]) for r in records.values())
    got = Counter((records[k]["dataset"], records[k]["stratum"]) for k in pairs)
    table = [{"dataset": d, "stratum": f"{d}|{stratum}", "w": size[(d, stratum)] / got[(d, stratum)], "change": s - b,
              "passage": f"{d}:{rows[('qwen', 'B', k)]['passage_id']}"}
             for k, (b, s) in pairs.items() for d, stratum in [(records[k]["dataset"], records[k]["stratum"])]]
    out = {}
    for d in (*READING, "all"):
        part = [r for r in table if d in ("all", r["dataset"])]
        n = round(sum(r["w"] for r in part))
        total = rr.weighted_total(part, lambda r: r["change"], n)
        out[d] = {"n": n, "mean_points": round(100 * total["items"] / n, 2), "ci95_points": [round(100 * v / n, 2) for v in total["ci95"]]}
    return out


def join(mimo: Path, run_dir: Path, out: Path = OUT) -> dict[str, Any]:
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    if key["plan_sha256"] != v1.sha256_file(DOCS / "plan.md"):
        raise _fail("the plan changed after the shards were built")
    rows, every = design_rows(mimo, run_dir)
    old = figure_labels(run_dir)
    if key["units"] != units_of(rows, set(old)):
        raise _fail("the key does not match the answers")
    labels = label_slots(key["units"], out)
    keys = sorted(k for model, arm, k in rows if (model, arm) == ("mimo", "B"))
    passage = {k: f"{sr.short_dataset(k)}:{rows[('mimo', 'B', k)]['passage_id']}" for k in keys}
    exact = {(k, a): bool(rows[("mimo", a, k)]["em"]) for k in keys for a in ARMS}
    said = {(k, a): labels[("mimo", a, k)] for k in keys for a in ARMS}

    def table(value: Any) -> dict[str, Any]:
        return per_dataset(keys, passage, {slot: float(value(slot)) for slot in said})

    legal = {}
    for d in LEGAL:
        mine = sorted({k for k, _, _ in every if d in k})
        right = {(k, a, r): float(every[(k, a, r)]["correct"]) for k in mine for a in ARMS for r in ("1", "2")}
        legal[d] = {**compare(mine, {k: k for k in mine}, {(k, a): (right[(k, a, "1")] + right[(k, a, "2")]) / 2
                                                          for k in mine for a in ARMS}),
                    "fixed": sum(right[(k, "S", "1")] > right[(k, "B", "1")] for k in mine),
                    "broken": sum(right[(k, "S", "1")] < right[(k, "B", "1")] for k in mine)}
    f1_mean = {d: {a: _pct(statistics.fmean(float(every[(k, a, r)]["token_f1"]) for k in keys if d in k for r in ("1", "2")))
                   for a in ARMS} for d in READING}
    report = {
        "status": "exploratory, not registered; AI judge, no human labels", "plan_sha256": key["plan_sha256"],
        "judge": "Claude Opus 5.6, 2026-12-29", "units": len(key["units"]),
        "anchors": anchor_check(old, labels),
        "mimo_labels": {a: dict(Counter(said[(k, a)] for k in keys)) for a in ARMS},
        "mimo_exact_not_called_correct": sum(exact[s] and said[s] != "correct" for s in said),
        "mimo_strict": table(lambda s: exact[s] or said[s] == "correct"),
        "mimo_partial_counted_right": table(lambda s: exact[s] or said[s] != "incorrect"),
        "mimo_exact_match": table(lambda s: exact[s]),
        "mimo_token_f1_two_draws": f1_mean, "mimo_legal_two_draws": legal,
        "qwen_by_this_judge": qwen_estimates(run_dir, labels),
        "qwen_S_minus_B_clustered": qwen_clustered(run_dir, labels, rows),
    }
    (DOCS / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return report


# ---------------------------------------------------------------- the second direct draw of Qwen (plan_redraw.md)

def redraw_units(run_dir: Path, redraw: Path) -> tuple[list[dict[str, Any]], dict[str, dict], dict[str, dict]]:
    """The units given by B2 alone, with every ViBidLQA item and the reviewed ones."""
    items = rr.load_items(run_dir, redraw)
    chosen = rr.in_review(items, first_key(run_dir))
    return [u for u in rr.units_of(chosen) if u["draws"] == ["B2"]], items, chosen


def draw_one(out: Path) -> dict[tuple[str, str], tuple[str, str]]:
    """(item key, draw 1 name) -> (unit id, label) of Qwen's ViBidLQA answers in the main pass."""
    units = json.loads((out / "key.json").read_text(encoding="utf-8"))["units"]
    labels = label_slots(units, out)
    return {(u["item_key"], f"{arm}1"): (u["unit_id"], labels[("qwen", arm, u["item_key"])])
            for u in units for model, arm in u["slots"] if model == "qwen" and "bidlqa" in u["item_key"]}


def build_redraw(run_dir: Path, redraw: Path, out: Path = OUT) -> dict[str, Any]:
    new, _, chosen = redraw_units(run_dir, redraw)
    by_unit = {unit: (key, draw) for (key, draw), (unit, _) in sorted(draw_one(out).items(), reverse=True)}
    repeats = random.Random(SEED).sample(sorted(by_unit), REPEATS)
    units = [{"item_key": u["item_key"], "draw": "B2", "repeat_of": None} for u in new]
    units += [{"item_key": by_unit[r][0], "draw": by_unit[r][1], "repeat_of": r} for r in repeats]
    random.Random(SEED).shuffle(units)
    for number, unit in enumerate(units, 1):
        unit["unit_id"] = f"R{number:04d}"
    questions = {f"{i.dataset_id}:{i.item_id}": i.question for i in v1.rebuild_items("main").values()}
    folder = out / "redraw"
    folder.mkdir(exist_ok=True)
    if (folder / "labels.jsonl").exists():
        raise _fail("the addendum already has labels")
    (folder / "units.txt").write_text("\n".join(
        block(u["unit_id"], sr.TASK_TYPES["bidlqa"], questions[u["item_key"]], chosen[u["item_key"]]["gold"],
              plain(chosen[u["item_key"]]["text"][u["draw"]])) for u in units), encoding="utf-8")
    key = {"plan_sha256": v1.sha256_file(DOCS / "plan_redraw.md"), "units": units}
    (folder / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return key


def join_redraw(run_dir: Path, redraw: Path, out: Path = OUT) -> dict[str, Any]:
    key = json.loads((out / "redraw/key.json").read_text(encoding="utf-8"))
    if key["plan_sha256"] != v1.sha256_file(DOCS / "plan_redraw.md"):
        raise _fail("the addendum's plan changed after the units were built")
    labels = sr.read_labels(out / "redraw/labels.jsonl", {u["unit_id"] for u in key["units"]})
    if len(labels) != len(key["units"]):
        raise _fail(f"{len(labels)} labels for {len(key['units'])} units")
    first = draw_one(out)
    by_unit = dict(first.values())
    pairs = [(by_unit[u["repeat_of"]] == "correct", labels[u["unit_id"]] == "correct") for u in key["units"] if u["repeat_of"]]
    agreement = statistics.fmean(a == b for a, b in pairs)
    label = {slot: value for slot, (_, value) in first.items()}
    label.update({(u["item_key"], "B2"): labels[u["unit_id"]] for u in key["units"] if not u["repeat_of"]})
    new, items, chosen = redraw_units(run_dir, redraw)
    if {u["item_key"] for u in new} != {k for k, draw in label if draw == "B2"}:
        raise _fail("the key does not match the answers")
    for item_key, item in chosen.items():  # a B2 answer equal to a draw-1 answer takes that answer's label
        for draw in ("B1", "S1"):
            if (item_key, "B2") not in label and not item["em"]["B2"] and (item_key, draw) in label and (
                    v1.normalize_em_answer(item["text"]["B2"]) == v1.normalize_em_answer(item["text"][draw])):
                label[(item_key, "B2")] = label[(item_key, draw)]
    numbers = set(json.loads((REDRAW / "key/asks_number.json").read_text(encoding="utf-8")))
    rows = rr.to_rows(items, chosen, lambda k, d: label[(k, d)])
    report = {
        "status": "exploratory, not registered; AI judge, no human labels", "plan_sha256": key["plan_sha256"],
        "judge": "Claude Opus 5.6, 2026-12-29", "new_units": len(new),
        "repeats": {"units": len(pairs), "strict_agreement": round(agreement, 4), "first_only_correct": sum(a and not b for a, b in pairs),
                    "now_only_correct": sum(b and not a for a, b in pairs), "labels_usable": agreement >= MIN_REPEAT},
        "strict": {**rr.summarise(rows), **{name: rr.weighted_total(rows, value, len(items)) for name, value in (
            ("right_S1_minus_B1", lambda r: r["S1"] - r["B1"]), ("right_S1_minus_B2", lambda r: r["S1"] - r["B2"]))}},
        "partial_counted_right": rr.summarise(rr.to_rows(items, chosen, lambda k, d: label[(k, d)], ("correct", "partial"))),
        "asks_number": rr.summarise([r for r in rows if r["item_key"] in numbers]),
        "other_questions": rr.summarise([r for r in rows if r["item_key"] not in numbers]),
    }
    (DOCS / "results_redraw.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("build", "join", "build-redraw", "join-redraw"))
    parser.add_argument("--mimo", type=Path, required=True, help="MC-105's MiMo scores.jsonl")
    parser.add_argument("--run-dir", type=Path, required=True, help="MC-90's run folder, with semantic_review/")
    parser.add_argument("--redraw", type=Path, help="MC-91's scores.jsonl")
    args = parser.parse_args(argv)
    if args.action.endswith("-redraw"):
        if args.redraw is None:
            parser.error(f"{args.action} needs --redraw")
        if args.action == "build-redraw":
            print(f"{len(build_redraw(args.run_dir, args.redraw)['units'])} units")
        else:
            print(json.dumps(join_redraw(args.run_dir, args.redraw), ensure_ascii=False, indent=1))
        return 0
    if args.action == "build":
        key = build(args.mimo, args.run_dir)
        slots = Counter(s[0] for u in key["units"] for s in u["slots"])
        print(f"plan {key['plan_sha256'][:8]}, {len(key['units'])} units for {dict(slots)} answers")
    else:
        print(json.dumps(join(args.mimo, args.run_dir), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
