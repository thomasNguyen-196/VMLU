## Context

See `proposal.md` for the motivation. Everything not named here is MC-100's (`openspec/changes/diagnostic-legal-oracle/design.md`).

## Goals / Non-Goals

**Goals:**
- Measure what the governing provision does to Legal MC accuracy on all 134 items.
- Put that next to MC-101's whole-set result for BM25.

**Non-Goals:**
- Re-running arm K. Its gain is read from MC-101 over MC-101's own B draws.
- Changing any registered artefact of MC-100 or MC-101.

## Decisions

### 1. Items and draws
- **Pool.** The 134 items of MC-101's frozen manifest, checked against its registration.
- **Fresh draws for both arms on every item**, the 56 of MC-100 included. The endpoint's B has moved between runs on these items (84.33 in MC-101, 86.57 in MC-111), so O and B are compared only within this run.

### 2. Evidence
- **The 56 items of MC-100** keep their frozen provisions and labels. Their O prompts are byte for byte MC-100's (tested).
- **The 78 new items.** Six Claude agents, 13 items each in item-id order. As in MC-100, an agent sees the exact prompt and the gold letter, returns locations on hethongphapluat.com only, and labels the provision against the gold; code extracts the text verbatim. The agents are not told how Qwen answered these items.
- **No owner review before the run.** In MC-100 the owner agreed with the agents on 14 of 14 labels. Here the labels do not enter the primary comparison, so the run does not wait for a review. The new labels are reported as the agents'.

### 3. Items without a provision
Some items will be `not_found`: MC-100 had 3 of 56. There is no law to hand over, so they run B only and take their B score in arm O. They stay in the denominator with a difference of 0. Dropping them would no longer measure the whole set.

### 4. Analysis (plan `diagnostic-legal-oracle-full-v1`)
- **Primary.** O against B over the 134 items, whatever the support label: mean per-item difference, percentile bootstrap (2,000 resamples, seed 7), two-sided sign-flip p-value (20,000 resamples, seed 7).
- **Why every label counts.** MC-101's whole-set number for K includes the items whose gold the law contradicts. The two numbers are comparable only if O includes them too.
- **Reading rule.** The provision raises Legal MC accuracy as a whole when O's mean exceeds B's and p < 0.05. Otherwise no whole-set gain is claimed.
- **Descriptive:**
  - the same comparison in MC-100's strata, on the 78 new items, and per support label;
  - O's gain here against K's gain in MC-101, item by item, each over the B of its own run;
  - clear rescues and regressions, the share answering A, tokens, evidence length.

### 5. Registration (MC-120)
The root block, the detail card and `registration.json` with the SHA-256 of the protocols, templates, both evidence files, the manifest and MC-101's scores, and the report's top-level keys. All are committed as `pre-register MC-120` before the first request.

## Risks / Trade-offs

- **Tailored oracle.** As in MC-100, O is an upper bound on what retrieval could give, not a method.
- **Known earlier outcomes.** The outcomes of MC-100 and MC-101 on these items are known. No prompt, setting or item is chosen from them; the 78 new items are simply the rest of the pool.
- **Little room on the new items.** They were right on both earlier draws. A small whole-set gain is expected mostly from MC-100's `wrong` stratum; the new information is whether O loses points on the rest.
- **Agent-located evidence without review.** A weak provision lowers O on that item, so the error is on the cautious side for a ceiling claim.
- **Cross-run comparison with K** is descriptive: the runs are two months apart on the same endpoint and model id.

## Migration Plan

New files only.
