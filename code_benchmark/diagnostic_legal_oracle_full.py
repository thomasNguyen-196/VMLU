"""The governing provision on the whole Legal MC set (openspec change diagnostic-legal-oracle-full; card MC-120).

MC-100 handed Qwen3.5-9B the provision that governs a question (arm O) on 56 of the 134 Legal MC items: all 28 it had
missed and 28 of the 106 it had not. MC-101 ran two BM25 units (arm K) on all 134. This card runs O and fresh B on
all 134, so that the ceiling of retrieval and what BM25 reached refer to the same items.

* Items: the pool of MC-101's frozen manifest.
* Evidence: MC-100's frozen records for its 56 items; for the other 78, provisions located the same way (agents see
  the prompt and the gold and return locations; the text is extracted here, verbatim, from the stored page). The gold
  is used to locate and label evidence, never in a request.

Usage (repo root):
  .venv/bin/python -m code_benchmark.diagnostic_legal_oracle_full worklist
  .venv/bin/python -m code_benchmark.diagnostic_legal_oracle_full page <url> [--article N [--clauses 1 3] [--part X]]
  .venv/bin/python -m code_benchmark.diagnostic_legal_oracle_full check <found_k.jsonl>
  .venv/bin/python -m code_benchmark.diagnostic_legal_oracle_full freeze-evidence
  .venv/bin/python -m code_benchmark.diagnostic_legal_oracle_full manifest [--write]
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from code_benchmark import diagnostic_legal_oracle as lo
    from code_benchmark import diagnostic_legal_retrieval as lr
    from code_benchmark import diagnostic_prospective as dp
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import diagnostic_legal_oracle as lo
    import diagnostic_legal_retrieval as lr
    import diagnostic_prospective as dp
    import vi_multimodel as v1

ROOT = dp.ROOT
DATA_DIR = ROOT / "data" / "diagnostic_legal_oracle_full"
PROTOCOL_PATH = DATA_DIR / "protocol.json"
EVIDENCE_PATH = DATA_DIR / "oracle_evidence_v1.jsonl"  # the 78 new items; MC-100's file holds the other 56
MANIFEST_PATH = DATA_DIR / "manifest_v1.json"
REGISTRATION_PATH = DATA_DIR / "registration.json"
WORK_ROOT = ROOT / "all_res" / "diagnostic_legal_oracle_full"
SOURCES_DIR = WORK_ROOT / "sources"
EVIDENCE_DIR = WORK_ROOT / "evidence"
PROTOCOL_ID = "vmlu-diagnostic-legal-oracle-full"
PHASE = "legal-oracle-full"
DATASET = lo.DATASET
ARMS = ("B", "O")
BATCHES = 6


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def load_protocol(path: Path = PROTOCOL_PATH) -> dict[str, Any]:
    protocol = lo._read_json(path, "legal-oracle-full protocol")  # noqa: SLF001 - same package
    if protocol.get("protocol_id") != PROTOCOL_ID or protocol.get("protocol_version") != 1:
        raise _fail("unsupported legal-oracle-full protocol id/version")
    if protocol.get("dataset") != DATASET or set(protocol.get("arms", {})) != set(ARMS) or protocol.get("draws") != 2:
        raise _fail(f"the legal-oracle-full protocol runs arms {list(ARMS)} on two draws of {DATASET}")
    return protocol


# ---------------------------------------------------------------- items and MC-100

def _registered(manifest: dict[str, Any], registration_path: Path, card: str) -> dict[str, Any]:
    """`manifest`, checked against its own hash and the one its card registered."""
    frozen = lo._read_json(registration_path, f"{card} registration")["frozen"]  # noqa: SLF001
    unhashed = {key: value for key, value in manifest.items() if key != "manifest_sha256"}
    if not (manifest.get("manifest_sha256") == frozen["manifest_sha256"]
            == v1.sha256_bytes(v1.canonical_json(unhashed))):
        raise _fail(f"the {card} manifest differs from its registration")
    return frozen


def load_pool(protocol: dict[str, Any]) -> dict[str, Any]:
    """{"pool", "strata", "new", "mc100"}: MC-101's 134 items, MC-100's strata among them, the 78 others in id order,
    and MC-100's evidence records; each frozen file checked against what its card registered."""
    mc101, mc100 = lr.load_frozen_manifest(), lo.load_frozen_manifest()
    _registered(mc101, lr.REGISTRATION_PATH, "MC-101")
    frozen = _registered(mc100, lo.REGISTRATION_PATH, "MC-100")
    if v1.sha256_file(lo.EVIDENCE_PATH) != frozen["evidence_sha256"]:
        raise _fail("the MC-100 oracle evidence differs from its registration")
    if mc101["strata"] != mc100["strata"]:
        raise _fail("MC-100's and MC-101's strata differ")
    pool, strata = sorted(mc101["pool"]), mc100["strata"]
    selected = {item for items in strata.values() for item in items}
    new = [item for item in pool if item not in selected]
    sizes = protocol["pool"]
    if (len(pool), len(selected), len(new)) != (sizes["size"], sizes["mc100_items"], sizes["new_items"]):
        raise _fail(f"pool sizes {len(pool)}/{len(selected)}/{len(new)} differ from the protocol")
    return {"pool": pool, "strata": strata, "new": new, "mc100": lo.load_evidence(lo.EVIDENCE_PATH, strata)}


