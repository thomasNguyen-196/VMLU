#!/usr/bin/env python3
"""Build the thesis demo: one self-contained HTML file that walks through the results chapter by chapter.

Numbers come from the tracked result files where one exists, through the functions that draw the thesis figures. Values
that only live in a thesis table are typed in TABLES, and CLAIMS lists the sentence of the draft that carries each of
them: the build stops when the draft no longer says so. Chapter 6 lives in Open Prism, not in the Markdown drafts; pass
its .tex with --chapter6 to check those values too. Real questions come from examples.json (extract_examples.py).

    .venv/bin/python tools/thesis_demo/build.py [--chapter6 chuong6.tex] [--out FILE]
"""
from __future__ import annotations

import argparse
import base64
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from code_benchmark import plot_ch4_baseline as c4  # noqa: E402
from code_benchmark import plot_ch5_charts as c5  # noqa: E402

DRAFT = ROOT / "vmlu_docs/01_thesis_and_proposals/kltn_draft"
OUT = ROOT / "vmlu_docs/01_thesis_and_proposals/DEMO_KET_QUA_KLTN.html"
RESEARCH = ROOT / "docs/research"
FONTS = HERE / "fonts"

SUBJECTS = {
    "administrative_law": "Luật hành chính", "business_law": "Luật kinh doanh", "civil_law": "Luật dân sự",
    "criminal_law": "Luật hình sự", "economic_law": "Luật kinh tế", "education_law": "Luật giáo dục",
    "elementary_history": "Lịch sử tiểu học", "high_school_history": "Lịch sử THPT",
    "high_school_literature": "Ngữ văn THPT", "history_of_world_civilization": "Lịch sử văn minh thế giới",
    "idealogical_and_moral_cultivation": "Tu dưỡng tư tưởng và đạo đức", "introduction_to_laws": "Pháp luật đại cương",
    "introduction_to_vietnam_culture": "Cơ sở văn hóa Việt Nam", "logic": "Logic học",
    "middle_school_history": "Lịch sử THCS", "middle_school_literature": "Ngữ văn THCS",
    "revolutionary_policy_of_the_vietnamese_commununist_part": "Đường lối cách mạng của Đảng",
    "vietnamese_language_and_literature": "Tiếng Việt và văn học", "accountant": "Kế toán", "civil_servant": "Công chức",
    "clinical_pharmacology": "Dược lâm sàng", "driving_license_certificate": "Sát hạch lái xe",
    "environmental_engineering": "Kỹ thuật môi trường", "internal_basic_medicine": "Nội khoa cơ sở",
    "preschool_pedagogy": "Giáo dục mầm non", "tax_accountant": "Kế toán thuế", "tax_civil_servant": "Công chức thuế",
    "business_administration": "Quản trị kinh doanh", "high_school_civil_education": "Giáo dục công dân THPT",
    "high_school_geography": "Địa lý THPT", "ho_chi_minh_ideology": "Tư tưởng Hồ Chí Minh",
    "macroeconomics": "Kinh tế vĩ mô", "microeconomics": "Kinh tế vi mô",
    "middle_school_civil_education": "Giáo dục công dân THCS", "middle_school_geography": "Địa lý THCS",
    "principles_of_marxism_and_leninism": "Nguyên lý Mác – Lênin", "sociology": "Xã hội học",
    "applied_informatics": "Tin học ứng dụng", "computer_architecture": "Kiến trúc máy tính",
    "computer_network": "Mạng máy tính", "discrete_mathematics": "Toán rời rạc", "electrical_engineering": "Kỹ thuật điện",
    "elementary_mathematics": "Toán tiểu học", "elementary_science": "Khoa học tiểu học",
    "high_school_biology": "Sinh học THPT", "high_school_chemistry": "Hóa học THPT", "high_school_mathematics": "Toán THPT",
    "high_school_physics": "Vật lý THPT", "introduction_to_chemistry": "Hóa đại cương",
    "introduction_to_physics": "Vật lý đại cương", "introduction_to_programming": "Nhập môn lập trình",
    "metrology_engineer": "Kỹ sư đo lường", "middle_school_biology": "Sinh học THCS", "middle_school_chemistry": "Hóa học THCS",
    "middle_school_mathematics": "Toán THCS", "middle_school_physics": "Vật lý THCS", "operating_system": "Hệ điều hành",
    "statistics_and_probability": "Xác suất thống kê",
}

