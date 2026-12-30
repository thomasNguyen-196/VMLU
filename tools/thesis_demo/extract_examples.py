#!/usr/bin/env python3
"""Freeze the real logged items the thesis demo page replays into examples.json.

Offline; sends no request. Every item is copied from a finished run, nothing is written by hand except the choice of
items, which is illustrative and is labelled so on the page. The run folders are archived, so extract these first from
../vmlu_all_res_archives into one folder and pass it as --source:

    diagnostic_router_loop    self_loop/*/{scores,predictions}.jsonl
    diagnostic_router_v2, _v3 heldout/*/scores.jsonl
    diagnostic_prospective    wide/*/scores.jsonl
    diagnostic_legal_agent_v2, diagnostic_legal_agent_mimo
                              run/*/{scores,predictions}.jsonl and run/*/attempts/*45-0002_{DSHF,OMPF}-r1/

    .venv/bin/python tools/thesis_demo/extract_examples.py --source DIR
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from code_benchmark import diagnostic_self_loop as sl  # noqa: E402
from code_benchmark import harness_flow as hf  # noqa: E402

OUT = Path(__file__).with_name("examples.json")
QWEN, MIMO = "qwen3-5-9b-65k-prospective", "mimo-v2-6-flash"
LOOP_ITEMS = ("22-0004", "25-0003", "49-0004", "46-0001", "49-0002")
AGENT_ITEM = "45-0002"
LEGAL_ITEM = "LG-0136"
# (dataset, item): answers of Qwen asked directly that exact match calls wrong, except the last one
JUDGE_ITEMS = (("vi-drop-200", "8250"), ("vi-drop-200", "7429"), ("bidlqa-test", "BIDLQA-T-0158"),
               ("vi-drop-200", "301"), ("vi-squad-200", "2805"), ("bidlqa-test", "BIDLQA-T-0167"))
JUDGE_DIRS = ("mimo_cot_judge_20261229", "mimo_cot_judge_20261229/redraw", "reading_by_meaning_20261229/part1")


def fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def one(source: Path, pattern: str) -> Path:
    found = sorted(source.glob(pattern))
    if len(found) != 1:
        raise fail(f"expected one {pattern} under {source}, found {len(found)}")
    return found[0]


def question_of(prompt: str) -> tuple[str, list[str]]:
    """Question and options from a multiple-choice prompt (the text after the instruction line)."""
    body = prompt.split("\n", 1)[1].split("\nĐáp án:")[0].strip()
    parts = re.split(r"\n(?=[A-E]\. )", body)
    return parts[0].strip(), [p.strip() for p in parts[1:]]


def loop_items(source: Path) -> list[dict[str, Any]]:
    base = f"diagnostic_router_loop/self_loop/{QWEN}"
    scores: dict[str, dict[str, Any]] = {}
    texts: dict[str, dict[str, Any]] = {}
    for store, name in ((scores, "scores"), (texts, "predictions")):
        for r in rows(source / base / f"{name}.jsonl"):
            if r["dataset_id"] == sl.VMLU and r["item_id"] in LOOP_ITEMS:
                store.setdefault(r["item_id"], {})[r["replicate_id"]] = r
    out = []
    for item in LOOP_ITEMS:
        s, t = scores[item], texts[item]
        question, options = question_of(t["S-r1"]["raw_prompt"])
        direct = s["B-r1"]
        cot = [s[k]["prediction"] or "" for k in ("S-r1", "S-r2", "S-r3")]
        final, rounds = sl.loop_qwen(direct["prediction"], direct["confidence"], cot, 0.8)
        out.append({"id": item, "question": question, "options": options, "gold": direct["gold_answer"],
                    "direct": direct["prediction"], "confidence": direct["confidence"], "probs": direct["letter_probs"],
                    "cot": cot, "cot_text": [t[k]["raw_response"].strip() for k in ("S-r1", "S-r2", "S-r3")],
                    "tokens": [s[k]["total_tokens"] for k in ("B-r1", "S-r1", "S-r2", "S-r3")],
                    "final": final, "rounds": rounds})
    return out


def loop_check(source: Path) -> dict[str, Any]:
    """The loop replayed on all 603 items, to prove the page's replay rule is the registered one."""
    out = {}
    for student, profile in (("qwen", QWEN), ("mimo", MIMO)):
        items: dict[Any, dict[str, Any]] = {}
        for r in rows(source / f"diagnostic_router_loop/self_loop/{profile}/scores.jsonl"):
            if "correct" in r:
                items.setdefault((r["dataset_id"], r["item_id"]), {})[r["replicate_id"]] = r
        right = 0
        for it in items.values():
            said = {k: it.get(k, {}).get("prediction") or "" for k in ("B-r1", "B-r2", "S-r1", "S-r2", "S-r3")}
            cot = [said[k] for k in ("S-r1", "S-r2", "S-r3")]
            final = (sl.loop_qwen(said["B-r1"], it["B-r1"].get("confidence"), cot, 0.8) if student == "qwen"
                     else sl.loop_mimo(said["B-r1"], said["B-r2"], cot))[0]
            right += final == next(iter(it.values()))["gold_answer"]
        out[student] = {"n": len(items), "right": right, "accuracy": round(100 * right / len(items), 2)}
    return out


