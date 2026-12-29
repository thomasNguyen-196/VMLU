# Every Opus 5.5 label graded again by Opus 5.6 (results)

Plan: `plan.md` (sha256 `f90304be…`), hashed before any answer was read again. Exploratory: an AI judge, no human labels; the registered analyses stand.
Numbers: `results.json`, written by `code_benchmark/regrade_agents.py join`. Packets, key and labels: `all_res/agent_regrade_20261229/` (not in git).

Judging: 22 Claude Opus 5.6 instances (`claude-opus-5-6`), one shard each; 7,626 distinct answers read, no missing or surplus row. They stand
for 15,200 answers: exact matches are right and empty answers wrong without being read, and equal answers of an item are read once. An independent
script that shares only the frozen normalizer gives the same 18 shares. With the Opus 5.5 labels as input the join reproduces every number published before.

## The two judges

| Part | Answers read | Agreement | Kappa | Right, Opus 5.5 | Right, Opus 5.6 |
|---|---|---|---|---|---|
| ViBidLQA, agent arms | 5,412 | 97.76% | 0.954 | 57.98% | 58.89% |
| Reading-400, agent arms | 4,227 | 99.46% | 0.989 | 58.08% | 58.15% |

- On ViBidLQA the 121 differing labels sit on 38 items, and 83 of them are answers whose gold at least one judge flagged (33% of all answers read are
  flagged). Typical case: the gold names one element of a list in the law and the answer gives the whole list.
- By model, agreement on ViBidLQA is 98.9% (Qwen), 98.8% (MiMo) and 94.1% (Muse).
- **Repeatability of Opus 5.6:** 97.21% on 680 ViBidLQA answers (kappa 0.944) and 96.98% on 464 Reading-400 answers (kappa 0.940). Of the 14 differing
  Reading-400 labels, 13 belong to one item (`vi-squad-200:1400`), and of the 19 on ViBidLQA, 12 belong to one item (`BIDLQA-TR-1418`).
  The 2.4 points by which Opus 5.6 looked more lenient on Reading-400 in the morning came from that one item, not from the model.

## Share right, % (item score = mean of draws 1-2)

| Set | Model | C | DSHF | OMPF | OMPS | O |
|---|---|---|---|---|---|---|
| ViBidLQA | Qwen | 1.12 | 41.12 | 27.00 | 39.75 | |
| | MiMo | 7.88 | 89.25 | 88.25 | 88.12 | |
| | Muse | 30.00 | 82.88 | 80.75 | 81.12 | |
| Reading-400 | Qwen | 19.00 | 53.12 | 54.00 | 60.12 | 75.38 |
| | MiMo | 29.88 | 83.12 | 83.12 | 83.00 | 94.88 |
| | Muse | 36.62 | 82.38 | 81.88 | 81.88 | 97.61 (188 items) |

C and O keep the Opus 5.6 labels they had.

## What changes

**One conclusion: Muse's harness gap on ViBidLQA is no longer significant.** OMPF - DSHF is -2.12 [-4.00; -0.25], p 0.039, p Holm 0.078 (with Opus 5.5:
-2.50, p Holm 0.024). The registered token-F1 test (-1.93, p Holm 0.0014) stands in the card. The estimate barely moves; the test sits at the threshold
and depends on the judge.

The remaining interaction on ViBidLQA after the prompt change goes from -0.38 to +0.25; both intervals hold 0, so nothing is concluded from the sign.

Everything else keeps its conclusion:

| Test | Opus 5.5 | Opus 5.6 |
|---|---|---|
| ViBidLQA, Qwen OMPF - DSHF | -13.50 | -14.12 [-18.62; -9.50], p Holm 0.00015 |
| ViBidLQA, MiMo OMPF - DSHF | -1.25 | -1.00 [-2.62; 0.62], p Holm 0.295 |
| ViBidLQA, interaction | +12.25 | +13.12 [8.25; 17.88] |
| ViBidLQA, change of the interaction with the dsh prompt | -12.62 | -12.88 [-17.62; -8.25], p Holm 0.00015 |
| ViBidLQA, MiMo - Muse over the three arms | +7.12 | +6.96 [4.67; 9.50] |
| ViBidLQA, interaction without suspect golds | +12.15 (317 items) | +12.91 [7.35; 18.63] (306 items) |
| Reading-400, interaction | -1.12 | -0.88 [-5.25; 3.25] |
| Reading-400, Qwen OMPS - OMPF | +5.38, p Holm 0.014 | +6.12 [2.50; 9.62], p Holm 0.0027 |

The omp runs of 2026-11-25 (MC-88, MC-89): Qwen 76.50 (was 75.75), MiMo 94.50 (was 94.25). The bias of the automatic metrics keeps its pattern: EM is
23.8 points low for Qwen and 51.2 for MiMo; recall of at least 0.5 is 3.0 and 2.5 low.

## Limits

- One family of AI judges. Agreement between two Opus versions says nothing about agreement with a person.
- 94 of the 400 ViBidLQA golds are flagged as doubtful (76 by both judges). How to grade a full list against a gold that names one element is not fixed
  by the rubric, and sessions differ on it.
