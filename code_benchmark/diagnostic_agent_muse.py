"""MC-119 inputs (openspec change diagnostic-agent-muse), offline: the protocol, Muse Spark 1.3's harness
specifications and the manifests of its two parts.

* Legal part: MC-116's arms (DSHF, OMPF, B on Part M; DSHF, OMPF, C on Part S) plus MC-117's OMPS on MC-115's 646
  items, draws 1 and 2. The tasks are copied, not rebuilt: MC-116's and MC-117's builders run on their own frozen
  protocols, each result must equal its frozen manifest file, and the attempts are merged item-major (per item, draw 1
  then draw 2, arms DSHF, OMPF, OMPS, then the part's baseline).
* Reading part: MC-118's manifest (DSHF, OMPF, OMPS, C, O on Reading-400, draws 1 and 2), rebuilt with MC-118's builder
  and required to equal its frozen file; rows and order unchanged.

The harness specifications are MC-116's (MC-112's dsh and MC-113's omp protocols with MiMo's route) with only the
model route replaced: MC-119's dsh profile and omp configuration (each read by its SHA-256), omp's model argument, the
response-model pin and the system-prompt pins. OMPS is OMPF with `--system-prompt <dsh's system prompt for Muse>`,
read from a file by its SHA-256 (MC-117's construction). The reading part also sets omp's `--cwd` to MC-118's work
directory. Reasoning effort is not in these specifications: the effort relay of `run_agent_muse` adds it to every
forwarded request.

From the repo root:
  .venv/bin/python -m code_benchmark.diagnostic_agent_muse manifest --part legal|reading          # build, print counts
  .venv/bin/python -m code_benchmark.diagnostic_agent_muse manifest --part legal|reading --write  # freeze it
"""
from __future__ import annotations

import argparse
import copy
import json
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from code_benchmark import diagnostic_legal_agent as la
    from code_benchmark import diagnostic_legal_agent_draws as ld
    from code_benchmark import diagnostic_legal_agent_mimo as lm
    from code_benchmark import diagnostic_legal_agent_omp_prompt as lp
    from code_benchmark import diagnostic_prospective as dp
    from code_benchmark import diagnostic_reading_agent as ra
    from code_benchmark import vi_multimodel as v1
except ImportError:  # executed from code_benchmark/
    import diagnostic_legal_agent as la  # type: ignore[no-redef]
    import diagnostic_legal_agent_draws as ld  # type: ignore[no-redef]
    import diagnostic_legal_agent_mimo as lm  # type: ignore[no-redef]
    import diagnostic_legal_agent_omp_prompt as lp  # type: ignore[no-redef]
    import diagnostic_prospective as dp  # type: ignore[no-redef]
    import diagnostic_reading_agent as ra  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]

ROOT = la.ROOT
DATA_DIR = ROOT / "data" / "diagnostic_agent_muse"
WORK_ROOT = ROOT / "all_res" / "diagnostic_agent_muse"
PROTOCOL_PATH = DATA_DIR / "protocol.json"
REGISTRATION_PATH = DATA_DIR / "registration.json"
MANIFEST_PATHS = {"legal": DATA_DIR / "manifest_legal_v1.json", "reading": DATA_DIR / "manifest_reading_v1.json"}
PROTOCOL_ID = "vmlu-diagnostic-agent-muse"
PHASES = {"legal": "agent-muse-legal", "reading": "agent-muse-reading"}
PARTS = ("legal", "reading")
DRAWS = (1, 2)
LEGAL_ARMS = {"M": ("DSHF", "OMPF", "OMPS", "B"), "S": ("DSHF", "OMPF", "OMPS", "C")}
READING_ARMS = ra.ARMS  # DSHF, OMPF, OMPS, C, O
MODEL_ID = "muse-spark-1.3-contributor"
MODEL_REF = f"zengo/{MODEL_ID}"
MIMO_REF = f"zengo/{lm.MODEL_ID}"
EFFORT = "xhigh"
SYSTEM_PROMPT_FLAG = lp.SYSTEM_PROMPT_FLAG
PIN_KEYS = ("dsh_system_sha256", "ompf_system_sha256", "omps_system_sha256")
PROTOCOL_KEYS = ("protocol_id", "protocol_version", "change", "purpose", "model", "draws", "parts", "harnesses",
                 "relay", "direct", "refusal_guard", "operational", "smoke", "reference", "scoring", "analysis")


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def _sha_checked(path: Path, sha256: str | None, label: str) -> str:
    if not sha256 or not path.is_file() or v1.sha256_file(path) != sha256:
        raise _fail(f"{label} {path} is missing or differs from its registered SHA-256")
    return sha256


# ---------------------------------------------------------------- protocol

