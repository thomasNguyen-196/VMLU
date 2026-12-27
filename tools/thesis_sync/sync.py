"""Thesis drafts (Markdown) -> the local Open Prism project (LaTeX), rebuilt 2026-11-30.

Commands (from the repo root, with the uv venv):
  .venv/bin/python tools/thesis_sync/sync.py status                 # which chapters/figures differ from Open Prism
  .venv/bin/python tools/thesis_sync/sync.py push 5 7 --label "..." # snapshot, write (If-Match), upload, compile, snapshot
  .venv/bin/python tools/thesis_sync/sync.py selfcheck <dir>        # <dir>/src/*.md must convert to <dir>/out/*.tex

Before any push:
  * Open Prism must run (`docker start open-prism-open-prism-1`, http://127.0.0.1:3737). The access token is read
    from the container into memory and never printed.
  * The owner edits Open Prism directly. `status` flags a chapter whose Open Prism copy is not what the current
    Markdown converts to; port those edits into the Markdown first, or the push would overwrite them. A push writes
    only with If-Match on the version it compared, so a change made in between is refused, not overwritten.
Rules of the conversion are in md2tex.py and filter.lua; README.md lists them.
"""
from __future__ import annotations

import argparse
import difflib
import json
import subprocess  # nosec B404 - docker exec with a fixed argv, to read the local token
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md2tex  # noqa: E402

ROOT = HERE.parents[1]
DRAFT = ROOT / "vmlu_docs" / "01_thesis_and_proposals" / "kltn_draft"
BASE = "http://127.0.0.1:3737/api"
CONTAINER = "open-prism-open-prism-1"
PROJECT = "01a2255d-c673-75cc-a354-bd11dc01686d"  # "Khóa luận tốt nghiệp UIT" (local)
# key -> (Markdown file, Open Prism path, kind, label)
CHAPTERS = {
    "1": ("chuong_1_tong_quan.md", "chapters/main/chuong1.tex", "chapter", "Chương 1"),
    "2": ("chuong_2_co_so_ly_thuyet.md", "chapters/main/chuong2.tex", "chapter", "Chương 2"),
    "refs": ("chuong_2_co_so_ly_thuyet.md", "chapters/back/tai_lieu_tham_khao.tex", "references", ""),
    "3": ("chuong_3_phuong_phap.md", "chapters/main/chuong3.tex", "chapter", "Chương 3"),
    "4": ("chuong_4_khung_phan_tich.md", "chapters/main/chuong4.tex", "chapter", "Chương 4"),
    "5": ("chuong_5_agent_harness.md", "chapters/main/chuong5.tex", "chapter", "Chương 5"),
    "7": ("chuong_7_ket_luan.md", "chapters/main/chuong7.tex", "chapter", "Chương 7"),
    "A": ("phu_luc.md", "chapters/back/phu_luc.tex", "appendix", ""),
    "B": ("phu_luc_b.md", "chapters/back/phu_luc_b.tex", "appendix", ""),
}
FIG_DIR = "graphics/kltn"
_TOKEN: str | None = None


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


# ---------------------------------------------------------------- the API

def token() -> str:
    global _TOKEN
    if _TOKEN is None:
        _TOKEN = subprocess.run(["docker", "exec", CONTAINER, "cat", "/data/access-token"],  # nosec B603 B607
                                capture_output=True, text=True, check=True).stdout.strip()
    return _TOKEN


def call(method: str, path: str, body: bytes | dict | None = None, raw: bool = False,
         content_type: str = "application/json", headers: dict | None = None) -> tuple[int, Any, dict]:
    data = body if isinstance(body, (bytes, bytearray)) or body is None else json.dumps(body).encode()
    h = {"Authorization": f"Bearer {token()}", "Origin": "http://127.0.0.1:3737", **(headers or {})}
    if data is not None:
        h["Content-Type"] = content_type
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:  # nosec B310 - loopback API only
            out = r.read()
            return r.status, (out if raw else (json.loads(out) if out else None)), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:500], {}


def read_file(path: str) -> tuple[bytes | None, str | None]:
    s, out, h = call("GET", f"/projects/{PROJECT}/files/{urllib.parse.quote(path)}", raw=True)
    if s == 404:
        return None, None
    if s != 200:
        raise _fail(f"read {path}: HTTP {s}")
    return out, (h.get("ETag") or h.get("etag"))


def tree() -> dict[str, int]:
    s, out, _ = call("GET", f"/projects/{PROJECT}/tree")
    if s != 200:
        raise _fail(f"tree: HTTP {s}")
    return {e["path"]: e["size"] for e in out["entries"] if e["kind"] == "file"}


def snapshot(label: str) -> str:
    s, out, _ = call("POST", f"/projects/{PROJECT}/history", {"label": label[:100]})
    if s not in (200, 201):
        raise _fail(f"snapshot: HTTP {s} {out}")
    return out["rev"]


# ---------------------------------------------------------------- conversion

def convert(key: str, reference: str | None) -> tuple[str, list[str]]:
    md_name, _, kind, label = CHAPTERS[key]
    md_path = DRAFT / md_name
    if kind == "chapter":
        return md2tex.convert(md_path, label, "(bản nháp Markdown) sang LaTeX.", reference)
    if kind == "appendix":
        return md2tex.convert_appendix(md_path, reference)
    _, refs = md2tex.split_references(md_path.read_text(encoding="utf-8"))
    if refs is None:
        raise _fail(f"{md_name} has no '{md2tex.REFS_HEADING}' section")
    return md2tex.references_tex(refs, md_name), []


def figures_of(tex: str) -> list[str]:
    return sorted(set(md2tex.re.findall(r"\{kltn/([^}]+\.png)\}", tex)))


