"""MC-119's registered analysis (plan diagnostic-agent-muse), run once per part after the part's attempts are final.

The item score is the mean over Muse's draws 1-2. Tests, Holm over three within each family (protocol `analysis`):
  legal_M   (246 items, correctness, margin 2.24):  M1 OMPF-DSHF, M2 DSHF-B, M3 OMPS-OMPF
  legal_S   (400 items, token-F1 v3, no margin):     S1 OMPF-DSHF, S2 DSHF-C, S3 OMPS-OMPF
  reading_R (400 items, gold-token recall):          R1 OMPF-DSHF, R2 DSHF-C, R3 OMPS-OMPF
  reading_F1 (400 items, token-F1 v3):               F1 OMPF-DSHF, F2 DSHF-C, F3 OMPS-OMPF
Each: mean per-item difference, 95% percentile bootstrap (2,000, seed 7), two-sided paired sign-flip p (20,000,
seed 7), as MC-112 to MC-118 (analyze_router_labels.difference_block).

Beside, not tested: Qwen's and MiMo's same comparisons on the same items, draws 1-2 (every score file read by its
registered SHA-256: Qwen's legal files through MC-116's protocol, MiMo's MC-116 file, both models' MC-117 OMPS files,
both models' MC-118 files); per item, Muse's (OMPF - DSHF) and (OMPS - OMPF) minus each other model's, with a
bootstrap CI; per arm, the three models' means; per arm, Muse's outcomes, requests, tool calls, tokens and cap hits.

Items an owner's amendment held out (rule `hold_out`) leave every family of their part, and attempts held out
(rule `hold_out_attempts`) leave their arm; the report lists both under `held_out_items`.

From the repo root:
  .venv/bin/python -m code_benchmark.analyze_agent_muse --part legal|reading
"""
from __future__ import annotations

import argparse
import copy
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from code_benchmark import analyze_legal_agent_draws as ad
    from code_benchmark import analyze_legal_agent_mimo as aml
    from code_benchmark import analyze_legal_agent_v2 as alv2
    from code_benchmark import analyze_router_labels as arl
    from code_benchmark import diagnostic_agent_muse as am
    from code_benchmark import diagnostic_legal_agent_draws as ld
    from code_benchmark import diagnostic_prospective as dp
    from code_benchmark import run_agent_muse as rm
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import analyze_legal_agent_draws as ad  # type: ignore[no-redef]
    import analyze_legal_agent_mimo as aml  # type: ignore[no-redef]
    import analyze_legal_agent_v2 as alv2  # type: ignore[no-redef]
    import analyze_router_labels as arl  # type: ignore[no-redef]
    import diagnostic_agent_muse as am  # type: ignore[no-redef]
    import diagnostic_legal_agent_draws as ld  # type: ignore[no-redef]
    import diagnostic_prospective as dp  # type: ignore[no-redef]
    import run_agent_muse as rm  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

PLAN_ID = "diagnostic-agent-muse"
CARD_ID = "MC-119"
REPORT_FILE = "agent_muse_{part}_report.json"
DRAWS = ("1", "2")
ALPHA = 0.05
FAMILIES = {"legal": ("legal_M", "legal_S"), "reading": ("reading_R", "reading_F1")}
FAMILY_SCOPE = {"legal_M": "M", "legal_S": "S", "reading_R": "R", "reading_F1": "R"}
Cells = ad.Cells


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def reference_rows(protocol: dict[str, Any], name: str, root: Path = am.ROOT) -> list[dict[str, Any]]:
    spec = protocol["reference"][name]
    path = root / spec["path"]
    if not path.is_file() or v1.sha256_file(path) != spec["sha256"]:
        raise _fail(f"{spec['card']}'s score file {path} is missing or differs from its registered SHA-256")
    return _read_jsonl(path)


def without(manifest: dict[str, Any], held: set[str], held_attempts: set[str] = frozenset()) -> dict[str, Any]:
    """The manifest with the held-out items removed from its rows and parts, and the held-out attempts from its rows."""
    if not held and not held_attempts:
        return manifest
    out = copy.deepcopy(manifest)
    out["items"] = [row for row in out["items"] if dp.item_key(row["dataset_id"], row["item_id"]) not in held
                    and dp.run_key(row) not in held_attempts]
    if "parts" in out:
        out["parts"] = {part: [key for key in keys if key not in held] for part, keys in out["parts"].items()}
    return out