def load_protocol(path: Path = PROTOCOL_PATH) -> dict[str, Any]:
    protocol = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(protocol, dict) or set(protocol) != set(PROTOCOL_KEYS):
        raise _fail(f"the agent-muse protocol must have exactly the keys {list(PROTOCOL_KEYS)}")
    if (protocol["protocol_id"], protocol["protocol_version"]) != (PROTOCOL_ID, 1):
        raise _fail("unsupported agent-muse protocol id or version")
    if protocol["model"]["model_id"] != MODEL_ID or protocol["model"]["reasoning_effort"] != EFFORT:
        raise _fail(f"the agent-muse protocol must run {MODEL_ID} at reasoning effort {EFFORT}")
    if tuple(protocol["draws"]) != DRAWS or tuple(protocol["parts"]) != PARTS:
        raise _fail(f"the agent-muse protocol must run parts {PARTS} at draws {DRAWS}")
    legal = {part: tuple(arms) for part, arms in protocol["parts"]["legal"]["arms"].items()}
    if legal != LEGAL_ARMS or tuple(protocol["parts"]["reading"]["arms"]) != READING_ARMS:
        raise _fail(f"the agent-muse protocol must run {LEGAL_ARMS} (legal) and {READING_ARMS} (reading)")
    if set(protocol["harnesses"]["pins"]) != set(PIN_KEYS):
        raise _fail(f"the harness pins must be exactly {PIN_KEYS}")
    return protocol


