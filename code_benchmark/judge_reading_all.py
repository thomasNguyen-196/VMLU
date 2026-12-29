"""Every reading score of the thesis by meaning (plan docs/research/reading-by-meaning-2026-12-29/). Exploratory, offline.

Part 1 is Chapter 4: the baseline of four models (MC-53 to MC-56), Qwen's design-set draws (MC-90 to MC-92) and the
self-repair runs of Qwen and MiMo (MC-105), under the three-label guide of judge_mimo_cot. Part 2 is Reading-400 without
an agent (arms C and O of MC-118 and MC-119) under the rubric of the agent arms. Exact matches are right and empty answers
wrong without being read; equal answers of an item share one unit.

  python -m code_benchmark.judge_reading_all build --source DIR   # DIR holds the score files extracted from the archives
  python -m code_benchmark.judge_reading_all join --source DIR    # after the judges: docs/research/.../results.json
  python -m code_benchmark.judge_reading_all tables --source DIR --legal DIR   # numbers of the thesis tables, added after the
                                                                               # plan: tables.json (--legal holds all_res/)
"""
from __future__ import annotations

import argparse
import json
import random
import re
import statistics
import sys
import textwrap
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_diagnostic_prospective as adp
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import diagnostic_reading_agent as ra
    from code_benchmark import diagnostic_semantic_review as sr
    from code_benchmark import diagnostic_table_loop as tl
    from code_benchmark import judge_legal_direct as jd
    from code_benchmark import judge_mimo_cot as jm
    from code_benchmark import judge_reading400 as jr
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_diagnostic_prospective as adp  # type: ignore[no-redef]
    import analyze_router_labels as arl  # type: ignore[no-redef]
    import diagnostic_reading_agent as ra  # type: ignore[no-redef]
    import diagnostic_semantic_review as sr  # type: ignore[no-redef]
    import diagnostic_table_loop as tl  # type: ignore[no-redef]
    import judge_legal_direct as jd  # type: ignore[no-redef]
    import judge_mimo_cot as jm  # type: ignore[no-redef]
    import judge_reading400 as jr  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/research/reading-by-meaning-2026-12-29"
OUT = ROOT / "all_res/reading_by_meaning_20261229"
SEED, SHARDS_1, SHARDS_2, REPEATS, ANCHORS_PER_SHARD = 20261230, 20, 10, 240, 4
MAIN = {"muse": "muse-spark-1-3-contributor", "mimo": "mimo-v2-6-flash", "mimo25": "mimo-v2-5", "qwen": "qwen3-5-9b-65k"}
WIDE = ("wide", "wide-supplements/wide-s-r2", "wide-supplements/wide-b-r2")
QWEN, MIMO = "qwen3-5-9b-65k-prospective", "mimo-v2-6-flash"
DIRECT_ARMS, AGENT_ARMS, READING_ITEMS = ("C", "O"), ("DSHF", "OMPF", "OMPS"), 1003
MIN_AGREEMENT, MAX_GAP = 0.95, 3.0  # the plan's rule for using old and new labels together
# a ViBidLQA question that asks for the number of an article, clause or point
ARTICLE_QUESTION = re.compile(r"(điều|khoản|điểm) (nào|mấy|bao nhiêu|số mấy)", re.IGNORECASE)
MODELS = ("qwen", "mimo", "muse")
Slot = tuple[str, str, str, str]  # (run, model, arm-rDraw, item key)


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def item_key(row: dict[str, Any]) -> str:
    return f"{row['dataset_id']}:{row['item_id']}"


def norm(text: Any) -> str:
    return v1.normalize_em_answer(jm.plain(text))


def reading_rows(path: Path) -> list[dict[str, Any]]:
    return [r for r in jm.read_jsonl(path) if r.get("em") is not None]


