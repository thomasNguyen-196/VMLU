# MiMo on the design set by meaning: chain-of-thought against direct asking (results)

Plan: `plan.md` (sha256 `1ff3062f…`), hashed before any answer was judged. Exploratory. Numbers: `results.json`, written by
`code_benchmark/judge_mimo_cot.py join`. Shards, key and labels: `all_res/mimo_cot_judge_20261229/` (not in git).

Judging: 10 Claude Opus 5.6 instances, 1,761 units for 2,436 answers (1,934 MiMo, 502 Qwen anchors), no missing or surplus
row. No exact match was called anything but correct. AI judge; no human labels.

## MiMo: CoT changes nothing by meaning

Draw 1, % right, strict.

| Set | B | S | S − B [95% CI] | p Holm | Fixed / broken | Token-F1, B → S (two draws) |
|---|---|---|---|---|---|---|
| Vi-SQuAD (188) | 96.8 | 98.9 | +2.1 [−0.5; 4.7] | 0.67 | 5 / 1 | 89.0 → 90.4 |
| Vi-DROP (188) | 93.1 | 93.6 | +0.5 [−3.3; 4.4] | 1.0 | 8 / 7 | 56.6 → 76.3 |
| ViBidLQA (591) | 88.2 | 87.5 | −0.7 [−2.6; 1.2] | 1.0 | 13 / 17 | 73.5 → 76.4 |
| All (967) | 90.8 | 90.9 | +0.1 [−1.4; 1.6] | | 26 / 25 | |

- No dataset meets "CoT helps MiMo". Counting partial answers as right does not change that (+2.1, +1.1, −1.5; all p Holm above 0.2).
- By exact match CoT gains 29 points on Vi-DROP and 8 on ViBidLQA: that is the shorter last line, not better answers.
- Legal sets as scored, two draws: Legal MC 93.3 → 92.2 (p 0.55; 3 fixed, 4 broken), Legal NLI 90.9 → 91.3 (p 1.0; 5 and 5).

## The anchors fail the plan's rule, so Qwen needs this judge's labels in a shared figure

Strict agreement is 97.2% (kappa 0.94), above the 95% asked. The share of correct S answers differs by 3.9 points, above the 3
allowed (B: 1.9). All 14 changes go one way, from partial or incorrect to correct: typos of one word, rounding (5,4 for 5), a
dropped side phrase. This judge is milder on near-misses.

Qwen by meaning, estimated from the same reviewed sample (sampling-only 95% intervals):

| Set | B, S in the figure today | S − B | B, S by this judge | S − B |
|---|---|---|---|---|
| Vi-SQuAD | 94.5, 94.1 | −0.3 [−0.8; 0.2] | 94.5, 94.1 | −0.3 [−0.8; 0.2] |
| Vi-DROP | 53.7, 94.4 | +40.6 [34.3; 47.0] | 54.8, 94.9 | +40.1 [33.8; 46.4] |
| ViBidLQA | 67.8, 70.3 | +2.4 [−2.8; 7.7] | 69.2, 74.7 | +5.5 [0.6; 10.4] |

Vi-SQuAD and Vi-DROP do not depend on the judge. ViBidLQA moves by 3 points with how near-misses are graded. The intervals above
cover the sampling of the reviewed answers only. With the passage-clustered interval of the ViBidLQA review, which also covers
the chance in items, its S − B is +5.5 [−0.3; 11.2]: not significant. All 967 items: +11.0 [6.4; 15.6] (`qwen_S_minus_B_clustered`).

## Addendum: the second direct draw of Qwen on ViBidLQA (`plan_redraw.md`, sha256 `b7aabfb7…`, `results_redraw.json`)

The owner chose one judge for both models. One more instance read 180 units: 118 answers of B2 and 62 repeats. The repeats agree
62 of 62, so the labels are used.

| Strict reading, items of 591 | CoT | Direct, asked again | Difference (95% interval) |
|---|---|---|---|
| Broken (draw-1 direct answer right) | 38 | 32 | 6 (−18 to 30) |
| Fixed (draw-1 direct answer wrong) | 70 | 49 | 21 (−4 to 46) |
| Right overall | 74.7% | 72.1% | 2.6 points (−3.2 to 8.4) |

- **Reading of the plan:** no evidence that CoT breaks more than a plain re-ask.
- **Partial counted as right:** broken 39 against 14, difference 25 (1.4 to 48.8), fixed 51 against 25 (5.8 to 45.4). Under this looser
  reading CoT does change more answers, in both directions; the share right stays equal (83.8% and 83.7%).
- **Thesis, 2026-12-29:** Hình 4.3 (both models), section 4.3 with Bảng 4.1, 3.6.2, 7.1.2 and appendix A.12 use this pass. Section 4.2 and
  Bảng A.5 keep the first review.