def scopes(part: str, manifest: dict[str, Any]) -> dict[str, list[str]]:
    """{"M": keys, "S": keys} for the legal part, {"R": keys} for the reading part, in manifest order."""
    if part == "legal":
        return {name: list(keys) for name, keys in manifest["parts"].items()}
    keys = list(dict.fromkeys(dp.item_key(row["dataset_id"], row["item_id"]) for row in manifest["items"]))
    return {"R": keys}


def check_complete(cells: Cells, keys: list[str], arms: tuple[str, ...], label: str) -> None:
    for key in keys:
        missing = [f"{arm}{draw}" for arm in arms for draw in DRAWS if f"{arm}{draw}" not in cells.get(key, {})]
        if missing:
            raise _fail(f"{label} {key} lacks {missing[:4]}")


# ---------------------------------------------------------------- the other models' cells

def other_cells(protocol: dict[str, Any], part: str, root: Path = am.ROOT) -> dict[str, Cells]:
    """{"qwen": cells, "mimo": cells}: every arm of the part, draws 1-2, from the registered score files."""
    if part == "reading":
        mc118 = json.loads((root / protocol["parts"]["reading"]["mc118_manifest"]).read_text(encoding="utf-8"))
        return {model: alv2.load_cells(reference_rows(protocol, f"mc118_scores_{model}", root), mc118)
                for model in ("qwen", "mimo")}
    mimo_protocol = am.mimo_protocol(protocol, root)
    mc116 = json.loads((root / protocol["parts"]["legal"]["mc116_manifest"]).read_text(encoding="utf-8"))
    qwen = aml.qwen_cells(mimo_protocol, mc116, root)
    mimo = alv2.load_cells(reference_rows(protocol, "mc116_scores", root), mc116)
    datasets = sorted(mc116["dataset_counts"])
    for model, cells in (("qwen", qwen), ("mimo", mimo)):
        rows = reference_rows(protocol, f"mc117_scores_{model}", root)
        for dataset_id in datasets:
            alv2.add_rows(cells, rows, ("OMPS",), dataset_id)
    return {"qwen": qwen, "mimo": mimo}


# ---------------------------------------------------------------- beside

def scores(keys: list[str], cells: Cells, arm: str, metric: str) -> list[float]:
    return [ad.item_score(cells[key], arm, metric, DRAWS) for key in keys]


def gap_versus(keys: list[str], muse: Cells, other: Cells, left: str, right: str, metric: str) -> dict[str, Any]:
    """Per item, Muse's left-right gap minus the other model's, draws 1-2: positive when Muse's gap is larger."""
    mine = [a - b for a, b in zip(scores(keys, muse, left, metric), scores(keys, muse, right, metric), strict=True)]
    theirs = [a - b for a, b in zip(scores(keys, other, left, metric), scores(keys, other, right, metric), strict=True)]
    return {"n": len(keys), "muse_gap_points": ad._pct(statistics.fmean(mine)),  # noqa: SLF001
            "other_gap_points": ad._pct(statistics.fmean(theirs)),  # noqa: SLF001
            "muse_minus_other": arl.difference_block(mine, theirs)}


def attempt_profile(rows: list[dict[str, Any]], cap: int) -> dict[str, Any]:
    """MC-116's per-arm profile plus cap hits (largest completion at the cap) and the effort sent."""
    out = aml.attempt_profile(rows)
    for arm, block in out.items():
        mine = [row for row in rows if row.get("arm") == arm]
        block["cap_hits"] = sum(1 for row in mine if row.get("outcome") == "answer_cap"
                                or (isinstance(row.get("max_completion_tokens_used"), int)
                                    and row["max_completion_tokens_used"] >= cap))
        block["refused"] = sum(1 for row in mine if row.get("outcome") == "refused")
        block["effort_sent"] = dict(Counter(str(row.get("reasoning_effort_sent")) for row in mine))
    return out


# ---------------------------------------------------------------- the report

