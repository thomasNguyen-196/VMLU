"""Figures for thesis chapter 4: four models on six Vietnamese datasets, direct API against omp with full tools,
B against S on the wide phase, the steps of the self-repair loop (figure 3.2), and before/after it. Stdlib SVG plus a
2x PNG, with the helpers of plot_ch5_charts.

Reading is drawn by meaning, never by tokens (owner, 2026-12-29): docs/research/reading-by-meaning-2026-12-29, the share
of answers Claude Opus 5.6 judged right against the reference. Only fig_direct_vs_omp, which the thesis no longer uses,
still draws token-F1.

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
# Models whose reading scores the direct-versus-omp figure leaves out: answer format, not content, drives their token-F1.
NO_READING = {"mimo-v2-6-flash", "mimo-v2-5", "MiMo V2.6 Flash"}
DATASETS_DO = (("VMLU Valid", "accuracy", "VMLU valid"), ("VMLU Dev", "accuracy", "VMLU dev"),
               ("Legal NLI", "accuracy", "Legal NLI"), ("Vi-SQuAD", "token_f1", "Vi-SQuAD"),
               ("Vi-DROP", "token_f1", "Vi-DROP"), ("ViBidLQA Test", "token_f1", "ViBidLQA test"))


MEANING = ROOT / "docs/research/reading-by-meaning-2026-12-29"
SETS = (("squad", "Vi-SQuAD", 200), ("drop", "Vi-DROP", 200), ("bidlqa", "ViBidLQA", 603))
JUDGED_AS = {"muse-spark-1-3-contributor": "muse", "mimo-v2-6-flash": "mimo", "mimo-v2-5": "mimo25", "qwen3-5-9b-65k": "qwen"}


def by_meaning(name: str = "results.json") -> dict:
    return json.loads((MEANING / name).read_text(encoding="utf-8"))


def share(points: float, n: int) -> float:
    """The unrounded share behind a published two-decimal value of n answers, so that one decimal rounds correctly."""
    return 100 * round(points * n / 100) / n


def main_scores() -> dict[tuple[str, str], float]:
    data = json.loads((ROOT / "web/data/vi-multimodel-main-results.json").read_text(encoding="utf-8"))
    out = {}
    for cell in data["cells"]:
        if cell.get("accuracy") is not None:
            out[(cell["profile_id"], cell["dataset_id"])] = cell["accuracy"]
    judged = by_meaning()["chapter4_strict"]["4.1"]
    for pid, name in JUDGED_AS.items():
        for (did, _), (key, _, n) in zip(READING, SETS, strict=True):
            out[(pid, did)] = share(judged[name][key], n)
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
              ("Đọc hiểu: đúng theo nghĩa, %", READING, MODELS))
    for k, (title, datasets, models) in enumerate(panels):
        groups = [(label, [scores[(pid, did)] for pid, _, _ in models]) for did, label in datasets]
        body += four_bar_panel(title, groups, [(name, color) for _, name, color in models], 16, 38 + k * (h + 14),
                               pc.WIDTH - 32, h, 1)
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


# Wide phase, MC-90 to MC-92, Qwen on multiple choice: mean accuracy of the two draws per arm, and the items S rescued
# and broke against B on draw 1.
WIDE = (("Legal MC", 85.1, 86.2, 9, 11), ("Legal NLI", 92.0, 87.7, 4, 9))
# Self-repair loop: (dataset, before, after, always-S, registered test met) for Qwen and MiMo. The first row is
# MC-104 on 603 new items; the others are MC-105, multiple choice only (reading: loop_rows).
LOOP = (("Câu mới, 603 câu", (69.0, 76.3, 74.0, True), (76.3, 78.4, 78.8, False)),
        ("VMLU valid", (69.9, 82.0, 80.4, True), (77.8, 83.2, 82.4, True)),
        ("Legal MC", (91.1, 87.0, 82.9, False), (91.8, 92.5, 91.8, False)),
        ("Legal NLI", (90.7, 89.3, 83.3, False), (89.3, 88.7, 89.3, False)))


SUBJECT_GROUPS = (("stem", "STEM"), ("social_science", "Khoa học xã hội"), ("humanity", "Nhân văn"), ("other", "Khác"))
# MC-104, 603 new items (thesis table A.6): (accuracy, mean tokens per item) of direct asking, the self-repair loop,
# CoT for every item and a vote over three CoT answers.
NEW_ITEMS = (("Qwen3.5-9B", ((69.0, 118), (76.3, 1334), (74.0, 1049), (76.5, 3135))),
             ("MiMo V2.6 Flash", ((76.3, 423), (78.4, 1390), (78.8, 1137), (80.3, 3619))))


# Hình 4.3: MiMo's multiple choice, mean of draws 1-2 of MC-105 on the design items (judge_mimo_cot.py).
MIMO_LEGAL = ROOT / "docs/research/mimo-cot-judge-2026-12-29/results.json"
LEGAL_KEYS = {"Legal MC": "legal-mc", "Legal NLI": "legal-nli"}


def swatches(items: tuple[tuple[str, str], ...], y: float) -> list[str]:
    out, cx = [], 16.0
    for name, color in items:
        out.append(f'<rect x="{cx:.1f}" y="{y}" width="12" height="12" rx="2" fill="{color}"/>')
        out.append(f'<text x="{cx + 17:.1f}" y="{y + 11}" font-size="{pc.FS_SMALL}" fill="{INK_2}">{name}</text>')
        cx += 17 + pc.text_width(name, pc.FS_SMALL) + 22
    return out


def wide_columns() -> list[tuple[str, list, list, list]]:
    """(model, multiple choice, reading by meaning, items CoT fixed and broke) for the two columns of fig_wide: scores are
    means of two draws, the changed items those of draw 1."""
    legal = json.loads(MIMO_LEGAL.read_text(encoding="utf-8"))["mimo_legal_two_draws"]
    reading = {"Qwen3.5-9B": by_meaning()["chapter4_strict"]["4.3"],
               "MiMo V2.6 Flash": by_meaning("tables.json")["chapter4"]["mimo_design_two_draws"]}
    choice = {"Qwen3.5-9B": [(name, row[:2], row[2:]) for name, *row in WIDE],
              "MiMo V2.6 Flash": [(name, [legal[key]["B"], legal[key]["S"]], (legal[key]["fixed"], legal[key]["broken"]))
                                  for name, key in LEGAL_KEYS.items()]}
    out = []
    for model, sets in reading.items():
        rows = [(name, sets[key]) for key, name, _ in SETS]
        out.append((model, [(name, scores) for name, scores, _ in choice[model]],
                    [(name, [share(row["B"], 2 * row["n"]), share(row["S"], 2 * row["n"])]) for name, row in rows],
                    [(name, *changed) for name, _, changed in choice[model]]
                    + [(name, row["cot_against_draw1"]["fixed"], row["cot_against_draw1"]["broken"]) for name, row in rows]))
    if [r["n"] for r in (reading["Qwen3.5-9B"][k] for k, _, _ in SETS)] != [reading["MiMo V2.6 Flash"][k]["n"] for k, _, _ in SETS]:
        raise SystemExit("Error: the two models do not cover the same reading items")
    return out


def fig_wide() -> tuple[str, str, list[str], float]:
    """Direct asking against CoT on the design set, one column per model on shared scales."""
    series = (("Hỏi thẳng", pc.BLUE), ("CoT, suy luận từng bước", pc.ORANGE))
    columns, gap, h, y0, row_h, label_w = wide_columns(), 30, 122, 32, 20, 74
    w = (pc.WIDTH - 32 - gap) / 2
    y1 = y0 + 24 + 2 * (h + 8) + 6
    top, axis = y1 + 50, label_w + (w - label_w) * 0.42  # the axis of the fixed/broken bars, inside a column
    changed = [row for *_, rows in columns for row in rows]
    unit = min((axis - label_w - 30) / max(r[2] for r in changed), (w - axis - 32) / max(r[1] for r in changed))
    body = swatches(series, 10)
    for c, (model, choice, meaning, rows) in enumerate(columns):
        x = 16 + c * (w + gap)
        body.append(f'<text x="{x:.1f}" y="{y0 + 16}" font-size="{pc.FS + 1}" font-weight="700" fill="{INK}">{model}</text>')
        for i, (title, groups) in enumerate((("Trắc nghiệm: độ chính xác, %", choice), ("Đọc hiểu: đúng theo nghĩa, %", meaning))):
            body += four_bar_panel(title, groups, list(series), x, y0 + 24 + i * (h + 8), w, h, 1)
        body.append(f'<text x="{x:.1f}" y="{y1 + 16}" font-size="{pc.FS}" font-weight="600" fill="{INK}">'
                    f'CoT đổi kết quả, số câu</text>')
        mid = x + axis
        for i, (label, fixed, broken) in enumerate(rows):
            y = top + i * row_h
            body.append(f'<text x="{x:.1f}" y="{y + 14}" font-size="{pc.FS_SMALL}" fill="{INK}">{label}</text>')
            body.append(f'<rect x="{mid + 1:.1f}" y="{y + 2}" width="{fixed * unit:.1f}" height="15" rx="3" fill="{pc.AQUA}"/>')
            body.append(f'<text x="{mid + fixed * unit + 6:.1f}" y="{y + 14}" font-size="{pc.FS_SMALL}" fill="{INK}">'
                        f'{fixed}</text>')
            body.append(f'<rect x="{mid - 1 - broken * unit:.1f}" y="{y + 2}" width="{broken * unit:.1f}" height="15" rx="3" '
                        f'fill="{YELLOW}"/>')
            body.append(f'<text x="{mid - broken * unit - 6:.1f}" y="{y + 14}" font-size="{pc.FS_SMALL}" fill="{INK}" '
                        f'text-anchor="end">{broken}</text>')
        body.append(f'<line x1="{mid:.1f}" y1="{top - 4}" x2="{mid:.1f}" y2="{top + len(rows) * row_h - 4}" '
                    f'stroke="{pc.INK_3}" stroke-width="1.5"/>')
    body += swatches((("CoT sửa đúng", pc.AQUA), ("CoT làm sai", YELLOW)), y1 + 28)
    return ("hinh_4_3_wide_b_va_s.svg", "Hình 4.3. Hỏi thẳng và CoT trên tập thiết kế, Qwen3.5-9B và MiMo-V2.6-Flash", body,
            top + 5 * row_h + 10)


def loop_panel(title: str, rows: list[tuple[str, tuple[float, float, float | None, bool]]], y0: float,
               x_range: tuple[float, float] = (50, 100), label_w: float = 150, value_w: float = 118,
               step: int = 10, decimals: int = 1, gain_w: float = 0, row_h: float = 30
               ) -> tuple[list[str], float]:
    """One row per dataset: hollow dot before, filled dot after, an arrow between them, a diamond for always-S.

    A row without an always-S score has no diamond. gain_w > 0 adds a column of that width with after minus before;
    the last row is then the overall score, in bold under a rule."""
    left, right = 16 + label_w, pc.WIDTH - 16 - value_w - gain_w
    top = y0 + 30
    value_x = pc.WIDTH - 22 - gain_w
    bottom = top + row_h * len(rows)
    lo, hi = x_range
    sx = lambda v: left + (v - lo) / (hi - lo) * (right - left)  # noqa: E731
    out = [f'<text x="16" y="{y0 + 16}" font-size="{pc.FS}" font-weight="600" fill="{INK}">{title}</text>',
           f'<text x="{value_x}" y="{top - 6}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
           f'text-anchor="end">Trước → sau</text>']
    if gain_w:
        out.append(f'<text x="{pc.WIDTH - 22}" y="{top - 6}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
                   f'text-anchor="end">Mức tăng</text>')
    for t in range(int(lo), int(hi) + 1, step):
        out.append(f'<line x1="{sx(t):.1f}" y1="{top}" x2="{sx(t):.1f}" y2="{bottom}" stroke="{pc.GRID}" '
                   f'stroke-width="1"/>')
        out.append(f'<text x="{sx(t):.1f}" y="{bottom + 15}" font-size="{pc.FS_SMALL}" fill="{INK_2}" '
                   f'text-anchor="middle">{t}</text>')
    for i, (name, (before, after, always_s, met)) in enumerate(rows):
        text_y = top + row_h * (i + 0.5) + 5
        cy = text_y - (5 if always_s is None else 9)  # before and after on this line, always-S just below it
        weight = ' font-weight="700"' if met else ""
        overall = gain_w > 0 and i == len(rows) - 1
        if overall:
            out.append(f'<line x1="16" y1="{top + row_h * i:.1f}" x2="{pc.WIDTH - 22}" y2="{top + row_h * i:.1f}" '
                       f'stroke="{pc.INK_3}" stroke-width="1"/>')
        out.append(f'<text x="16" y="{text_y:.1f}" font-size="{pc.FS}" fill="{INK}"{weight if overall else ""}>{name}</text>')
        x0, x1 = sx(before), sx(after)
        if abs(x1 - x0) > 9:
            tip = x1 - 7 if x1 > x0 else x1 + 7
            out.append(f'<line x1="{x0:.1f}" y1="{cy:.1f}" x2="{tip:.1f}" y2="{cy:.1f}" stroke="{pc.BLUE}" '
                       f'stroke-width="2"/>')
        out.append(pc.marker("circle", x0, cy, pc.BLUE, False))
        out.append(pc.marker("circle", x1, cy, pc.BLUE, True))
        if always_s is not None:
            out.append(pc.marker("diamond", sx(always_s), cy + 10, pc.ORANGE, True, 4))
        out.append(f'<text x="{value_x}" y="{text_y:.1f}" font-size="{pc.FS_SMALL}" fill="{INK}"{weight} '
                   f'text-anchor="end">{vn_number(before, decimals)} → {vn_number(after, decimals)}</text>')
        if gain_w:
            out.append(f'<text x="{pc.WIDTH - 22}" y="{text_y:.1f}" font-size="{pc.FS_SMALL}" fill="{INK}"{weight} '
                       f'text-anchor="end">{pc.num(round(after - before, decimals), decimals)}</text>')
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


# (fill, outline) of a box in the loop diagram; direct asking and CoT keep the hues they have in figures 4.3 to 4.5
LOOP_KINDS = {"direct": ("#e7f0fb", pc.BLUE), "cot": ("#fdece5", pc.ORANGE), "rule": (pc.SURFACE, pc.INK_3),
              "final": ("#e6f6ef", pc.AQUA)}
# What "sure enough" means, as diagnostic_table_loop.choose applies it.
LOOP_SURE = (("Qwen, câu trắc nghiệm", ("Hỏi thẳng một lần ở temperature 0 và đọc xác suất của",
                                        "chữ cái được chọn. Đủ chắc khi xác suất từ 0,80 trở lên.")),
             ("MiMo, và mọi câu đọc hiểu", ("Hỏi thẳng hai lần. Đủ chắc khi hai lần cho cùng một đáp án.",)))


def loop_box(x: float, y: float, w: float, h: float, kind: str, lines: tuple[str, ...]) -> list[str]:
    """A box centred on (x, y); its first line is bold, the others are smaller."""
    fill, outline = LOOP_KINDS[kind]
    out = [f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{outline}" stroke-width="1.4"/>']
    top = y - (len(lines) - 1) * 9 + 5
    for k, line in enumerate(lines):
        style = f'font-size="14" font-weight="600" fill="{INK}"' if k == 0 else f'font-size="12.5" fill="{INK_2}"'
        out.append(f'<text x="{x}" y="{top + 18 * k:.1f}" text-anchor="middle" {style}>{line}</text>')
    return out


def loop_question(x: float, y: float, half_w: float, half_h: float, lines: tuple[str, ...]) -> list[str]:
    fill, outline = LOOP_KINDS["rule"]
    corners = f"{x},{y - half_h} {x + half_w},{y} {x},{y + half_h} {x - half_w},{y}"
    out = [f'<polygon points="{corners}" fill="{fill}" stroke="{outline}" stroke-width="1.4" stroke-linejoin="round"/>']
    top = y - (len(lines) - 1) * 8.5 + 5
    return out + [f'<text x="{x}" y="{top + 17 * k:.1f}" text-anchor="middle" font-size="13.5" fill="{INK}">{line}</text>'
                  for k, line in enumerate(lines)]


def loop_arrow(points: str, label: str = "", at: tuple[float, float] = (0, 0)) -> list[str]:
    out = [f'<polyline points="{points}" fill="none" stroke="{INK_2}" stroke-width="1.4" marker-end="url(#tip)"/>']
    return out + ([f'<text x="{at[0]}" y="{at[1]}" font-size="13" fill="{INK_2}">{label}</text>'] if label else [])


def fig_loop_steps() -> tuple[str, str, list[str], float]:
    """Section 3.9: the three steps of the self-repair loop and where each one stops."""
    ask, check, final = 162.0, 376.0, 588.0
    rows = (96.0, 206.0, 316.0)
    out = [f'<defs><marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           f'<path d="M0,0 L10,5 L0,10 z" fill="{INK_2}"/></marker></defs>']
    out += loop_box(ask, 25, 104, 32, "rule", ("Câu hỏi",)) + loop_arrow(f"{ask},41 {ask},{rows[0] - 28}")
    for k, y in enumerate(rows, 1):
        out.append(f'<text x="8" y="{y + 5}" font-size="14" font-weight="600" fill="{INK_2}">Bước {k}</text>')
    out += loop_box(ask, rows[0], 160, 52, "direct", ("Hỏi thẳng", "một hoặc hai lần"))
    out += loop_box(ask, rows[1], 160, 52, "cot", ("Hỏi CoT", "một lần"))
    out += loop_box(ask, rows[2], 160, 52, "cot", ("Hỏi CoT", "thêm hai lần"))
    out += loop_question(check, rows[0], 78, 36, ("Đủ chắc?",))
    out += loop_question(check, rows[1], 98, 43, ("Trùng một đáp án", "hỏi thẳng?"))
    out += loop_box(check, rows[2], 150, 52, "rule", ("Lấy đa số", "của ba lần CoT"))
    for y, half, name in ((rows[0], 78, "Đáp án hỏi thẳng"), (rows[1], 98, "Đáp án trùng nhau"), (rows[2], 75, "Đáp án đa số")):
        out += loop_box(final, y, 164, 40, "final", (name,)) + loop_arrow(f"{ask + 80},{y} {check - half},{y}")
        out += loop_arrow(f"{check + half},{y} {final - 82},{y}", "" if y == rows[2] else "có", (check + half + 3, y - 7))
    for low, below in ((rows[0] + 36, rows[1]), (rows[1] + 43, rows[2])):  # from a question down to the next step
        turn = low + 14
        out += loop_arrow(f"{check},{low} {check},{turn} {ask},{turn} {ask},{below - 27}", "không", (check - 46, turn - 5))
    y = rows[2] + 62
    out.append(f'<text x="8" y="{y}" font-size="13.5" font-weight="600" fill="{INK}">Thế nào là “đủ chắc”?</text>')
    for name, lines in LOOP_SURE:
        y += 22
        out.append(f'<text x="8" y="{y}" font-size="13" fill="{INK}">{name}</text>')
        for k, line in enumerate(lines):
            y += 17 if k else 0
            out.append(f'<text x="208" y="{y}" font-size="13" fill="{INK_2}">{line}</text>')
    return "hinh_3_2_vong_tu_sua.svg", "Hình 3.2. Ba bước của vòng tự sửa", out, y + 14


def loop_rows(model: str) -> list[tuple[str, tuple[float, float, float, bool]]]:
    """The six familiar sets of MC-105 for one model: multiple choice as registered, reading by meaning; the flag is the
    Holm test over the card's 12 cells with the reading cells by meaning."""
    column = {"qwen": 0, "mimo": 1}[model]
    cells = by_meaning()["chapter4_strict"]["4.5.2"]
    choice = [(name, both[column]) for name, *both in LOOP if name != "Câu mới, 603 câu"]
    return choice + [(name, (*(share(cells[f"{model}:{key}"][c], n) for c in ("before", "after", "always_S")),
                             cells[f"{model}:{key}"]["p_holm"] < 0.05)) for key, name, n in SETS]


