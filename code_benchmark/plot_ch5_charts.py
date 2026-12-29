"""Figures for thesis chapter 5 (agent and harness), as stdlib SVG plus a 2x PNG rendered by headless Chrome.

They replace the chapter's larger tables. Every number is the registered or exploratory value already reported
in the chapter, copied from:
- the MC-114 and MC-115 analysis reports (MC-115 waves, MC-114 reading stages);
- the exploratory interaction report of 2026-11-20 and the MC-117 follow-up (decomposition, action flows,
  strict scoring);
- the ViBidLQA judge report (565ef74f...) and its beside analysis (9ab3da04...);
- the MC-118 analysis report (9c376d4c...) and its full judge report (d1843e78...);
- the MC-119 analysis reports (93302d20..., ec945009...) and its strict recount (b3fce576...).

Palette and marks follow the chart conventions of plot_cost_quality (three categorical slots validated all-pairs
on white; an ordinal blue ramp for ordered stages).

  .venv/bin/python -m code_benchmark.plot_ch5_charts [--no-png]
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess  # nosec B404 — headless Chrome only, on SVG files this script wrote
import tempfile
from dataclasses import dataclass
from pathlib import Path
from html import escape

try:
    from code_benchmark.plot_cost_quality import FONT, GRID, INK, INK_2, INK_3, OUT_DIR, SURFACE, text_width, vn_number
except ImportError:  # executed from code_benchmark/
    from plot_cost_quality import FONT, GRID, INK, INK_2, INK_3, OUT_DIR, SURFACE, text_width, vn_number  # type: ignore[no-redef]

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
ORDINAL = ("#86b6ef", "#5598e7", "#2a78d6", "#184f95")  # validated --ordinal on the light surface
LEGAL_DIRECT = Path(__file__).resolve().parents[1] / "docs/research/legal-direct-judge-2026-12-28/results.json"
WIDTH = 680
COL_W = 74  # width of one value column on the right of a dot panel
FS, FS_SMALL = 14, 13  # about 8 pt and 7.5 pt at the text width of an A4 page


def num(value: float, decimals: int = 2) -> str:
    text = vn_number(value, decimals)
    return ("+" + text) if value > 0 else text.replace("-", "−")


# ---------------------------------------------------------------- dot-and-whisker panels

@dataclass
class Series:
    name: str
    color: str
    shape: str  # circle | square | diamond
    filled: bool = True


@dataclass
class Row:
    label: str
    values: list[tuple[float, tuple[float, float] | None] | None]  # one (estimate, ci or None) per series
    texts: list[str] | None = None  # value-column texts; default: each series' estimate


def marker(shape: str, x: float, y: float, color: str, filled: bool, r: float = 5.0) -> str:
    fill = color if filled else SURFACE
    ring = f'stroke="{SURFACE if filled else color}" stroke-width="2"'
    if shape == "circle":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" {ring}/>'
    if shape == "square":
        s = r * 0.9
        return f'<rect x="{x - s:.1f}" y="{y - s:.1f}" width="{2 * s:.1f}" height="{2 * s:.1f}" rx="1.5" fill="{fill}" {ring}/>'
    d = r * 1.25
    return (f'<polygon points="{x:.1f},{y - d:.1f} {x + d:.1f},{y:.1f} {x:.1f},{y + d:.1f} {x - d:.1f},{y:.1f}" '
            f'fill="{fill}" {ring}/>')


def legend(series: list[Series], x: float, y: float) -> tuple[list[str], float]:
    out, cx = [], x
    for s in series:
        out.append(marker(s.shape, cx + 6, y - 4, s.color, s.filled, 4.5))
        out.append(f'<text x="{cx + 16}" y="{y}" font-size="{FS_SMALL}" fill="{INK_2}">{escape(s.name)}</text>')
        cx += 16 + text_width(s.name, FS_SMALL) + 22
    return out, y


def ticks(lo: float, hi: float) -> list[float]:
    span = hi - lo
    step = 2 if span <= 16 else 5 if span <= 40 else 10
    first = int(lo // step) * step
    return [v for v in range(first, int(hi) + step, step) if lo <= v <= hi]


def dot_panel(title: str, rows: list[Row], series: list[Series], x_range: tuple[float, float], y0: float,
              label_w: float = 190, value_cols: list[str] | None = None, unit: str = "",
              col_w: float = COL_W) -> tuple[list[str], float]:
    """Rows of estimates with 95% intervals; series offset vertically inside a row; a zero line."""
    row_h = 18 + 11 * len(series)
    value_w = col_w * len(value_cols) if value_cols else 0
    left, right = 16 + label_w, WIDTH - 16 - value_w
    top = y0 + 30
    bottom = top + row_h * len(rows)
    lo, hi = x_range
    sx = lambda v: left + (v - lo) / (hi - lo) * (right - left)  # noqa: E731
    out = [f'<text x="16" y="{y0 + 16}" font-size="{FS}" font-weight="600" fill="{INK}">{escape(title)}</text>']
    if value_cols:
        for k, name in enumerate(value_cols):
            out.append(f'<text x="{right + col_w * k + col_w - 6}" y="{top - 6}" font-size="{FS_SMALL}" fill="{INK_2}" '
                       f'text-anchor="end">{escape(name)}</text>')
    for t in ticks(lo, hi):
        px = sx(t)
        out.append(f'<line x1="{px:.1f}" y1="{top}" x2="{px:.1f}" y2="{bottom}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{px:.1f}" y="{bottom + 15}" font-size="{FS_SMALL}" fill="{INK_2}" '
                   f'text-anchor="middle">{num(t, 0) if t else "0"}</text>')
    out.append(f'<line x1="{sx(0):.1f}" y1="{top - 2}" x2="{sx(0):.1f}" y2="{bottom}" stroke="{INK_3}" stroke-width="1.5" '
               f'stroke-dasharray="4 3"/>')
    if unit:
        out.append(f'<text x="{(left + right) / 2:.1f}" y="{bottom + 31}" font-size="{FS_SMALL}" fill="{INK_2}" '
                   f'text-anchor="middle">{escape(unit)}</text>')
    for i, row in enumerate(rows):
        cy = top + row_h * (i + 0.5)
        if i:
            out.append(f'<line x1="16" y1="{top + row_h * i:.1f}" x2="{WIDTH - 16}" y2="{top + row_h * i:.1f}" '
                       f'stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="16" y="{cy + 4:.1f}" font-size="{FS}" fill="{INK}">{escape(row.label)}</text>')
        n = len(series)
        for k, (s, value) in enumerate(zip(series, row.values, strict=True)):
            if value is None:
                continue
            est, ci = value
            y = cy + (k - (n - 1) / 2) * 11
            if ci:
                out.append(f'<line x1="{sx(ci[0]):.1f}" y1="{y:.1f}" x2="{sx(ci[1]):.1f}" y2="{y:.1f}" '
                           f'stroke="{s.color}" stroke-width="2" stroke-linecap="round"/>')
            out.append(marker(s.shape, sx(est), y, s.color, s.filled))
        if value_cols:
            texts = row.texts or [num(v[0]) if v else "" for v in row.values][: len(value_cols)]
            for k, text in enumerate(texts):
                out.append(f'<text x="{right + col_w * k + col_w - 6}" y="{cy + 4:.1f}" font-size="{FS_SMALL}" fill="{INK}" '
                           f'text-anchor="end">{escape(text)}</text>')
    return out, bottom + (40 if unit else 24)


# ---------------------------------------------------------------- stacked and grouped bars

def stacked_bars(bars: list[tuple[str, list[float], str]], parts: list[str], colors: tuple[str, ...], y0: float,
                 label_w: float = 170, right_w: float = 150, gap_after: tuple[int, ...] = (),
                 dark_from: int = 2, value_fmt=lambda v: f"{vn_number(v, 1)}%", scale_max: float | None = None,
                 ) -> tuple[list[str], float]:
    """Horizontal stacked bars with a 2 px surface gap between segments and labels inside wide segments."""
    out: list[str] = []
    cx = 16
    for part, color in zip(parts, colors, strict=True):
        out.append(f'<rect x="{cx}" y="{y0}" width="11" height="11" rx="2" fill="{color}"/>')
        out.append(f'<text x="{cx + 16}" y="{y0 + 10}" font-size="{FS_SMALL}" fill="{INK_2}">{escape(part)}</text>')
        cx += 16 + text_width(part, FS_SMALL) + 18
        if cx > WIDTH - 200:
            cx, y0 = 16, y0 + 18
    left, right = 16 + label_w, WIDTH - 16 - right_w
    y = y0 + 30
    total_max = scale_max or max(sum(v) for _, v, _ in bars)
    for i, (label, values, note) in enumerate(bars):
        h = 22
        out.append(f'<text x="16" y="{y + h / 2 + 4:.1f}" font-size="{FS}" fill="{INK}">{escape(label)}</text>')
        x = left
        for k, (v, color) in enumerate(zip(values, colors, strict=True)):
            w = v / total_max * (right - left)
            last = k == len(values) - 1
            seg_w = max(w - (0 if last else 2), 0.5)
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{seg_w:.1f}" height="{h}" '
                       f'rx="{4 if last else 0}" fill="{color}"/>')
            if last and seg_w > 8:  # square the inner side of the rounded end
                out.append(f'<rect x="{x:.1f}" y="{y}" width="4" height="{h}" fill="{color}"/>')
            text = value_fmt(v)
            if text_width(text, FS_SMALL) + 6 < seg_w:
                ink = SURFACE if k >= dark_from else INK
                out.append(f'<text x="{x + seg_w / 2:.1f}" y="{y + h / 2 + 4:.1f}" font-size="{FS_SMALL}" fill="{ink}" '
                           f'text-anchor="middle">{escape(text)}</text>')
            x += w
        if note:
            out.append(f'<text x="{x + 8:.1f}" y="{y + h / 2 + 4:.1f}" font-size="{FS_SMALL}" fill="{INK}">'
                       f'{escape(note)}</text>')
        y += h + (22 if i in gap_after else 10)
    return out, y + 6


def grouped_panel(title: str, groups: list[tuple[str, list[float]]], series: list[tuple[str, str]], x0: float,
                  y0: float, w: float, h: float, vmax: float, fmt, bar_w: float = 34) -> list[str]:
    """Vertical bars: one group per model, one bar per series (harness), value labels on top."""
    out = [f'<text x="{x0}" y="{y0 + 14}" font-size="{FS}" font-weight="600" fill="{INK}">{escape(title)}</text>']
    top, bottom = y0 + 32, y0 + h - 22
    out.append(f'<line x1="{x0}" y1="{bottom}" x2="{x0 + w}" y2="{bottom}" stroke="{INK_3}" stroke-width="1"/>')
    band = w / len(groups)
    for g, (name, values) in enumerate(groups):
        gx = x0 + band * g + band / 2
        out.append(f'<text x="{gx:.1f}" y="{bottom + 16}" font-size="{FS_SMALL}" fill="{INK_2}" '
                   f'text-anchor="middle">{escape(name)}</text>')
        n = len(values)
        for k, (v, (_, color)) in enumerate(zip(values, series, strict=True)):
            bx = gx + (k - n / 2) * (bar_w + 2) + 1
            bh = max(v / vmax * (bottom - top), 0.0)
            if bh > 0:
                r = 4 if bh >= 4 else round(bh, 1)  # a very low bar must not round below the baseline
                out.append(f'<path d="M{bx:.1f},{bottom} V{bottom - bh + r:.1f} q0,-{r} {r},-{r} H{bx + bar_w - r:.1f} '
                           f'q{r},0 {r},{r} V{bottom} Z" fill="{color}"/>')
            out.append(f'<text x="{bx + bar_w / 2:.1f}" y="{bottom - bh - 5:.1f}" font-size="{FS_SMALL}" fill="{INK}" '
                       f'text-anchor="middle">{escape(fmt(v))}</text>')
    return out


# ---------------------------------------------------------------- figures

def svg(title: str, body: list[str], height: float) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height:.0f}" '
            f'viewBox="0 0 {WIDTH} {height:.0f}" font-family="{FONT}" role="img" aria-label="{escape(title)}">\n'
            f'<title>{escape(title)}</title>\n<rect width="{WIDTH}" height="{height:.0f}" fill="{SURFACE}"/>\n'
            + "\n".join(body) + "\n</svg>\n")


Figure = tuple[str, str, list[str], float]  # file name, title, SVG body, height


def fig_mc115() -> Figure:
    series = [Series("Bốn lượt, KTC 95%", BLUE, "circle"), Series("Chỉ lượt 1–2", ORANGE, "circle", False),
              Series("Chỉ lượt 3–4", AQUA, "diamond", False)]
    body, _ = legend(series, 16, 16)
    cols = ["Bốn lượt", "p gốc", "p sau Holm", "Ý nghĩa"]
    mc = [Row("OMPF − DSHF", [(-7.42, (-10.87, -3.76)), (-8.94, None), (-5.89, None)], ["−7,42", "0,0001", "0,0003", "Có"]),
          Row("DSHF − B", [(3.46, (-0.30, 7.52)), (5.08, None), (1.83, None)], ["+3,46", "0,091", "0,091", "Không"]),
          Row("OMPF − B", [(-3.96, (-7.22, -0.61)), (-3.86, None), (-4.07, None)], ["−3,96", "0,026", "0,053", "Không"])]
    part, y = dot_panel("Trắc nghiệm, 246 câu, điểm độ chính xác", mc, series, (-12, 10), 30,
                        label_w=112, value_cols=cols, col_w=82)
    body += part
    vb = [Row("OMPF − DSHF", [(-2.62, (-4.72, -0.42)), (-4.28, None), (-0.95, None)], ["−2,62", "0,023", "0,023", "Có"]),
          Row("DSHF − C", [(17.37, (15.02, 19.71)), (18.77, None), (15.98, None)], ["+17,37", "<0,0001", "0,0002", "Có"]),
          Row("OMPF − C", [(14.76, (12.67, 16.84)), (14.49, None), (15.03, None)], ["+14,76", "<0,0001", "0,0002", "Có"])]
    part, y = dot_panel("ViBidLQA, 400 câu, điểm token-F1", vb, series, (-6, 22), y + 6, label_w=112,
                        value_cols=cols, unit="Chênh lệch, điểm", col_w=82)
    body += part
    return "hinh_5_2_mc115_bon_luot.svg", "Hình 5.2. MC-115: chênh lệch theo bốn lượt và theo từng đợt", body, y


def fig_stages() -> Figure:
    parts = ["Không tìm thấy file", "Thấy nhưng không mở", "Mở, chưa tới điều luật", "Đã đọc tới điều luật"]
    bars = [("DSHF · trắc nghiệm", [11.6, 18.9, 12.7, 56.7], "79,2; lift +6,7"),
            ("OMPF · trắc nghiệm", [19.8, 47.6, 11.3, 21.3], "66,7; lift −2,6"),
            ("DSHF · ViBidLQA", [22.3, 14.0, 21.3, 41.9], "46,4; lift +33,0"),
            ("OMPF · ViBidLQA", [11.8, 26.0, 41.5, 20.8], "41,0; lift +26,6")]
    body, y = stacked_bars(bars, parts, ORDINAL, 10, label_w=140, right_w=118, gap_after=(1,), scale_max=100.5)
    body.append(f'<text x="{WIDTH - 16}" y="{48}" font-size="{FS_SMALL}" fill="{INK_2}" text-anchor="end">'
                f'Điểm khi đã đọc</text>')
    return "hinh_5_3_buoc_tra_cuu.svg", "Hình 5.3. Lượt chạy theo bước tra cứu", body, y


def fig_decomposition() -> Figure:
    parts = ["Phần do tỉ lệ đọc", "Phần trong cùng trạng thái đọc"]
    bars = [("Trắc nghiệm", [0.93, 13.51], "14,44 [8,89; 20,22]"),
            ("ViBidLQA, token-F1", [4.84, 6.80], "11,64 [7,79; 15,58]"),
            ("ViBidLQA, giám khảo", [9.40, 2.85], "12,25 [7,25; 17,37]")]
    body, y = stacked_bars(bars, parts, (BLUE, ORANGE), 10, label_w=140, right_w=140, dark_from=0,
                           value_fmt=lambda v: vn_number(v, 2), scale_max=15.0)
    return "hinh_5_4_tach_tuong_tac.svg", "Hình 5.4. Chênh lệch giữa hai mô hình theo bước đọc và bước trả lời", body, y


def fig_flows() -> Figure:
    series = [("dsh", BLUE), ("omp", ORANGE)]
    body: list[str] = []
    cx = 16
    for name, color in series:
        body.append(f'<rect x="{cx}" y="10" width="11" height="11" rx="2" fill="{color}"/>')
        body.append(f'<text x="{cx + 16}" y="20" font-size="{FS_SMALL}" fill="{INK_2}">{name}</text>')
        cx += 70
    pct = lambda v: vn_number(v, 0)  # noqa: E731
    panels = [("Điểm trắc nghiệm", [("Qwen", [77.4, 68.5]), ("MiMo", [85.6, 91.3])], 100, lambda v: vn_number(v, 1)),
              ("Lần đọc do mô hình tự chọn khoảng, %", [("Qwen", [77.8, 63.5]), ("MiMo", [98.6, 94.3])], 100, pct),
              ("Lần đọc do harness tự chia trang, %", [("Qwen", [0.0, 32.4]), ("MiMo", [0.0, 2.8])], 100, pct),
              ("Trả lời ngay sau grep, không đọc, %", [("Qwen", [12.8, 51.0]), ("MiMo", [22.2, 30.1])], 100, pct)]
    w, h = (WIDTH - 48) / 2, 170
    for i, (title, groups, vmax, fmt) in enumerate(panels):
        x0 = 16 + (i % 2) * (w + 16)
        y0 = 34 + (i // 2) * (h + 12)
        body += grouped_panel(title, groups, series, x0, y0, w, h, vmax, fmt)
    return "hinh_5_5_luong_hanh_dong.svg", "Hình 5.5. Luồng hành động ở trắc nghiệm", body, 34 + 2 * (h + 12)


def fig_mc_strict() -> Figure:
    series = [Series("Bộ trích đăng ký", BLUE, "circle"), Series("Chấm chặt: chỉ một chữ cái", ORANGE, "square")]
    body, _ = legend(series, 16, 16)
    rows = [Row("Qwen: OMPF − DSHF", [(-8.94, (-14.0, -3.9)), (12.60, (6.7, 18.3))]),
            Row("MiMo: OMPF − DSHF", [(5.69, (2.8, 8.5)), (10.37, (6.1, 14.4))]),
            Row("Muse: OMPF − DSHF", [(-1.02, (-2.85, 0.61)), (-1.42, (-3.46, 0.20))]),
            Row("MiMo trừ Qwen", [(14.63, (8.9, 20.5)), (-2.24, (-9.8, 5.1))]),
            Row("Qwen: OMPS − OMPF", [(4.27, (-0.6, 8.9)), (-13.01, (-18.1, -7.9))]),
            Row("MiMo: OMPS − OMPF", [(-2.85, (-5.5, -0.6)), (-10.37, (-14.6, -6.1))]),
            Row("Muse: OMPS − OMPF", [(0.81, (-0.20, 1.83)), (1.02, (-0.20, 2.24))]),
            Row("MiMo trừ Qwen, sau đổi prompt", [(7.52, (1.6, 13.2)), (0.41, (-6.9, 7.3))])]
    part, y = dot_panel("Trắc nghiệm, 246 câu, điểm độ chính xác", rows, series, (-20, 22), 26, label_w=228,
                        value_cols=["Đăng ký", "Chặt"], unit="Chênh lệch, điểm")
    return "hinh_5_6_trac_nghiem_cham_chat.svg", "Hình 5.7. Trắc nghiệm theo hai cách chấm", body + part, y


def fig_vibidlqa_metrics() -> Figure:
    """Judge column: Qwen and MiMo from the 2026-11-28 pass, Muse from the 2026-12-01 pass (report e59e79da...).
    Muse's token-F1 as MC-119 registered it; its recall from the 2026-12-01 report."""
    series = [Series("token-F1, đăng ký", BLUE, "circle"), Series("Recall", ORANGE, "square"),
              Series("Giám khảo", AQUA, "diamond")]
    body, _ = legend(series, 16, 16)
    rows = [Row("Qwen: OMPF − DSHF", [(-4.28, (-7.24, -1.27)), (-8.49, (-12.52, -4.70)), (-13.50, (-18.0, -8.88))]),
            Row("MiMo: OMPF − DSHF", [(7.36, (4.96, 9.71)), (-2.61, (-4.11, -1.21)), (-1.25, (-3.0, 0.38))]),
            Row("Muse: OMPF − DSHF", [(-1.93, (-2.98, -0.83)), (-2.32, (-3.64, -1.13)), (-2.50, (-4.38, -0.75))]),
            Row("MiMo trừ Qwen", [(11.64, (7.91, 15.53)), (5.88, (1.72, 10.11)), (12.25, (7.62, 17.25))]),
            Row("Qwen: OMPS − OMPF", [(5.74, (2.93, 8.47)), (8.26, (4.46, 12.08)), (12.62, (8.25, 17.0))]),
            Row("MiMo: OMPS − OMPF", [(-9.00, (-11.41, -6.75)), (2.38, (0.96, 3.94)), (0.0, (-1.5, 1.5))]),
            Row("Muse: OMPS − OMPF", [(0.76, (-0.16, 1.68)), (1.00, (0.00, 2.11)), (0.62, (-0.88, 2.13))]),
            Row("MiMo trừ Qwen, sau đổi prompt", [(-3.10, (-7.18, 0.82)), (0.0, (-4.35, 4.39)), (-0.38, (-4.88, 4.25))])]
    part, y = dot_panel("ViBidLQA, 400 câu, điểm", rows, series, (-21, 21), 26, label_w=228,
                        value_cols=["F1", "Recall", "Giám khảo"], unit="Chênh lệch, điểm")
    return "hinh_5_7_vibidlqa_ba_thuoc_do.svg", "Hình 5.7. ViBidLQA theo ba thước đo", body + part, y


