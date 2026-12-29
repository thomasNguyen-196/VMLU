# MiMo on the design set by meaning: chain-of-thought against direct asking (plan)

Written and hashed on 2026-12-29, before any of these MiMo answers was judged. Exploratory and offline: it re-reads
answers of MC-105, sends no request to a benchmarked model and changes no registered analysis.

## Why

Thesis Hình 4.3 compares direct asking (B) and chain-of-thought (S) for Qwen3.5-9B only. MC-105 logged both for
MiMo-V2.6-Flash on the same 1,239 items. The two legal sets can be compared as scored. The three reading sets cannot:
MiMo's direct answers add working or explanations, token-F1 punishes the length, and S is scored on its last line, so
S gains F1 by being shorter. The owner asked on 2026-12-29 for the reading answers to be judged by meaning by Claude
Opus 5.6, to put all five sets of MiMo in the figure.

Already known before this plan: exact match, token-F1 and the share of answers that contain the whole gold, for both
draws of both arms, and all of Qwen's results.

## Answers

- **MiMo:** draw 1 of B and of S on the 967 reading items of the design set (188 Vi-SQuAD, 188 Vi-DROP, 591 ViBidLQA):
  1,934 answers. The text judged is the scored prediction (whole reply for B, last line for S, markdown marks removed).
- **Anchors:** the 502 Qwen answers of draw 1 that the first review labelled (2026-10-24, the basis of Hình 4.3). They
  measure whether this judge is as strict as the reviewers behind Qwen's bars.
- **Units.** Within an item, answers that are equal after the frozen EM normalization share one unit, whichever model or
  arm gave them, so equal texts cannot get different labels.

## Judging

The guide of the Qwen review (`diagnostic_semantic_review.REVIEWER_INSTRUCTIONS`), word for word: question, reference and
candidate, labels correct / partial / incorrect. Two mechanical changes: units are laid out as text blocks instead of
JSON lines, and a candidate is never cut (the Qwen review cut at 500 characters). Units are shuffled (seed 20261229) into
10 shards. They carry no model, arm, draw or score. Each shard goes to one fresh Claude Opus 5.6 instance, which judges
by reading. This is an AI judge and is never reported as a human review.

## Reading rules, fixed now

- **Strict, as in the thesis:** only "correct" counts as right.
- **An exact match is right**, as in the Qwen review. The judge still reads those units; how many it does not call
  correct is reported.
- **One figure for both models.** The anchors are compared with the labels the figure uses today (first review for
  Vi-SQuAD and Vi-DROP, the review of 2026-12-28 for ViBidLQA). Qwen's bars stay as they are when strict agreement is at
  least 95% and the share of correct anchors differs by at most 3 points in each arm. Otherwise Qwen's bars are
  re-estimated from this judge's labels, so that one judge stands behind both models.

## Analysis (exploratory)

- MiMo per dataset and over the 967 items: share right for B and S; S − B with a 95% percentile bootstrap over passages
  (2,000, seed 7) and a two-sided sign-flip p over passages (20,000, seed 7), Holm over the three datasets; items S fixes
  and breaks.
- The same with "partial" counted as right, and the same by exact match and token-F1 beside it.
- The two legal sets as scored: mean of draws 1-2, and fixed/broken in draw 1, like Qwen's bars.
- Reading fixed now: "CoT helps MiMo on a dataset" needs a Holm p below 0.05 and a positive difference by meaning.
- No test compares the two models: Qwen's bars are estimates from a sample, MiMo's a full count.
