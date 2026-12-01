"""Legal agent, exploratory: a blind judge on the ViBidLQA (Part S) agent answers of MC-114, MC-116 and MC-117
(plan docs/research/legal-agent-vibidlqa-judge-2026-11-28/). Not part of any card's registration.

One unit per item: its ViBidLQA context, question, gold and 12 answers (2 models × DSHF/OMPF/OMPS × draws 1-2) in a
seeded order, with no model, arm, draw or score. The join computes, on judge labels, the registered definitions:
per-model OMPF - DSHF, the interaction iota, P1-P3 and the remaining interaction, beside token-F1 and recall.

  python -m code_benchmark.judge_legal_vibidlqa build [--shards 14]
  python -m code_benchmark.judge_legal_vibidlqa join
  python -m code_benchmark.judge_legal_vibidlqa beside   # added after the join, not in the plan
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
    from code_benchmark import analyze_legal_agent_interaction as ali
    from code_benchmark import analyze_reading_agent as an
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import diagnostic_legal_agent_v2 as l2
    from code_benchmark import judge_reading400 as jr
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_diagnostic_prospective as adp  # type: ignore[no-redef]
    import analyze_legal_agent_interaction as ali  # type: ignore[no-redef]
    import analyze_reading_agent as an  # type: ignore[no-redef]
    import analyze_router_labels as arl  # type: ignore[no-redef]
    import diagnostic_legal_agent_v2 as l2  # type: ignore[no-redef]
    import judge_reading400 as jr  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/research/legal-agent-vibidlqa-judge-2026-11-28/plan.md"
OUT = ROOT / "all_res/diagnostic_legal_agent_omp_prompt/judge_vibidlqa"
SEED = 7
MODELS = ("qwen", "mimo")
ARMS = ("DSHF", "OMPF", "OMPS")
DRAWS = ("1", "2")
CELLS = tuple((m, a, d) for m in MODELS for a in ARMS for d in DRAWS)
# (model, arm) -> score file glob of the card that produced draws 1-2
SOURCES = {("qwen", "DSHF"): "all_res/diagnostic_legal_agent_v2/run/*/scores.jsonl",
           ("qwen", "OMPF"): "all_res/diagnostic_legal_agent_v2/run/*/scores.jsonl",
           ("qwen", "OMPS"): "all_res/diagnostic_legal_agent_omp_prompt/run/qwen3-5-9b-65k-omps/scores.jsonl",
           ("mimo", "DSHF"): "all_res/diagnostic_legal_agent_mimo/run/*/scores.jsonl",
           ("mimo", "OMPF"): "all_res/diagnostic_legal_agent_mimo/run/*/scores.jsonl",
           ("mimo", "OMPS"): "all_res/diagnostic_legal_agent_omp_prompt/run/mimo-v2-6-flash-omps/scores.jsonl"}
CONTROLS = {"interaction_f1_mc116": 11.64, "p3_f1_mc117": -14.74}


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def load_cells(root: Path = ROOT) -> dict[tuple[str, str, str, str], dict[str, Any]]:
    """{(model, arm, draw, item_id): scored Part S row} for the 12 cells, from the registered score files."""
    out: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for (model, arm), pattern in SOURCES.items():
        paths = sorted(glob.glob(str(root / pattern)))
        if len(paths) != 1:
            raise _fail(f"{model} {arm}: expected one score file for {pattern}, found {len(paths)}")
        for line in open(paths[0], encoding="utf-8"):
            row = json.loads(line)
            if row.get("part") != "S":
                continue
            row_arm, draw = str(row["replicate_id"]).split("-r")
            if row_arm == arm and draw in DRAWS:
                key = (model, arm, draw, str(row["item_id"]))
                if key in out:
                    raise _fail(f"{key} appears twice")
                out[key] = row
    return out


def contexts() -> dict[str, tuple[str, str]]:
    """{item_id: (ViBidLQA context, the question the cards sent)} from the registered loader."""
    out: dict[str, tuple[str, str]] = {}
    for split in l2.BIDLQA_SPLITS:
        pairs, _ = l2._split_rows(split)  # noqa: SLF001 - the registered loader, read only
        out.update({item.item_id: (str(row["context"]), str(item.question)) for item, row in pairs})
    return out


def build(shards: int, out: Path = OUT) -> dict[str, Any]:
    cells = load_cells()
    items = sorted({key[3] for key in cells})
    missing = [(m, a, d, i) for i in items for (m, a, d) in CELLS if (m, a, d, i) not in cells]
    if len(items) != 400 or missing:
        raise _fail(f"{len(items)} items; missing cells {missing[:5]}")
    ctx = contexts()
    random.Random(f"{SEED}:legal-judge-order").shuffle(items)
    (out / "shards").mkdir(parents=True, exist_ok=True)
    (out / "labels").mkdir(parents=True, exist_ok=True)
    key_file: dict[str, Any] = {"plan_sha256": v1.sha256_file(PLAN), "shards": shards, "units": []}
    for k in range(shards):
        texts = []
        for item_id in items[k::shards]:
            order = list(CELLS)
            random.Random(f"{SEED}:legal-judge:{item_id}").shuffle(order)
            first = cells[order[0] + (item_id,)]
            jid = v1.sha256_bytes(item_id.encode())[:8]
            context, question = ctx[item_id]
            lines = [f"=== ITEM {jid} ===", "PASSAGE (the law text that holds the gold):", context.strip(), "",
                     f"QUESTION: {question.strip()}", f"GOLD: {str(first['gold_answer']).strip()}"]
            for number, cell in enumerate(order, 1):
                lines += [f"--- ANSWER {number} ---", str(cells[cell + (item_id,)].get("raw_response") or "").strip()
                          or "(empty)"]
            texts.append("\n".join(lines) + "\n")
            key_file["units"].append({"item_id": item_id, "jid": jid, "shard": k, "slots": [list(c) for c in order]})
        (out / "shards" / f"shard_{k:02d}.txt").write_text("\n".join(texts), encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key_file, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return key_file


def join(out: Path = OUT) -> dict[str, Any]:
    key_file = json.loads((out / "key.json").read_text(encoding="utf-8"))
    if key_file["plan_sha256"] != v1.sha256_file(PLAN):
        raise _fail("the plan changed after the shards were built")
    labels = {k: jr.read_labels(out / "labels" / f"shard_{k:02d}.csv", len(CELLS)) for k in range(key_file["shards"])}
    cells = load_cells()
    judged = {}
    for unit in key_file["units"]:
        for slot, (model, arm, draw) in enumerate(unit["slots"], 1):
            label = labels[unit["shard"]].get((unit["jid"], slot))
            if label is None:
                raise _fail(f"shard {unit['shard']} has no label for {unit['jid']} answer {slot}")
            judged[(model, arm, draw, unit["item_id"])] = label
    rows = {m: [] for m in MODELS}
    for (model, arm, draw, item_id), label in judged.items():
        row = cells[(model, arm, draw, item_id)]
        rows[model].append({**row, "dataset_id": "S", "item_id": item_id, "replicate_id": f"{arm}-r{draw}",
                            "judge": float(label["label"])})
    cellmaps = {m: an.cells_of(rows[m]) for m in MODELS}
    keys = sorted({f"S:{i}" for *_, i in judged})
    report: dict[str, Any] = {"plan_sha256": key_file["plan_sha256"], "status": "exploratory, not registered",
                              "answers": len(judged), "items": len(keys), "metrics": {}}
    for metric in ("judge", "token_recall", "token_f1"):
        values = an.test_values(cellmaps, keys, metric)  # H1 qwen OMPF-DSHF, H2 mimo, H3 iota, H4 P3
        p_values = {"P1": an.gap(cellmaps["qwen"], keys, "OMPS", "OMPF", metric),
                    "P2": an.gap(cellmaps["mimo"], keys, "OMPS", "OMPF", metric), "P3": values["H4"]}
        blocks = {"S1_qwen_OMPF_minus_DSHF": values["H1"], "S1_mimo_OMPF_minus_DSHF": values["H2"],
                  "iota": values["H3"], **p_values,
                  "remaining_interaction": an.interaction(cellmaps, keys, "OMPS", "DSHF", metric)}
        diff = {name: arl.difference_block(v, [0.0] * len(v)) for name, v in blocks.items()}
        holm = adp.holm_adjust({name: diff[name]["sign_flip_p"] for name in ("P1", "P2", "P3")})
        report["metrics"][metric] = {
            "arm_means_points": {m: {a: an._pct(statistics.fmean(an.scores(cellmaps[m], keys, a, metric)))  # noqa: SLF001
                                     for a in ARMS} for m in MODELS},
            "tests": {name: {"mean_points": d["mean_points"], "ci95_points": d["ci95_points"], "p": d["sign_flip_p"],
                             **({"p_holm_P1_P3": round(holm[name], 6)} if name in holm else {})}
                      for name, d in diff.items()}}
    f1 = report["metrics"]["token_f1"]["tests"]
    report["controls_against_registered_f1"] = {"iota": (f1["iota"]["mean_points"], CONTROLS["interaction_f1_mc116"]),
                                                "P3": (f1["P3"]["mean_points"], CONTROLS["p3_f1_mc117"])}
    per_cell = {}
    for m in MODELS:
        for a in ARMS:
            pairs = [(float(cells[(m, a, d, i)].get("token_recall") or 0), float(cells[(m, a, d, i)].get("token_f1") or 0),
                      judged[(m, a, d, i)]["label"]) for d in DRAWS for i in (k.split(":", 1)[1] for k in keys)]
            per_cell[f"{m}:{a}"] = {"judge_points": an._pct(statistics.fmean(j for *_, j in pairs)),  # noqa: SLF001
                                    "recall_bias_points": an._pct(statistics.fmean(r - j for r, _, j in pairs)),  # noqa: SLF001
                                    "f1_bias_points": an._pct(statistics.fmean(f - j for _, f, j in pairs)),  # noqa: SLF001
                                    "r_ge_05": jr.confusion([(r >= 0.5, j) for r, _, j in pairs])}
    report["per_cell"] = per_cell
    report["flags"] = {"gold_suspect": sum(lab["gold_suspect"] for lab in judged.values()),
                       "hedge": sum(lab["hedge"] for lab in judged.values())}
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"report sha256 {v1.sha256_file(out / 'report.json')}")
    return report


def judged_labels(out: Path = OUT) -> dict[tuple[str, str, str, str], dict[str, Any]]:
    """{(model, arm, draw, item_id): judge label row} from the shards' label files."""
    key_file = json.loads((out / "key.json").read_text(encoding="utf-8"))
    labels = {k: jr.read_labels(out / "labels" / f"shard_{k:02d}.csv", len(CELLS)) for k in range(key_file["shards"])}
    return {(m, a, d, unit["item_id"]): labels[unit["shard"]][(unit["jid"], slot)]
            for unit in key_file["units"] for slot, (m, a, d) in enumerate(unit["slots"], 1)}