def fig_loop() -> tuple[str, str, list[str], float]:
    series = [pc.Series("Hỏi thẳng, trước", pc.BLUE, "circle", False), pc.Series("Vòng tự sửa, sau", pc.BLUE, "circle"),
              pc.Series("CoT cho mọi câu", pc.ORANGE, "diamond")]
    body, _ = pc.legend(series, 16, 16)
    y: float = 26
    for title, model in (("Qwen3.5-9B", "qwen"), ("MiMo V2.6 Flash", "mimo")):
        part, y = loop_panel(title, loop_rows(model), y)
        body += part
    body.append(f'<text x="{(16 + 150 + pc.WIDTH - 16 - 118) / 2:.1f}" y="{y + 8}" font-size="{pc.FS_SMALL}" '
                f'fill="{INK_2}" text-anchor="middle">Trắc nghiệm: độ chính xác, %. Đọc hiểu: đúng theo nghĩa, %</text>')
    return "hinh_4_5_vong_tu_sua_truoc_sau.svg", "Hình 4.5. Trước và sau vòng tự sửa trên sáu bộ quen thuộc", body, y + 18


def vmlu_test_rows(stem: str) -> list[tuple[str, tuple[float, float, None, bool]]]:
    """(before, after) per subject group and overall, from the two vmlu.ai score reports of one model."""
    before, after = (json.loads((ROOT / "docs/research" / f"{stem.format(arm=arm)}.json").read_text(encoding="utf-8"))
                     for arm in ("before", "loop"))
    for report, arm in ((before, "before"), (after, "loop")):
        if report["arm"] != arm or report["item_count"] != 9833:
            raise SystemExit(f"Error: {stem}: not the {arm} report on the 9,833 test items")
    rows, subjects = [], 0
    for key, name in SUBJECT_GROUPS:
        a, b = before["categories"][key], after["categories"][key]
        if set(a["subjects"]) != set(b["subjects"]):
            raise SystemExit(f"Error: {stem}: the two reports list different subjects in {key}")
        subjects += len(a["subjects"])
        rows.append((f"{name}, {len(a['subjects'])} môn", (a["total"], b["total"], None, False)))
    return [*rows, (f"Tổng, {subjects} môn", (before["total"], after["total"], None, True))]