def fig_mc118() -> Figure:
    """Judge column: H1-H4 from the 2026-11-26 full pass, Muse from the 2026-12-01 pass (report 912ae5f4...)."""
    series = [Series("R, đăng ký", BLUE, "circle"), Series("token-F1", ORANGE, "square"),
              Series("Giám khảo", AQUA, "diamond")]
    body, _ = legend(series, 16, 16)
    rows = [Row("H1: Qwen OMPF − DSHF", [(2.43, (-1.12, 6.11)), (2.84, (-0.37, 6.16)), (1.12, (-2.75, 5.25))]),
            Row("H2: MiMo OMPF − DSHF", [(-0.47, (-2.18, 1.21)), (5.07, (2.81, 7.27)), (0.0, (-1.62, 1.5))]),
            Row("H3: chênh lệch hai mô hình", [(-2.89, (-6.82, 0.91)), (2.23, (-1.62, 5.94)), (-1.12, (-5.5, 2.88))]),
            Row("H4: giảm khi đổi prompt", [(-1.27, (-4.84, 2.60)), (-6.58, (-10.21, -3.01)), (-5.50, (-9.38, -1.62))]),
            Row("Muse: OMPF − DSHF", [(0.40, (-1.37, 2.08)), (-0.56, (-2.23, 0.96)), (-0.75, (-2.75, 1.13))]),
            Row("Muse: OMPS − OMPF", [(0.24, (-0.92, 1.36)), (0.80, (-0.35, 1.96)), (0.0, (-1.13, 1.13))])]
    part, y = dot_panel("Đọc hiểu phổ thông, 400 câu, điểm", rows, series, (-12, 10), 26, label_w=215,
                        value_cols=["R", "F1", "Giám khảo"], unit="Chênh lệch, điểm")
    return "hinh_5_8_mc118_kiem_dinh.svg", "Hình 5.9. Đọc hiểu phổ thông: các phép kiểm định theo ba thước đo", body + part, y


