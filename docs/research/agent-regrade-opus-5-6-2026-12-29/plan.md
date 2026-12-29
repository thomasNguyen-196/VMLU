# Every Opus 5.5 label graded again by Opus 5.6 (plan)

Written and hashed on 2026-12-29, before any of these answers was read again. Offline: it re-reads stored answers, sends no request to a
benchmarked model and changes no registered analysis or card.

## Why

The owner asked on 2026-12-29 that everything Claude Opus 5.5 graded be graded again by Opus 5.6. Chapter 4, the direct ViBidLQA answers
and Reading-400 without agent already have Opus 5.6 labels; the agent arms of Chapter 5 do not. On Reading-400 the two judges agree on
96.8% of 464 answers, but Opus 5.6 calls 2.4 points more of them right, so arms graded by different judges are not on one scale.

## Answers

| Part | Passes replaced | Answers |
|---|---|---|
| legal | ViBidLQA, DSHF / OMPF / OMPS, draws 1-2, Qwen and MiMo (2026-11-28), Muse (2026-12-01) | 7,200 |
| reading | Reading-400, the same arms and draws, Qwen and MiMo (2026-11-26, and the 600 of MC-118's registered sample), Muse (2026-12-01) | 7,200 |
| reading | Reading-400, the omp runs MC-88 (Qwen) and MC-89 (MiMo) (2026-11-25) | 800 |

MC-118's registered judge sample keeps its place in the card; the new labels are a later, exploratory reading of the same answers.

Rules, those of `reading-by-meaning-2026-12-29`: an answer equal to the gold after the frozen EM normalization, in its raw text or in the
extracted prediction, is right without being read, and an empty answer is wrong. Opus 5.5 had labelled all 4,602 agent answers of the first kind
right and all 29 empty ViBidLQA answers wrong. Answers of one item whose raw text is equal after that normalization are read once and share the label.

## Judging

Fresh Claude Opus 5.6 instances, one shard each, judging by reading: legal 14 shards, reading 8. One unit is an item: passage, question, gold
and its distinct answers in a seeded order (seed 20261231). Nothing names a model, arm, draw, score or earlier label. The rubrics are those of
the earlier passes, word for word except file paths and answer counts. AI judge; never reported as a human review.

**Reliability.** Opus 5.6 had already read 48 legal items (2026-12-28) and 40 reading items (2026-12-29) of these arms as anchors. They
are read again with the rest; the agreement on their answers that needed reading is the repeatability of Opus 5.6. The new label is the one used.

## What replaces what

The new labels replace the Opus 5.5 labels everywhere, whatever they show. The direct arms C and O keep their Opus 5.6 labels. If the repeatability
of a part is below 95%, the thesis says so beside its numbers.

## Analysis

Score of an item: mean of draws 1-2. Intervals: 95% percentile bootstrap (2,000, seed 7) over items. p: two-sided sign-flip (20,000, seed 7).
Per part, with the definitions already used in Chapter 5:

1. Share right per model and arm.
2. OMPF - DSHF, DSHF - C, OMPS - OMPF per model, Holm over the three models of each comparison. Reading also O - DSHF.
3. The interaction (MiMo's OMPF - DSHF minus Qwen's), the same with OMPS in place of OMPF, and the change between them; on ViBidLQA Holm over
   Qwen's prompt effect, MiMo's prompt effect and the change, as in MC-117.
4. MiMo minus Muse, mean of the three arms.
5. ViBidLQA without the items whose gold looks wrong: at least half of the item's answers that were read carry `gold_suspect`. The same rule on
   the Opus 5.5 labels of the same answers is reported beside it.
6. Opus 5.5 against Opus 5.6 on the answers that were read: agreement, kappa, share right, per part and model.
7. MC-88 and MC-89: share right, and EM, F1 >= 0.5, R = 1 and R >= 0.5 against the label, as in `reading-judge-2026-11-25`.

A conclusion of the thesis changes when a test differs from its Opus 5.5 version in sign or in being below 0.05 after Holm; every such case is
listed in the results. All tests are exploratory: the measure was chosen after the registered results were known.