def part_one(source: Path) -> dict[Slot, dict[str, Any]]:
    """Every Chapter 4 reading answer by (run, model, arm-rDraw, item)."""
    out: dict[Slot, dict[str, Any]] = {}

    def add(run: str, model: str, rows: list[dict[str, Any]], expected: int) -> None:
        for row in rows:
            slot = (run, model, str(row["replicate_id"]), item_key(row))
            if slot in out:
                raise _fail(f"{slot} appears twice")
            out[slot] = row
        if len(rows) != expected:
            raise _fail(f"{run} {model}: {len(rows)} reading answers, expected {expected}")

    for model, folder in MAIN.items():
        add("baseline", model, reading_rows(ROOT / f"all_res/vi_multimodel_v1/main/{folder}/scores.jsonl"), READING_ITEMS)
    wide = [r for p in WIDE for r in reading_rows(source / "diagnostic_prospective" / p / QWEN / "scores.jsonl") if r["arm"] in jm.ARMS]
    add("design", "qwen", wide, 4 * 967)
    for model, folder in (("qwen", QWEN), ("mimo", MIMO)):
        add("loop", model, reading_rows(source / "diagnostic_router_loop/table_loop" / folder / "scores.jsonl"), 5 * READING_ITEMS)
    return out


def part_two(source: Path) -> dict[Slot, dict[str, Any]]:
    """Every Reading-400 answer of draws 1-2 by (run, model, arm-rDraw, item)."""
    out: dict[Slot, dict[str, Any]] = {}
    for model, path in (("qwen", "diagnostic_reading_agent/run/qwen3-5-9b-65k-reading-agent"),
                        ("mimo", "diagnostic_reading_agent/run/mimo-v2-6-flash-reading-agent"),
                        ("muse", "diagnostic_agent_muse/run/muse-spark-1-3-reading-agent")):
        for row in reading_rows(source / path / "scores.jsonl"):
            arm, draw = str(row["replicate_id"]).split("-r")
            if arm in DIRECT_ARMS + AGENT_ARMS and draw in ("1", "2"):
                out[("reading400", model, f"{arm}-r{draw}", item_key(row))] = row
    return out


def of_arms(rows: dict[Slot, dict[str, Any]], arms: tuple[str, ...]) -> dict[Slot, dict[str, Any]]:
    return {slot: row for slot, row in rows.items() if slot[2].split("-r")[0] in arms}


def group(rows: dict[Slot, dict[str, Any]], text: str = "prediction") -> dict[tuple[str, str], list[Slot]]:
    """{(item, normalized answer): slots}, without exact matches and empty answers."""
    groups: dict[tuple[str, str], list[Slot]] = defaultdict(list)
    for slot in sorted(rows):
        answer = norm(rows[slot].get(text))
        if answer and answer != norm(rows[slot]["gold_answer"]):
            groups[(slot[3], answer)].append(slot)
    return dict(groups)


def earlier_units(source: Path) -> dict[tuple[str, str], tuple[str, str]]:
    """{(item, normalized answer): (label, answer as read)} of the pass of 2026-12-29, draw 1 of MiMo and Qwen."""
    rows, _ = jm.design_rows(source / "diagnostic_router_loop/table_loop" / MIMO / "scores.jsonl",
                             source / "diagnostic_prospective/wide" / QWEN)
    units = json.loads((jm.OUT / "key.json").read_text(encoding="utf-8"))["units"]
    labels = jm.label_slots(units, jm.OUT)
    out = {}
    for unit in units:
        slot = (*unit["slots"][0], unit["item_key"])
        answer = jm.plain(rows[slot]["prediction"])
        out[(unit["item_key"], v1.normalize_em_answer(answer))] = (labels[slot], answer)
    return out


def build_one(source: Path, out: Path) -> dict[str, Any]:
    rows, earlier = part_one(source), earlier_units(source)
    questions = {f"{i.dataset_id}:{i.item_id}": i.question for i in v1.rebuild_items("main").values()}
    golds: dict[str, str] = {}
    for slot, row in rows.items():
        gold = jm.plain(row["gold_answer"])
        if golds.setdefault(slot[3], gold) != gold:
            raise _fail(f"{slot[3]}: the gold differs between runs")
    groups = group(rows)
    units = [{"item_key": k, "answer": jm.plain(rows[slots[0]]["prediction"]), "norm": t, "repeat": False}
             for (k, t), slots in sorted(groups.items()) if (k, t) not in earlier]
    again = random.Random(f"{SEED}:repeats").sample(sorted(earlier), REPEATS)
    units += [{"item_key": k, "answer": earlier[(k, t)][1], "norm": t, "repeat": True} for k, t in again]
    random.Random(f"{SEED}:order").shuffle(units)
    for number, unit in enumerate(units):
        unit.update(unit_id=f"R{number + 1:04d}", shard=number % SHARDS_1)
    for k in range(SHARDS_1):
        text = "\n".join(jm.block(u["unit_id"], sr.TASK_TYPES[sr.short_dataset(u["item_key"])], questions[u["item_key"]],
                                  golds[u["item_key"]], u["answer"]) for u in units if u["shard"] == k)
        (out / "shards" / f"shard_{k:02d}.txt").write_text(text, encoding="utf-8")
    (out / "guide.md").write_text(sr.REVIEWER_INSTRUCTIONS, encoding="utf-8")
    return {"units": units}