def fig_vmlu_test() -> tuple[str, str, list[str], float]:
    series = [pc.Series("Hỏi thẳng, trước", pc.BLUE, "circle", False), pc.Series("Vòng tự sửa, sau", pc.BLUE, "circle")]
    body, _ = pc.legend(series, 16, 16)
    y: float = 26
    for title, stem in (("Qwen3.5-9B", "qwen-vmlu-test-server-grade-mc109-{arm}-2026-11-07"),
                        ("MiMo V2.6 Flash", "mimo-vmlu-test-server-grade-mc110c-{arm}-2026-11-11")):
        part, y = loop_panel(title, vmlu_test_rows(stem), y, (60, 90), 174, 112, 5, 2, 76, 24)
        body += part
    body.append(f'<text x="{(16 + 174 + pc.WIDTH - 16 - 188) / 2:.1f}" y="{y + 8}" font-size="{pc.FS_SMALL}" '
                f'fill="{INK_2}" text-anchor="middle">Điểm vmlu.ai, trung bình các môn trong nhóm</text>')
    return "hinh_4_6_vmlu_test_nhom_mon.svg", "Hình 4.6. Điểm vmlu.ai trên VMLU test theo nhóm môn", body, y + 18


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chapter 4 figures (stdlib SVG, 2x PNG via headless Chrome).")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--no-png", action="store_true")
    args = ap.parse_args(argv)
    for fn in (fig_four_models, fig_compliance, fig_direct_vs_omp, fig_wide, fig_loop_steps, fig_loop_new_items,
               fig_loop, fig_vmlu_test):
        name, title, body, height = fn()
        path = args.out_dir / name
        path.write_text(pc.svg(title, body, height), encoding="utf-8")
        if not args.no_png:
            pc.render_png(path.resolve(), height)
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