# ---------------------------------------------------------------- commands

def status(keys: list[str]) -> int:
    files = tree()
    for key in keys:
        current, _ = read_file(CHAPTERS[key][1])
        new, _ = convert(key, current.decode("utf-8") if current else None)
        if current is None:
            print(f"{key:>4}: new file {CHAPTERS[key][1]}")
            continue
        diff = [l for l in difflib.unified_diff(current.decode("utf-8").splitlines(), new.splitlines(), lineterm="", n=0)
                if l[:1] in "+-" and l[:3] not in ("+++", "---")]
        added = sum(l.startswith("+") for l in diff)
        print(f"{key:>4}: {'same' if not diff else f'+{added} -{len(diff) - added} lines'}")
        for name in figures_of(new):
            local = DRAFT / "hinh" / name
            remote = f"{FIG_DIR}/{name}"
            if remote not in files:
                print(f"      figure {name}: missing on Open Prism")
            elif local.is_file() and files[remote] != local.stat().st_size:
                print(f"      figure {name}: size differs ({files[remote]} vs {local.stat().st_size} local)")
    print("Removed lines may be the owner's edits made in Open Prism: port them into the Markdown before a push.")
    return 0


def upload(file_path: Path) -> None:
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{file_path.name}\"\r\n"
            f"Content-Type: {'application/pdf' if file_path.suffix == '.pdf' else 'image/png'}\r\n\r\n").encode() + file_path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    s, out, _ = call("POST", f"/projects/{PROJECT}/upload?dir={urllib.parse.quote(FIG_DIR)}", body,
                     content_type=f"multipart/form-data; boundary={boundary}")
    if s not in (200, 201):
        raise _fail(f"upload {file_path.name}: HTTP {s} {out}")


def push(keys: list[str], label: str, figures: list[str]) -> int:
    planned = []
    for key in keys:
        current, etag = read_file(CHAPTERS[key][1])
        new, notes = convert(key, current.decode("utf-8") if current else None)
        planned.append((key, current, etag, new))
        print(f"{key}: {', '.join(n for n in notes if not n.startswith('kept')) or 'tables kept'}")
    before = snapshot(f"Trước khi đồng bộ {', '.join(keys)}: {label}")
    print(f"snapshot before {before[:12]}")
    for key, current, etag, new in planned:
        if current is not None and current.decode("utf-8") == new:
            print(f"{key}: unchanged")
            continue
        headers = {"If-Match": etag} if etag else {"If-None-Match": "*"}
        s, out, _ = call("PUT", f"/projects/{PROJECT}/files/{urllib.parse.quote(CHAPTERS[key][1])}", new.encode("utf-8"),
                         content_type="text/plain; charset=utf-8", headers=headers)
        if s != 200:
            raise _fail(f"write {CHAPTERS[key][1]}: HTTP {s} {out} (changed on Open Prism since it was read?)")
        print(f"{key}: written")
    for name in figures:
        upload(DRAFT / "hinh" / name)
        print(f"figure {name}: uploaded")
    s, started, _ = call("POST", f"/projects/{PROJECT}/compile")
    run_id = started["runId"]
    for _ in range(150):
        time.sleep(2)
        s, run, _ = call("GET", f"/projects/{PROJECT}/compile/latest")
        if isinstance(run, dict) and run.get("runId") == run_id and run.get("status") not in ("queued", "running"):
            break
    else:
        raise _fail("the compile did not finish in 5 minutes")
    print(f"compile {run['status']}, {len(run.get('diagnostics') or [])} diagnostics, {run.get('durationMs')} ms")
    after = snapshot(label)
    print(f"snapshot after {after[:12]}")
    return 0 if run["status"] == "success" else 1


def selfcheck(folder: Path) -> int:
    """Every Markdown in <folder>/src must convert to <folder>/out byte for byte (each out file is its own width
    reference), the way the 13:55 upload of 2026-11-30 was checked."""
    ok = True
    for key, (md_name, path, kind, label) in CHAPTERS.items():
        out = folder / "out" / Path(path).name
        src = folder / "src" / md_name
        if not out.is_file() or not src.is_file():
            continue
        ref = out.read_text(encoding="utf-8")
        if kind == "chapter":
            got, _ = md2tex.convert(src, label, "(bản nháp Markdown) sang LaTeX.", ref)
        elif kind == "appendix":
            got, _ = md2tex.convert_appendix(src, ref)
        else:
            got = md2tex.references_tex(md2tex.split_references(src.read_text(encoding="utf-8"))[1], md_name)
        print(f"{key:>4} {Path(path).name}: {'identical' if got == ref else 'DIFFERS'}")
        ok &= got == ref
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    st = sub.add_parser("status")
    st.add_argument("keys", nargs="*", default=list(CHAPTERS))
    pu = sub.add_parser("push")
    pu.add_argument("keys", nargs="+", choices=list(CHAPTERS))
    pu.add_argument("--label", required=True, help="history label after the push (at most 100 characters)")
    pu.add_argument("--figure", action="append", default=[], help="a PNG in kltn_draft/hinh/ to upload")
    pu.add_argument("--reset-widths", action="append", default=[],
                    help="recompute the column widths of tables whose caption contains this text")
    sc = sub.add_parser("selfcheck")
    sc.add_argument("folder", type=Path)
    args = ap.parse_args(argv)
    if args.command == "status":
        return status(args.keys)
    if args.command == "push":
        md2tex.RESET_WIDTHS = tuple(args.reset_widths)
        return push(args.keys, args.label, args.figure)
    return selfcheck(args.folder)


if __name__ == "__main__":
    raise SystemExit(main())