# Values the thesis states only in a table or a sentence: [estimate, low, high, raw p, Holm p, significant].
TABLES: dict[str, Any] = {
    "evidence": {
        "all": {"n": 134, "oracle": [85.1, 92.9], "oracle_test": "+7,8 điểm, KTC 95% từ 2,6 đến 13,1; p gốc 0,0056, có ý nghĩa",
                "bm25": [84.3, 84.7], "bm25_test": "+0,4 điểm, KTC 95% từ −5,2 đến 5,6; p gốc 1,0, không có ý nghĩa"},
        "wrong": {"n": 23, "oracle": [37.0, 82.6], "oracle_test": "+45,7 điểm, KTC 95% từ 26,1 đến 63,0; p gốc 0,0004, có ý nghĩa",
                  "bm25": [32.6, 52.2], "bm25_test": "mô tả: giữ 38% lợi ích của điều luật đúng"},
    },
    "gap": {
        "v1": {"qwen": [-8.94, -14.02, -4.07, "0,0004", "0,0008", 1], "mimo": [5.69, 3.05, 8.54, "0,0001", "0,0002", 1],
               "muse": [-1.02, -2.85, 0.61, "0,341", "0,572", 0]},
        "strict": {"qwen": [12.60, 6.7, 18.3, None, None, None], "mimo": [10.37, 6.1, 14.4, None, None, None],
                   "muse": [-1.02, -2.85, 0.61, None, None, None]},
        "vibidlqa": {"qwen": [-14.13, -18.63, -9.50, "<0,0001", "0,0002", 1], "mimo": [-1.00, -2.63, 0.63, "0,295", "0,295", 0],
                     "muse": [-2.13, -4.00, -0.25, "0,039", "0,078", 0]},
        "reading": {"qwen": [0.88, -2.88, 4.88, "0,717", "1,000", 0], "mimo": [0.0, -1.63, 1.50, "1,000", "1,000", 0],
                    "muse": [-0.50, -2.63, 1.50, "0,705", "1,000", 0]},
    },
    # share of runs that read the provision, one-letter answers, provision read (ViBidLQA), right by meaning
    "states": {"qwen": {"dsh": [56.7, 42.1, 41.9, 41.1], "omp": [21.3, 65.7, 20.8, 27.0], "omps": [41.8, 42.3, 34.6, 39.8]},
               "mimo": {"dsh": [88.0, 75.0, 83.1, 89.3], "omp": [68.2, 88.8, 68.8, 88.3], "omps": [73.1, 78.0, 73.8, 88.1]},
               "muse": {"dsh": [92.2, 100.0, 86.0, 82.9], "omp": [85.6, 99.4, 85.0, 80.8], "omps": [80.7, 99.8, 86.5, 81.1]}},
}

