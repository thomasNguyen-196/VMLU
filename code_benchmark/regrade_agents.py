"""Every Claude Opus 5.5 label graded again by Opus 5.6 (plan docs/research/agent-regrade-opus-5-6-2026-12-29/). Exploratory, offline.

Part legal is ViBidLQA and part reading is Reading-400: the agent arms DSHF, OMPF and OMPS, draws 1-2, of Qwen, MiMo and Muse, and
for reading also the omp runs MC-88 and MC-89. Exact matches are right and empty answers wrong without being read; answers of one item
with the same raw text share one unit. The join writes results.json: the Chapter 5 numbers on Opus 5.6 labels only, Opus 5.5 against 5.6,
and the repeatability of Opus 5.6.

--source holds the Reading-400 score files and earlier labels, --legal a folder whose all_res/ holds the ViBidLQA ones, both extracted
from the archives.

  python -m code_benchmark.regrade_agents build --source DIR --legal DIR
  python -m code_benchmark.regrade_agents join --source DIR --legal DIR
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import diagnostic_reading_agent as ra
    from code_benchmark import judge_legal_direct as jd
    from code_benchmark import judge_legal_vibidlqa as jl
    from code_benchmark import judge_reading400 as jr
    from code_benchmark import judge_reading_all as ja
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_router_labels as arl  # type: ignore[no-redef]
    import diagnostic_reading_agent as ra  # type: ignore[no-redef]
    import judge_legal_direct as jd  # type: ignore[no-redef]
    import judge_legal_vibidlqa as jl  # type: ignore[no-redef]
    import judge_reading400 as jr  # type: ignore[no-redef]
    import judge_reading_all as ja  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/research/agent-regrade-opus-5-6-2026-12-29"
OUT = ROOT / "all_res/agent_regrade_20261229"
SEED, SHARDS = 20261231, {"legal": 14, "reading": 8}
MODELS, ARMS = ("qwen", "mimo", "muse"), ("DSHF", "OMPF", "OMPS")
OMP_RUN = "OMP-MC88-89"  # the arm name of the 2026-11-25 answers: one draw, Qwen and MiMo
FIRST_READING, MUSE_READING = "diagnostic_reading_agent/judge_full", "diagnostic_agent_muse/judge/reading"
Cell = tuple[str, str, str, str]  # (model, arm, draw, item)
Unit = tuple[str, str]  # (item, normalized raw answer)


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def manifest_keys() -> dict[tuple[str, str], str]:
    """{(squad or drop, item id): Reading-400 item key}."""
    return {("squad" if "squad" in i.dataset_id else "drop", str(i.item_id)): f"{i.dataset_id}:{i.item_id}" for i in ra.base_items()}


def load(part: str, source: Path, legal: Path) -> dict[Cell, dict[str, Any]]:
    """The answers Opus 5.5 graded, by cell."""
    if part == "legal":
        return {cell: row for cell, row in jd.load_rows(legal).items() if cell[1] in ARMS}
    rows = {(m, *rep.split("-r"), item): row for (_, m, rep, item), row in ja.of_arms(ja.part_two(source), ARMS).items()}
    keys = manifest_keys()
    for entry in jr.load_items():
        for model, raw in entry["raw"].items():
            rows[(model, OMP_RUN, "1", keys[(entry["dataset"], entry["item_id"])])] = {
                "raw_response": raw, "prediction": raw, "gold_answer": entry["gold"]}
    return rows


def verdict(row: dict[str, Any]) -> bool | None:
    """The plan's rule for an answer that is not read: exact is right, empty is wrong, None has to be read."""
    raw, gold = ja.norm(row.get("raw_response")), ja.norm(row["gold_answer"])
    if not raw:
        return False
    return True if gold in (raw, ja.norm(row.get("prediction"))) else None


def to_read(rows: dict[Cell, dict[str, Any]]) -> dict[Unit, list[Cell]]:
    groups: dict[Unit, list[Cell]] = defaultdict(list)
    for cell in sorted(rows):
        if verdict(rows[cell]) is None:
            groups[(cell[3], ja.norm(rows[cell]["raw_response"]))].append(cell)
    return dict(groups)