def wrapped(text: Any) -> str:
    """The same text with long lines broken: the judges' reading tool cuts a line after 2,000 characters."""
    return "\n".join("\n".join(textwrap.wrap(line, 1000, break_on_hyphens=False)) for line in str(text or "").strip().splitlines())


def build_two(source: Path, out: Path) -> dict[str, Any]:
    rows = part_two(source)
    items = {f"{i.dataset_id}:{i.item_id}": i for i in ra.base_items()}
    passages = {v1.sha256_bytes(k.encode("utf-8")): e["text"] for k, e in ra.load_passages().items()}
    if len(items) != 400:
        raise _fail(f"{len(items)} Reading-400 items, expected 400")
    direct = group(of_arms(rows, DIRECT_ARMS))
    agents = group(of_arms(rows, AGENT_ARMS))
    keys = sorted(items)
    random.Random(f"{SEED}:order2").shuffle(keys)
    units = []
    for k in range(SHARDS_2):
        shard = keys[k::SHARDS_2]
        anchors = set(random.Random(f"{SEED}:anchors2:{k}").sample(shard, ANCHORS_PER_SHARD))
        blocks = []
        for key in shard:
            answers = [t for (i, t) in direct if i == key]
            answers += [t for (i, t) in agents if i == key and key in anchors and t not in answers]
            if not answers:
                continue
            answers.sort()
            random.Random(f"{SEED}:slots2:{key}").shuffle(answers)
            jid = v1.sha256_bytes(key.encode())[:8]
            lines = [f"=== ITEM {jid} ({len(answers)} answers) ===", "PASSAGE:", wrapped(passages[items[key].passage_id]), "",
                     f"QUESTION: {items[key].question.strip()}", f"GOLD: {items[key].gold_answer.strip()}"]
            for number, answer in enumerate(answers, 1):
                slot = (direct.get((key, answer)) or agents[(key, answer)])[0]
                lines += [f"--- ANSWER {number} ---", wrapped(rows[slot].get("raw_response"))]
            blocks.append("\n".join(lines) + "\n")
            units.append({"item_key": key, "jid": jid, "shard": k, "anchor": key in anchors, "answers": answers})
        (out / "shards" / f"shard_{k:02d}.txt").write_text("\n".join(blocks), encoding="utf-8")
    return {"units": units}