C4, C5, C7, C3 = "chuong_4_khung_phan_tich.md", "chuong_5_agent_harness.md", "chuong_7_ket_luan.md", "chuong_3_phuong_phap.md"
CLAIMS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (C3, ("8.172 câu trả lời", "432 câu trả lời", "4.956 câu trả lời", "1.388 câu trả lời", "24.958 câu trả lời",
          "28.980 câu trả lời", "hơn 68 nghìn câu trả lời", "79,4% so với 80,2%, và chỉ hỏi lại 45,9% số câu",
          "19.666 câu trả lời trên VMLU test do vmlu.ai chấm")),
    (C4, ("| Cả bộ, 134 câu | 85,1 | — | 92,9 | +7,8 [2,6; 13,1]; p gốc 0,0056; có ý nghĩa |",
          "| Từng sai, 23 câu | 37,0 | — | 82,6 | +45,7 [26,1; 63,0]; p gốc 0,0004; có ý nghĩa |",
          "| Cả bộ, 134 câu | 84,3 | 84,7 | — | +0,4 [−5,2; 5,6]; p gốc 1,0; không có ý nghĩa |",
          "| Từng sai, 23 câu | 32,6 | 52,2 | 84,8 | Mô tả: giữ 38% lợi ích của điều luật đúng |",
          "345 trong 590 câu bị EM chấm sai, tức 58%", "EM cho 39,0%, trong khi chấm theo nghĩa cho 74,7%",
          "12,0% số câu đọc hiểu và 10,3% số câu trắc nghiệm", "8 câu có đáp án chuẩn đáng nghi",
          "CoT sửa đúng 131 câu, còn hỏi lại y nguyên chỉ sửa đúng 59", "CoT làm sai 63 câu, hỏi lại làm sai 57",
          "1.065 so với 2 ở Legal MC, 391 so với 6 ở Vi-DROP", "Điểm giữ nguyên 89,04% trước và sau khi tráo",
          "126/146 câu, tức 86,3%", "Chỉ 4 câu giữ cùng chữ cái", "sửa đúng 65 câu và làm sai 21", "MiMo tăng 2,2 điểm; p gốc và p sau Holm 0,079",
          "1.334 so với 1.049 token mỗi câu", "Trường hợp này xảy ra ở 94 trong 200 câu, trong đó 28 câu có đáp án sai; CoT trả lời đúng 25",
          "vòng tự sửa còn kém hỏi thẳng 4,1 điểm", "1,9 đến 10,2 lần token", "1.660 token mỗi câu, gấp 12,6 lần hỏi thẳng; MiMo tốn 3.115, gấp 3,6 lần",
          "Qwen tăng 9,54 điểm và tăng ở 53/58 môn. MiMo tăng 4,39 điểm và tăng ở 52/58 môn", "chỉ dùng khoảng 43% số token",
          "8 trong 46 lượt trả lời, tức 17,4%", "Ở Vi-DROP, CoT nâng tỉ lệ đúng từ 59,0% lên 89,9%",
          "hỏi thẳng đúng 90,8% và CoT đúng 90,5%")),
    (C5, ("| OMPF − DSHF | Qwen | −8,94 [−14,02; −4,07] | 0,0004 | 0,0008 | Có |",
          "| | MiMo | +5,69 [3,05; 8,54] | 0,0001 | 0,0002 | Có |", "| | Muse | −1,02 [−2,85; 0,61] | 0,341 | 0,572 | Không |",
          "| OMPF − DSHF | Qwen | −14,13 [−18,63; −9,50] | <0,0001 | 0,0002 | Có |", "| | MiMo | −1,00 [−2,63; 0,63] | 0,295 | 0,295 | Không |",
          "| | Muse | −2,13 [−4,00; −0,25] | 0,039 | 0,078 | Không |", "OMPF − DSHF & Qwen & +0,88 [−2,88; 4,88] & 0,717 & 1,000",
          "& MiMo & 0,00 [−1,63; 1,50]", "& Muse & −0,50 [−2,63; 1,50] & 0,705", "+12,60 điểm với Qwen và +10,37 với MiMo",
          "từ +14,63 xuống +7,52 điểm, tức khoảng 49%", "từ +13,13 xuống +0,25 điểm", "thành −2,24 điểm",
          "gấp khoảng 370 đến 710 lần hỏi trực tiếp", "nhánh O hơn DSHF 22,3 điểm ở Qwen và 11,8 điểm ở MiMo",
          "| Qwen | DSHF | 56,7% | 42,1% | 41,9% | 41,1% |", "| | OMPF | 21,3% | 65,7% | 20,8% | 27,0% |", "| | OMPS | 41,8% | 42,3% | 34,6% | 39,8% |",
          "| MiMo | DSHF | 88,0% | 75,0% | 83,1% | 89,3% |", "| | OMPF | 68,2% | 88,8% | 68,8% | 88,3% |", "| | OMPS | 73,1% | 78,0% | 73,8% | 88,1% |",
          "| Muse | DSHF | 92,2% | 100,0% | 86,0% | 82,9% |", "| | OMPF | 85,6% | 99,4% | 85,0% | 80,8% |", "| | OMPS | 80,7% | 99,8% | 86,5% | 81,1% |")),
    (C7, ("MiMo tăng 22,0 điểm ở Vi-DROP", "Theo nghĩa, MiMo chỉ tăng 1,5 điểm", "MiMo trong omp hơn dsh 7,4 điểm",
          "tăng từ 67,09 lên 76,63 và MiMo từ 76,32 lên 80,71", "TTA GRPO nâng tỉ lệ phân tích JSON từ 75,0% lên 100% (8/8)",
          "từ 50,0% lên 87,5% (7/8)", "$h_0 = 59{,}67\\% \\pm 1{,}53\\%$", "$> 62{,}72\\%$", "chỉ 5,9%", "0/200 ở TTA Base, 0/200 ở TTA GRPO",
          "đạt 73,33% trên tập phát triển", "chỉ đạt 51,67% trên 240 câu", "GRPO* đạt 56,67%", "$p = 0{,}0501$", "từ chối trả lời 10/20 câu ViBidLQA",
          "từ 78,33% lên 85,00%")),
)
CHAPTER6 = ("64,44\\% $\\pm$ 1,92\\% & --- & 55,83\\% (134/240)", "\\textbf{73,33\\%} (22/30)", "51,67\\% (124/240)", "70,00\\% (21/30)",
            "\\textbf{56,67\\%} (136/240)", "ViBidLQA sụt từ 65,0\\% xuống 40,0\\%", "60,0\\% $\\to$ 80,0\\%", "194/3.300 (5,9\\%)",
            "TTA Base (8 lượt) & \\textbf{0/400} & 6/8 (75\\%) & 4/8 (50\\%) & 61,0\\%", "\\textbf{8/8 (100\\%)} & \\textbf{7/8 (87,5\\%)} & 62,0\\%",
            "\\textbf{20/20 (100\\%)}", "\\textbf{15/20 (75\\%)}", "\\textbf{7/9 lượt (77,8\\%)}", "tối thiểu 63/100 câu")


def fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def check_claims(chapter6: Path | None) -> int:
    plan = [(DRAFT / name, texts) for name, texts in CLAIMS] + ([(chapter6, CHAPTER6)] if chapter6 else [])
    missing = [f"{path.name}: {text}" for path, texts in plan for text in texts
               if text not in path.read_text(encoding="utf-8")]
    if missing:
        raise fail("the draft no longer carries these statements:\n  " + "\n  ".join(missing))
    return sum(len(texts) for _, texts in plan)


def baseline() -> dict[str, Any]:
    scores, compliance = c4.main_scores(), load(c4.COMPLIANCE)["profiles"]
    keys = {"muse-spark-1-3-contributor": "muse", "mimo-v2-6-flash": "mimo", "mimo-v2-5": "mimo25", "qwen3-5-9b-65k": "qwen"}
    out = []
    for (did, name), n in zip((*c4.MC, *c4.READING), (744, 146, 150, 200, 200, 603), strict=True):
        out.append({"name": name, "n": n, "reading": (did, name) in c4.READING,
                    "score": {keys[pid]: scores[(pid, did)] for pid, *_ in c4.MODELS},
                    "format": {keys[pid]: compliance[pid][did]["pct"] for pid, *_ in c4.MODELS}})
    return {"sets": out}


def design() -> dict[str, Any]:
    out = {}
    sizes = {"Legal MC": 134, "Legal NLI": 138, "Vi-SQuAD": 188, "Vi-DROP": 188, "ViBidLQA": 591}
    for key, (_, choice, meaning, changed) in zip(("qwen", "mimo"), c4.wide_columns(), strict=True):
        out[key] = [{"name": name, "n": sizes[name], "before": pair[0], "after": pair[1], "fixed": fixed, "broken": broken}
                    for (name, pair), (_, fixed, broken) in zip([*choice, *meaning], changed, strict=True)]
    return out


def meaning() -> dict[str, Any]:
    cell = c4.by_meaning()["chapter4_strict"]["4.2"]
    lost, wrong = int(cell["em_wrong_but_right"]), cell["em_wrong"]
    if (cell["n"], wrong, lost) != (967, 590, 345):
        raise fail("section 4.2 counts changed")
    return {"n": 967, "em_right": 967 - wrong, "lost": lost, "wrong": wrong - lost, "by_set": cell["by_set"]}


def loop_sets() -> dict[str, Any]:
    cells = c4.by_meaning()["chapter4_strict"]["4.5.2"]
    ids = {"VMLU valid": "vi-multimodel-v1-vmlu-valid", "Legal MC": "vi-multimodel-v1-legal-mc-146",
           "Legal NLI": "vi-multimodel-v1-legal-nli-150", "Vi-SQuAD": "squad", "Vi-DROP": "drop", "ViBidLQA": "bidlqa"}
    out = {}
    for model in ("qwen", "mimo"):
        out[model] = []
        for name, (before, after, cot, met) in c4.loop_rows(model):
            cell = cells[f"{model}:{ids[name.replace(' test', '')]}"]
            out[model].append({"name": name, "before": before, "after": after, "cot": cot, "met": bool(met),
                               "p": cell["p"], "holm": cell["p_holm"]})
    if sum(r["met"] for rows in out.values() for r in rows) != 4:
        raise fail("the loop no longer beats direct asking on exactly 4 of 12 cells")
    return out