def texts(part: str) -> dict[str, tuple[str, str]]:
    """{item: (passage, question)}."""
    if part == "legal":
        return jl.contexts()
    passages = {v1.sha256_bytes(k.encode("utf-8")): e["text"] for k, e in ra.load_passages().items()}
    return {f"{i.dataset_id}:{i.item_id}": (passages[i.passage_id], i.question) for i in ra.base_items()}


def unit_text(part: str, jid: str, passage: str, question: str, gold: str, answers: list[str]) -> str:
    """The block one judge reads for one item; nothing in it names a model, an arm, a draw or a score."""
    heading = "PASSAGE (the law text that holds the gold):" if part == "legal" else "PASSAGE:"
    lines = [f"=== ITEM {jid} ({len(answers)} answers) ===", heading, ja.wrapped(passage), "",
             f"QUESTION: {question.strip()}", f"GOLD: {gold.strip()}"]
    for number, answer in enumerate(answers, 1):
        lines += [f"--- ANSWER {number} ---", ja.wrapped(answer)]
    return "\n".join(lines) + "\n"


def build(part: str, source: Path, legal: Path, out: Path = OUT) -> dict[str, Any]:
    rows, folder, where = load(part, source, legal), out / part, texts(part)
    golds: dict[str, str] = {}
    for (*_, item), row in rows.items():
        gold = str(row["gold_answer"]).strip()
        if ja.norm(golds.setdefault(item, gold)) != ja.norm(gold):
            raise _fail(f"{part} {item}: the gold differs between runs")
    groups = to_read(rows)
    by_item: dict[str, list[str]] = defaultdict(list)
    for item, answer in sorted(groups):
        by_item[item].append(answer)
    items = sorted(by_item)
    random.Random(f"{SEED}:order:{part}").shuffle(items)
    for name in ("shards", "labels"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    if any((folder / "labels").iterdir()):
        raise _fail(f"{folder / 'labels'} already holds labels")
    units = []
    for k in range(SHARDS[part]):
        blocks = []
        for item in items[k::SHARDS[part]]:
            answers = by_item[item]
            random.Random(f"{SEED}:slots:{item}").shuffle(answers)
            jid = v1.sha256_bytes(item.encode())[:8]
            blocks.append(unit_text(part, jid, *where[item], golds[item],
                                    [str(rows[groups[(item, a)][0]]["raw_response"]) for a in answers]))
            units.append({"item": item, "jid": jid, "shard": k, "answers": answers})
        (folder / "shards" / f"shard_{k:02d}.txt").write_text("\n".join(blocks), encoding="utf-8")
    if len({u["jid"] for u in units}) != len(units):
        raise _fail(f"{part}: item ids collide")
    key = {"plan_sha256": v1.sha256_file(DOCS / "plan.md"), "answers": len(rows), "units": units}
    (folder / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return key


def collect(units: list[dict[str, Any]], labels: dict[int, dict[tuple[str, int], dict[str, Any]]]) -> dict[Unit, dict[str, Any]]:
    """The label row of every unit that was read; a missing or a surplus row is an error."""
    out: dict[Unit, dict[str, Any]] = {}
    for unit in units:
        for slot, answer in enumerate(unit["answers"], 1):
            row = labels[unit["shard"]].get((unit["jid"], slot))
            if row is None:
                raise _fail(f"shard {unit['shard']} has no label for {unit['jid']} answer {slot}")
            out[(unit["item"], answer)] = row
    surplus = sum(map(len, labels.values())) - len(out)
    if surplus:
        raise _fail(f"{surplus} label rows match no answer")
    return out


def read_again(part: str, out: Path = OUT) -> dict[Unit, dict[str, Any]]:
    key = json.loads((out / part / "key.json").read_text(encoding="utf-8"))
    if key["plan_sha256"] != v1.sha256_file(DOCS / "plan.md"):
        raise _fail("the plan changed after the shards were built")
    most = max(len(u["answers"]) for u in key["units"])
    return collect(key["units"], {k: jr.read_labels(out / part / "labels" / f"shard_{k:02d}.csv", most) for k in range(SHARDS[part])})


def grades(rows: dict[Cell, dict[str, Any]], labels: dict[Unit, dict[str, Any]]) -> dict[Cell, bool]:
    out = {}
    for cell, row in rows.items():
        known = verdict(row)
        out[cell] = bool(labels[(cell[3], ja.norm(row["raw_response"]))]["label"]) if known is None else known
    return out


def opus_55(part: str, source: Path, legal: Path) -> dict[Cell, dict[str, Any]]:
    """The label row Opus 5.5 gave every cell."""
    if part == "legal":
        first = jl.judged_labels(legal / "all_res/diagnostic_legal_agent_omp_prompt/judge_vibidlqa")
        second, _ = jd.jam.judged("legal", legal / "all_res/diagnostic_agent_muse/judge")
        return {**first, **{cell: row for cell, row in second.items() if cell[0] == "muse"}}
    out: dict[Cell, dict[str, Any]] = {}
    for path, shards in ((source / FIRST_READING, 14), (source / MUSE_READING, 8)):
        units = json.loads((path / "key.json").read_text(encoding="utf-8"))["units"]
        old = {k: jr.read_labels(path / "labels" / f"shard_{k:02d}.csv", 18) for k in range(shards)}
        for unit in units:
            for slot, (m, a, d) in enumerate(unit["slots"], 1):
                out.setdefault((m, a, d, unit["key"]), old[unit["shard"]][(unit["jid"], slot)])
    keys, units = manifest_keys(), json.loads((jr.OUT / "key.json").read_text(encoding="utf-8"))["units"]
    old = {k: jr.read_labels(jr.OUT / "labels" / f"shard_{k}.csv") for k in range(jr.SHARDS)}
    for unit in units:
        for slot, m in enumerate(unit["slots"], 1):
            out[(m, OMP_RUN, "1", keys[(unit["dataset"], unit["item_id"])])] = old[unit["owner"]][(unit["jid"], slot)]
    return out


def opus_56_before(part: str, source: Path) -> dict[tuple[Any, ...], bool]:
    """What Opus 5.6 said of these answers before this pass: by cell for legal, by (item, normalized prediction) for reading."""
    if part == "legal":
        key = json.loads((jd.OUT / "key.json").read_text(encoding="utf-8"))
        rows = jd.collect(key["units"], {k: jr.read_labels(jd.OUT / "labels" / f"shard_{k:02d}.csv", 24) for k in range(jd.SHARDS)})
        return {cell: bool(row["label"]) for cell, row in rows.items() if cell[1] in ARMS}
    folder = ja.OUT / "part2"
    units = json.loads((folder / "key.json").read_text(encoding="utf-8"))["units"]
    found = {k: jr.read_labels(folder / "labels" / f"shard_{k:02d}.csv", 40) for k in range(ja.SHARDS_2)}
    return {(u["item_key"], a): bool(found[u["shard"]][(u["jid"], n)]["label"]) for u in units if u["anchor"] for n, a in enumerate(u["answers"], 1)}


def direct_arms(part: str, source: Path) -> dict[Cell, bool]:
    """Opus 5.6 grades of the arms that were already its own: C on ViBidLQA, C and O on Reading-400."""
    if part == "legal":
        key = json.loads((jd.OUT / "key.json").read_text(encoding="utf-8"))
        rows = jd.collect(key["units"], {k: jr.read_labels(jd.OUT / "labels" / f"shard_{k:02d}.csv", 24) for k in range(jd.SHARDS)})
        return {cell: bool(row["label"]) for cell, row in rows.items() if cell[1] == "C"}
    folder = ja.OUT / "part2"
    units = json.loads((folder / "key.json").read_text(encoding="utf-8"))["units"]
    found = {k: jr.read_labels(folder / "labels" / f"shard_{k:02d}.csv", 40) for k in range(ja.SHARDS_2)}
    text = {(u["item_key"], a): "correct" if found[u["shard"]][(u["jid"], n)]["label"] else "incorrect"
            for u in units for n, a in enumerate(u["answers"], 1)}
    return {(m, *rep.split("-r"), item): ja.grade(row, item, text) == "correct"
            for (_, m, rep, item), row in ja.of_arms(ja.part_two(source), ja.DIRECT_ARMS).items()}


def item_means(cells: dict[Cell, bool]) -> dict[tuple[str, str], dict[str, float]]:
    """{(model, arm): {item: mean over draws}}."""
    score: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for (model, arm, _, item), right in cells.items():
        score[(model, arm)][item].append(float(right))
    return {slot: {i: statistics.fmean(v) for i, v in items.items()} for slot, items in score.items()}


def test(diffs: list[float]) -> dict[str, Any]:
    b = arl.difference_block(diffs, [0.0] * len(diffs))
    return {"n": len(diffs), "mean_points": b["mean_points"], "ci95_points": b["ci95_points"], "p": b["sign_flip_p"]}


def chapter_five(means: dict[tuple[str, str], dict[str, float]], part: str) -> dict[str, Any]:
    """The arm shares and tests of 5.3 to 5.5 (analysis 1 to 4 of the plan)."""
    def gap(model: str, left: str, right: str) -> dict[str, float]:
        a, b = means[(model, left)], means[(model, right)]
        return {i: a[i] - b[i] for i in sorted(set(a) & set(b))}

    arms = ("C", *ARMS, *(("O",) if part == "reading" else ()))
    out: dict[str, Any] = {"arms": {m: {a: {"items": len(means[(m, a)]), "points": ja.mean_points(means[(m, a)].values())}
                                        for a in arms} for m in MODELS}}
    pairs = (("OMPF_minus_DSHF", "OMPF", "DSHF"), ("DSHF_minus_C", "DSHF", "C"), ("OMPS_minus_OMPF", "OMPS", "OMPF"),
             *((("O_minus_DSHF", "O", "DSHF"),) if part == "reading" else ()))
    for name, left, right in pairs:
        out[name] = ja.with_holm({m: test(list(gap(m, left, right).values())) for m in MODELS})

    def interaction(left: str, right: str) -> dict[str, Any]:
        q, m = gap("qwen", left, right), gap("mimo", left, right)
        return test([m[i] - q[i] for i in q])

    out["interaction"], out["interaction_after_prompt"] = interaction("OMPF", "DSHF"), interaction("OMPS", "DSHF")
    change = {"qwen_prompt": test(list(gap("qwen", "OMPS", "OMPF").values())),
              "mimo_prompt": test(list(gap("mimo", "OMPS", "OMPF").values())), "interaction_change": interaction("OMPS", "OMPF")}
    out["prompt_family"] = ja.with_holm(change)
    out["mimo_minus_muse"] = test([statistics.fmean(means[("mimo", a)][i] - means[("muse", a)][i] for a in ARMS)
                                   for i in sorted(means[("mimo", "DSHF")])])
    return out


def suspect_items(rows: dict[Cell, dict[str, Any]], flag: dict[Cell, bool]) -> set[str]:
    """Items of which at least half of the answers that needed reading carry gold_suspect."""
    seen: dict[str, list[bool]] = defaultdict(list)
    for cell, row in rows.items():
        if verdict(row) is None:
            seen[cell[3]].append(flag[cell])
    return {item for item, flags in seen.items() if 2 * sum(flags) >= len(flags)}


def without(cells: dict[Cell, bool], dropped: set[str]) -> dict[str, Any]:
    means = item_means({c: v for c, v in cells.items() if c[3] not in dropped})
    full = {m: [means[(m, "OMPF")][i] - means[(m, "DSHF")][i] for i in sorted(means[(m, "DSHF")])] for m in ("qwen", "mimo")}
    return {"items_dropped": len(dropped), "items_kept": len(full["qwen"]), "qwen_OMPF_minus_DSHF": test(full["qwen"]),
            "mimo_OMPF_minus_DSHF": test(full["mimo"]),
            "interaction": test([m - q for q, m in zip(full["qwen"], full["mimo"], strict=True)])}


def compare(pairs: list[tuple[bool, bool]]) -> dict[str, Any]:
    block = ja.reliability(pairs)
    return {k: v for k, v in block.items() if k != "together_allowed"}


def omp_runs(rows: dict[Cell, dict[str, Any]], now: dict[Cell, bool], before: dict[Cell, bool]) -> dict[str, Any]:
    """MC-88 and MC-89: the automatic metrics against the label, as on 2026-11-25."""
    out: dict[str, Any] = {}
    for model in ("qwen", "mimo"):
        cells = [c for c in rows if c[:2] == (model, OMP_RUN)]
        values = {c: jr.metric_values(rows[c]["raw_response"], rows[c]["gold_answer"]) for c in cells}
        out[model] = {"answers": len(cells), "right_points": ja.mean_points(now[c] for c in cells),
                      "right_points_opus_5_5": ja.mean_points(before[c] for c in cells),
                      "metric_minus_label_points": {name: jr.confusion([(values[c][name], now[c]) for c in cells])["bias_pts"]
                                                    for name in jr.METRICS}}
    return out


def part_report(part: str, source: Path, legal: Path, out: Path) -> dict[str, Any]:
    rows, labels = load(part, source, legal), read_again(part, out)
    now = grades(rows, labels)
    earlier = opus_55(part, source, legal)
    if set(earlier) != set(rows):
        raise _fail(f"{part}: {len(set(earlier) ^ set(rows))} cells have no Opus 5.5 label or no answer")
    before = {cell: bool(row["label"]) for cell, row in earlier.items()}
    read = [cell for cell in rows if verdict(rows[cell]) is None]
    direct = direct_arms(part, source)
    agent = {cell: v for cell, v in now.items() if cell[1] != OMP_RUN}
    old = opus_56_before(part, source)
    name = (lambda c: c) if part == "legal" else (lambda c: (c[3], ja.norm(rows[c].get("prediction"))))
    seen = [(old[name(c)], now[c]) for c in read if name(c) in old and c[1] != OMP_RUN]
    report: dict[str, Any] = {
        "answers": len(rows), "exact_or_empty": len(rows) - len(read), "answers_read": len(read), "units_read": len(labels),
        "opus_5_6_repeat": compare(seen),
        "opus_5_5_to_5_6": {"read": {m: compare([(before[c], now[c]) for c in read if m in ("all", c[0])]) for m in ("all", *MODELS)},
                            "every_answer_agreement": round(statistics.fmean(before[c] == now[c] for c in rows), 4)},
        "flags": dict(Counter(f for row in labels.values() for f in ("gold_suspect", "hedge") if row[f])),
        "opus_5_6": chapter_five(item_means({**agent, **direct}), part),
        "opus_5_5": chapter_five(item_means({**{c: v for c, v in before.items() if c[1] != OMP_RUN}, **direct}), part)}
    if part == "legal":
        flag_now = {c: bool(labels[(c[3], ja.norm(rows[c]["raw_response"]))]["gold_suspect"]) for c in read}
        report["without_suspect_gold"] = {"opus_5_6": without(now, suspect_items(rows, flag_now)),
                                          "opus_5_5": without(before, suspect_items(rows, {c: earlier[c]["gold_suspect"] for c in read}))}
    else:
        report["mc88_mc89"] = omp_runs(rows, now, before)
    return report


def changed(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Tests that differ from their Opus 5.5 version in sign or in being below 0.05 (after Holm where there is a family)."""
    out = []
    significant = lambda t: t.get("p_holm", t["p"]) < 0.05  # noqa: E731
    for part, block in report.items():
        new, old = block["opus_5_6"], block["opus_5_5"]
        for name in new:
            if name == "arms":
                continue
            tests = {name: (new[name], old[name])} if "p" in new[name] else {f"{name}:{k}": (new[name][k], old[name][k]) for k in new[name]}
            for label, (a, b) in tests.items():
                if a["mean_points"] * b["mean_points"] < 0 or significant(a) != significant(b):
                    out.append({"part": part, "test": label, "opus_5_5": b, "opus_5_6": a})
    return out


def join(source: Path, legal: Path, out: Path = OUT) -> dict[str, Any]:
    parts = {part: part_report(part, source, legal, out) for part in SHARDS}
    report = {"status": "exploratory, not registered; AI judge, no human labels", "judge": "Claude Opus 5.6, 2026-12-29",
              "plan_sha256": v1.sha256_file(DOCS / "plan.md"), **parts, "conclusions_changed": changed(parts)}
    (DOCS / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("build", "join"))
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--legal", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.action == "join":
        print(json.dumps(join(args.source, args.legal), ensure_ascii=False, indent=1))
        return 0
    for part in SHARDS:
        key = build(part, args.source, args.legal)
        sizes = [sum(len(u["answers"]) for u in key["units"] if u["shard"] == k) for k in range(SHARDS[part])]
        print(f"{part}: plan {key['plan_sha256'][:8]}, {key['answers']} answers, {len(key['units'])} items, {sum(sizes)} to read {sizes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
