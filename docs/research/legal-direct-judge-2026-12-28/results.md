# Legal agent, exploratory: a blind judge on the direct ViBidLQA answers (results)

Plan: `plan.md` (sha256 `2eed5d08…`), hashed before any answer was judged. Exploratory; the registered analyses stand. Numbers: `results.json`, written by `code_benchmark/judge_legal_direct.py join`. Packets, key and labels: `all_res/legal_direct_judge_20261228/` (not in git).

Judging: 8 Claude Opus 5.6 instances (`claude-opus-5-6`), one shard each, 3,264 labels, no missing or surplus row.

## The two judges agree, so one chart is allowed

| Anchors | Answers | Agreement | Correct, Opus 5.5 | Correct, Opus 5.6 |
|---|---|---|---|---|
| All | 864 | 99.54% (kappa 0.990) | | |
| Qwen | 288 | 98.96% | 29.51% | 29.86% |
| MiMo | 288 | 99.65% | 82.99% | 82.64% |
| Muse | 288 | 100% | 76.74% | 76.74% |

The four disagreements go both ways (2 and 2). The plan asked for at least 95% and at most 3 points per model.

## Share of correct answers, % (item score = mean of draws 1-2)

| Model | C, new | DSHF | OMPF | OMPS | C by token-F1 |
|---|---|---|---|---|---|
| Qwen3.5-9B | 1.12 | 40.62 | 27.12 | 39.75 | 13.85 |
| MiMo-V2.6-Flash | 7.88 | 88.50 | 87.25 | 87.25 | 24.80 |
| Muse Spark 1.3 | 30.00 | 82.00 | 79.50 | 80.12 | 41.61 |

The two draws of C agree closely: 1.25 and 1.00, 7.75 and 8.00, 29.75 and 30.25.

## DSHF - C, points

| Model | By meaning [95% CI] | p Holm | By token-F1 |
|---|---|---|---|
| Qwen | +39.50 [35.63; 43.25] | 0.00015 | +18.77 |
| MiMo | +80.62 [76.88; 84.25] | 0.00015 | +26.47 |
| Muse | +52.00 [47.38; 56.63] | 0.00015 | +33.66 |

## Why token-F1 is higher than the judged share on C

Wrong answers still share words with the gold: they earn 13.2 (Qwen), 21.1 (MiMo) and 24.2 (Muse) points of token-F1 on average. Only 22 of the 2,400 answers have F1 of at least 0.75 and are judged wrong (18 Muse, 4 MiMo). Sixteen of them were read again after the join; each misses a legal element, for example "nghiên cứu tiền khả thi" for "nghiên cứu khả thi".

87 items carry a `gold_suspect` flag on at least one direct answer. Without them (313 items) the shares are 1.1, 8.8 and 34.7%.

## Limits

No human labels. The judges are two versions of one model family, so their agreement shows repeatability, not correctness.
