# Legal agent, exploratory: a blind judge on the ViBidLQA agent answers of MC-114, MC-116 and MC-117 (results)

> **Graded again on 2026-12-29.** Claude Opus 5.6 re-read these 4,800 answers; its labels replace the Opus 5.5 labels below. See `../agent-regrade-opus-5-6-2026-12-29/results.md`.

Run on 2026-11-28 under `plan.md` (sha256 `1f7b1f32…`, written before judging). This pass is **exploratory and not part of any card's registration.** MC-114 to MC-117's registered analyses stand.

## Setup

- **Code and outputs.** Code `code_benchmark/judge_legal_vibidlqa.py` (`build`, `join`, `beside`). Outputs under `all_res/diagnostic_legal_agent_omp_prompt/judge_vibidlqa/` (gitignored):
  - `report.json` (the plan's analysis), SHA-256 `565ef74f32c988032d8e00bf6a80aa5bd1655b8f29e0c5a928185cabc31a10d4`;
  - `beside.json` (added after the join, **not in the plan**), SHA-256 `9ab3da04380bb83c1a0b27066eada36ddbe50539bd7b731b87055b3f5b9f3b52`.
- **Answers.** 4,800: Part S's 400 ViBidLQA items × DSHF/OMPF/OMPS × draws 1–2 × Qwen3.5-9B-65K and MiMo-V2.6-Flash. They come from the registered score files of MC-114 (Qwen DSHF/OMPF), MC-116 (MiMo DSHF/OMPF) and MC-117 (both OMPS).
- **Judges.** 20 fresh Claude Opus 5.5 instances, one shard of 20 items each; the plan said "about 28", and the first 14-shard build was rebuilt as 20 before any judging because the shards were too long. Each item showed:
  - its ViBidLQA context;
  - the question and the gold;
  - the 12 answers in a seeded order, with no model, arm, draw or score.

  The rubric was 2026-11-25's with the plan's legal additions; the shared prompt has SHA-256 `24c0d86b…`.
- **Cost.** 2,352,562 subagent tokens in all, 107.9k–128.6k per instance.
- **Reliability.** No answer was judged twice in this pass. The same rubric reached 99.2% agreement (κ 0.98) between independent passes on Reading-400 (2026-11-25 and 2026-11-26).
- **Controls.** On token-F1 the join reproduces the registered numbers exactly: ι 11.64 (MC-116) and P3 −14.74 (MC-117).

## Accuracy per cell (points, mean over 400 items × 2 draws)

| | Judge | Recall R | token-F1 | R − judge | F1 − judge |
|---|---:|---:|---:|---:|---:|
| Qwen DSHF | 40.62 | 50.59 | 32.62 | +9.97 | −8.00 |
| Qwen OMPF | 27.12 | 42.10 | 28.34 | +14.98 | +1.21 |
| Qwen OMPS | 39.75 | 50.36 | 34.08 | +10.61 | −5.67 |
| MiMo DSHF | 88.50 | 89.02 | 51.26 | +0.52 | −37.24 |
| MiMo OMPF | 87.25 | 86.41 | 58.62 | −0.84 | −28.63 |
| MiMo OMPS | 87.25 | 88.80 | 49.62 | +1.55 | −37.63 |

On ViBidLQA, neither automatic metric is model-neutral:
- **F1 understates MiMo** by 29–38 points; for Qwen the gap is −8 to +1.
- **R overstates Qwen** by 10–15 points and is about right for MiMo. Qwen often repeats words of the provision without the element the question asks for: R ≥ 0.5 gives 105–139 false positives per Qwen cell, against 41–51 per MiMo cell.
- **R's bias also differs between Qwen's arms:** +15.0 in OMPF against +10.0 in DSHF. R therefore understates Qwen's OMPF deficit by about 5 points.

## The registered definitions on judge labels (exploratory)

95% percentile bootstrap (2,000, seed 7); two-sided paired sign-flip p (20,000, seed 7); Holm over {P1, P2, P3}.

| Quantity | Judge | Recall R | token-F1 (= registered) |
|---|---|---|---|
| S1 Qwen OMPF − DSHF (MC-114) | **−13.50** [−18.00, −8.88], p 0.0001 | −8.49 | −4.28 |
| S1 MiMo OMPF − DSHF (MC-116) | −1.25 [−3.00, 0.38], p 0.19 | −2.61 | **+7.36** |
| ι = MiMo gap − Qwen gap (3.8) | **+12.25** [7.62, 17.25], p 0.0001 | +5.88 | +11.64 |
| P1 Qwen OMPS − OMPF | **+12.62** [8.25, 17.00], Holm 0.0002 | +8.26 | +5.74 |
| P2 MiMo OMPS − OMPF | 0.00 [−1.50, 1.50], Holm 1.0 | +2.38 | −9.00 |
| P3 = P2 − P1 | **−12.62** [−17.38, −8.00], Holm 0.0002 | −5.88 | −14.74 |
| Remaining interaction (3.10) | −0.38 [−4.88, 4.25], p 0.92 | 0.00 | −3.10 |
| Qwen OMPS − DSHF | −0.88 [−5.38, 3.50], p 0.75 | −0.23 | +1.45 |
| MiMo OMPS − DSHF | −1.25 [−2.88, 0.50], p 0.19 | −0.23 | −1.65 |

## Beside (added after the join, not in the plan)

**The interaction split by reading state.** This uses `analyze_legal_agent_interaction.decomposition`, the split of Table 5.7 (the plan hashed 641ef1aa…), with judge labels in place of F1. "Read" means the attempt read the governing article.

| | token-F1 (Table 5.7) | Judge |
|---|---|---|
| ι | 11.64 | 12.25 [7.25, 17.37] |
| Part from the read rate | 4.84 [3.20, 6.62], 41.6% | **9.40 [6.74, 12.27], 76.7%** |
| Part within the same read state | 6.80 [2.75, 10.84], 58.4% | 2.85 [−1.82, 7.56], 23.3% |

| Judge accuracy | Read rate | If read | If not read |
|---|---:|---:|---:|
| Qwen DSHF | 41.9% | 68.1 | 20.9 |
| Qwen OMPF | 20.8% | 56.6 | 19.4 |
| Qwen OMPS | 34.6% | 54.5 | 31.9 |
| MiMo DSHF | 83.1% | 89.2 | 85.2 |
| MiMo OMPF | 68.8% | 87.6 | 86.4 |
| MiMo OMPS | 73.8% | 89.2 | 81.9 |

When both harnesses read the article on the same item and draw, OMPF − DSHF on the judge is:
- Qwen −15.74 [−27.93, −3.60] (108 pairs, 89 items);
- MiMo −1.34 [−3.47, 0.77] (522 pairs, 301 items).

On F1 the same pairs gave −6.83 for Qwen and +7.77 for MiMo.

**Gold.** The judges flagged 981 answer rows `gold_suspect`; 83 items were flagged by at least 6 of their 12 answers. Typical cases are a gold that is a partial clause or an article title, not the answer. Dropping those 83 items (317 left) changes no reading:
- S1 Qwen −13.72 [−18.9, −8.4];
- S1 MiMo −1.58 [−3.2, −0.2];
- ι +12.15 [6.5, 17.7];
- P1 +14.83 [9.8, 19.9];
- P3 −15.62 [−20.7, −10.4];
- remaining −3.47 [−9.1, 1.9].

`hedge` was flagged on 67 rows.

**Kinds of errors.** None of Qwen's errors are refusals: answers saying the law does not answer are 18, 13 and 6 rows in its DSHF, OMPF and OMPS cells. By keywords in the judges' reasons, a different article or different content is the most common named error: about 163 of Qwen's 583 OMPF errors and 83 of its 475 DSHF errors. This keyword count is rough.

## Readings

1. **On legal ViBidLQA, the model × harness interaction is real in content.** ι is +12.25 on the judge, about the registered F1 value (11.64), but its makeup is different.
   - **On the judge it is entirely Qwen's.** Qwen in omp loses 13.5 points, while MiMo's harness gap is −1.25, not distinguishable from 0.
   - **MC-116's "omp is better for MiMo" on ViBidLQA (+7.36 F1) does not survive.** It was answer length, as the MC-117 follow-up suspected from recall.
2. **The prompt swap removes all of it.** With dsh's system prompt, omp gives Qwen back 12.6 points; the remaining interaction is −0.38 [−4.88, 4.25]. OMPS is level with DSHF for both models.
3. **Under the judge, the interaction sits mostly in the read rate (77%), not in the answer step.** This revises Table 5.7's ViBidLQA reading, whose same-state part (58% on F1) was mostly MiMo's shorter answers.
   - Reading the article matters a great deal for Qwen (68 vs 21 points) and little for MiMo (89 vs 85). MiMo seems to answer from grep lines or from what it already knows (not checked).
   - omp halves Qwen's read rate (41.9% → 20.8%), so Qwen loses.
   - Qwen also answers worse in omp when both harnesses read (−15.7 on 108 pairs), consistent with omp's cut pages (§5.4.2). Those pairs are few, so this part adds little to the gap.
4. **Recall was the right direction but the wrong size.** The MC-117 follow-up's recall reading (ι 5.88, remaining 0) had the sign and the conclusion right, but understated the content interaction by about half, because R credits Qwen's partial answers.
5. **Scoring legal short answers needs a judge or a better gold.** F1 is biased against the verbose model, and R is biased toward the model that copies provision words. About a fifth of the items have a doubtful gold. Future legal cards should register a judge pass, or a cleaned gold, beside F1.