def build(source: Path, out: Path = OUT) -> dict[str, Any]:
    summary = {}
    for part, make in (("part1", build_one), ("part2", build_two)):
        for folder in ("shards", "labels"):
            (out / part / folder).mkdir(parents=True, exist_ok=True)
        if any((out / part / "labels").iterdir()):
            raise _fail(f"{out / part / 'labels'} already holds labels")
        key = {"plan_sha256": v1.sha256_file(DOCS / "plan.md"), **make(source, out / part)}
        (out / part / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        summary[part] = key
    return summary


def grade(row: dict[str, Any], key: str, labels: dict[tuple[str, str], str]) -> str:
    """The plan's label of one answer: empty is wrong, an exact match is right, anything else has been read."""
    answer = norm(row.get("prediction"))
    if not answer:
        return "incorrect"
    if answer == norm(row["gold_answer"]):
        return "correct"
    if (key, answer) not in labels:
        raise _fail(f"{key}: an answer has no label")
    return labels[(key, answer)]


def reliability(pairs: list[tuple[bool, bool]]) -> dict[str, Any]:
    """(earlier, now) per answer read again, with the plan's rule."""
    agree = statistics.fmean(a == b for a, b in pairs)
    before, now = (100 * statistics.fmean(p[k] for p in pairs) for k in (0, 1))
    return {"answers": len(pairs), "agreement": round(agree, 4), "kappa": jr.confusion([(b, a) for a, b in pairs])["kappa"],
            "earlier_correct_points": round(before, 2), "now_correct_points": round(now, 2),
            "earlier_only_correct": sum(a and not b for a, b in pairs), "now_only_correct": sum(b and not a for a, b in pairs),
            "together_allowed": agree >= MIN_AGREEMENT and abs(now - before) <= MAX_GAP}


def changes(before: dict[str, float], after: dict[str, float]) -> dict[str, Any]:
    fixed, broken = sum(after[k] > before[k] for k in before), sum(after[k] < before[k] for k in before)
    return {"fixed": fixed, "broken": broken, "mcnemar_p": adp.mcnemar_exact_p(broken, fixed)}


def paired(after: dict[str, float], before: dict[str, float], passage: dict[str, str]) -> dict[str, Any]:
    by_passage: dict[str, list[float]] = defaultdict(list)
    for key in sorted(before):
        by_passage[passage[key]].append(after[key] - before[key])
    return jm.clustered(by_passage)


def with_holm(blocks: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    for name, value in adp.holm_adjust({k: b["p"] for k, b in blocks.items()}).items():
        blocks[name]["p_holm"] = round(value, 6)
    return blocks


def mean_points(values: Any) -> float:
    return round(100 * statistics.fmean(values), 2)


def labels_one(source: Path, out: Path) -> tuple[dict[tuple[str, str], str], dict[str, Any]]:
    """Labels by (item, normalized answer): those of 2026-12-29 and the new ones, with the reliability of the repeats."""
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    if key["plan_sha256"] != v1.sha256_file(DOCS / "plan.md"):
        raise _fail("the plan changed after the shards were built")
    earlier = {k: label for k, (label, _) in earlier_units(source).items()}
    labels, pairs = dict(earlier), []
    for k in range(SHARDS_1):
        mine = {u["unit_id"]: u for u in key["units"] if u["shard"] == k}
        found = sr.read_labels(out / "labels" / f"shard_{k:02d}.jsonl", set(mine))
        if set(found) != set(mine):
            raise _fail(f"part 1 shard {k} lacks {len(set(mine) - set(found))} units")
        for unit_id, unit in mine.items():
            slot = (unit["item_key"], unit["norm"])
            if unit["repeat"]:
                pairs.append((earlier[slot] == "correct", found[unit_id] == "correct"))
            else:
                labels[slot] = found[unit_id]
    return labels, reliability(pairs)


def chapter_four(rows: dict[Slot, dict[str, Any]], labels: dict[tuple[str, str], str], loop_report: dict[str, Any],
                 accepted: tuple[str, ...]) -> dict[str, Any]:
    """Sections 4.1, 4.2, 4.3 and 4.5.2 with the labels in `accepted` counted as right."""
    right: dict[tuple[str, str, str], dict[str, float]] = defaultdict(dict)
    exact: dict[tuple[str, str, str], dict[str, float]] = defaultdict(dict)
    passage: dict[str, str] = {}
    for (run, model, rep, key), row in rows.items():
        right[(run, model, rep)][key] = float(grade(row, key, labels) in accepted)
        exact[(run, model, rep)][key] = float(bool(row["em"]))
        if row.get("passage_id"):
            passage[key] = f"{sr.short_dataset(key)}:{row['passage_id']}"

    def sets(scores: dict[str, float]) -> dict[str, float]:
        return {d: mean_points(v for k, v in scores.items() if d in k) for d in jm.READING}

    out: dict[str, Any] = {"4.1": {m: sets(next(v for (r, n, _), v in right.items() if (r, n) == ("baseline", m))) for m in MAIN}}
    b1, b2, s1, s2 = (right[("design", "qwen", rep)] for rep in ("B-r1", "B-r2", "S-r1", "S-r2"))
    e1, e2 = exact[("design", "qwen", "B-r1")], exact[("design", "qwen", "B-r2")]
    out["4.2"] = {"n": len(b1), "em_points": mean_points(e1.values()), "meaning_points": mean_points(b1.values()),
                  "em_wrong": sum(not v for v in e1.values()), "em_wrong_but_right": sum(b1[k] and not e1[k] for k in b1),
                  "by_set": {"em": sets(e1), "meaning": sets(b1)},
                  "changed_between_draws_points": {"em": mean_points(e1[k] != e2[k] for k in e1),
                                                   "meaning": mean_points(b1[k] != b2[k] for k in b1)}}
    b, s = ({k: (one[k] + two[k]) / 2 for k in one} for one, two in ((b1, b2), (s1, s2)))
    pick = lambda scores, d: {k: v for k, v in scores.items() if d in ("all", *(x for x in jm.READING if x in k))}  # noqa: E731
    design = {d: paired(pick(s, d), pick(b, d), passage) for d in jm.READING}
    with_holm(design)
    design["all"] = paired(s, b, passage)
    for d in design:
        design[d].update(n=len(pick(b, d)), B=mean_points(pick(b, d).values()), S=mean_points(pick(s, d).values()),
                         draws={name: mean_points(pick(v, d).values()) for name, v in (("B-r1", b1), ("B-r2", b2), ("S-r1", s1), ("S-r2", s2))},
                         cot_against_draw1=changes(pick(b1, d), pick(s1, d)), again_against_draw1=changes(pick(b1, d), pick(b2, d)),
                         both_draws={"S_only": sum(s1[k] and s2[k] and not b1[k] and not b2[k] for k in pick(b, d)),
                                     "B_only": sum(b1[k] and b2[k] and not s1[k] and not s2[k] for k in pick(b, d))})
    out["4.3"] = design
    cells: dict[str, dict[str, Any]] = {}
    for model in ("qwen", "mimo"):
        reps = {rep: right[("loop", model, rep)] for rep in ("B-r1", "B-r2", *tl.S_REPLICATES)}
        final, vote = {}, {}
        for key in reps["B-r1"]:
            said = {rep: str(rows[("loop", model, rep, key)].get("prediction") or "") for rep in reps}
            final[key] = reps[tl.choose("reading", model, said, None, 0.0)[0]][key]
            vote[key] = reps[tl.vote(said, "reading")][key]
        for d in jm.READING:
            before, after = pick(reps["B-r1"], d), pick(final, d)
            cells[f"{model}:{d}"] = {**paired(after, before, passage), **changes(before, after), "n": len(before),
                                     "before": mean_points(before.values()), "after": mean_points(after.values()),
                                     "always_S": mean_points(pick(reps["S-r1"], d).values()),
                                     "always_vote": mean_points(pick(vote, d).values())}
        for dataset, block in loop_report["datasets"][model].items():
            if block["task"] == "multiple_choice":
                cells[f"{model}:{dataset}"] = {"p": block["loop_vs_B"]["p"], "mean_points": block["loop_vs_B"]["mean_points"]}
    if len(cells) != 12:
        raise _fail(f"{len(cells)} loop cells, expected 12")
    out["4.5.2"] = with_holm(cells)
    return out


def reading400_means(source: Path, out: Path) -> dict[tuple[str, str], dict[str, float]]:
    return reading400(source, out)[0]


def reading400(source: Path, out: Path) -> tuple[dict[tuple[str, str], dict[str, float]], dict[str, Any], int]:
    """(item means by (model, arm), reliability block, gold_suspect count) of Reading-400."""
    key, rows = json.loads((out / "key.json").read_text(encoding="utf-8")), part_two(source)
    if key["plan_sha256"] != v1.sha256_file(DOCS / "plan.md"):
        raise _fail("the plan changed after the shards were built")
    judged: dict[tuple[str, str], dict[str, Any]] = {}
    for k in range(SHARDS_2):
        found = jr.read_labels(out / "labels" / f"shard_{k:02d}.csv", 40)
        wanted = {(u["jid"], n): (u["item_key"], a) for u in key["units"] if u["shard"] == k for n, a in enumerate(u["answers"], 1)}
        if set(found) != set(wanted):
            raise _fail(f"part 2 shard {k}: {len(set(wanted) ^ set(found))} label rows do not match")
        judged.update({wanted[slot]: row for slot, row in found.items()})
    agent: dict[tuple[str, str, str], bool] = {}  # (model, arm-rDraw, item)
    for path, shards in ((source / "diagnostic_reading_agent/judge_full", 14), (source / "diagnostic_agent_muse/judge/reading", 8)):
        units = json.loads((path / "key.json").read_text(encoding="utf-8"))["units"]
        old = {k: jr.read_labels(path / "labels" / f"shard_{k:02d}.csv", 18) for k in range(shards)}
        for unit in units:
            for slot, (m, a, d) in enumerate(unit["slots"], 1):
                agent.setdefault((m, f"{a}-r{d}", unit["key"]), bool(old[unit["shard"]][(unit["jid"], slot)]["label"]))
    pairs, exact_right = [], []
    for (_, model, rep, item), row in of_arms(rows, AGENT_ARMS).items():
        answer = norm(row.get("prediction"))
        if answer and answer == norm(row["gold_answer"]):
            exact_right.append(agent[(model, rep, item)])
        elif (item, answer) in judged and any(u["item_key"] == item and u["anchor"] for u in key["units"]):
            pairs.append((agent[(model, rep, item)], bool(judged[(item, answer)]["label"])))
    text = {k: "correct" if v["label"] else "incorrect" for k, v in judged.items()}
    score: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for (_, model, rep, item), row in rows.items():
        arm = rep.split("-r")[0]
        value = float(agent[(model, rep, item)]) if arm in AGENT_ARMS else float(grade(row, item, text) == "correct")
        score[(model, arm)][item].append(value)
    means = {slot: {i: statistics.fmean(v) for i, v in items.items()} for slot, items in score.items()}
    again = {"read_again": reliability(pairs), "agent_exact_matches_labelled_right": [sum(exact_right), len(exact_right)]}
    return means, again, sum(v["gold_suspect"] for v in judged.values())


def chapter_five(source: Path, out: Path) -> dict[str, Any]:
    """Section 5.5: C and O by meaning beside the agent arms, whose labels are those of the two earlier passes."""
    means, again, suspect = reading400(source, out)
    report: dict[str, Any] = {**again, "arms": {m: {a: {"items": len(means[(m, a)]), "points": mean_points(means[(m, a)].values())}
                                           for a in ("C", *AGENT_ARMS, "O")} for m in MODELS}}
    for name, left, right_arm in (("DSHF_minus_C", "DSHF", "C"), ("O_minus_DSHF", "O", "DSHF")):
        blocks = {}
        for m in MODELS:
            common = sorted(set(means[(m, left)]) & set(means[(m, right_arm)]))
            b = arl.difference_block([means[(m, left)][i] for i in common], [means[(m, right_arm)][i] for i in common])
            blocks[m] = {"n": len(common), "mean_points": b["mean_points"], "ci95_points": b["ci95_points"], "p": b["sign_flip_p"]}
        report[name] = with_holm(blocks)
    report["gold_suspect_answers"] = suspect
    return report


def agent_tests(means: dict[tuple[str, str], dict[str, float]]) -> dict[str, Any]:
    """omp - dsh, dsh - direct and the prompt change per model, Holm over the three models of each comparison, and the
    MiMo - Qwen interaction before and after the prompt change."""
    out: dict[str, Any] = {}
    for name, left, right in (("OMPF_minus_DSHF", "OMPF", "DSHF"), ("DSHF_minus_C", "DSHF", "C"), ("OMPS_minus_OMPF", "OMPS", "OMPF")):
        blocks = {}
        for m in MODELS:
            items = sorted(means[(m, left)])
            b = arl.difference_block([means[(m, left)][i] for i in items], [means[(m, right)][i] for i in items])
            blocks[m] = {"mean_points": b["mean_points"], "ci95_points": b["ci95_points"], "p": b["sign_flip_p"]}
        out[name] = with_holm(blocks)
    items = sorted(means[("qwen", "DSHF")])
    for name, arm in (("interaction", "OMPF"), ("interaction_after_prompt", "OMPS")):
        gap = {m: [means[(m, arm)][i] - means[(m, "DSHF")][i] for i in items] for m in ("qwen", "mimo")}
        b = arl.difference_block(gap["mimo"], gap["qwen"])
        out[name] = {"mean_points": b["mean_points"], "ci95_points": b["ci95_points"], "p": b["sign_flip_p"]}
    return out


def design_extras(rows: dict[Slot, dict[str, Any]], labels: dict[tuple[str, str], str]) -> dict[str, Any]:
    """Chapter 4 numbers the plan did not list: MiMo over two draws, EM against meaning, question types, and the items on
    which the loop stops at a wrong answer given twice."""
    right: dict[tuple[str, str, str], dict[str, float]] = defaultdict(dict)
    for (run, model, rep, key), row in rows.items():
        right[(run, model, rep)][key] = float(grade(row, key, labels) == "correct")
    passage = {k: f"{sr.short_dataset(k)}:{r['passage_id']}" for (_, _, _, k), r in rows.items() if r.get("passage_id")}
    q = {rep: right[("design", "qwen", rep)] for rep in ("B-r1", "B-r2", "S-r1", "S-r2")}
    keys = sorted(q["B-r1"])
    em = {rep: {k: float(rows[("design", "qwen", rep, k)]["em"]) for k in keys} for rep in q}
    mimo = {a: {k: (right[("loop", "mimo", f"{a}-r1")][k] + right[("loop", "mimo", f"{a}-r2")][k]) / 2 for k in keys} for a in "BS"}

    def mimo_block(part: list[str]) -> dict[str, Any]:
        b1, s1 = ({k: right[("loop", "mimo", f"{a}-r1")][k] for k in part} for a in "BS")
        return {**paired({k: mimo["S"][k] for k in part}, {k: mimo["B"][k] for k in part}, passage), "n": len(part),
                "B": mean_points(mimo["B"][k] for k in part), "S": mean_points(mimo["S"][k] for k in part),
                "cot_against_draw1": changes(b1, s1)}

    blocks = with_holm({d: mimo_block([k for k in keys if d in k]) for d in jm.READING})
    wrong, held = [k for k in keys if not q["B-r1"][k]], [k for k in keys if q["B-r1"][k]]
    count = lambda part, test: sum(1 for k in part if test(k))  # noqa: E731
    fixes = (count(wrong, lambda k: q["S-r1"][k] and not q["B-r2"][k]), count(wrong, lambda k: q["B-r2"][k] and not q["S-r1"][k]))
    breaks = (count(held, lambda k: q["B-r2"][k] and not q["S-r1"][k]), count(held, lambda k: q["S-r1"][k] and not q["B-r2"][k]))
    bidlqa_held = [k for k in held if "bidlqa" in k]
    em_broken = [k for k in keys if em["B-r1"][k] and not em["S-r1"][k]]
    questions = {f"{i.dataset_id}:{i.item_id}": unicodedata.normalize("NFC", i.question) for i in v1.rebuild_items("main").values()}
    kinds = {"article_number": [k for k in keys if "bidlqa" in k and ARTICLE_QUESTION.search(questions[k])],
             "other": [k for k in keys if "bidlqa" in k and not ARTICLE_QUESTION.search(questions[k])]}
    stops = {}
    for model in ("qwen", "mimo"):
        for d in jm.READING:
            part = [k for k in right[("loop", model, "B-r1")] if d in k]
            first = [k for k in part if tl.router.answers_agree(*(str(rows[("loop", model, rep, k)].get("prediction") or "")
                                                                  for rep in ("B-r1", "B-r2")), "reading")]
            bad = [k for k in first if not right[("loop", model, "B-r1")][k]]
            stops[f"{model}:{d}"] = {"items": len(part), "stopped_after_two_equal_answers": len(first), "wrong": len(bad),
                                     "of_these_right_by_cot": count(bad, lambda k, m=model: right[("loop", m, "S-r1")][k])}
    return {"mimo_design_two_draws": {**blocks, "all": mimo_block(keys)},
            "qwen_em_and_meaning": {rep: {"em": mean_points(em[rep].values()), "meaning": mean_points(q[rep].values())} for rep in q},
            "em_wrong_but_right_by_set": {d: count([k for k in keys if d in k], lambda k: q["B-r1"][k] and not em["B-r1"][k])
                                          for d in jm.READING},
            "em_broken_by_cot": {"items": len(em_broken), "right_by_meaning": count(em_broken, lambda k: q["S-r1"][k])},
            "draw1_wrong": {"items": len(wrong), "only_cot_fixes": fixes[0], "only_again_fixes": fixes[1],
                            "mcnemar_p": adp.mcnemar_exact_p(fixes[1], fixes[0])},
            "draw1_right": {"items": len(held), "only_cot_breaks": breaks[0], "only_again_breaks": breaks[1],
                            "mcnemar_p": adp.mcnemar_exact_p(breaks[0], breaks[1])},
            "bidlqa_broken_cot_minus_again": {"items": len(bidlqa_held), **paired(
                {k: 1 - q["S-r1"][k] for k in bidlqa_held}, {k: 1 - q["B-r2"][k] for k in bidlqa_held}, passage)},
            "changed_between_cot_draws_points": mean_points(q["S-r1"][k] != q["S-r2"][k] for k in keys),
            "bidlqa_question_types": {name: {"n": len(part), **{rep: mean_points(q[rep][k] for k in part) for rep in q}}
                                      for name, part in kinds.items()},
            "loop_stops": stops}


def tables(source: Path, legal: Path, out: Path = OUT) -> dict[str, Any]:
    """Numbers of the thesis tables that the plan did not list; chosen after the results of the plan were known."""
    rows = part_one(source)
    labels, _ = labels_one(source, out / "part1")
    law = jd.earlier_labels(legal)
    key = json.loads((jd.OUT / "key.json").read_text(encoding="utf-8"))
    fresh = jd.collect(key["units"], {k: jr.read_labels(jd.OUT / "labels" / f"shard_{k:02d}.csv", 24) for k in range(jd.SHARDS)})
    law.update({cell: bool(row["label"]) for cell, row in fresh.items() if cell[1] == "C"})
    means: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for (model, arm, _, item), value in law.items():
        means[(model, arm)][item].append(float(value))
    report = {"status": "exploratory; analyses chosen after the planned results were known", "chapter4": design_extras(rows, labels),
              "vibidlqa": agent_tests({s: {i: statistics.fmean(v) for i, v in items.items()} for s, items in means.items()}),
              "reading400": agent_tests(reading400_means(source, out / "part2"))}
    (DOCS / "tables.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return report


def join(source: Path, out: Path = OUT) -> dict[str, Any]:
    rows = part_one(source)
    labels, again = labels_one(source, out / "part1")
    loop = json.loads((source / "diagnostic_router_loop/table_loop/analysis/table_loop_report.json").read_text(encoding="utf-8"))
    report = {"status": "exploratory, not registered; AI judge, no human labels", "judge": "Claude Opus 5.6, 2026-12-29",
              "plan_sha256": v1.sha256_file(DOCS / "plan.md"), "chapter4_read_again": again,
              "chapter4_new_labels": dict(Counter(labels.values())),
              "chapter4_strict": chapter_four(rows, labels, loop, ("correct",)),
              "chapter4_partial_counted_right": chapter_four(rows, labels, loop, ("correct", "partial")),
              "chapter5_reading400": chapter_five(source, out / "part2")}
    (DOCS / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("build", "join", "tables"))
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--legal", type=Path, help="a folder whose all_res/ holds the ViBidLQA agent runs and their labels")
    args = parser.parse_args(argv)
    if args.action == "tables":
        if args.legal is None:
            parser.error("tables needs --legal")
        print(json.dumps(tables(args.source, args.legal), ensure_ascii=False, indent=1))
        return 0
    if args.action == "join":
        print(json.dumps(join(args.source), ensure_ascii=False, indent=1))
        return 0
    made = build(args.source)
    one, two = made["part1"]["units"], made["part2"]["units"]
    print(f"plan {made['part1']['plan_sha256']}")
    print(f"part 1: {len(one)} units, {sum(u['repeat'] for u in one)} read again")
    print(f"part 2: {len(two)} items, {sum(len(u['answers']) for u in two)} answers, {sum(u['anchor'] for u in two)} anchor items")
    return 0


if __name__ == "__main__":
    sys.exit(main())
