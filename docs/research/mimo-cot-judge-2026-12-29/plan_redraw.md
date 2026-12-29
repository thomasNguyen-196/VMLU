# Addendum: Qwen's second direct draw on ViBidLQA by the same judge (plan)

Written and hashed on 2026-12-29, after the join of `plan.md` and before any label of this addendum. Exploratory, offline.

## Why

The anchors failed the rule of `plan.md`, so Qwen's by-meaning numbers move to this judge's labels (the owner chose this on
2026-12-29). Thesis Bảng 4.1 compares CoT with a plain re-ask on ViBidLQA and needs the second direct draw (B2, MC-91), whose
118 answers that differ from draw 1 have labels from the review of 2026-12-28 only.

## Answers and judging

- The 118 units of the 2026-12-28 key given by B2 alone. A B2 answer equal to B1 or S1 takes the label that text already has.
- 62 repeats: ViBidLQA units of Qwen's draw 1 already labelled in this pass, drawn with seed 20261229, so that the file is
  not made of one kind of answer and the judge's repeatability is measured.
- The 180 units are renumbered, shuffled with the same seed and read by one fresh Claude Opus 5.6 instance with the same guide,
  layout and instructions.

## Rules, fixed now

- The repeats agree under the strict reading on at least 95%: the 118 labels are used beside the draw-1 labels. Below that, all
  399 units of the 2026-12-28 key are read again by one instance and only that reading is used.
- The repeats never replace a first label.
- The analysis is that of `semantic-redraw-vibidlqa-2026-12-28/plan.md`, unchanged: the same 305 items, weights, passage-clustered
  intervals and reading of the interval of "broken by CoT minus broken by the re-ask".