SCORE_SERIES = [("Hỏi thẳng (B hoặc C)", "#9aa3ad"), ("DSHF", BLUE), ("OMPF", ORANGE), ("OMPS", AQUA)]
# Mean score per model and arm, draws 1-2: the no-tool baseline (B or C) and the three agent arms.
# Qwen: MC-111 to MC-114 and MC-117; MiMo: MC-116 and MC-117; reading: MC-118; Muse: MC-119.
SCORE_PANELS = {
    "mc": ("Trắc nghiệm luật, 246 câu: độ chính xác, %",
           [("Qwen3.5-9B", [72.4, 77.4, 68.5, 72.8]), ("MiMo-V2.6-Flash", [81.5, 85.6, 91.3, 88.4]),
            ("Muse Spark 1.3", [90.0, 93.3, 92.3, 93.1])]),
    "vibidlqa": ("ViBidLQA, 400 câu: token-F1",
                 [("Qwen3.5-9B", [13.9, 32.6, 28.3, 34.1]), ("MiMo-V2.6-Flash", [24.8, 51.3, 58.6, 49.6]),
                  ("Muse Spark 1.3", [41.6, 75.3, 73.3, 74.1])]),
    "reading": ("Reading-400, 400 câu: gold-token recall R",
                [("Qwen3.5-9B", [24.3, 49.4, 51.9, 54.6]), ("MiMo-V2.6-Flash", [32.1, 78.8, 78.3, 79.8]),
                 ("Muse Spark 1.3", [33.1, 72.7, 73.1, 73.3])]),
}