def mimo_protocol(protocol: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    spec = protocol["parts"]["legal"]
    path = root / spec["mc116_protocol"]
    _sha_checked(path, spec["mc116_protocol_sha256"], "MC-116 protocol")
    return lm.load_protocol(path)


def omps_text(protocol: dict[str, Any], root: Path = ROOT) -> str:
    spec = protocol["harnesses"]
    path = root / spec["omps_prompt_file"]
    _sha_checked(path, spec["omps_prompt_sha256"], "Muse OMPS prompt")
    return path.read_bytes().decode("utf-8")


def _replace_once(argv: list[str], old: str, new: str) -> list[str]:
    if argv.count(old) != 1:
        raise _fail(f"omp's argument list must name {old} exactly once")
    return [new if value == old else value for value in argv]


def harness_protocols(protocol: dict[str, Any], part: str, root: Path = ROOT, *,
                      with_omps: bool = True) -> dict[str, dict[str, Any]]:
    """{"dsh", "OMPF", "OMPS"}: MC-116's dsh and omp specifications with Muse's route laid over them. Only these change:
    the dsh profile (path, SHA-256, id), the omp configuration (path, SHA-256), omp's model argument, the response-model
    pins and omp's system-prompt pins; for the reading part, omp's `--cwd` (MC-118's work directory). OMPS adds
    `--system-prompt <dsh's prompt for Muse>`. `with_omps=False` skips OMPS (the self-test that captures dsh's prompt)."""
    if part not in PARTS:
        raise _fail(f"unknown part {part!r}")
    dsh, omp = lm.harness_protocols(mimo_protocol(protocol, root), root)
    dsh, ompf = copy.deepcopy(dsh), copy.deepcopy(omp)
    spec, model, pins = protocol["harnesses"], protocol["model"], protocol["harnesses"]["pins"]
    _sha_checked(root / spec["dsh_profile"], spec["dsh_profile_sha256"], "Muse dsh profile")
    _sha_checked(root / spec["omp_config"], spec["omp_config_sha256"], "Muse omp configuration")
    dsh["harness"].update({"profile": spec["dsh_profile"], "profile_sha256": spec["dsh_profile_sha256"],
                           "profile_id": spec["dsh_profile_id"]})
    dsh["proxy"]["expected_response_model"] = model["expected_response_model"]
    ompf["harness"].update({"config": spec["omp_config"], "config_sha256": spec["omp_config_sha256"],
                            "argv": _replace_once(ompf["harness"]["argv"], MIMO_REF, MODEL_REF),
                            "invocation": str(ompf["harness"]["invocation"]).replace(MIMO_REF, MODEL_REF),
                            "probe_system_prompt_sha256": pins["ompf_system_sha256"]})
    ompf["proxy"].update({"expected_response_model": model["expected_response_model"],
                          "system_prompt_sha256": pins["ompf_system_sha256"]})
    if part == "reading":
        workdir = protocol["parts"]["reading"]["workdir"]
        argv = list(ompf["harness"]["argv"])
        if argv.count("--cwd") != 1:
            raise _fail("omp's argument list must set --cwd exactly once")
        legal_workdir = argv[argv.index("--cwd") + 1]
        argv[argv.index("--cwd") + 1] = workdir
        ompf["harness"]["argv"] = argv
        ompf["harness"]["invocation"] = str(ompf["harness"]["invocation"]).replace(legal_workdir, workdir)
    if MODEL_REF not in ompf["harness"]["argv"] or MIMO_REF in " ".join(ompf["harness"]["argv"]):
        raise _fail("omp's argument list must name Muse and not MiMo")
    out = {"dsh": dsh, "OMPF": ompf}
    if with_omps:
        omps = copy.deepcopy(ompf)
        if SYSTEM_PROMPT_FLAG in omps["harness"]["argv"]:
            raise _fail(f"the OMPF argument list already sets {SYSTEM_PROMPT_FLAG}")
        omps["harness"]["argv"] = [*omps["harness"]["argv"], SYSTEM_PROMPT_FLAG, omps_text(protocol, root)]
        omps["harness"]["system_prompt_file"] = spec["omps_prompt_file"]
        omps["harness"]["probe_system_prompt_sha256"] = pins["omps_system_sha256"]
        omps["proxy"]["system_prompt_sha256"] = pins["omps_system_sha256"]
        out["OMPS"] = omps
    return out


# ---------------------------------------------------------------- the manifests

def _source(protocol: dict[str, Any], part: str, name: str, root: Path = ROOT) -> Path:
    spec = protocol["parts"][part]
    path = root / spec[name]
    _sha_checked(path, spec[f"{name}_sha256"], f"{part} {name}")
    return path


def _common_hashes(protocol: dict[str, Any], root: Path, protocol_path: Path) -> dict[str, str]:
    spec = protocol["harnesses"]
    return {"agent_muse_protocol_sha256": v1.sha256_file(protocol_path),
            "dsh_profile_sha256": _sha_checked(root / spec["dsh_profile"], spec["dsh_profile_sha256"], "dsh profile"),
            "omp_config_sha256": _sha_checked(root / spec["omp_config"], spec["omp_config_sha256"], "omp config"),
            "omps_prompt_sha256": str(spec["omps_prompt_sha256"])}


def _finish(manifest: dict[str, Any]) -> dict[str, Any]:
    manifest["manifest_sha256"] = v1.sha256_bytes(v1.canonical_json(manifest))
    return manifest


def merge_legal(m116: dict[str, Any], items116: dict[str, v1.EvalItem], items117: dict[str, v1.EvalItem]
                ) -> list[v1.EvalItem]:
    """Item-major in MC-116's item order: per item, draw 1 then draw 2, arms DSHF, OMPF, OMPS, then the baseline."""
    by_key: dict[tuple[str, str], v1.EvalItem] = {}
    for item in [*items116.values(), *items117.values()]:
        key = (f"{item.dataset_id}:{item.item_id}", item.replicate_id)
        if key in by_key:
            raise _fail(f"{key} appears twice in MC-116's and MC-117's manifests")
        by_key[key] = item
    out = []
    for part in ("M", "S"):
        for item_key in m116["parts"][part]:
            for draw in DRAWS:
                for arm in LEGAL_ARMS[part]:
                    key = (item_key, f"{arm}-r{draw}")
                    if key not in by_key:
                        raise _fail(f"{item_key} {arm}-r{draw} is in neither MC-116's nor MC-117's manifest")
                    out.append(by_key.pop(key))
    if by_key:
        raise _fail(f"{len(by_key)} attempts of MC-116 or MC-117 have no place in MC-119's legal order")
    return out


def build_legal_manifest(protocol: dict[str, Any] | None = None, root: Path = ROOT,
                         protocol_path: Path = PROTOCOL_PATH) -> tuple[dict[str, Any], dict[str, v1.EvalItem]]:
    """(manifest, rebuilt run-key map), self-hashed: MC-116's attempts plus MC-117's OMPS attempts, both rebuilt by
    their own builders from one rebuild of MC-112's to MC-114's manifests, each equal to its frozen file."""
    protocol = protocol or load_protocol(protocol_path)
    mimo = mimo_protocol(protocol, root)
    omps_path = _source(protocol, "legal", "mc117_protocol", root)
    omps = lp.load_protocol(omps_path)
    sources = ld.source_manifests(mimo)
    m116, items116 = lm.build_manifest(mimo, rebuilt=sources, root=root)
    if m116 != lm.load_frozen_manifest(_source(protocol, "legal", "mc116_manifest", root)):
        raise _fail("MC-116's rebuilt manifest differs from its frozen file")
    m117, items117 = lp.build_manifest(omps, rebuilt=sources, root=root)
    if m117 != lp.load_frozen_manifest(_source(protocol, "legal", "mc117_manifest", root)):
        raise _fail("MC-117's rebuilt manifest differs from its frozen file")
    if m117["corpus_of"] != m116["corpus_of"] or m117["parts"] != m116["parts"]:
        raise _fail("MC-116's and MC-117's manifests disagree on items or folders")
    items = merge_legal(m116, items116, items117)
    spec = protocol["parts"]["legal"]
    manifest: dict[str, Any] = {
        "protocol_id": PROTOCOL_ID, "protocol_version": 1, "phase": PHASES["legal"],
        **_common_hashes(protocol, root, protocol_path),
        "mc116_protocol_sha256": spec["mc116_protocol_sha256"], "mc116_manifest_sha256": m116["manifest_sha256"],
        "mc116_manifest_file_sha256": spec["mc116_manifest_sha256"],
        "mc117_protocol_sha256": spec["mc117_protocol_sha256"], "mc117_manifest_sha256": m117["manifest_sha256"],
        "mc117_manifest_file_sha256": spec["mc117_manifest_sha256"],
        **{name: m116[name] for name in ("corpus_v1_folder_sha256", "corpus_v2_folder_sha256")},
        "parts": m116["parts"], "corpus_of": m116["corpus_of"], "n": len(items), "item_count": m116["item_count"],
        "dataset_counts": m116["dataset_counts"],
        "arm_counts": dict(sorted(Counter(dp.arm_of_replicate(item.replicate_id) for item in items).items())),
        "items": [v1.manifest_item(item) for item in items],
    }
    return _finish(manifest), {item.run_key: item for item in items}


def build_reading_manifest(protocol: dict[str, Any] | None = None, root: Path = ROOT,
                           protocol_path: Path = PROTOCOL_PATH) -> tuple[dict[str, Any], dict[str, v1.EvalItem]]:
    """(manifest, rebuilt run-key map), self-hashed: MC-118's attempts and order, rebuilt by MC-118's builder from its
    frozen protocol and required to equal its frozen manifest file."""
    protocol = protocol or load_protocol(protocol_path)
    source = _source(protocol, "reading", "mc118_protocol", root)
    m118, items118 = ra.build_manifest(ra.load_protocol(source), root, source)
    if m118 != ra.load_frozen_manifest(_source(protocol, "reading", "mc118_manifest", root)):
        raise _fail("MC-118's rebuilt manifest differs from its frozen file")
    items = [v1.item_from_manifest_row(row, items118) for row in m118["items"]]
    spec = protocol["parts"]["reading"]
    manifest: dict[str, Any] = {
        "protocol_id": PROTOCOL_ID, "protocol_version": 1, "phase": PHASES["reading"],
        **_common_hashes(protocol, root, protocol_path),
        "mc118_protocol_sha256": spec["mc118_protocol_sha256"], "mc118_manifest_sha256": m118["manifest_sha256"],
        "mc118_manifest_file_sha256": spec["mc118_manifest_sha256"],
        "corpus_folder_sha256": m118["corpus_folder_sha256"], "passage_of": m118["passage_of"],
        "n": len(items), "item_count": m118["item_count"], "dataset_counts": m118["dataset_counts"],
        "arm_counts": m118["arm_counts"], "items": list(m118["items"]),
    }
    return _finish(manifest), {item.run_key: item for item in items}


def build_manifest(part: str, protocol: dict[str, Any] | None = None, root: Path = ROOT,
                   protocol_path: Path = PROTOCOL_PATH) -> tuple[dict[str, Any], dict[str, v1.EvalItem]]:
    if part == "legal":
        return build_legal_manifest(protocol, root, protocol_path)
    if part == "reading":
        return build_reading_manifest(protocol, root, protocol_path)
    raise _fail(f"unknown part {part!r}")


def load_frozen_manifest(part: str) -> dict[str, Any]:
    return json.loads(MANIFEST_PATHS[part].read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MC-119 inputs, offline: the manifests of Muse's two parts.")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("manifest", help="build a part's manifest and print its counts")
    build.add_argument("--part", required=True, choices=PARTS)
    build.add_argument("--write", action="store_true", help="freeze it to manifest_<part>_v1.json")
    args = parser.parse_args(argv)
    protocol = load_protocol()
    harness_protocols(protocol, args.part)  # fails on a changed base protocol, profile, configuration or prompt
    manifest, _ = build_manifest(args.part, protocol)
    print(f"part={args.part} items={manifest['item_count']} attempts={manifest['n']} arms={manifest['arm_counts']} "
          f"datasets={manifest['dataset_counts']} manifest_sha256={manifest['manifest_sha256']}")
    if args.write:
        path = MANIFEST_PATHS[args.part]
        if path.exists():
            raise _fail(f"{path} already exists; refusing to replace a frozen manifest")
        path.write_bytes(v1.canonical_json(manifest) + b"\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
