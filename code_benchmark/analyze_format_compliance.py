"""Format compliance of the main-v1 baseline answers (MC-53 to MC-56): the share of answers written in the format the
prompt asked for, per model and dataset. Descriptive and offline: it reads the recorded answers and sends no request.

Rules, fixed on 22/12/2026 before any count was made:
* Multiple choice (VMLU valid, Legal MC, Legal NLI). The prompt says "Chỉ đưa ra chữ cái đứng trước câu trả lời
  đúng". An answer complies when nothing but one letter A-E is left once whitespace, *, _, `, brackets, full stops and
  colons are removed. This is `explore_legal_agent_omp_prompt.lone_letter`, the rule behind chapter 5's format share.
* Reading (Vi-SQuAD, Vi-DROP, ViBidLQA test). The prompt asks for "một cụm từ hoặc số ngắn gọn". An answer complies
  when, with *, _ and ` removed, it is one non-empty line of at most gold + SLACK syllables, counted with tokenize_vi
  (the token-F1 tokenizer). SLACK is 5; the output also reports 10 as a sensitivity check.

Usage (repo root): .venv/bin/python -m code_benchmark.analyze_format_compliance [--out PATH]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

try:
    from code_benchmark.explore_legal_agent_omp_prompt import lone_letter
    from code_benchmark.vi_multimodel import tokenize_vi
except ImportError:  # run from code_benchmark/
    from explore_legal_agent_omp_prompt import lone_letter  # type: ignore[no-redef]
    from vi_multimodel import tokenize_vi  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "all_res" / "vi_multimodel_v1" / "main"
OUT = ROOT / "docs" / "research" / "format-compliance-main-v1-2026-12-22.json"
PROFILES = ("muse-spark-1-3-contributor", "mimo-v2-6-flash", "mimo-v2-5", "qwen3-5-9b-65k")
MC = ("vi-multimodel-v1-vmlu-valid", "vi-multimodel-v1-legal-mc-146", "vi-multimodel-v1-legal-nli-150")
READING = ("vi-multimodel-v1-vi-squad-200", "vi-multimodel-v1-vi-drop-200", "vi-multimodel-v1-bidlqa-test")
EXPECTED_N = {"vi-multimodel-v1-vmlu-valid": 744, "vi-multimodel-v1-legal-mc-146": 146,
              "vi-multimodel-v1-legal-nli-150": 150, "vi-multimodel-v1-vi-squad-200": 200,
              "vi-multimodel-v1-vi-drop-200": 200, "vi-multimodel-v1-bidlqa-test": 603}
SLACK, SENSITIVITY_SLACK = 5, 10


def reading_complies(raw: str, gold: str, slack: int) -> bool:
    text = "".join(ch for ch in (raw or "") if ch not in "*_`").strip()
    return bool(text) and "\n" not in text and len(tokenize_vi(text)) <= len(tokenize_vi(gold)) + slack


def mc_complies(raw: str) -> bool:
    return lone_letter(raw or "") is not None


def count(profile: str) -> tuple[dict, str]:
    path = MAIN / profile / "scores.jsonl"
    data = path.read_bytes()
    rows = [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]
    cells = {}
    for dataset in MC + READING:
        items = [r for r in rows if r["dataset_id"] == dataset]
        if len(items) != EXPECTED_N[dataset] or len({r["item_id"] for r in items}) != len(items):
            raise SystemExit(f"Error: {profile} {dataset} has {len(items)} rows, expected {EXPECTED_N[dataset]}")
        if dataset in MC:
            ok = sum(mc_complies(r.get("raw_response")) for r in items)
            loose = ok
        else:
            ok = sum(reading_complies(r.get("raw_response"), r["gold_answer"], SLACK) for r in items)
            loose = sum(reading_complies(r.get("raw_response"), r["gold_answer"], SENSITIVITY_SLACK) for r in items)
        cells[dataset] = {"n": len(items), "compliant": ok, "pct": round(100 * ok / len(items), 1),
                          "pct_slack_10": round(100 * loose / len(items), 1)}
    return cells, hashlib.sha256(data).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    result = {"schema_version": 1, "source": "main-v1 baseline, MC-53 to MC-56 (scores.jsonl per profile)",
              "rules": {"multiple_choice": "lone_letter: only one letter A-E after removing whitespace, *, _, `, "
                                           "brackets, full stops and colons",
                        "reading": f"one non-empty line after removing *, _ and `, at most gold + {SLACK} syllables "
                                   "(tokenize_vi); pct_slack_10 allows gold + 10"},
              "profiles": {}, "inputs_sha256": {}}
    for profile in PROFILES:
        cells, sha = count(profile)
        result["profiles"][profile] = cells
        result["inputs_sha256"][profile] = sha
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    width = max(len(d) for d in MC + READING) - len("vi-multimodel-v1-")
    print(f"{'dataset':<{width}}  " + "  ".join(f"{p[:12]:>12}" for p in PROFILES))
    for dataset in MC + READING:
        name = dataset.replace("vi-multimodel-v1-", "")
        print(f"{name:<{width}}  " + "  ".join(
            f"{result['profiles'][p][dataset]['pct']:>5.1f} ({result['profiles'][p][dataset]['pct_slack_10']:>5.1f})"
            for p in PROFILES))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
