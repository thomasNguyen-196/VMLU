# ViBidLQA by meaning: CoT against a plain re-ask (results)

Plan: `plan.md` (SHA-256 `23bcccef…`, unchanged since before the first label). Numbers: `results.json`. Labels and packets:
`all_res/semantic_review_20261228/` (not tracked). AI-assisted review, not a human one.

**Main result: no evidence that CoT breaks more ViBidLQA answers than asking directly again.** CoT breaks 53 of 591 items, the re-ask 44. The
difference is 9 items, 95% interval −18 to 37. The interval is wide, so this does not show that they are equal.

| Strict reading, items of 591 | CoT | Direct, asked again | Difference (95% interval) |
|---|---|---|---|
| Broken (draw-1 direct answer right) | 53 | 44 | 9 (−18 to 37) |
| Fixed (draw-1 direct answer wrong) | 68 | 53 | 14 (−11 to 39) |
| Right overall | 70.3% | 69.4% | |

Draw-1 direct asking is right on 67.8%. The estimates rest on 27 (CoT) and 19 (re-ask) broken items actually read.

Descriptive, no test:

- **Partial counted as right.** Broken 40 against 18, difference 22 (−0.3 to 45); fixed 47 against 26, difference 20 (3 to 38). Here CoT changes more
  answers in both directions and the two cancel out: 82.8% right against 83.1% for the re-ask.
- **Questions that ask for an article or clause number** (57 reviewed). Broken 13 against 4, difference 9 (−0.3 to 17). On all other
  questions 40.5 against 40.1. The whole excess of CoT sits in this group, where CoT gives the content of the article or a wrong number.
  The pattern was found on these same answers, so it stays a hypothesis.
- **Kinds of error.** The re-ask also drops parts of the answer and gets details wrong, so those two kinds are not particular to CoT.
- **Labels.** The reviewers agree on 383 of 399 answers (96.0%, kappa 0.92). This pass and the first review agree on 299 of 303 shared answers
  under the strict reading. With the first review's labels for draw 1 the comparison is 57 against 44, difference 13 (−16 to 41).
- **Thesis.** On 28/12 the owner asked for the thesis to use this pass: Hình 4.3 and the table of section 4.3 show 53 broken and 68 fixed (57 and
  65 in the first review). Bảng A.5 and the totals over 967 items still come from the first review.
