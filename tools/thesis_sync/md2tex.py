"""Thesis Markdown -> LaTeX for Open Prism (rebuilt 2026-11-30 from the 13:55 upload's inputs and outputs).

Conversion: pandoc 3.9 (pypandoc_binary) with `markdown-auto_identifiers+lists_without_preceding_blankline`, LaTeX,
`--wrap=none`, `--top-level-division=chapter` and filter.lua. Around pandoc:
  * header: "% Chương N, chuyển từ <file> (bản nháp Markdown) sang LaTeX." then the draft's leading <!-- note --> as a
    % line;
  * table widths: a table whose caption already exists in the reference LaTeX (the project's current copy) keeps that
    column specification byte for byte; a new table (or one named with sync.py --reset-widths) gets widths from the
    printed width of its cells, so headers stay on one line (column_widths).
"""
from __future__ import annotations

import math
import re
import subprocess
import unicodedata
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
    # Figures stay near their text and inside their section (owner's rule, 21/12/2026): allow "here" first.
    return out.stdout.replace("\\begin{figure}\n", "\\begin{figure}[htbp]\n")


def table_key(tex: str, m: re.Match) -> str:
    """The caption, or for a table without one its header row."""
    if m.group("text"):
        return re.sub(r"\}?\\label\{[^}]*$", "", m.group("text"))  # a labelled caption keys like its plain text
    end = tex.index("\\midrule", m.end())
    head = re.sub(r"\\(begin|end)\{minipage\}(\[b\]\{\\linewidth\}\\raggedright)?|\\toprule\\noalign\{\}|\s+", " ",
                  tex[m.end():end])
    return "HEAD:" + " ".join(head.split())


def specs_by_caption(tex: str) -> dict[str, str]:
    return {table_key(tex, m): m.group("spec") + "  " + m.group("last") for m in SPEC.finditer(tex)}


# Column widths of a new table are computed from the printed width of its cells, in points. Page and font of the
# thesis (hcmuitthesis.cls + pandoc-macros.tex): A4 with 3.5 cm and 2 cm margins (UIT rule, 22/12/2026), tables in \footnotesize (10.91 pt)
# with \tabcolsep 3 pt. Character widths are Times-Roman's (mathptmx), in 1/1000 em; a math minus measured 0.78 em
# in the 01/12 PDF.
TEXT_PT, FONT_PT, TABCOLSEP_PT, SLACK_PT, PROSE_PT = 439.4, 10.91, 3.0, 1.0, 190.0
_TIMES = dict(zip(
    " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~",
    [250, 333, 408, 500, 500, 833, 778, 180, 333, 333, 500, 564, 250, 333, 250, 278] + [500] * 10
    + [278, 278, 564, 564, 564, 444, 921, 722, 667, 667, 722, 611, 556, 722, 722, 333, 389, 722, 611, 889, 722, 722,
       556, 722, 667, 556, 611, 722, 722, 944, 722, 722, 611, 333, 278, 333, 469, 500, 333, 444, 500, 444, 500, 444,
       333, 500, 500, 278, 278, 500, 278, 778, 500, 500, 500, 500, 333, 389, 278, 500, 500, 722, 500, 500, 444, 480,
       200, 480, 541], strict=True))
_TIMES.update({"−": 780, "–": 500, "—": 1000, "…": 1000, "“": 444, "”": 444, "‘": 333, "’": 333, "×": 564,
               "≈": 549, "≤": 549, "≥": 549, "Đ": 722, "đ": 500})
_ESCAPES = [(r"\\\(-\\\)|\$-\$", "−"), (r"\\[()]|(?<!\\)\$", ""), (r"\\textless(\{\})?", "<"), (r"\\textgreater(\{\})?", ">"),
            (r"\\ldots(\{\})?", "…"), (r"\\textasciitilde(\{\})?", "~"), (r"\\([%&_#$])", r"\1")]
MINIPAGE = re.compile(r"\\begin\{minipage\}\[b\]\{\\linewidth\}\\(?:raggedright|raggedleft|centering)\n(.*?)\n\\end\{minipage\}",
                      re.S)
ALIGN = re.compile(r">\{(\\(?:raggedright|raggedleft|centering))\\arraybackslash\}")


def printed_pt(cell: str) -> float:
    """Printed width of a table cell in points (LaTeX commands dropped, \\texttt at 600/1000 em a character)."""
    mono = sum(len(t) for t in re.findall(r"\\texttt\{([^}]*)\}", cell))
    cell = re.sub(r"\\texttt\{[^}]*\}", "", cell)
    for pattern, repl in _ESCAPES:
        cell = re.sub(pattern, repl, cell)
    text = " ".join(re.sub(r"\\[a-zA-Z]+\*?|[{}]", "", cell).split())
    units = 0
    for ch in text:
        if ch not in _TIMES:
            ch = unicodedata.normalize("NFD", ch)[0]
        units += _TIMES.get(ch, 500)
    return (units + 600 * mono) * FONT_PT / 1000


