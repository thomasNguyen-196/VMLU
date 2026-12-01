# MC-119, exploratory: a blind judge on Muse's agent answers (plan)

Written and hashed on 2026-12-01, before any of these answers was judged. This plan is **not part of MC-119's registration**. MC-119's registered analyses (reports `93302d20…` legal, `ec945009…` reading) stand, and this pass is reported beside them.

## Why

Two earlier exploratory passes judged the Qwen and MiMo agent answers with Claude Opus 5.5:
- `docs/research/reading-agent-full-judge-2026-11-26/`: the 4,800 Reading-400 answers of MC-118;
- `docs/research/legal-agent-vibidlqa-judge-2026-11-28/`: the 4,800 ViBidLQA (Part S) answers of MC-114, MC-116 and MC-117.

Both found that the token metrics are not model-neutral: token-F1 understates MiMo, which writes fuller answers, and on ViBidLQA the judge moved most of the gap between the two models to the reading step. Muse Spark 1.3 (MC-119) ran the same items in the same arms but was never judged. The owner asked on 2026-12-01 for the same judge on Muse.

Questions:
1. Does Muse's harness gap (OMPF − DSHF, OMPS − OMPF) stay near zero on judge labels, as it does on the registered metrics?
2. Do token-F1 and gold-token recall understate or overstate Muse against the judge, and by how much compared with Qwen and MiMo?
3. Where does Muse stand against Qwen and MiMo on judge labels?

## Answers judged

Muse's DSHF, OMPF and OMPS answers, draws 1–2, from MC-119's score files:

| Part | Items | Muse answers | Score file |
|---|---|---|---|
| Legal Part S (ViBidLQA, closed-book) | 400 | 2,400 | `all_res/diagnostic_agent_muse/run/muse-spark-1-3-legal-agent/scores.jsonl` |
| Reading (Reading-400) | 400 | 2,400 | `all_res/diagnostic_agent_muse/run/muse-spark-1-3-reading-agent/scores.jsonl` |

C, B and O are not judged, as in the earlier passes. Every attempt is judged as it ended, including the 5 legal and 21 reading attempts that hit a cap; an empty answer is judged as written.

## Anchor answers for reliability

In each part, 50 items drawn by seed 7 also carry that item's 12 Qwen and MiMo answers that the earlier pass judged (2 models × 3 arms × 2 draws). These units hold 18 answers; the other 350 hold Muse's 6. This gives 600 re-judged answers per part. Their agreement with the earlier pass's labels is the reliability figure. The earlier labels are not changed, and the anchor labels are used only for agreement.

## Blind judging

- **Units.** One unit per item: the passage, the question, the gold, and the item's answers in an order permuted by seed 7. Model, arm, draw and score are never shown.
- **Passage.**
  - Legal: the ViBidLQA context of Luật Đấu thầu 2023 that holds the gold, as in the 2026-11-28 pass.
  - Reading: the item's Reading-400 passage, as in the 2026-11-26 pass.
- **Shards and judges.** Items are shuffled by seed 7 into 8 shards per part. Each shard goes to one fresh Claude Opus 5.5 instance that knows only its instructions and its shard file. It judges by reading, not with code.
- **Rubrics, unchanged:**
  - Legal: the 2026-11-28 legal rubric (the gold is a span of the law; same legal content required: elements, amounts, time limits, actors, conditions, exceptions).
  - Reading: the 2026-11-25 rubric (`docs/research/reading-judge-2026-11-25/plan.md`, `ac99f17e…`).
  - Both record the `hedge` and `gold_suspect` flags beside the label.

## Analysis (exploratory)

The judge label (1/0) is the score. The item score is the mean over draws 1–2. The statistics follow the registered ones: a 95% percentile bootstrap (2,000 resamples, seed 7) and a two-sided paired sign-flip p (20,000, seed 7) (`analyze_router_labels.difference_block`).

Per part:
- **Muse's arm means** on judge labels.
- **Muse's two harness comparisons** on judge labels: OMPF − DSHF and OMPS − OMPF, with Holm over these two.
- **Beside the three models.** Qwen's and MiMo's means and the same two comparisons come from the earlier pass's labels. Per item, Muse's gap minus each other model's gap is given with its CI and p.
- **Metric bias.** For each model and arm: token-F1 (v3) and gold-token recall minus judge accuracy, in points, with TP/FP/FN/TN of R ≥ 0.5 against the judge.
- **Reliability.** Agreement and Cohen's κ on the 600 anchor answers.
- **Flags.** The `gold_suspect` and `hedge` counts.

Nothing here changes MC-119's registered conclusions. If the judge disagrees with them, both are reported.