def threshold_curve(source: Path) -> dict[str, Any]:
    """Two-round loop on the 660 design items for every threshold, by the function that chose 0.80."""
    path = ROOT / "all_res/ollama_result/Qwen3_5-9B-65K/mc_calibration_items_vmlu_mqa_all_gold_Qwen3_5-9B-65K-cal.csv"
    with path.open(encoding="utf-8") as handle:
        calibration = {r["id"]: r for r in csv.DictReader(handle)}
    cot = {r["item_id"]: r["correct"] for v in ("v2", "v3")
           for r in rows(source / f"diagnostic_router_{v}/heldout/{QWEN}/scores.jsonl")
           if r["dataset_id"] == "vi-multimodel-v1-vmlu-valid" and r["replicate_id"] == "S-r1"}
    data = [(float(calibration[i]["confidence"]) if calibration[i]["confidence"] else None,
             int(calibration[i]["correct"]), cot[i]) for i in sorted(cot) if i in calibration]
    chosen = sl.threshold_from_design(data)
    if len(data) != 660 or chosen["threshold"] != 0.8:
        raise fail("the design data do not reproduce the registered threshold")
    points = []
    for step in range(0, 21):
        limit = step / 20
        unsure = [c is None or c < limit for c, _, _ in data]
        points.append({"t": limit, "asked": round(100 * sum(unsure) / 660, 1),
                       "accuracy": round(100 * sum(s if u else b for (_, b, s), u in zip(data, unsure, strict=True)) / 660, 2),
                       "fixed": sum(u and s > b for (_, b, s), u in zip(data, unsure, strict=True)),
                       "broken": sum(u and s < b for (_, b, s), u in zip(data, unsure, strict=True))})
    return {"n": 660, "chosen": chosen, "direct": round(100 * sum(b for _, b, _ in data) / 660, 2), "points": points}


def judge_items(source: Path) -> list[dict[str, Any]]:
    answers = {(r["dataset_id"].removeprefix("vi-multimodel-v1-"), r["item_id"]): r
               for r in rows(one(source, f"diagnostic_prospective/wide/{QWEN}/scores.jsonl"))
               if r["replicate_id"] == "B-r1" and "token_f1" in r}
    labels = {}
    for name in JUDGE_DIRS:
        base = ROOT / "all_res" / name
        units: dict[str, str] = {}
        for path in [*base.glob("shards/*"), *base.glob("units.txt")]:
            parts = re.split(r"^=== (\S+) ===$", path.read_text(encoding="utf-8"), flags=re.M)
            units.update(zip(parts[1::2], parts[2::2], strict=True))
        said = {r["unit_id"]: r for path in [*base.glob("labels/*.jsonl"), *base.glob("labels.jsonl")] for r in rows(path)}
        for unit in json.loads((base / "key.json").read_text(encoding="utf-8"))["units"]:
            m = re.search(r"question: (.*?)\nreference_answer: (.*?)\ncandidate_answer: (.*)", units.get(unit["unit_id"], ""), re.S)
            if m and unit["unit_id"] in said:
                key = (unit["item_key"].split(":")[0].removeprefix("vi-multimodel-v1-"), unit["item_key"].split(":")[1])
                labels[(*key, m[3].strip())] = (said[unit["unit_id"]]["label"], m[1].strip(), m[2].strip())
    out = []
    for key in JUDGE_ITEMS:
        row = answers[key]
        label, question, gold = labels[(*key, row["raw_response"].strip())]
        out.append({"dataset": key[0], "id": key[1], "question": question, "gold": gold, "answer": row["raw_response"].strip(),
                    "em": int(row["em"]), "f1": round(100 * row["token_f1"]), "label": label})
    return out


