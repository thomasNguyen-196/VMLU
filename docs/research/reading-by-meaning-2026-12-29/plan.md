# Every reading score of the thesis by meaning (plan)

Written and hashed on 2026-12-29, before any of these answers was judged. Offline: it re-reads stored answers, sends no request
to a benchmarked model and changes no registered analysis or card.

## Why

The owner decided on 2026-12-29 that reading answers are to be graded by meaning against the reference, not by tokens. The thesis
still rests on exact match, token-F1 or token recall in 4.1, 4.2, 4.3, 4.5.2 and 5.5. The agent arms of Chapter 5 and MiMo's answers
in 4.3 already have by-meaning labels; the answers below do not.

**What this changes.** Token-F1 and recall are the registered measures of MC-105, MC-114 to MC-119. By-meaning scores replace them in
the text after their results were known, so every test on these labels is exploratory, whatever its p value. The registered results stay
on record in the cards and the thesis says that the measure was changed.

## Answers

| Part | Thesis | Answers |
|---|---|---|
| 1 | 4.1 | Direct answers of four models on Vi-SQuAD 200, Vi-DROP 200, ViBidLQA test 603 (MC-53 to MC-56): 4,012 |
| 1 | 4.2, 4.3 | Qwen on the 967 design items, B and S, draws 1-2 (MC-90 to MC-92): 3,868 |
| 1 | 4.5.2 | Qwen and MiMo-V2.6-Flash on the same 1,003 items, B draws 1-2 and S draws 1-3 (MC-105): 10,030 |
| 2 | 5.5 | Reading-400 without agent, C and O, draws 1-2, of Qwen, MiMo and Muse (MC-118, MC-119): 4,266 |

Not judged: Qwen's draws 3-4 on ViBidLQA (MC-115), which stand behind one sentence of 5.3.

Rules for all parts: an answer equal to the reference after the frozen EM normalization is right without being read (on 2026-12-29 the
judge called every such unit correct); an empty answer is wrong; answers of one item that are equal after that normalization share one
unit, whichever model, arm or draw gave them.

## Judging

Fresh Claude Opus 5.6 instances, one shard each, judging by reading. No shard names a model, arm, draw or score. AI judge; never reported
as a human review.

- **Part 1:** the guide, layout and three labels of `mimo-cot-judge-2026-12-29`, word for word. Units labelled there keep their label.
  240 of those units, drawn with seed 20261230, are read again. Shuffled into 20 shards.
- **Part 2:** the Reading-400 rubric of the agent arms (`all_res/diagnostic_agent_muse/judge/reading/instructions.txt`), word for word except
  file paths and answer counts: passage, question, gold and the item's distinct answers in a seeded order, labels 1/0. In 40 items, 4 per
  shard, the item's agent answers already judged by Opus 5.5 are read again. 10 shards.

## May old and new labels stand together?

Decided per part on the answers read again: strict agreement of at least 95%, and a share of correct answers that differs by at most 3
points. If a part fails, its old and new labels are not mixed: the older answers are read again with the new ones, or the two are shown
apart and the thesis says so.

## Analysis

Strict: only "correct" counts. "Partial counted as right" is reported beside for part 1. Intervals: 95% percentile bootstrap (2,000, seed 7)
over passages in part 1 and items in part 2. p: two-sided sign-flip (20,000, seed 7) over the same units; exact McNemar for fixed against
broken.

1. **4.1:** share right per model and set, one draw; descriptive.
2. **4.2:** Qwen, direct, draw 1, 967 items: share right by EM and by meaning, a full count in place of the sampled estimate; items whose
   result changes between draws 1 and 2.
3. **4.3:** S - B per set for Qwen, mean of draws 1-2, Holm over the three sets, and over the 967 items; items fixed and broken by S-r1
   and by B-r2 against B-r1. MiMo's draw 1 numbers of 2026-12-29 stay.
4. **4.5.2:** loop - direct in the six reading cells, with MC-105's own definition of before and after; Holm over the card's 12 cells, the
   six multiple-choice cells unchanged; always-S beside.
5. **5.5:** share right of C and O per model beside the agent arms; DSHF - C and O - DSHF per model, Holm over the three models.

A conclusion of the thesis changes when the by-meaning test differs from the token-based one in sign or in being below 0.05 after Holm;
every such case is listed in the results.
