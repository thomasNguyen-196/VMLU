"""Thesis Markdown -> LaTeX for Open Prism (rebuilt 2026-11-30 from the 13:55 upload's inputs and outputs).

Conversion: pandoc 3.9 (pypandoc_binary) with `markdown-auto_identifiers+lists_without_preceding_blankline`, LaTeX,
`--wrap=none`, `--top-level-division=chapter` and filter.lua. Around pandoc:
  * header: "% Chương N, chuyển từ <file> (bản nháp Markdown) sang LaTeX." then the draft's leading <!-- note --> as a
    % line;
  * table widths: a table whose caption already exists in the reference LaTeX (the project's current copy) keeps that
    column specification byte for byte; a new table gets widths from its cell lengths (square root, clamped).
"""
from __future__ import annotations

import math
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
_PANDOC: str | None = None


def pandoc_path() -> str:
    """pandoc 3.9 from the pypandoc_binary 1.17 wheel (uvx caches it); $PANDOC overrides."""
    global _PANDOC
    if _PANDOC is None:
        import os
        _PANDOC = os.environ.get("PANDOC") or subprocess.run(
            ["uvx", "--from", "pypandoc_binary==1.17", "python", "-c",
             "import pypandoc; print(pypandoc.get_pandoc_path())"],
            capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
    return _PANDOC
FILTER = HERE / "filter.lua"
SPEC = re.compile(r"\\begin\{longtable\}\[\]\{@\{\}\n(?P<spec>(?:  >\{[^\n]*\n)*?)  (?P<last>>\{[^\n]*?)@\{\}\}\n"
                  r"(?P<cap>\\caption\{(?P<text>[^\n]*?)\}\\tabularnewline\n)?")


def split_leading_comment(md: str) -> tuple[list[str], str]:
    stripped = md.lstrip()
    if stripped.startswith("<!--"):
        end = stripped.index("-->")
        lines = [line.strip() for line in stripped[4:end].strip().splitlines() if line.strip()]
        return lines, stripped[end + 3:].lstrip("\n")
    return [], md


STANDALONE = re.compile(r"(?m)^<!--\s*(.*?)\s*-->\s*$")


def comment_blocks(md: str) -> str:
    """A comment alone on its line becomes a raw LaTeX `% note` block (ends a list, as the 13:55 upload had it);
    a comment inside a sentence stays inline and filter.lua turns it into \\ghichu{note}."""
    return STANDALONE.sub(lambda m: "\n```{=latex}\n% " + m.group(1) + "\n```\n", md)


def pandoc(md: str) -> str:
    out = subprocess.run([pandoc_path(), "-f", "markdown-auto_identifiers+lists_without_preceding_blankline",
                          "-t", "latex", "--wrap=none", "--columns=1", "--top-level-division=chapter", f"--lua-filter={FILTER}"],
                         input=md, capture_output=True, text=True, check=True)
    return out.stdout


def table_key(tex: str, m: re.Match) -> str:
    """The caption, or for a table without one its header row."""
    if m.group("text"):
        return m.group("text")
    end = tex.index("\\midrule", m.end())
    head = re.sub(r"\\(begin|end)\{minipage\}(\[b\]\{\\linewidth\}\\raggedright)?|\\toprule\\noalign\{\}|\s+", " ",
                  tex[m.end():end])
    return "HEAD:" + " ".join(head.split())


def specs_by_caption(tex: str) -> dict[str, str]:
    return {table_key(tex, m): m.group("spec") + "  " + m.group("last") for m in SPEC.finditer(tex)}


def table_rows(tex: str, start: int) -> list[list[str]]:
    """Cells of the longtable starting at `start` (header and body), from pandoc's output."""
    end = tex.index("\\end{longtable}", start)
    body = tex[start:end]
    body = re.sub(r"\\begin\{minipage\}\[b\]\{\\linewidth\}\\raggedright\n(.*?)\n\\end\{minipage\}", r"\1", body, flags=re.S)
    rows = []
    for line in body.split("\n"):
        if line.endswith("\\\\") and "&" in line:
            rows.append([c.strip() for c in line[:-2].split("&")])
    return rows


def heuristic_spec(n: int, rows: list[list[str]]) -> str:
    lengths = []
    for col in range(n):
        longest = max((len(re.sub(r"\\[a-zA-Z]+|[{}]", "", r[col])) for r in rows if col < len(r)), default=4)
        lengths.append(min(max(math.sqrt(max(longest, 1)), 2.2), 9.0))
    total = sum(lengths)
    widths = [round(v / total, 4) for v in lengths]
    widths[-1] = round(1 - sum(widths[:-1]), 4)
    pad = f"{2 * (n - 1)}\\tabcolsep"
    cols = [f"  >{{\\raggedright\\arraybackslash}}p{{(\\linewidth - {pad}) * \\real{{{w:.4f}}}}}" for w in widths]
    return "\n".join(cols)


def header_tail(tex: str, m: re.Match) -> str:
    """The header row without its first cell: a new table laid out like an existing one reuses its widths."""
    start = m.end()
    end = tex.index("\\midrule", start)
    cells = re.sub(r"\\(begin|end)\{minipage\}(\[b\]\{\\linewidth\}\\raggedright)?|\\toprule\\noalign\{\}", " ",
                   tex[start:end]).split("&")
    return "|".join(" ".join(c.split()) for c in cells[1:])


def fix_tables(tex: str, reference: str | None) -> tuple[str, list[str]]:
    known = specs_by_caption(reference or "")
    alike = {}
    for m in SPEC.finditer(reference or ""):
        alike.setdefault(header_tail(reference, m), m.group("spec") + "  " + m.group("last"))
    notes = []
    pieces, pos = [], 0
    for m in SPEC.finditer(tex):
        caption = table_key(tex, m)
        n = m.group("spec").count(">{") + 1
        if caption in known:
            spec = known[caption]
            notes.append(f"kept widths: {caption[:50]}")
        elif header_tail(tex, m) in alike and alike[header_tail(tex, m)].count(">{") == n:
            spec = alike[header_tail(tex, m)]
            notes.append(f"alike widths: {caption[:50]}")
        else:
            spec = heuristic_spec(n, table_rows(tex, m.start()))
            notes.append(f"new widths: {(caption or '(no caption)')[:50]}")
        start = m.start("spec")
        end = m.end("last")
        pieces.append(tex[pos:start])
        pieces.append(spec)
        pos = end
    pieces.append(tex[pos:])
    return "".join(pieces), notes


def convert(md_path: Path, label: str, source_note: str, reference: str | None = None) -> tuple[str, list[str]]:
    md = md_path.read_text(encoding="utf-8")
    comments, body = split_leading_comment(md)
    body, _ = drawn_figures(split_references(body)[0])
    tex = pandoc(comment_blocks(body))
    tex, notes = fix_tables(tex, reference)
    head = [f"% {label}, chuyển từ {md_path.name} {source_note}"] + [f"% {line}" for line in comments]
    return "\n".join(head) + "\n\n" + tex, notes


# ---------------------------------------------------------------- special files (rebuilt 2026-11-30)

REFS_HEADING = "## Tài liệu tham khảo"
# Figures drawn outside the Markdown: a ```mermaid block followed by its "*Hình X.Y. ...*" line becomes this file.
DRAWN = {"Hình 3.1": ("kltn/hinh_3_1_quy_trinh.pdf", "0.55")}
MERMAID = re.compile(r"```mermaid\n(?P<src>.*?)```\n\n\*(?P<label>Hình \d+\.\d+)\. (?P<cap>[^*]+)\*", re.S)


def drawn_figures(md: str) -> tuple[str, list[str]]:
    sources = []

    def repl(m: re.Match) -> str:
        path, width = DRAWN[m.group("label")]
        sources.append(m.group("src"))
        cap = m.group("cap")
        return ("```{=latex}\n\\begin{figure}\n\\centering\n"
                f"\\includegraphics[width={width}\\linewidth,height=\\textheight,keepaspectratio,alt={{{cap}}}]{{{path}}}\n"
                f"\\caption{{{cap}}}\n\\end{{figure}}\n```")
    return MERMAID.sub(repl, md), sources


def split_references(md: str) -> tuple[str, str | None]:
    i = md.find("\n" + REFS_HEADING + "\n")
    return (md, None) if i < 0 else (md[:i + 1], md[i + 1:])


def inline_latex(md: str) -> str:
    tex = pandoc(md).strip()
    return tex


def references_tex(refs_md: str, md_name: str) -> str:
    body = refs_md.split("\n", 1)[1].strip()
    paras = [p.strip() for p in body.split("\n\n") if p.strip()]
    intro = [p for p in paras if not re.match(r"^\[\d+\] ", p)]
    items = [p for p in paras if re.match(r"^\[\d+\] ", p)]
    lines = [f"% Danh mục tài liệu tham khảo, chuyển nguyên văn từ cuối {md_name}."]
    lines += [f"% {p}" for p in intro]
    lines += ["\\chapter*{Tài liệu tham khảo}", "\\addcontentsline{toc}{chapter}{Tài liệu tham khảo}",
              "% Căn lề trái: URL, DOI và số trang dài không làm giãn hay tràn dòng.", "\\begingroup", "\\raggedright",
              "\\begin{list}{}{\\setlength{\\labelwidth}{2.6em}\\setlength{\\leftmargin}{3.2em}"
              "\\setlength{\\labelsep}{0.6em}\\setlength{\\itemsep}{0.4em}}"]
    for item in items:
        number, rest = re.match(r"^\[(\d+)\] (.*)$", item, re.S).groups()
        tex = inline_latex(rest)
        # DOIs and URLs break anywhere (xurl): wrap them in \\url{}
        tex = re.sub(r"doi: ([^\s,]+?)(?=[.,]?(?:\s|$))", r"doi: \\url{\1}", tex)
        tex = re.sub(r"(?<![{/])(https?://[^\s}]+?)(?=[.,]?(?:\s|$))", r"\\url{\1}", tex)
        tex = re.sub(r"commit ([0-9a-f]{12,})", r"commit \\nolinkurl{\1}", tex)
        lines.append(f"\\item[{{[{number}]}}] " + tex)
    lines += ["\\end{list}", "\\endgroup"]
    return "\n".join(lines) + "\n"


APPENDIX_TITLE = re.compile(r"^\\chapter\{PHỤ LỤC ([A-Z])\. (.*?)\}$", re.M)


def convert_appendix(md_path: Path, reference: str | None = None) -> tuple[str, list[str]]:
    """Phụ lục A/B: one header line, no blank line, the title in sentence case ("PHỤ LỤC A. CHI TIẾT ..." ->
    "Chi tiết ..."); main.tex puts \\appendix before them."""
    md = md_path.read_text(encoding="utf-8")
    tex, notes = fix_tables(pandoc(comment_blocks(md)), reference)
    m = APPENDIX_TITLE.search(tex)
    if not m:
        raise SystemExit(f"Error: {md_path.name} has no PHỤ LỤC title")
    title = m.group(2).lower()
    tex = tex[:m.start()] + "\\chapter{" + title[:1].upper() + title[1:] + "}" + tex[m.end():]
    head = f"% Phụ lục {m.group(1)}, chuyển từ {md_path.name} sang LaTeX; main.tex đặt \\appendix trước các phụ lục.\n"
    return head + tex.lstrip("\n"), notes
