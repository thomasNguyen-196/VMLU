# Legal agent, exploratory: a blind judge on the ViBidLQA agent answers of MC-114, MC-116 and MC-117 (plan)

Written and hashed on 2026-11-28, before any of these answers was judged. This plan is **not part of any card's registration**. MC-114 to MC-117's registered analyses stand, and this pass is reported beside them.

## Why

The legal cards scored Part S (400 closed-book ViBidLQA items) by vi-reading-v3 token-F1. MC-118 and the 2026-11-25 check found that token-F1 is not model-neutral: it understates MiMo, which writes fuller answers, by about 20 points more than Qwen. The legal results that rest on Part S F1 are:
- MC-116's interaction ι = +11.64;
- MC-117's P1 = +5.74, P2 = −9.00, P3 = −14.74 and the remaining interaction −3.10;
- MC-114's S1 = −4.28.

The MC-117 follow-up already re-read Part S by gold-token recall (ι 5.88; remaining 0.00), which suggests part of the F1 interaction is answer length. A blind judge reads meaning directly. The owner asked on 2026-11-28 to make Chapter 5 firmer ("làm chương 5 chắc hơn đi").

## Answers (4,800)

Part S's 400 items, both draws, three agent arms, two models. These are the draws the registered interaction tests used:

| Model | DSHF, OMPF (draws 1–2) | OMPS (draws 1–2) |
|---|---|---|
| Qwen3.5-9B-65K | MC-114 | MC-117 |
| MiMo-V2.6-Flash | MC-116 | MC-117 |

Qwen's draws 3–4 (MC-115), C and O are not judged.

## Blind judging

- **Units.** One unit per item: the item's ViBidLQA context (the passage of Luật Đấu thầu 2023 that holds the gold), the question, the gold, and the item's 12 answers in an order permuted by seed 7. Model, arm, draw and score are never shown.
- **Judges.** Items are shuffled by seed 7 into shards of about 28 items. Each shard goes to one fresh Claude Opus 5.5 instance.
- **Rubric.** The 2026-11-25 rubric (`docs/research/reading-judge-2026-11-25/plan.md`, `ac99f17e…`), with the additions below for legal answers.
  - The gold is a span of the law that answers the question.
  - The answer is CORRECT when its final answer carries the same legal content: the elements the question asks for, with the same amounts, time limits, actors, conditions and exceptions.
    - Paraphrase is accepted.
    - Extra detail is accepted when it is accurate and does not change what is asked.
    - When the gold lists several conditions or items, and the question asks for all of them, every one is required.
  - The answer is WRONG when it:
    - drops a required element;
    - states a different amount, time limit, actor or condition;
    - contradicts the gold;
    - answers from a different provision;
    - says the law or folder does not answer.

## Analysis (exploratory)

The judge label (1/0) is the score. The item score is the mean over draws 1–2. The definitions are those of the registered cards:

- per model, OMPF − DSHF (MC-114's S1 for Qwen; MC-116's S1 for MiMo);
- the interaction ι, (3.8);
- P1, P2 and P3, (3.9);
- the remaining interaction, (3.10).

The statistics follow the registered ones: 95% percentile bootstrap (2,000, seed 7) and two-sided paired sign-flip p (20,000, seed 7). Holm runs over {P1, P2, P3}, as in MC-117, with ι reported beside.

Reported beside:
- judge accuracy per cell;
- token-F1 and recall per cell, and the bias of each against the judge;
- TP/FP/FN/TN for R ≥ 0.5;
- the `gold_suspect` and `hedge` counts.