def vmlu_test() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for model, stem in (("qwen", "qwen-vmlu-test-server-grade-mc109-{}-2026-11-07.json"), ("mimo", "mimo-vmlu-test-server-grade-mc110c-{}-2026-11-11.json")):
        before, after = (load(RESEARCH / stem.format(arm)) for arm in ("before", "loop"))
        rows = [{"group": g, "name": SUBJECTS[s], "before": v, "after": after["categories"][g]["subjects"][s]}
                for g, cell in before["categories"].items() for s, v in cell["subjects"].items()]
        if len(rows) != 58:
            raise fail(f"{model}: {len(rows)} subjects, not 58")
        out[model] = {"total": [before["total"], after["total"]], "subjects": rows,
                      "groups": {g: [cell["total"], after["categories"][g]["total"]] for g, cell in before["categories"].items()}}
    return out


def agents() -> dict[str, Any]:
    keys = ("qwen", "mimo", "muse")
    panel = lambda rows: {k: values for k, (_, values) in zip(keys, rows, strict=True)}  # noqa: E731
    reading = panel(c5.arm_shares("reading"))
    given = load(c5.REGRADE)["reading"]["opus_5_6"]["arms"]
    return {"mc": panel(c5.SCORE_PANELS["mc"][1]), "vibidlqa": panel(c5.arm_shares("legal")), "reading": reading,
            "reading_given": {k: round(given[k]["O"]["points"], 1) for k in ("qwen", "mimo")}}


def cost() -> dict[str, Any]:
    """Mean tokens per question of Qwen asked directly, in dsh and in omp: the points of figure 5.3."""
    with (DRAFT / "hinh/chat_luong_chi_phi.csv").open(encoding="utf-8") as handle:
        rows = {(r["panel"], r["policy"]): float(r["mean_tokens_per_item"]) for r in csv.DictReader(handle) if r["card"] == "MC-114"}
    pick = lambda panel, direct: [rows[(panel, arm)] for arm in (direct, "DSHF", "OMPF")]  # noqa: E731
    return {"vibidlqa": {"items": "400 câu ViBidLQA", "tokens": pick("ViBidLQA, 400 câu không kèm đoạn văn", "C")},
            "mc": {"items": "112 câu luật VMLU", "tokens": pick("Luật VMLU, 112 câu mới", "B")}}


def collect() -> dict[str, Any]:
    confidence = load(RESEARCH / "loop-confidence-2026-12-29.json")["new_603"]
    prompts = RESEARCH / "system-prompts-2026-11-21"
    return {**TABLES, "examples": load(HERE / "examples.json"), "baseline": baseline(), "design": design(), "meaning": meaning(),
            "new603": {k: [list(p) for p in points] for k, (_, points) in zip(("qwen", "mimo"), c4.NEW_ITEMS, strict=True)},
            "confidence": {m: confidence[m]["all"] for m in ("qwen", "mimo")}, "loop": loop_sets(), "vmlu": vmlu_test(),
            "agents": agents(), "cost": cost(),
            "prompts": {"dsh": (prompts / "dsh_qwen.txt").read_text(encoding="utf-8").strip(),
                        "omp": (prompts / "omp_default_qwen.txt").read_text(encoding="utf-8").strip()}}


def font_css() -> str:
    """The font files as data URIs, so the page needs no network."""
    out = []
    for css in sorted(FONTS.glob("*.css")):
        for block in re.findall(r"/\* (\S+) \*/\s*(@font-face \{.*?\})", css.read_text(encoding="utf-8"), re.S):
            subset, rule = block
            weight = re.search(r"font-weight: (\d+)", rule)[1]
            data = base64.b64encode((FONTS / f"{css.stem}-{weight}-{subset}.woff2").read_bytes()).decode()
            out.append(re.sub(r"url\(\S+?\)", f"url(data:font/woff2;base64,{data})", rule))
    if not out:
        raise fail(f"no fonts under {FONTS}")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the self-contained thesis demo page.")
    ap.add_argument("--chapter6", type=Path, help="chuong6.tex from Open Prism, to check the Chapter 6 values")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    checked = check_claims(args.chapter6)
    data = json.dumps(collect(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (HERE / "page.html").read_text(encoding="utf-8")
    for mark, text in (("/*FONTS*/", font_css()), ("/*CSS*/", (HERE / "page.css").read_text(encoding="utf-8")), ("/*DATA*/", data),
                       ("/*JS*/", (HERE / "page.js").read_text(encoding="utf-8"))):
        if page.count(mark) != 1:
            raise fail(f"page.html must hold {mark} once")
        page = page.replace(mark, text)
    args.out.write_text(page, encoding="utf-8")
    print(f"wrote {args.out} ({len(page.encode()) // 1024} KB); {checked} statements checked against the draft"
          + ("" if args.chapter6 else "; Chapter 6 not checked"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