def _omps_attempts(cells: dict[tuple[str, str, str, str], dict[str, Any]]) -> list[dict[str, Any]]:
    """MC-117's OMPS attempts shaped like analyze_legal_agent_interaction's, so its featurizer reads them."""
    manifest, provisions = l2.load_frozen_manifest(), l2.load_provisions()
    out = []
    for (model, arm, draw, item_id), row in cells.items():
        if arm != "OMPS":
            continue
        key = f"{row['dataset_id']}:{item_id}"
        located = provisions[item_id]["provisions"] if manifest["support"].get(key) != "no_provision" else []
        run_dir = ROOT / Path(SOURCES[(model, "OMPS")]).parent
        # "OMPF" selects omp's trajectory reader; the arm is restored after featurizing
        out.append({"model": model, "arm": "OMPF", "draw": draw, "key": key, "run_dir": run_dir, "row": row,
                    "provisions": located, "part": "S", "score": 0.0, "baseline": 0.0})
    return out


def beside(out: Path = OUT) -> dict[str, Any]:
    """Analyses added after the join (not in the plan): the interaction split by reading state on judge labels, the
    paired both-read gap, read rates per arm, and the tests without the items whose gold most judges flagged."""
    judged = judged_labels(out)
    cells = load_cells()
    score = {k: float(v["label"]) for k, v in judged.items()}
    attempts = [a for a in ali.qwen_attempts() + ali.mimo_attempts() if a["part"] == "S"]
    omps = _omps_attempts(cells)
    ali.featurize(attempts + omps)
    for a in omps:
        a["arm"] = "OMPS"
    report: dict[str, Any] = {"status": "exploratory, added after the judge join; not in the plan",
                              "decomposition_token_f1": ali.decomposition(attempts)}
    for a in attempts + omps:
        a["f1"], a["score"] = a["score"], score[(a["model"], a["arm"], a["draw"], a["key"].split(":", 1)[1])]
    report["decomposition_judge"] = ali.decomposition(attempts)
    report["read_state"] = {}
    for a_model in MODELS:
        for arm in ARMS:
            group = [a for a in attempts + omps if a["model"] == a_model and a["arm"] == arm and a["features"]["stage"]]
            read = [a["score"] for a in group if a["features"]["stage"] == "read"]
            other = [a["score"] for a in group if a["features"]["stage"] != "read"]
            report["read_state"][f"{a_model}:{arm}"] = {
                "attempts": len(group), "read_rate_pct": an._pct(len(read) / len(group)),  # noqa: SLF001
                "judge_if_read": an._pct(statistics.fmean(read)), "judge_if_not": an._pct(statistics.fmean(other))}  # noqa: SLF001
    report["both_read"] = {}
    for a_model in MODELS:
        pairs: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
        for a in attempts:
            if a["model"] == a_model:
                pairs.setdefault((a["key"], a["draw"]), {})[a["arm"]] = a
        both = [(k[0], p["OMPF"]["score"] - p["DSHF"]["score"]) for k, p in pairs.items()
                if len(p) == 2 and all(x["features"]["stage"] == "read" for x in p.values())]
        by_item: dict[str, list[float]] = {}
        for item, diff in both:
            by_item.setdefault(item, []).append(diff)
        items = sorted(by_item)
        rng = random.Random(SEED)
        means = []
        for _ in range(2000):
            pick = [d for item in rng.choices(items, k=len(items)) for d in by_item[item]]
            means.append(100 * statistics.fmean(pick))
        means.sort()
        report["both_read"][a_model] = {"pairs": len(both), "items": len(items),
                                        "ompf_minus_dshf_points": an._pct(statistics.fmean(d for _, d in both)),  # noqa: SLF001
                                        "ci95_points": [round(means[50], 2), round(means[1949], 2)]}
    flagged: dict[str, int] = {}
    for (_, _, _, item_id), label in judged.items():
        flagged[item_id] = flagged.get(item_id, 0) + int(label["gold_suspect"])
    suspect = {i for i, n in flagged.items() if n >= len(CELLS) // 2}
    rows = {m: [] for m in MODELS}
    for (m, a, d, item_id), label in judged.items():
        if item_id not in suspect:
            rows[m].append({**cells[(m, a, d, item_id)], "dataset_id": "S", "item_id": item_id,
                            "replicate_id": f"{a}-r{d}", "judge": float(label["label"])})
    cellmaps = {m: an.cells_of(rows[m]) for m in MODELS}
    keys = sorted(cellmaps["qwen"])
    values = an.test_values(cellmaps, keys, "judge")
    blocks = {"S1_qwen_OMPF_minus_DSHF": values["H1"], "S1_mimo_OMPF_minus_DSHF": values["H2"], "iota": values["H3"],
              "P1": an.gap(cellmaps["qwen"], keys, "OMPS", "OMPF", "judge"), "P3": values["H4"],
              "remaining_interaction": an.interaction(cellmaps, keys, "OMPS", "DSHF", "judge")}
    report["without_suspect_gold"] = {
        "rule": f"drop items whose gold >= {len(CELLS) // 2} of {len(CELLS)} answers' judges flagged",
        "items_dropped": len(suspect), "items_kept": len(keys),
        "tests": {name: {k: d[k] for k in ("mean_points", "ci95_points")}
                  for name, d in ((n, arl.difference_block(v, [0.0] * len(v))) for n, v in blocks.items())}}
    report["omps_minus_dshf"] = {}
    for a_model in MODELS:
        full = {m: an.cells_of([{**cells[(m, a, d, i)], "dataset_id": "S", "item_id": i, "replicate_id": f"{a}-r{d}",
                                 "judge": float(lab["label"])} for (m2, a, d, i), lab in judged.items() if m2 == m])
                for m in MODELS}
        all_keys = sorted(full["qwen"])
        report["omps_minus_dshf"][a_model] = {
            metric: {k: d[k] for k in ("mean_points", "ci95_points", "sign_flip_p")}
            for metric, d in ((mt, arl.difference_block(v, [0.0] * len(v))) for mt, v in
                              ((mt, an.gap(full[a_model], all_keys, "OMPS", "DSHF", mt))
                               for mt in ("judge", "token_recall", "token_f1")))}
    (out / "beside.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"beside sha256 {v1.sha256_file(out / 'beside.json')}")
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Legal agent exploratory ViBidLQA judge")
    ap.add_argument("command", choices=("build", "join", "beside"))
    ap.add_argument("--shards", type=int, default=14)
    args = ap.parse_args(argv)
    if args.command == "build":
        key_file = build(args.shards)
        print(f"{len(key_file['units'])} items in {args.shards} shards -> {OUT / 'shards'}")
        return 0
    if args.command == "beside":
        extra = beside()
        print(json.dumps({k: extra[k] for k in ("decomposition_judge", "both_read", "read_state")}, ensure_ascii=False))
        return 0
    report = join()
    print(json.dumps({"judge": report["metrics"]["judge"], "controls": report["controls_against_registered_f1"],
                      "flags": report["flags"]}, ensure_ascii=False)[:3000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
