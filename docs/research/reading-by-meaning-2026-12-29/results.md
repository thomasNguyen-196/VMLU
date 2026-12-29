# Every reading score of the thesis by meaning (results)

> The agent arms of Chapter 5 quoted here carry Opus 5.5 labels. Opus 5.6 graded them again later the same day: `../agent-regrade-opus-5-6-2026-12-29/results.md`.

Plan: `plan.md` (sha256 `e411d976…`), hashed before any answer was judged. Exploratory. Numbers: `results.json` (sha256 `16cb12a8…`), written by
`python -m code_benchmark.judge_reading_all join`. Shards, keys and labels: `all_res/reading_by_meaning_20261229/` (not in git). The main shares were
recomputed by a separate script from the raw labels and agree.

**Judging.** 30 Claude Opus 5.6 instances: 3,696 units in part 1, 2,451 answers in part 2; no missing or surplus row. AI judge, no human labels.

**Before judging,** the part 2 shards were rebuilt: an arm filter had let OMPF and OMPS in beside O. Long passage lines were also broken at 1,000
characters, because the reading tool cuts lines. No label existed yet.

## Reliability: old and new labels may stand together

| | Read again | Agreement | κ | Correct, earlier → now |
|---|---|---|---|---|
| Part 1 (Opus 5.6, 2026-12-29) | 240 | 98.75% | 0.954 | 84.2 → 83.8 |
| Part 2 (Opus 5.5, agent arms) | 464 | 96.77% | 0.935 | 51.7 → 54.1 |

Part 2's judge is slightly milder than the earlier one (13 changes to right, 2 to wrong), so C and O may be up to about 2 points generous beside the
agent arms. All 2,843 exact matches among the agent answers had been called right, which supports counting exact matches without reading.

## 4.1, share right, %

| | Vi-SQuAD | Vi-DROP | ViBidLQA test | Token-F1 in the thesis |
|---|---|---|---|---|
| Muse Spark 1.3 | 94.0 | 90.5 | 84.6 | 89.0 / 73.9 / 76.9 |
| MiMo-V2.6-Flash | 97.5 | 94.5 | 87.6 | 86.5 / 50.0 / 74.3 |
| MiMo V2.5 | 97.0 | 91.0 | 89.6 | 78.3 / 43.3 / – |
| Qwen3.5-9B | 97.0 | 60.5 | 72.0 | 91.9 / 59.8 / 63.8 |

## 4.2, Qwen asked directly, draw 1, 967 items

EM 39.0%, by meaning 74.7% (sampled estimate before: 70.1%). 345 of the 590 answers EM calls wrong are right (58%). Asking again changes the result
of 12.0% of the items by meaning, 16.5% by EM.

## 4.3, Qwen, CoT − direct, mean of two draws

| Set | Direct | CoT | Difference [95% CI] | p Holm | Fixed / broken by CoT | Fixed / broken by asking again |
|---|---|---|---|---|---|---|
| Vi-SQuAD (188) | 97.1 | 96.0 | −1.1 [−3.8; 1.6] | 0.56 | 4 / 5 | 4 / 3 |
| Vi-DROP (188) | 59.0 | 89.9 | +30.9 [24.3; 37.3] | 0.0002 | 66 / 2 | 20 / 10 |
| ViBidLQA (591) | 72.7 | 75.6 | +3.0 [0.2; 5.7] | 0.087 | 61 / 56 | 35 / 44 |
| All (967) | 74.8 | 82.4 | +7.6 [5.2; 10.0] | p < 0.0001 | 131 / 63 | 59 / 57 |

Fixed and broken are counted against direct draw 1. Over both draws CoT alone is right on 74 items, direct asking alone on 16. With partial counted as
right: all +6.1 [3.9; 8.4], ViBidLQA +1.0 [−1.4; 3.3].

The estimates of this morning came from a sample. The full count replaces them: all +11 → +7.6, ViBidLQA broken by CoT 38 → 56 and by asking again 32 → 44.

## 4.5.2, self-repair loop − direct (Holm over the 12 cells of MC-105)

