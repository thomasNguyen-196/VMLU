# MC-119, exploratory: a blind judge on Muse's agent answers (results)

> **Graded again on 2026-12-29.** Claude Opus 5.6 re-read these 4,800 Muse answers; its labels replace the Opus 5.5 labels below. See `../agent-regrade-opus-5-6-2026-12-29/results.md`.

Plan: `plan.md` (sha256 `6d187253…`), hashed before any answer was judged. Exploratory, not part of MC-119's registration; MC-119's registered reports (`93302d20…` legal, `ec945009…` reading) stand.

Reports:
- legal: `all_res/diagnostic_agent_muse/judge/legal/report.json`, sha256 `e59e79da…`;
- reading: `all_res/diagnostic_agent_muse/judge/reading/report.json`, sha256 `912ae5f4…`.

Judging: 16 Claude Opus 5.5 instances (8 shards per part), each with its shard and the earlier pass's rubric. Every count check passed: 2,400 Muse answers per part, plus 600 anchor answers per part.

## Reliability

The 600 anchor answers per part (Qwen and MiMo, already judged by the earlier pass) were judged again blind, mixed with Muse's answers.

| Part | Agreement | κ | Correct, earlier pass | Correct, this pass |
|---|---|---|---|---|
| Legal (ViBidLQA) | 590/600, 98.3% | 0.966 | 54.17% | 54.17% |
| Reading-400 | 600/600, 100% | 1.000 | 65.17% | 65.17% |

The earlier two passes agreed on 99.17% (κ 0.98). Mixing in 6 Muse answers did not shift the earlier labels.

## Judge accuracy per arm (points, item score = mean of draws 1–2)

| Part | Model | DSHF | OMPF | OMPS |
|---|---|---|---|---|
| Legal (ViBidLQA) | Qwen | 40.62 | 27.12 | 39.75 |
| | MiMo | 88.50 | 87.25 | 87.25 |
| | Muse | 82.00 | 79.50 | 80.12 |
| Reading-400 | Qwen | 53.00 | 54.12 | 59.50 |
| | MiMo | 82.88 | 82.88 | 82.75 |
| | Muse | 82.88 | 82.12 | 82.12 |

Qwen's and MiMo's labels are the earlier passes'; Muse's are this pass's.

## Muse's harness comparisons on judge labels (Holm over the two per part)

| Part | Comparison | Mean [95% CI] | p | p Holm |
|---|---|---|---|---|
| Legal | OMPF − DSHF | −2.50 [−4.38; −0.75] | 0.012 | 0.024 |
| Legal | OMPS − OMPF | +0.62 [−0.88; +2.13] | 0.515 | 0.515 |
| Reading | OMPF − DSHF | −0.75 [−2.75; +1.13] | 0.525 | 1.000 |
| Reading | OMPS − OMPF | 0.00 [−1.13; +1.13] | 1.000 | 1.000 |

For comparison, OMPF − DSHF on judge labels: legal Qwen −13.50 (p < 0.0001), MiMo −1.25 (p 0.19); reading Qwen +1.12, MiMo 0.00. Muse's OMPF − DSHF minus MiMo's: legal −1.25 [−3.75; +1.25] (p 0.37), reading −0.75 (p 0.62). Muse's minus Qwen's: legal +11.00 [+5.88; +15.88] (p < 0.0001).

## Metric bias against the judge (metric mean − judge accuracy, points, attempt level)

| Part | Model | token-F1 bias | recall bias | κ (R ≥ 0.5 vs judge) |
|---|---|---|---|---|
| Legal | Qwen | −8.0 / +1.2 / −5.7 | +10.0 / +15.0 / +10.6 | 0.59–0.70 |
| | MiMo | −37.2 / −28.6 / −37.6 | +0.5 / −0.8 / +1.6 | 0.56–0.60 |
| | Muse | −6.7 / −6.2 / −6.0 | −3.6 / −3.4 / −3.0 | 0.65–0.67 |
| Reading | Qwen | −11.1 / −9.4 / −12.4 | −3.6 / −2.3 / −4.9 | 0.74–0.81 |
| | MiMo | −27.8 / −22.7 / −26.9 | −4.1 / −4.6 / −2.9 | 0.76–0.78 |
| | Muse | −10.5 / −10.3 / −9.5 | −10.2 / −9.1 / −8.8 | 0.65–0.70 |

Cells are DSHF / OMPF / OMPS.

## Muse against the other models on judge labels (added after the join, not in the plan)

Per item, the mean over the three agent arms and two draws, Muse minus the other model:

| Part | Muse − MiMo | Muse − Qwen |
|---|---|---|
| Legal (ViBidLQA) | −7.12 [−9.71; −4.58], p < 0.0001 | +44.71 [+40.88; +48.17], p < 0.0001 |
| Reading-400 | −0.46 [−2.21; +1.21], p 0.65 | +26.83 [+23.83; +30.00], p < 0.0001 |

## Findings

1. **Muse's harness gap stays small on judge labels.** On reading it is zero. On ViBidLQA OMPF is 2.5 points below DSHF (p Holm 0.024), the same direction and size as the registered token-F1 S1 (−1.93). This is a fifth of Qwen's −13.5 and not different from MiMo's −1.25. OMPS changes nothing for Muse.
2. **On ViBidLQA, token-F1 reverses the order of MiMo and Muse.** By F1 Muse leads (73–75 against MiMo's 50–59), because F1 understates MiMo by 29–38 points and Muse by only 6–7. By the judge MiMo is ahead by 7.1 points (87–88.5 against 79.5–82). Recall is close to neutral for MiMo and Muse (within 4 points) and overstates Qwen by 10–15.
3. **On Reading-400, Muse and MiMo are equal by the judge** (82–83 each). Recall understates Muse by 9–10 points but MiMo by only 3–5, so the registered R puts Muse 5–7 points below MiMo when the judge sees no difference.
4. **Gold quality is the same problem as before.** The judge flagged `gold_suspect` on 20.5% of Muse's ViBidLQA labels (earlier pass 20.4%), mostly golds that cut one clause out of a list or repeat an article title, and on 1.8% of reading labels (earlier 1.8%).

Nothing here changes MC-119's registered conclusions; the registered metrics and the judge agree that Muse's harness gap is near zero.
