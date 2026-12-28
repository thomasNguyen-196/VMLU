"""Figures for thesis chapter 4: four models on six Vietnamese datasets, direct API against omp with full tools,
B against S on the wide phase, and before/after the self-repair loop. Stdlib SVG plus a 2x PNG, with the helpers
of plot_ch5_charts.

No reading cell of the two MiMo models is drawn (thesis decision of 2026-12-15): answering directly, MiMo bolds the
answer and appends working or a list, so token-F1 scores many right answers low (on Vi-DROP 71 of MiMo-V2.6-Flash's
95 answers under 0.5 still contain the gold answer, against 2 of Qwen's 74). Chapter 4 compares reading on Qwen and
Muse Spark 1.3 only.

The first two figures read the registered results published in web/data/vi-multimodel-main-results.json
(MC-53 to MC-56) and web/data/benchmark-reports.json (MC-80 to MC-89) and fail if a cell is missing. The wide-phase
and self-repair figures carry the numbers of the registered chapter-4 tables they replace (MC-90/91/92 wide report;
MC-104 and MC-105 self-loop reports), whose source reports live in gitignored all_res/ directories.

  .venv/bin/python -m code_benchmark.plot_ch4_baseline [--no-png]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

try:
    from code_benchmark import plot_ch5_charts as pc
    from code_benchmark.plot_cost_quality import INK, INK_2, OUT_DIR, ROOT, vn_number
except ImportError:  # executed from code_benchmark/
    import plot_ch5_charts as pc  # type: ignore[no-redef]
    from plot_cost_quality import INK, INK_2, OUT_DIR, ROOT, vn_number  # type: ignore[no-redef]

YELLOW = "#eda100"  # categorical slot 4; adjacent pairs of slots 1-4 pass the palette checks
MODELS = (("muse-spark-1-3-contributor", "Muse Spark 1.3", pc.BLUE), ("mimo-v2-6-flash", "MiMo V2.6 Flash", pc.ORANGE),
          ("mimo-v2-5", "MiMo V2.5", pc.AQUA), ("qwen3-5-9b-65k", "Qwen3.5-9B", YELLOW))
MC = (("vi-multimodel-v1-vmlu-valid", "VMLU valid"), ("vi-multimodel-v1-legal-mc-146", "Legal MC"),
      ("vi-multimodel-v1-legal-nli-150", "Legal NLI"))
READING = (("vi-multimodel-v1-vi-squad-200", "Vi-SQuAD"), ("vi-multimodel-v1-vi-drop-200", "Vi-DROP"),
           ("vi-multimodel-v1-bidlqa-test", "ViBidLQA test"))
DIRECT_OMP = (("Qwen3.5-9B", "qwen-direct-mc83", "qwen-omp-full-tools-mc88", YELLOW),
              ("MiMo V2.6 Flash", "mimo26-direct-mc85", "mimo-omp-full-tools-mc89", pc.ORANGE),
              ("Muse Spark 1.3", "muse13-direct", "muse13-omp-full-tools-mc86-r2", pc.BLUE))
# Models whose reading scores the direct-versus-omp figure leaves out: answer format, not content, drives their
# token-F1. Hình 4.1 does draw them, because that format is the behaviour the baseline shows (owner, 22/12/2026).
NO_READING = {"mimo-v2-6-flash", "mimo-v2-5", "MiMo V2.6 Flash"}
DATASETS_DO = (("VMLU Valid", "accuracy", "VMLU valid"), ("VMLU Dev", "accuracy", "VMLU dev"),
               ("Legal NLI", "accuracy", "Legal NLI"), ("Vi-SQuAD", "token_f1", "Vi-SQuAD"),
               ("Vi-DROP", "token_f1", "Vi-DROP"), ("ViBidLQA Test", "token_f1", "ViBidLQA test"))


def main_scores() -> dict[tuple[str, str], float]:
    data = json.loads((ROOT / "web/data/vi-multimodel-main-results.json").read_text(encoding="utf-8"))
    out = {}
    for cell in data["cells"]:
        value = cell.get("accuracy") if cell.get("accuracy") is not None else cell.get("token_f1")
        out[(cell["profile_id"], cell["dataset_id"])] = value
    for pid, _, _ in MODELS:
        for did, _ in MC + READING:
            if out.get((pid, did)) is None:
                raise SystemExit(f"Error: no score for {pid} on {did}")
    return out


def report_scores() -> dict[tuple[str, str, str], float]:
    data = json.loads((ROOT / "web/data/benchmark-reports.json").read_text(encoding="utf-8"))
    out = {}
    for report in data["reports"]:
        for b in report["benchmarks"]:
            if b["level"] == "dataset":
                out[(report["id"], b["dataset"], b["metric"])] = b["score"]
    return out


def fig_four_models() -> tuple[str, str, list[str], float]:
    scores = main_scores()
    series = [(name, color) for _, name, color in MODELS]
    body: list[str] = []
    cx = 16
    for name, color in series:
        body.append(f'<rect x="{cx}" y="10" width="12" height="12" rx="2" fill="{color}"/>')
        body.append(f'<text x="{cx + 17}" y="21" font-size="{pc.FS_SMALL}" fill="{INK_2}">{name}</text>')
        cx += 17 + pc.text_width(name, pc.FS_SMALL) + 22
    h = 230
    panels = (("Trắc nghiệm: độ chính xác, %", MC, MODELS),
              ("Đọc hiểu: token-F1", READING, MODELS))
    for k, (title, datasets, models) in enumerate(panels):
        groups = [(label, [scores[(pid, did)] for pid, _, _ in models]) for did, label in datasets]
        body += four_bar_panel(title, groups, [(name, color) for _, name, color in models], 16, 38 + k * (h + 14),
                               pc.WIDTH - 32, h)
    return ("hinh_4_1_bon_mo_hinh.svg", "Hình 4.1. Bốn mô hình trên sáu bộ dữ liệu tiếng Việt", body,
            38 + 2 * (h + 14))


COMPLIANCE = ROOT / "docs/research/format-compliance-main-v1-2026-12-22.json"


def fig_compliance() -> tuple[str, str, list[str], float]:
    """Share of answers in the format the prompt asked for (analyze_format_compliance.py, main-v1 baseline)."""
    data = json.loads(COMPLIANCE.read_text(encoding="utf-8"))["profiles"]
    body: list[str] = []
    cx = 16
    for _, name, color in MODELS:
        body.append(f'<rect x="{cx}" y="10" width="12" height="12" rx="2" fill="{color}"/>')
        body.append(f'<text x="{cx + 17}" y="21" font-size="{pc.FS_SMALL}" fill="{INK_2}">{name}</text>')
        cx += 17 + pc.text_width(name, pc.FS_SMALL) + 22
    h = 230
    panels = (("Trắc nghiệm: chỉ ghi một chữ cái, % câu", MC), ("Đọc hiểu: một dòng, ngắn gọn, % câu", READING))
    for k, (title, datasets) in enumerate(panels):
        groups = [(label, [data[pid][did]["pct"] for pid, _, _ in MODELS]) for did, label in datasets]
        body += four_bar_panel(title, groups, [(name, color) for _, name, color in MODELS], 16, 38 + k * (h + 14),
                               pc.WIDTH - 32, h)
    return ("hinh_4_2_tuan_thu_dinh_dang.svg", "Hình 4.2. Tỉ lệ câu trả lời đúng định dạng câu lệnh yêu cầu", body,
            38 + 2 * (h + 14))


def four_bar_panel(title: str, groups: list[tuple[str, list[float]]], series: list[tuple[str, str]], x0: float,
                   y0: float, w: float, h: float, digits: int = 0) -> list[str]:
    out = [f'<text x="{x0}" y="{y0 + 16}" font-size="{pc.FS}" font-weight="600" fill="{INK}">{title}</text>']
    top, bottom = y0 + 40, y0 + h - 24
    out.append(f'<line x1="{x0}" y1="{bottom}" x2="{x0 + w}" y2="{bottom}" stroke="#8a8984" stroke-width="1"/>')
    band, bar_w = w / len(groups), 30
    for g, (name, values) in enumerate(groups):
        gx = x0 + band * g + band / 2
        out.append(f'<text x="{gx:.1f}" y="{bottom + 18}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
                   f'text-anchor="middle">{name}</text>')
        n = len(values)
        for k, (v, (_, color)) in enumerate(zip(values, series, strict=True)):
            bx = gx + (k - n / 2) * (bar_w + 2) + 1
            bh = v / 100 * (bottom - top)
            out.append(f'<path d="M{bx:.1f},{bottom} V{bottom - bh + 4:.1f} q0,-4 4,-4 H{bx + bar_w - 4:.1f} '
                       f'q4,0 4,4 V{bottom} Z" fill="{color}"/>')
            out.append(f'<text x="{bx + bar_w / 2:.1f}" y="{bottom - bh - 5:.1f}" font-size="{pc.FS_SMALL - 1.5}" '
                       f'fill="{INK}" text-anchor="middle">{vn_number(v, digits)}</text>')
    return out


def fig_direct_vs_omp() -> tuple[str, str, list[str], float]:
    scores = report_scores()
    series = [pc.Series(name, color, shape) for (name, _, _, color), shape in
              zip(DIRECT_OMP, ("circle", "square", "diamond"), strict=True)]
    body, _ = pc.legend(series, 16, 16)
    rows = []
    for dataset, metric, label in DATASETS_DO:
        values = []
        for name, direct, omp, _ in DIRECT_OMP:
            if metric == "token_f1" and name in NO_READING:
                values.append(None)
                continue
            d, o = scores.get((direct, dataset, metric)), scores.get((omp, dataset, metric))
            if d is None or o is None:
                raise SystemExit(f"Error: missing {dataset} {metric} for {direct} or {omp}")
            values.append((round(o - d, 2), None))
        rows.append(pc.Row(label, values))
    part, y = pc.dot_panel("omp đủ công cụ trừ gọi API trực tiếp, điểm", rows, series, (-16, 6), 26, label_w=150,
                           value_cols=["Qwen", "MiMo", "Muse"], unit="Chênh lệch, điểm")
    return "hinh_4_2_truc_tiep_va_omp.svg", "Hình 4.2. Gọi API trực tiếp so với qua omp đủ công cụ", body + part, y


# Wide phase, MC-90 to MC-92: mean of the two draws per arm (accuracy for MC, token-F1 v2 for reading), and the
# items S rescued and broke against B on draw 1 (exact match for reading).
WIDE = (("Legal MC", 85.1, 86.2, 9, 11), ("Legal NLI", 92.0, 87.7, 4, 9), ("Vi-SQuAD", 92.8, 89.3, 18, 32),
        ("Vi-DROP", 54.5, 75.9, 54, 17), ("ViBidLQA", 64.6, 65.9, 64, 49))
# Self-repair loop: (dataset, before, after, always-S, registered test met) for Qwen and MiMo. The first row is
# MC-104 on 603 new items; the others are MC-105 (accuracy for MC, token-F1 v3 for reading).
LOOP = (("Câu mới, 603 câu", (69.0, 76.3, 74.0, True), (76.3, 78.4, 78.8, False)),
        ("VMLU valid", (69.9, 82.0, 80.4, True), (77.8, 83.2, 82.4, True)),
        ("Legal MC", (91.1, 87.0, 82.9, False), (91.8, 92.5, 91.8, False)),
        ("Legal NLI", (90.7, 89.3, 83.3, False), (89.3, 88.7, 89.3, False)),
        ("Vi-SQuAD", (89.7, 90.0, 89.8, False), (88.9, 91.3, 90.6, False)),
        ("Vi-DROP", (54.3, 69.7, 75.4, True), (54.0, 76.0, 77.6, True)),
        ("ViBidLQA test", (65.0, 69.7, 67.6, True), (72.9, 78.1, 76.6, True)))


LOOP_READING = {"Vi-SQuAD", "Vi-DROP", "ViBidLQA test"}
# MC-104, 603 new items (thesis table A.6): (accuracy, mean tokens per item) of direct asking, the self-repair loop,
# CoT for every item and a vote over three CoT answers.
NEW_ITEMS = (("Qwen3.5-9B", ((69.0, 118), (76.3, 1334), (74.0, 1049), (76.5, 3135))),
             ("MiMo V2.6 Flash", ((76.3, 423), (78.4, 1390), (78.8, 1137), (80.3, 3619))))


SEMANTIC = ROOT / "docs/research/semantic-accuracy-design-set-2026-12-27.json"
SEMANTIC_KEYS = {"Vi-SQuAD": "squad", "Vi-DROP": "drop", "ViBidLQA": "bidlqa"}
# ViBidLQA was read again together with the second direct draw; the figure shares that pass with the table of 4.3.
REDRAW = ROOT / "docs/research/semantic-redraw-vibidlqa-2026-12-28/results.json"


def swatches(items: tuple[tuple[str, str], ...], y: float) -> list[str]:
    out, cx = [], 16.0
    for name, color in items:
        out.append(f'<rect x="{cx:.1f}" y="{y}" width="12" height="12" rx="2" fill="{color}"/>')
        out.append(f'<text x="{cx + 17:.1f}" y="{y + 11}" font-size="{pc.FS_SMALL}" fill="{INK_2}">{name}</text>')
        cx += 17 + pc.text_width(name, pc.FS_SMALL) + 22
    return out


def fig_wide() -> tuple[str, str, list[str], float]:
    """Qwen3.5-9B on the design set. Reading is drawn twice: by the automatic metric and by meaning
    (an estimate from the reviewed answers of draw 1: analyze_semantic_by_dataset.py, and for ViBidLQA
    review_semantic_redraw.py)."""
    data = json.loads(SEMANTIC.read_text(encoding="utf-8"))
    if data["model"] != "Qwen3.5-9B":
        raise SystemExit(f"Error: {SEMANTIC.name} is not about Qwen3.5-9B")
    meaning = {name: data["datasets"][key] for name, key in SEMANTIC_KEYS.items()}
    again = json.loads(REDRAW.read_text(encoding="utf-8"))["strict"]
    if again["population"] != meaning["ViBidLQA"]["n"]:
        raise SystemExit(f"Error: {REDRAW.name} does not cover the ViBidLQA items of the design set")
    share = 100 / again["population"]
    meaning["ViBidLQA"] = {**meaning["ViBidLQA"], "b_meaning": {"pct": again["right_B1"]["items"] * share},
                           "s_meaning": {"pct": again["right_S1"]["items"] * share},
                           "rescued_meaning": again["fixed_cot"], "broken_meaning": again["broken_cot"]}
    series = (("Hỏi thẳng", pc.BLUE), ("CoT, suy luận từng bước", pc.ORANGE))
    body = [f'<text x="16" y="22" font-size="{pc.FS}" font-weight="600" fill="{INK}">'
            f'Mô hình: Qwen3.5-9B, tập thiết kế 1.239 câu</text>', *swatches(series, 34)]
    full, h, y0 = pc.WIDTH - 32, 146, 54
    mc = [(name, [b, s]) for name, b, s, _, _ in WIDE if name not in meaning]
    reading = [(name, [b, s]) for name, b, s, _, _ in WIDE if name in meaning]
    split = full * len(mc) / len(WIDE)
    body += four_bar_panel("Trắc nghiệm: độ chính xác, %", mc, list(series), 16, y0, split - 14, h, 1)
    body += four_bar_panel("Đọc hiểu: token-F1", reading, list(series), 16 + split + 14, y0,
                           full - split - 14, h, 1)
    y1 = y0 + h + 6
    by_meaning = [(name, [meaning[name]["b_meaning"]["pct"], meaning[name]["s_meaning"]["pct"]]) for name, _ in reading]
    body += four_bar_panel("Đọc hiểu: đúng theo nghĩa, %", by_meaning, list(series), 16 + split + 14, y1,
                           full - split - 14, h, 1)
    for k, line in enumerate(("Điểm theo nghĩa là ước", "tính từ các câu trả lời", "được duyệt ở lượt 1.", "Hai khung trên là trung", "bình hai lượt.")):
        body.append(f'<text x="16" y="{y1 + 40 + 18 * k}" font-size="{pc.FS_SMALL}" fill="{INK_2}">{line}</text>')
    y2 = y1 + h + 10
    body.append(f'<text x="16" y="{y2 + 16}" font-size="{pc.FS}" font-weight="600" fill="{INK}">'
                f'CoT so với hỏi thẳng ở lượt 1, số câu</text>')
    body += swatches((("CoT sửa đúng", pc.AQUA), ("CoT làm sai", YELLOW)), y2 + 28)
    rows: list[tuple[str, float, float, bool]] = []
    for name, _, _, rescued, broke in WIDE:
        if name not in meaning:
            rows.append((name, rescued, broke, True))
            continue
        m = meaning[name]
        if (m["rescued_em"], m["broken_em"]) != (rescued, broke):
            raise SystemExit(f"Error: {name}: exact-match counts differ from the review's")
        rows += [(f"{name}, theo EM", rescued, broke, True),
                 (f"{name}, theo nghĩa", m["rescued_meaning"]["items"], m["broken_meaning"]["items"], False)]
    label_w, top, row_h = 158, y2 + 50, 21
    mid = 16 + label_w + (full - label_w) * 0.45
    unit = min((mid - 16 - label_w - 34) / max(r[2] for r in rows), (16 + full - mid - 40) / max(r[1] for r in rows))
    for i, (label, rescued, broke, exact) in enumerate(rows):
        y = top + i * row_h
        about = "" if exact else "≈"
        body.append(f'<text x="16" y="{y + 14}" font-size="{pc.FS_SMALL}" fill="{INK}">{label}</text>')
        body.append(f'<rect x="{mid + 1:.1f}" y="{y + 2}" width="{rescued * unit:.1f}" height="15" rx="3" fill="{pc.AQUA}"/>')
        body.append(f'<text x="{mid + rescued * unit + 6:.1f}" y="{y + 14}" font-size="{pc.FS_SMALL}" fill="{INK}">'
                    f'{about}{rescued:.0f}</text>')
        body.append(f'<rect x="{mid - 1 - broke * unit:.1f}" y="{y + 2}" width="{broke * unit:.1f}" height="15" rx="3" '
                    f'fill="{YELLOW}"/>')
        body.append(f'<text x="{mid - broke * unit - 6:.1f}" y="{y + 14}" font-size="{pc.FS_SMALL}" fill="{INK}" '
                    f'text-anchor="end">{about}{broke:.0f}</text>')
    bottom = top + len(rows) * row_h
    body.append(f'<line x1="{mid:.1f}" y1="{top - 4}" x2="{mid:.1f}" y2="{bottom - 4}" stroke="{pc.INK_3}" '
                f'stroke-width="1.5"/>')
    return "hinh_4_3_wide_b_va_s.svg", "Hình 4.3. Qwen3.5-9B: hỏi thẳng và CoT trên tập thiết kế", body, bottom + 8


def loop_panel(title: str, rows: list[tuple[str, tuple[float, float, float, bool]]], y0: float,
               x_range: tuple[float, float] = (50, 100), label_w: float = 150, value_w: float = 118
               ) -> tuple[list[str], float]:
    """One row per dataset: hollow dot before, filled dot after, an arrow between them, a diamond for always-S."""
    left, right = 16 + label_w, pc.WIDTH - 16 - value_w
    top, row_h = y0 + 30, 30
    bottom = top + row_h * len(rows)
    lo, hi = x_range
    sx = lambda v: left + (v - lo) / (hi - lo) * (right - left)  # noqa: E731
    out = [f'<text x="16" y="{y0 + 16}" font-size="{pc.FS}" font-weight="600" fill="{INK}">{title}</text>',
           f'<text x="{pc.WIDTH - 22}" y="{top - 6}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
           f'text-anchor="end">Trước → sau</text>']
    for t in range(int(lo), int(hi) + 1, 10):
        out.append(f'<line x1="{sx(t):.1f}" y1="{top}" x2="{sx(t):.1f}" y2="{bottom}" stroke="{pc.GRID}" '
                   f'stroke-width="1"/>')
        out.append(f'<text x="{sx(t):.1f}" y="{bottom + 15}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
                   f'text-anchor="middle">{t}</text>')
    for i, (name, (before, after, always_s, met)) in enumerate(rows):
        cy = top + row_h * (i + 0.5) - 4  # before and after on this line, always-S just below it
        weight = ' font-weight="700"' if met else ""
        out.append(f'<text x="16" y="{cy + 9:.1f}" font-size="{pc.FS}" fill="{INK}">{name}</text>')
        x0, x1 = sx(before), sx(after)
        if abs(x1 - x0) > 9:
            tip = x1 - 7 if x1 > x0 else x1 + 7
            out.append(f'<line x1="{x0:.1f}" y1="{cy:.1f}" x2="{tip:.1f}" y2="{cy:.1f}" stroke="{pc.BLUE}" '
                       f'stroke-width="2"/>')
        out.append(pc.marker("circle", x0, cy, pc.BLUE, False))
        out.append(pc.marker("circle", x1, cy, pc.BLUE, True))
        out.append(pc.marker("diamond", sx(always_s), cy + 10, pc.ORANGE, True, 4))
        out.append(f'<text x="{pc.WIDTH - 22}" y="{cy + 9:.1f}" font-size="{pc.FS_SMALL}" fill="{INK}"{weight} '
                   f'text-anchor="end">{vn_number(before, 1)} → {vn_number(after, 1)}</text>')
    return out, bottom + 24


def fig_loop_new_items() -> tuple[str, str, list[str], float]:
    """Accuracy against tokens on the 603 new items, one panel per model on shared axes. Marks as in fig_loop."""
    for (name, points), row in zip(NEW_ITEMS, LOOP[0][1:], strict=True):
        if tuple(score for score, _ in points[:3]) != row[:3]:
            raise SystemExit(f"Error: {name}: scores on the new items differ from LOOP")
    series = [pc.Series("Hỏi thẳng", pc.BLUE, "circle", False), pc.Series("Vòng tự sửa", pc.BLUE, "circle"),
              pc.Series("CoT cho mọi câu", pc.ORANGE, "diamond"),
              pc.Series("Bỏ phiếu ba lần CoT", pc.ORANGE, "diamond", False)]
    body, _ = pc.legend(series, 16, 18)
    top, bottom, (lo, hi), (x_lo, x_hi) = 66, 256, (68, 82), (80, 6000)
    panel_w = (pc.WIDTH - 32 - 20) / 2
    # label offsets: below the mark where the CoT point sits just above it, otherwise above
    below = {("Qwen3.5-9B", 2), ("MiMo V2.6 Flash", 1)}
    for k, (name, points) in enumerate(NEW_ITEMS):
        x0 = 16 + k * (panel_w + 20)
        left, right = x0 + 26, x0 + panel_w
        sx = lambda v, a=left, b=right: a + math.log(v / x_lo) / math.log(x_hi / x_lo) * (b - a)  # noqa: E731
        sy = lambda v: bottom - (v - lo) / (hi - lo) * (bottom - top)  # noqa: E731
        body.append(f'<text x="{x0:.1f}" y="48" font-size="{pc.FS}" font-weight="600" fill="{INK}">'
                    f'{name}: độ chính xác, %</text>')
        for t in range(lo, hi + 1, 2):
            body.append(f'<line x1="{left:.1f}" y1="{sy(t):.1f}" x2="{right:.1f}" y2="{sy(t):.1f}" '
                        f'stroke="{pc.INK_3 if t == lo else pc.GRID}" stroke-width="1"/>')
            if (t - lo) % 4 == 0:
                body.append(f'<text x="{left - 6:.1f}" y="{sy(t) + 4.5:.1f}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
                            f'text-anchor="end">{t}</text>')
        for t in (100, 300, 1000, 3000):
            body.append(f'<line x1="{sx(t):.1f}" y1="{bottom}" x2="{sx(t):.1f}" y2="{bottom + 4}" stroke="{pc.INK_3}"/>')
            body.append(f'<text x="{sx(t):.1f}" y="{bottom + 18}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
                        f'text-anchor="middle">{vn_number(t)}</text>')
        (y0, t0), (y1, t1) = points[0], points[1]
        body.append(f'<line x1="{sx(t0):.1f}" y1="{sy(y0):.1f}" x2="{sx(t1):.1f}" y2="{sy(y1):.1f}" stroke="{pc.BLUE}" '
                    f'stroke-width="2"/>')
        for i, ((score, tokens), s) in enumerate(zip(points, series, strict=True)):
            x, y = sx(tokens), sy(score)
            body.append(pc.marker(s.shape, x, y, s.color, s.filled))
            dy = 20 if (name, i) in below else -11
            body.append(f'<text x="{x:.1f}" y="{y + dy:.1f}" font-size="{pc.FS_SMALL}" fill="{INK}" text-anchor="middle" '
                        f'paint-order="stroke" stroke="{pc.SURFACE}" stroke-width="3">{vn_number(score, 1)}</text>')
    body.append(f'<text x="{pc.WIDTH / 2:.1f}" y="{bottom + 40}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
                f'text-anchor="middle">Token trung bình mỗi câu, thang log</text>')
    return "hinh_4_4_vong_tu_sua_cau_moi.svg", "Hình 4.4. Vòng tự sửa trên 603 câu mới: điểm và số token", body, bottom + 52


def fig_loop() -> tuple[str, str, list[str], float]:
    series = [pc.Series("Hỏi thẳng, trước", pc.BLUE, "circle", False), pc.Series("Vòng tự sửa, sau", pc.BLUE, "circle"),
              pc.Series("CoT cho mọi câu", pc.ORANGE, "diamond")]
    body, _ = pc.legend(series, 16, 16)
    familiar = [row for row in LOOP if row[0] != "Câu mới, 603 câu"]  # the 603 new items have their own figure
    part, y = loop_panel("Qwen3.5-9B", [(name, q) for name, q, _ in familiar], 26)
    body += part
    part, y = loop_panel("MiMo V2.6 Flash, chỉ trắc nghiệm",
                         [(name, m) for name, _, m in familiar if name not in LOOP_READING], y)
    body += part
    body.append(f'<text x="{(16 + 150 + pc.WIDTH - 16 - 118) / 2:.1f}" y="{y + 8}" font-size="{pc.FS_SMALL}" '
                f'fill="{INK_2}" text-anchor="middle">Điểm: độ chính xác với trắc nghiệm, token-F1 với đọc hiểu</text>')
    return "hinh_4_5_vong_tu_sua_truoc_sau.svg", "Hình 4.5. Trước và sau vòng tự sửa trên sáu bộ quen thuộc", body, y + 18


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chapter 4 figures (stdlib SVG, 2x PNG via headless Chrome).")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--no-png", action="store_true")
    args = ap.parse_args(argv)
    for fn in (fig_four_models, fig_compliance, fig_direct_vs_omp, fig_wide, fig_loop_new_items, fig_loop):
        name, title, body, height = fn()
        path = args.out_dir / name
        path.write_text(pc.svg(title, body, height), encoding="utf-8")
        if not args.no_png:
            pc.render_png(path.resolve(), height)
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
