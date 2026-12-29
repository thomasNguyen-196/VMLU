# Legal agent, exploratory: a blind judge on the direct ViBidLQA answers (plan)

Written and hashed on 2026-12-28, before any of these answers was judged. Not part of any card's registration. The registered analyses of MC-114, MC-116 and MC-119 stand.

## Why

Figure 5.1 of the thesis shows ViBidLQA (Part S, 400 closed-book items) by token-F1 for four arms: direct asking (C), DSHF, OMPF and OMPS. The owner asked on 2026-12-28 for the same chart by meaning, judged by Claude Opus 5.6. The three agent arms of the three models already have by-meaning labels from Claude Opus 5.5 (7,200 answers: `legal-agent-vibidlqa-judge-2026-11-28`, `muse-agent-judge-2026-12-01`). The direct arm was never judged.

## Answers judged

- **Direct arm, new:** C, draws 1-2, of Qwen3.5-9B (MC-114), MiMo-V2.6-Flash (MC-116) and Muse Spark 1.3 (MC-119): 2,400 answers.
- **Anchors:** 48 items, 6 per shard, also carry the item's 18 agent answers (3 models x 3 arms x 2 draws) that Opus 5.5 judged: 864 answers. They measure whether Opus 5.6 grades like Opus 5.5 did.

Every attempt is judged as it ended; an empty answer is judged as written.

## Blind judging

One unit per item: the ViBidLQA context that holds the gold, the question, the gold, and the answers in an order permuted by seed 20261228. Model, arm, draw and score are never shown. Items are shuffled into 8 shards of 50; each goes to one fresh Claude Opus 5.6 instance, which judges by reading, not with code. The rubric is the 2026-11-28 legal rubric, word for word (`all_res/diagnostic_agent_muse/judge/legal/instructions.txt`); only the file paths and the number of answers per item change.

## May the labels of the two judges stand in one chart?

Decided now, on the anchors:
- agreement of at least 95% over the 864 answers, and
- for each model, a share of correct answers that differs by at most 3 points between the two judges.

If both hold, the chart uses the new labels for C and the existing labels for the agent arms, and the thesis says so. If either fails, the two sets are not mixed: Opus 5.6 judges the other agent answers as well.

## Analysis (exploratory)

- Share of correct answers per model and arm; the item score is the mean of draws 1-2.
- DSHF - C per model by meaning: 95% percentile bootstrap (2,000, seed 7) and two-sided paired sign-flip p (20,000, seed 7), Holm over the three models, beside the same difference by token-F1.
- Token-F1 minus the judged share, per model, on C.
- Agreement and Cohen's kappa on the anchors; the `gold_suspect` and `hedge` counts.