def meaning_panel() -> tuple[str, list[tuple[str, list[float]]]]:
    """ViBidLQA by meaning, the same answers as the token-F1 panel. Labels by Claude Opus: 5.6 for direct asking,
    5.5 for the agent arms; allowed in one chart by the anchor rule of the 2026-12-28 plan."""
    data = json.loads(LEGAL_DIRECT.read_text(encoding="utf-8"))
    if not data["anchors"]["one_chart_allowed"]:
        raise SystemExit("Error: the two judges disagree too much on the anchors for one chart")
    means = data["arm_means_points"]
    for key, (name, values) in zip(("qwen", "mimo", "muse"), SCORE_PANELS["vibidlqa"][1], strict=True):
        if any(abs(a - b) > 0.051 for a, b in zip(means["token_f1"][key].values(), values, strict=True)):
            raise SystemExit(f"Error: {name}: the judged answers do not have the token-F1 of the chart")
    half_up = lambda v: math.floor(v * 10 + 0.5) / 10  # noqa: E731
    return ("ViBidLQA, 400 câu: đúng theo nghĩa, %",
            [(name, [half_up(means["meaning"][key][arm]) for arm in ("C", "DSHF", "OMPF", "OMPS")])
             for key, (name, _) in zip(("qwen", "mimo", "muse"), SCORE_PANELS["vibidlqa"][1], strict=True)])