def batches(new: list[str], count: int = BATCHES) -> list[list[str]]:
    """The new items in id order, cut into contiguous batches of equal size (the last may be shorter)."""
    size = -(-len(new) // count)
    return [new[start:start + size] for start in range(0, len(new), size)]


# ---------------------------------------------------------------- evidence of the new items

def page_summary(page: str) -> str:
    title = re.search(r"<title[^>]*>(.*?)</title>", page, re.IGNORECASE | re.DOTALL)
    lines = [f"title: {' '.join((title.group(1) if title else '?').split())}"]
    for number, text in lo.page_articles(page).items():
        lines.append(f"Điều {number} [{len(text)}]: {text.splitlines()[0][:150]}")
    return "\n".join(lines)


def chapter_locator(locator: str) -> str:
    """MC-100's reader names every `part` an attached document. A chapter heading of the document itself (used where
    the page marks up no articles) is not one: "Chương iii kèm theo, Điều 44" reads "Chương III, Điều 44"."""
    return re.sub(r"^Chương ([ivxlc]+) kèm theo, ", lambda m: f"Chương {m.group(1).upper()}, ", locator)


def build_evidence(rows: list[dict[str, Any]], new: list[str], protocol: dict[str, Any],
                   sources_dir: Path = SOURCES_DIR) -> list[dict[str, Any]]:
    """One record per new item, in item-id order, built by MC-100's code from the located rows."""
    records = lo.build_evidence(rows, {"new": new}, sources_dir=sources_dir,
                                max_provisions=protocol["evidence"]["max_provisions"],
                                max_chars=protocol["evidence"]["max_article_chars"])
    return [{**record, "provisions": [{**p, "locator": chapter_locator(p["locator"])} for p in record["provisions"]]}
            for record in records]


def load_found(paths: list[Path]) -> list[dict[str, Any]]:
    rows = []
    for path in paths:
        batch = path.stem.rsplit("_", 1)[-1]
        rows += [{**row, "located_by": f"mc120-agent-batch-{batch}"}
                 for row in lo._read_jsonl(path, "located rows")]  # noqa: SLF001
    return rows


def all_evidence(pool: dict[str, Any], path: Path = EVIDENCE_PATH) -> dict[str, dict[str, Any]]:
    """{item_id: record} over the 134 items: MC-100's frozen records and this card's."""
    return {**pool["mc100"], **lo.load_evidence(path, {"new": pool["new"]})}


# ---------------------------------------------------------------- manifest

def build_manifest(protocol_path: Path = PROTOCOL_PATH, evidence_path: Path = EVIDENCE_PATH
                   ) -> tuple[dict[str, Any], dict[str, v1.EvalItem]]:
    """(manifest, rebuilt run-key map), self-hashed. Item-major: item, draw, arm; O only for items with evidence."""
    protocol = load_protocol(protocol_path)
    pool = load_pool(protocol)
    evidence = all_evidence(pool, evidence_path)
    templates, frozen = dp.load_templates(), lo.legal_items()
    items: list[v1.EvalItem] = []
    for item_id in pool["pool"]:
        base, provisions = frozen[item_id], evidence[item_id]["provisions"]
        prompts = {"B": base.prompt}
        if provisions:
            prompts["O"] = dp.build_arm_prompt(base, "O", templates, provisions)
        for draw in range(1, protocol["draws"] + 1):
            for arm in ARMS:
                if arm in prompts:
                    items.append(dataclasses.replace(base, replicate_id=f"{arm}-r{draw}", prompt=prompts[arm]))
    rebuilt = {item.run_key: item for item in items}
    if len(rebuilt) != len(items):
        raise _fail("duplicate legal-oracle-full run keys")
    manifest: dict[str, Any] = {
        "protocol_id": PROTOCOL_ID, "protocol_version": 1, "phase": PHASE,
        "legal_oracle_full_protocol_sha256": v1.sha256_file(protocol_path),
        "campaign_protocol_sha256": v1.sha256_file(dp.PROTOCOL_PATH),
        "prompt_templates_sha256": v1.sha256_file(dp.TEMPLATES_PATH),
        "mc100_evidence_sha256": v1.sha256_file(lo.EVIDENCE_PATH),
        "evidence_sha256": v1.sha256_file(evidence_path),
        "pool": pool["pool"], "strata": {**pool["strata"], "new": pool["new"]},
        "support": {item_id: evidence[item_id]["support"] for item_id in pool["pool"]},
        "n": len(items), "item_count": len(pool["pool"]), "dataset_counts": {DATASET: len(pool["pool"])},
        "arm_counts": dict(sorted(Counter(dp.arm_of_replicate(item.replicate_id) for item in items).items())),
        "items": [v1.manifest_item(item) for item in items],
    }
    manifest["manifest_sha256"] = v1.sha256_bytes(v1.canonical_json(manifest))
    return manifest, rebuilt


def load_frozen_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    return lo._read_json(path, "frozen legal-oracle-full manifest")  # noqa: SLF001


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The governing provision on the whole Legal MC set (offline helpers).")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("worklist", help="write the agents' batches, with gold, under all_res/")
    page = sub.add_parser("page", help="store a hethongphapluat.com page once and print its articles")
    page.add_argument("url")
    page.add_argument("--article")
    page.add_argument("--clauses", nargs="*", default=[])
    page.add_argument("--part")
    check = sub.add_parser("check", help="extract every provision an agent located, as the build will")
    check.add_argument("found", type=Path)
    sub.add_parser("freeze-evidence", help="build and freeze the evidence of the new items from found_*.jsonl")
    manifest = sub.add_parser("manifest", help="build the manifest and compare it with the frozen one")
    manifest.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    if args.command == "page":
        lr.store_page(args.url, SOURCES_DIR)
        text = lo.stored_page(args.url, SOURCES_DIR)
        if args.article:
            locator, body = lo.provision_text(text, args.article, args.clauses, 6000, args.part)
            print(f"{locator} [{len(body)} characters]\n{body}")
        else:
            print(page_summary(text))
        return 0
    protocol = load_protocol()
    pool = load_pool(protocol)
    if args.command == "worklist":
        items = lo.legal_items()
        EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
        for number, ids in enumerate(batches(pool["new"]), 1):
            rows = [{"item_id": i, "prompt": items[i].prompt, "gold": items[i].gold_answer} for i in ids]
            path = EVIDENCE_DIR / f"batch_{number}.json"
            path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"batch {number}: {len(rows)} items -> {path}")
    elif args.command == "check":
        rows = load_found([args.found])
        records = build_evidence(rows, sorted(row["item_id"] for row in rows), protocol)
        for record in records:
            print(record["item_id"], record["support"],
                  "; ".join(f"{p['doc_id']} {p['locator']} [{len(p['text'])}]" for p in record["provisions"]) or "-")
        print(f"ok: {len(records)} records {dict(Counter(record['support'] for record in records))}")
    elif args.command == "freeze-evidence":
        if EVIDENCE_PATH.exists():
            raise _fail(f"{EVIDENCE_PATH} is frozen; delete it deliberately to rebuild")
        records = build_evidence(load_found(sorted(EVIDENCE_DIR.glob("found_*.jsonl"))), pool["new"], protocol)
        v1.write_jsonl_atomic(EVIDENCE_PATH, records)
        lo.load_evidence(EVIDENCE_PATH, {"new": pool["new"]})
        print(f"records={len(records)} support={dict(Counter(record['support'] for record in records))}")
        print(f"frozen -> {EVIDENCE_PATH} sha256={v1.sha256_file(EVIDENCE_PATH)}")
    else:
        built, _ = build_manifest()
        print(f"legal-oracle-full manifest {built['manifest_sha256']}: {built['n']} attempts {built['arm_counts']}")
        if args.write:
            if MANIFEST_PATH.exists():
                raise _fail(f"{MANIFEST_PATH} is frozen; delete it deliberately to rebuild")
            MANIFEST_PATH.write_text(json.dumps(built, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"frozen -> {MANIFEST_PATH}")
        elif MANIFEST_PATH.exists():
            same = load_frozen_manifest() == built
            print(f"frozen manifest {'matches' if same else 'DIFFERS'}")
            return 0 if same else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
