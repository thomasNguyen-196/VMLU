# Thesis sync: Markdown drafts → Open Prism (LaTeX)

Rebuilt on 2026-11-30. The drafts in `vmlu_docs/01_thesis_and_proposals/kltn_draft/*.md` are converted to the LaTeX
files of the local Open Prism project "Khóa luận tốt nghiệp UIT". The project runs in container
`open-prism-open-prism-1` at http://127.0.0.1:3737.

**Validation.** `selfcheck` on the inputs and outputs of the 13:55 upload (2026-11-30) reproduces all nine files byte
for byte: chương 1–5 and 7, phụ lục A and B, and the reference list.

## Use

```bash
docker start open-prism-open-prism-1                                  # if it is stopped
.venv/bin/python tools/thesis_sync/sync.py status                     # what would change, per chapter and figure
.venv/bin/python tools/thesis_sync/sync.py push 5 7 --label "…" --figure hinh_5_9_mc119_ba_mo_hinh.png
.venv/bin/python tools/thesis_sync/sync.py selfcheck <dir with src/*.md and out/*.tex>
```

Keys:
- `1`–`5`, `7`: the chapters;
- `refs`: the reference list, cut from the end of chương 2;
- `A`, `B`: the appendices.

## Before a push

`push` takes these steps:
1. It saves a version.
2. It writes each file with `If-Match` on the version it read.
3. It uploads the named figures.
4. It compiles.
5. It saves a labelled version.

The owner also edits in Open Prism directly. If `status` shows removed lines for a chapter, port those edits into
the Markdown first. Otherwise the push replaces them, although the earlier version can still be restored from
history.

## Conversion rules (`md2tex.py`, `filter.lua`)

**Pandoc.** pandoc 3.9 comes from the `pypandoc_binary==1.17` wheel through `uvx`; `$PANDOC` overrides it. Options:
- `-f markdown-auto_identifiers+lists_without_preceding_blankline`
- `-t latex --wrap=none --columns=1 --top-level-division=chapter`

**Header.** The output starts with `% Chương N, chuyển từ <file> (bản nháp Markdown) sang LaTeX.` Each line of the
draft's leading `<!-- … -->` follows as a `%` line.

**Headings.** The manual numbers are dropped (`Chương 5.`, `CHƯƠNG 1.`, `5.2.1.`), because LaTeX numbers headings
itself.

**Comments.**
- A comment on its own line becomes a `% …` block.
- A comment inside a sentence becomes `\ghichu{…}`, which prints nothing.

**Tables.**
- `*Bảng X.Y. Caption.*` before a table becomes the table's `\caption`.
- Column widths are kept byte for byte from the project's current copy. A table is matched by its caption, or by
  its header row when it has no caption.
- A new table reuses the widths of an existing table whose headers match from the second column on.
- Otherwise, or when `push --reset-widths <caption text>` names it, widths come from the printed width of the cells
  (Times-Roman metrics at the table font, `\footnotesize` 10.91 pt, on the 439.4 pt text width): every header stays
  on one line and no word is cut, then the space left goes where it puts the most body cells on one line, and each
  column keeps pandoc's alignment. When the headers alone are wider than the line they are scaled down and wrap;
  keep the existing widths of such a table rather than resetting it.

**Figures.**
- An image alone in a paragraph, followed by `*Hình X.Y. Caption.*`, becomes a figure. The caption doubles as the
  alt text, and the path changes from `hinh/<name>.svg` to `kltn/<name>.png` at the full line width.
- The PNG files come from `kltn_draft/hinh/`. The chương 5 charts are drawn by `code_benchmark/plot_ch5_charts.py`.

**Labels and references** (since 27/12/2026).
- Headings take `{#sec:chN-slug}` or `{#subsec:chN-slug}` at the end of the line; captions take `{#tab:…}` or `{#fig:…}`
  after the closing `*`, Hình 3.1 included. In a raw LaTeX table, write `\label{…}` right after `\caption{…}`.
- Chapters are `ch:chuong1` … `ch:chuong5`, `ch:harness-learning` (Chương 6) and `ch:chuong7`.
- A Phụ lục B formula takes ` {#eq:…}` after its closing `$$`; the typed `(B.1)` is then dropped and LaTeX numbers it.
- The text cites all of them with `\ref{…}` (`Chương`, `mục`, `Phụ lục`, `Bảng`, `Hình`, `công thức`), never as a typed
  number. This includes headings and table cells.

**Special cases.**
- Chương 2 is cut at `## Tài liệu tham khảo`, and the cut part becomes `tai_lieu_tham_khao.tex`. Each `[n]` entry
  becomes `\item[{[n]}]`, with DOIs and URLs in `\url{}` and commit hashes in `\nolinkurl{}`.
- The ```` ```mermaid ```` block of chương 3 becomes the pre-drawn `kltn/hinh_3_1_quy_trinh.pdf` at width 0.82
  (table `DRAWN`).
- The appendices start with one header line and no blank line. Their titles stay in capitals, as the owner set
  them on Open Prism on 12/12/2026 (`PHỤ LỤC A. CHI TIẾT …` → `CHI TIẾT …`).
- In appendix B, `$$ … \qquad (B.1)$$` without a label becomes `equation*` with `\tag{B.1}`; with one, `equation`.