def build_report(part: str, run_dir: Path, root: Path = am.ROOT, protocol: dict[str, Any] | None = None,
                 manifest: dict[str, Any] | None = None, others: dict[str, Cells] | None = None,
                 registration: dict[str, Any] | None = None) -> dict[str, Any]:
    protocol = protocol or am.load_protocol()
    manifest = manifest or am.load_frozen_manifest(part)
    registration = registration if registration is not None else rm.load_registration()
    held, held_attempts = rm.held_out(registration, part), rm.held_out_attempts(registration, part)
    scored = without(manifest, held, held_attempts)
    scores_path = run_dir / "scores.jsonl"
    rows = [row for row in _read_jsonl(scores_path)
            if dp.item_key(row["dataset_id"], row["item_id"]) not in held and dp.run_key(row) not in held_attempts]
    muse = alv2.load_cells(rows, scored)
    keys_by_scope = scopes(part, scored)
    others = other_cells(protocol, part, root) if others is None else others
    plan = protocol["analysis"]["families"]
    out: dict[str, Any] = {"plan_id": PLAN_ID, "card_id": CARD_ID, "part": part,
                           "manifest_sha256": manifest["manifest_sha256"], "scores_sha256": v1.sha256_file(scores_path),
                           "reference_sha256": {name: spec["sha256"] for name, spec in protocol["reference"].items()
                                                if isinstance(spec, dict)},
                           "held_out_items": sorted(held) + sorted(held_attempts), "families": {}}
    beside: dict[str, Any] = {}
    for family in FAMILIES[part]:
        spec = plan[family]
        keys, metric = keys_by_scope[FAMILY_SCOPE[family]], spec["metric"]
        tests = {name: tuple(pair) for name, pair in spec["tests"].items()}
        arms = tuple(dict.fromkeys(arm for pair in tests.values() for arm in pair))
        check_complete(muse, keys, arms, "Muse")
        for model, cells in others.items():
            check_complete(cells, keys, arms, model)
        blocks = ad.questions(keys, muse, {name: list(pair) for name, pair in tests.items()}, metric, DRAWS)
        out["families"][family] = {
            "n_items": len(keys), "metric": metric, "item_score": "mean over Muse's draws 1-2", "questions": blocks,
            "rules": alv2.rules(blocks, {name: list(pair) for name, pair in tests.items()}, ALPHA,
                                spec["margin_points"], list(tests) if spec["margin_points"] else []),
        }
        beside[family] = {
            **{f"{model}_draws_1_2": ad.questions(keys, cells, {n: list(p) for n, p in tests.items()}, metric, DRAWS)
               for model, cells in others.items()},
            **{f"gap_muse_minus_{model}": {f"{left}-{right}": gap_versus(keys, muse, cells, left, right, metric)
                                           for left, right in (("OMPF", "DSHF"), ("OMPS", "OMPF"))}
               for model, cells in others.items()},
            "arm_means_points": {arm: {"muse": ad._pct(statistics.fmean(scores(keys, muse, arm, metric))),  # noqa: SLF001
                                       **{model: ad._pct(statistics.fmean(scores(keys, cells, arm, metric)))  # noqa: SLF001
                                          for model, cells in others.items()}} for arm in arms},
        }
    if part == "legal":
        m_keys = keys_by_scope["M"]
        beside["legal_M"]["by_source"] = {
            source: ad.questions([k for k in m_keys if k.startswith(f"{ld.LEGAL_MC}:") == (source == "legal_mc")],
                                 muse, {n: list(p) for n, p in plan["legal_M"]["tests"].items()}, "correct", DRAWS)
            for source in ("legal_mc", "vmlu_law")}
    beside["attempts"] = attempt_profile(rows, int(protocol["harnesses"]["cap"]))
    out["beside_not_tested"] = beside
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--part", required=True, choices=am.PARTS)
    ap.add_argument("--run-dir", type=Path, default=None, help="default: the part's run directory")
    args = ap.parse_args(argv)
    run_dir = args.run_dir or rm.OUTPUT_ROOT / rm.PROFILE_IDS[args.part]
    report = build_report(args.part, run_dir)
    registered = (rm.load_registration().get("analysis") or {}).get("report_keys")
    if registered and list(report) != registered:
        raise _fail(f"report keys {list(report)} differ from the registered {registered}")
    out = run_dir / "analysis" / REPORT_FILE.format(part=args.part)
    if out.exists():
        raise _fail(f"{out} exists: the registered analysis runs once")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for family, block in report["families"].items():
        for name, rule in block["rules"].items():
            if isinstance(rule, dict):
                print(f"{family} {name}: {rule['left']}-{rule['right']} {rule['mean_points']:+.2f} "
                      f"p_holm={rule['p_holm']:.4f} -> {rule['reading']}")
    print(f"report -> {out} sha256 {v1.sha256_file(out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