def table_rows(tex: str, start: int) -> tuple[list[str], list[list[str]]]:
    """Header cells and body rows of the longtable starting at `start`, from pandoc's output."""
    end = tex.index("\\end{longtable}", start)
    block = MINIPAGE.sub(r"\1", tex[start:end])
    head_part, _, rest = block.partition("\\endfirsthead")
    body_part = rest.partition("\\endlastfoot")[2]

    def rows(part: str) -> list[list[str]]:
        return [[c.strip() for c in line[:-2].split("&")] for line in part.split("\n")
                if line.endswith("\\\\") and "&" in line]
    head = rows(head_part)
    return (head[-1] if head else []), rows(body_part)


def column_widths(head: list[str], body: list[list[str]], n: int) -> list[float]:
    """Widths in points: every header stays on one line and no word is cut (the floor); the space left goes where it
    puts the most body cells on one line (cells longer than PROSE_PT wrap anyway); the rest is shared out in
    proportion. Only when the floors alone overflow the line are they scaled down (then headers wrap)."""
    usable = TEXT_PT - 2 * (n - 1) * TABCOLSEP_PT
    floor, cells = [], []
    for col in range(n):
        h = printed_pt(head[col]) if col < len(head) else 0.0
        texts = [r[col] for r in body if col < len(r) and r[col]]
        words = [printed_pt(w) for t in texts for w in t.split()]
        floor.append(max([h] + words) + SLACK_PT)
        cells.append(sorted(w + SLACK_PT for w in map(printed_pt, texts) if w + SLACK_PT <= PROSE_PT))
    if sum(floor) > usable:
        return [f * usable / sum(floor) for f in floor]
    # knapsack over half points: best[b] = (cells on one line, -width used) with b half points spent on top of floors
    budget = int((usable - sum(floor)) * 2)
    best = [(0, 0)] + [(-1, 0)] * budget
    choice: list[list[int]] = [[0] * (budget + 1)]
    for col in range(n):
        steps = sorted({max(0, math.ceil((w - floor[col]) * 2)) for w in cells[col]} | {0})
        new, pick = [(-1, 0)] * (budget + 1), [0] * (budget + 1)
        for b in range(budget + 1):
            for s in steps:
                if s > b or best[b - s][0] < 0:
                    continue
                fit = sum(w <= floor[col] + s / 2 for w in cells[col])
                cand = (best[b - s][0] + fit, best[b - s][1] - s)
                if cand > new[b]:
                    new[b], pick[b] = cand, s
        best = new
        choice.append(pick)
    b = max(range(budget + 1), key=lambda i: best[i])
    extra = [0.0] * n
    for col in range(n - 1, -1, -1):
        extra[col] = choice[col + 1][b] / 2
        b -= choice[col + 1][b]
    widths = [f + e for f, e in zip(floor, extra, strict=True)]
    left = usable - sum(widths)
    return [w + left * w / sum(widths) for w in widths]


def heuristic_spec(n: int, head: list[str], body: list[list[str]], aligns: list[str]) -> str:
    """Column specification for a new table, in pandoc's form, keeping pandoc's alignment of each column."""
    widths = column_widths(head, body, n)
    fractions = [round(w / sum(widths), 4) for w in widths]
    fractions[-1] = round(1 - sum(fractions[:-1]), 4)
    pad = f"{2 * (n - 1)}\\tabcolsep"
    return "\n".join(f"  >{{{a}\\arraybackslash}}p{{(\\linewidth - {pad}) * \\real{{{f:.4f}}}}}"
                     for a, f in zip(aligns, fractions, strict=True))


def header_tail(tex: str, m: re.Match) -> str:
    """The header row without its first cell: a new table laid out like an existing one reuses its widths."""
    start = m.end()
    end = tex.index("\\midrule", start)
    cells = re.sub(r"\\(begin|end)\{minipage\}(\[b\]\{\\linewidth\}\\raggedright)?|\\toprule\\noalign\{\}", " ",
                   tex[start:end]).split("&")
    return "|".join(" ".join(c.split()) for c in cells[1:])


RESET_WIDTHS: tuple[str, ...] = ()  # caption substrings whose widths are recomputed (sync.py --reset-widths)


def fix_tables(tex: str, reference: str | None) -> tuple[str, list[str]]:
    known = {k: v for k, v in specs_by_caption(reference or "").items() if not any(r in k for r in RESET_WIDTHS)}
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
        elif (header_tail(tex, m) in alike and alike[header_tail(tex, m)].count(">{") == n
              and not any(r in caption for r in RESET_WIDTHS)):
            spec = alike[header_tail(tex, m)]
            notes.append(f"alike widths: {caption[:50]}")
        else:
            head, body = table_rows(tex, m.start())
            aligns = ALIGN.findall(m.group("spec") + m.group("last")) or ["\\raggedright"] * n
            spec = heuristic_spec(n, head, body, aligns)
            notes.append(f"new widths: {(caption or '(no caption)')[:50]}")
        start = m.start("spec")
        end = m.end("last")
        pieces.append(tex[pos:start])
        pieces.append(spec)
        pos = end
    pieces.append(tex[pos:])
    return "".join(pieces), notes