| | Before → after, % | Difference [95% CI] | p Holm | By token-F1, registered |
|---|---|---|---|---|
| Qwen, Vi-SQuAD | 95.5 → 96.5 | +1.0 [−1.5; 4.0] | 1.0 | +0.3, p Holm 1.0 |
| Qwen, Vi-DROP | 55.0 → 79.5 | +24.5 [19.2; 30.7] | 0.0005 | +15.4, 0.0005 |
| Qwen, ViBidLQA | 71.5 → 78.4 | +7.0 [4.2; 9.7] | 0.0005 | +4.8, 0.0005 |
| MiMo, Vi-SQuAD | 96.5 → 97.0 | +0.5 [−1.0; 2.1] | 1.0 | +2.3, 0.13 |
| MiMo, Vi-DROP | 93.5 → 95.0 | +1.5 [−2.0; 5.1] | 1.0 | +22.0, 0.0005 |
| MiMo, ViBidLQA | 88.4 → 88.9 | +0.5 [−1.0; 2.0] | 1.0 | +5.2, 0.0005 |

CoT for every item: Qwen 96.5 / 91.0 / 78.1, MiMo 98.0 / 94.0 / 87.7.

## 5.5, Reading-400, share right, %

| | C | DSHF | OMPF | OMPS | O | DSHF − C |
|---|---|---|---|---|---|---|
| Qwen | 19.0 | 53.0 | 54.1 | 59.5 | 75.4 | +34.0 [29.1; 38.5] |
| MiMo | 29.9 | 82.9 | 82.9 | 82.8 | 94.9 | +53.0 [48.6; 57.6] |
| Muse | 36.6 | 82.9 | 82.1 | 82.1 | 97.6 (188 items) | +46.3 [41.5; 50.9] |

All three DSHF − C: p Holm 0.0002. Muse's O arm covers 188 items only.

## Conclusions of the thesis that change

1. **4.1, ranking.** By token-F1 the MiMo models trail Qwen on Vi-SQuAD and Vi-DROP. By meaning they are level with it on Vi-SQuAD and 30 points or more above
   it on Vi-DROP, and lead ViBidLQA.
2. **4.3, CoT for Qwen.** The gain on reading is 7.6 points, not about 11. "Better in both draws", not met by EM, holds by meaning (74 against 16).
3. **4.3, Bảng 4.1.** All counts change; the reading stays: CoT breaks somewhat more than asking again (56 against 44) and fixes more (61 against 35).
4. **4.5.2, MiMo.** The gains on Vi-DROP and ViBidLQA were answer format. The loop helps in 4 of 12 cells: VMLU valid for both models, Vi-DROP and
   ViBidLQA for Qwen.
5. **5.3 and 5.4.1, MiMo on ViBidLQA** (labels of 2026-11-28). omp − dsh +7.36, significant → −1.25, not significant; prompt change −9.00, significant → 0.00.
6. **5.5.** The registered recall test and the labels agree: no interaction. Muse is level with MiMo, not 5 to 7 points below.

Unchanged: the loop helps Qwen on Vi-DROP and ViBidLQA; lookup beats direct asking for all three models; Qwen loses in omp on ViBidLQA, more by meaning
(−13.5) than by token-F1 (−4.3).

## Added after the planned analysis: `tables.json`

Written by `judge_reading_all.py tables` for the tables of the thesis, chosen after the results above were known.

- **MiMo on the design set, two draws:** direct 90.8, CoT 90.5; no set significant (p Holm 0.37 or more).
- **Qwen, items right or wrong at direct draw 1:** of 245 wrong, CoT fixes 131 and asking again 59 (discordant 84 against 12, p < 0.0001). Of 722 right,
  CoT breaks 63 and asking again 57 (43 against 37, p 0.58).
- **ViBidLQA questions that ask for an article, clause or point number (79):** direct 77.2 in both draws, CoT 62.0 and 63.3. Other questions (512):
  direct 72.9 and 71.1, CoT 76.2 and 79.1.
- **Why the loop trails CoT on Vi-DROP (Qwen):** on 94 of 200 items the two direct answers agree and the loop stops; 28 of them are wrong, and CoT is
  right on 25 of the 28.
- **Chapter 5 tests by meaning,** Holm over the three models of each comparison. New on Reading-400: the dsh prompt inside omp helps Qwen,
  +5.4 [1.8; 9.0], p Holm 0.014.