def agent_traces(source: Path) -> dict[str, Any]:
    out: dict[str, Any] = {"id": AGENT_ITEM, "runs": []}
    for model, folder in (("qwen", "diagnostic_legal_agent_v2"), ("mimo", "diagnostic_legal_agent_mimo")):
        base = one(source, f"{folder}/run/*")
        said = {r["replicate_id"]: r for r in rows(base / "predictions.jsonl") if r["item_id"] == AGENT_ITEM}
        scored = {r["replicate_id"]: r for r in rows(base / "scores.jsonl") if r["item_id"] == AGENT_ITEM}
        if "question" not in out:
            prompt = said["B-r1"]["raw_prompt"]
            out["question"], out["options"] = question_of(prompt)
            out["gold"] = scored["B-r1"]["gold_answer"]
        for arm, harness in (("DSHF-r1", "dsh"), ("OMPF-r1", "omp")):
            flow = hf.attempt_flow(one(base, f"attempts/*{AGENT_ITEM}_{arm}/*/events.jsonl").parent, harness)
            steps = []
            for s in flow.steps:
                if s["kind"] == "call":
                    path = (s.get("path") or "").replace("/work/van-ban-phap-luat", "").strip("/")
                    steps.append({"k": s["tool"], "q": s.get("pattern"), "f": path or None, "o": s.get("offset"), "l": s.get("limit")})
                elif s["kind"] == "result":
                    steps.append({"k": "result", "of": s["tool"], "chars": s["chars"], "empty": s.get("empty", False),
                                  "matches": s.get("matches"), "files": s.get("files"), "shown": s.get("shown")})
            row = scored[arm]
            out["runs"].append({"model": model, "harness": harness, "steps": steps, "answer": row["raw_response"].strip(),
                                "letter": row["prediction"], "correct": row["correct"], "tokens": row["total_tokens"],
                                "direct": [scored[k]["prediction"] for k in ("B-r1", "B-r2")]})
    return out


def legal_item() -> dict[str, Any]:
    base = ROOT / f"all_res/diagnostic_legal_oracle_full/run/{QWEN}"
    said = {r["replicate_id"]: r for r in rows(base / "predictions.jsonl") if r["item_id"] == LEGAL_ITEM}
    scored = {r["replicate_id"]: r for r in rows(base / "scores.jsonl") if r["item_id"] == LEGAL_ITEM}
    evidence, asked = said["O-r1"]["raw_prompt"].split("\n\nChỉ đưa ra chữ cái", 1)
    question, options = question_of(asked)
    return {"id": LEGAL_ITEM, "question": question, "options": options, "gold": scored["O-r1"]["gold_answer"],
            "evidence": evidence.split("\n", 1)[1], "direct": [scored[k]["prediction"] for k in ("B-r1", "B-r2")],
            "with_law": [scored[k]["prediction"] for k in ("O-r1", "O-r2")]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Freeze the logged items replayed by the thesis demo page.")
    ap.add_argument("--source", type=Path, required=True)
    args = ap.parse_args()
    out = {"loop": loop_items(args.source), "loop_check": loop_check(args.source), "threshold": threshold_curve(args.source),
           "judge": judge_items(args.source), "agent": agent_traces(args.source), "legal": legal_item()}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT}: loop {out['loop_check']}, threshold {out['threshold']['chosen']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