def owner_layout(tex: str) -> str:
    """Two layout habits of the owner's Open Prism edits (12/12/2026): a \\needspace line sits right above its
    heading, and a heading's \\label{} goes on the next line. A heading that cites a \\ref loses pandoc's
    \\texorpdfstring wrapper, whose bookmark text drops the number; hyperref resolves the \\ref in the bookmark itself."""
    arg = r"(?:[^{}]|\{[^{}]*\})*"
    tex = re.sub(r"^(\\(?:sub)*section\{)\\texorpdfstring\{(" + arg + r"\\ref\{[^{}]*\}" + arg + r")\}\{" + arg + r"\}\}",
                 lambda m: m[1] + m[2] + "}", tex, flags=re.M)
    tex = re.sub(r"^(\\needspace\{[^}]*\})\n\n", r"\1\n", tex, flags=re.M)
    return re.sub(r"^(\\(?:sub)*section\{.*\})(\\label\{[^}]*\})$", r"\1\n\2", tex, flags=re.M)


def convert(md_path: Path, label: str, source_note: str, reference: str | None = None) -> tuple[str, list[str]]:
    md = md_path.read_text(encoding="utf-8")
    comments, body = split_leading_comment(md)
    body, _ = drawn_figures(split_references(body)[0])
    tex = pandoc(comment_blocks(body))
    tex, notes = fix_tables(tex, reference)
    tex = owner_layout(tex)
    head = [f"% {label}, chuyển từ {md_path.name} {source_note}"] + [f"% {line}" for line in comments]
    return "\n".join(head) + "\n\n" + tex, notes


# ---------------------------------------------------------------- special files (rebuilt 2026-11-30)

REFS_HEADING = "## Tài liệu tham khảo"
# Figures drawn outside the Markdown: a ```mermaid block followed by its "*Hình X.Y. ...*" line becomes this file.
DRAWN = {"Hình 3.1": ("kltn/hinh_3_1_quy_trinh.pdf", "0.82")}
MERMAID = re.compile(r"```mermaid\n(?P<src>.*?)```\n\n\*(?P<label>Hình \d+\.\d+)\. (?P<cap>[^*]+)\*(?: \{#(?P<id>[\w:-]+)\})?", re.S)


def drawn_figures(md: str) -> tuple[str, list[str]]:
    sources = []

    def repl(m: re.Match) -> str:
        path, width = DRAWN[m.group("label")]
        sources.append(m.group("src"))
        cap = m.group("cap")
        lab = f"\\label{{{m.group('id')}}}" if m.group("id") else ""  # "{#fig:name}" after the caption, as in filter.lua
        return ("```{=latex}\n\\begin{figure}[htbp]\n\\centering\n"
                f"\\includegraphics[width={width}\\linewidth,height=\\textheight,keepaspectratio,alt={{{cap}}}]{{{path}}}\n"
                f"\\caption{{{cap}}}{lab}\n\\end{{figure}}\n```")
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
              "\\markboth{Tài liệu tham khảo}{Tài liệu tham khảo}",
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
        # \\hypertarget{ref:N}: Chương 6 (written on the server copy) links to the references by number
        lines.append(f"\\item[{{[{number}]}}]\\hypertarget{{ref:{number}}}{{}} " + tex)
    lines += ["\\end{list}", "\\endgroup"]
    return "\n".join(lines) + "\n"


APPENDIX_TITLE = re.compile(r"^\\chapter\{PHỤ LỤC ([A-Z])\. (.*?)\}$", re.M)


def convert_appendix(md_path: Path, reference: str | None = None) -> tuple[str, list[str]]:
    """Phụ lục A/B: one header line, no blank line, the title kept in capitals as the owner set it on Open Prism
    (12/12/2026: "PHỤ LỤC A. CHI TIẾT ..." -> "CHI TIẾT ..."); main.tex puts \\appendix before them."""
    md = md_path.read_text(encoding="utf-8")
    tex, notes = fix_tables(pandoc(comment_blocks(md)), reference)
    tex = owner_layout(tex)
    # "Bổ sung cho mục X." stays with what follows, so a heading is never left with that line alone at a page end.
    tex = re.sub(r"^(Bổ sung cho mục [^\n]*)\n\n", r"\1\n\n\\nopagebreak\n", tex, flags=re.M)
    m = APPENDIX_TITLE.search(tex)
    if not m:
        raise SystemExit(f"Error: {md_path.name} has no PHỤ LỤC title")
    tex = tex[:m.start()] + "\\chapter{" + m.group(2) + "}" + tex[m.end():]
    head = f"% Phụ lục {m.group(1)}, chuyển từ {md_path.name} sang LaTeX; main.tex đặt \\appendix trước các phụ lục.\n"
    return head + tex.lstrip("\n"), notes
