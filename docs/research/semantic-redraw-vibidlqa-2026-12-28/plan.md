# ViBidLQA by meaning: does chain-of-thought break more answers than asking directly again? (plan)

Written and hashed on 2026-12-28, before any label of this pass existed. Exploratory and offline: it re-reads answers
of MC-90 (draw 1) and MC-91 (draw 2 of direct asking), sends no request to a benchmarked model and changes no
registered analysis and no number in thesis Hình 4.3.

## Why

By meaning, CoT breaks about 57 of the 591 ViBidLQA items that direct asking got right and fixes about 65
(`semantic-accuracy-design-set-2026-12-27.json`). Direct asking also changes its own answers between two identical
requests. By exact match it breaks 46 items on a plain re-ask against 49 for CoT. The second direct draw was never read by meaning,
so the 57 has no yardstick. The owner approved reading it on 2026-12-28.

Already known before this plan: the exact-match and token-F1 results of all four draws, and the first review's labels
of draw 1, including a hand reading of its 28 "broken" items.

## Answers

- **Items.** The 208 ViBidLQA items of the first review (strata R 64 and G 49 whole, W_hi 70 of 253, W_lo 25 of 128) and stratum C
  (97 items, both draw-1 answers exact).
- **Answers per item.** B1 (direct, draw 1), S1 (CoT, draw 1), B2 (direct, draw 2). All three are labelled again in this
  pass, so that a difference between draws cannot come from new reviewers being stricter or milder than the old ones.
- **Not labelled.** An answer that matches the gold exactly is right. Within an item, answers that are equal after the
  frozen EM normalization share one unit, so equal texts cannot get different labels.

## Review

The first review's guide, packet fields and 500-character cut, unchanged. Units are shuffled (seed 20261228) and carry no arm, draw or
stratum. Two reviewers, one Sonnet and one Opus, label every unit in fresh sessions of about 130 units. A third fresh
session labels their disagreements from the packet text only, without seeing the two labels. This is AI-assisted
and is never reported as a human review.

## Analysis

Strict reading as in the thesis: only "correct" counts as right. Items are weighted by stratum (1, 253/70, 128/25).

- **Main quantity.** D = items broken by CoT (B1 right, S1 not) − items broken by the re-ask (B1 right, B2 not), scaled to 591.
- **Interval.** 95% normal interval from the weighted, passage-clustered variance. It covers both the sampling of the W strata and the
  chance in items and draws. The sampling-only interval of Hình 4.3 is printed beside it for comparison.
- **Reading, fixed now.**
  - Interval above 0: CoT breaks more than the ordinary fluctuation.
  - Interval containing 0: no evidence that it does. This is not proof of equality, so the interval is reported.
  - Interval below 0: CoT breaks fewer.
- **Descriptive, no test.** The same for items fixed; accuracy of B1, S1 and B2; partial counted as right; first-review labels for B1 and
  S1 with the new B2 labels; agreement of the reviewers and of the two reviews; and questions that ask for an
  article or clause number (by question wording) apart from the rest. That last pattern was found on these same draw-1 answers, so its
  CoT side is biased upwards.