def _score_figure(keys: tuple[str, ...], h: float = 190) -> tuple[list[str], float]:
    body: list[str] = []
    cx = 16
    for name, color in SCORE_SERIES:
        body.append(f'<rect x="{cx}" y="10" width="11" height="11" rx="2" fill="{color}"/>')
        body.append(f'<text x="{cx + 16}" y="20" font-size="{FS_SMALL}" fill="{INK_2}">{escape(name)}</text>')
        cx += 16 + text_width(name, FS_SMALL) + 22
    one = lambda v: vn_number(v, 1)  # noqa: E731
    for i, key in enumerate(keys):
        title, groups = meaning_panel() if key == "vibidlqa_meaning" else SCORE_PANELS[key]
        body += grouped_panel(title, groups, SCORE_SERIES, 16, 34 + i * (h + 8), WIDTH - 32, h, 100, one, bar_w=44)
    return body, 34 + len(keys) * (h + 8)


def fig_scores() -> Figure:
    """Chapter 5 legal set only (section 5.3); Reading-400 has its own figure in section 5.5."""
    body, height = _score_figure(("mc", "vibidlqa", "vibidlqa_meaning"), h=160)
    return "hinh_5_1_diem_ba_mo_hinh.svg", "Hình 5.1. Điểm của ba mô hình theo nhánh trên tập luật", body, height


def fig_scores_reading() -> Figure:
    body, height = _score_figure(("reading",))
    return ("hinh_5_5_doc_hieu_diem_theo_nhanh.svg", "Hình 5.5. Reading-400: điểm của ba mô hình theo nhánh",
            body, height)


def fig_mc119() -> Figure:
    """OMPF - DSHF per model and set, registered metrics: Qwen and MiMo as their cards report them (MC-114, MC-116,
    MC-118), Muse from MC-119's registered reports (93302d20..., ec945009...)."""
    series = [Series("Qwen3.5-9B", BLUE, "circle"), Series("MiMo-V2.6-Flash", ORANGE, "square"),
              Series("Muse Spark 1.3", AQUA, "diamond")]
    body, _ = legend(series, 16, 16)
    rows = [Row("Trắc nghiệm luật, độ chính xác", [(-8.94, (-14.0, -3.9)), (5.69, (2.8, 8.5)), (-1.02, (-2.85, 0.61))]),
            Row("ViBidLQA, token-F1", [(-4.28, (-7.24, -1.27)), (7.36, (4.96, 9.71)), (-1.93, (-2.98, -0.83))])]
    part, y = dot_panel("OMPF − DSHF theo mô hình", rows, series, (-16, 12), 26, label_w=228,
                        value_cols=["Qwen", "MiMo", "Muse"], unit="Chênh lệch, điểm")
    return "hinh_5_9_mc119_ba_mo_hinh.svg", "Hình 5.2. omp − dsh của ba mô hình trên tập luật", body + part, y


FIGURES = (fig_scores, fig_scores_reading, fig_mc119, fig_stages, fig_decomposition, fig_flows, fig_mc_strict, fig_vibidlqa_metrics,
           fig_mc118, fig_mc115)


def render_png(svg_path: Path, height: float) -> None:
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Error: headless Chrome is needed for the PNG copies (use --no-png to skip)")
    png = svg_path.with_suffix(".png")
    with tempfile.TemporaryDirectory() as profile:
        argv = [chrome, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
                "--force-device-scale-factor=2", f"--window-size={WIDTH},{int(height) + 1}",
                f"--screenshot={png}", svg_path.as_uri()]
        subprocess.run(argv, check=True, capture_output=True, timeout=120)  # nosec B603 - fixed argv, no shell


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chapter 5 figures (stdlib SVG, 2x PNG via headless Chrome).")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--no-png", action="store_true")
    args = ap.parse_args(argv)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for fn in FIGURES:
        name, title, body, height = fn()
        path = args.out_dir / name
        path.write_text(svg(title, body, height), encoding="utf-8")
        if not args.no_png:
            render_png(path, height)
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
