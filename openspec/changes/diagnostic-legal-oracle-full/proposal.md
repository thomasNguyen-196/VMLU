## Why

MC-100 handed Qwen3.5-9B the provision that governs a Legal MC question (arm O) on 56 of the 134 items: all 28 it had missed, and 28 of the 106 it had not. MC-101 put two BM25 units before all 134 questions (arm K) and moved the whole set by +0.4 points (p = 1.0). The thesis therefore has a whole-set number for BM25 and none for the governing provision, so it cannot say how much of the whole-set headroom BM25 leaves.

On 2026-12-28 the project owner asked why O was not measured on the whole set, and asked for the measurement.

The 78 items without O were right on both earlier B draws, so few points can be gained there. What the 78 can show is whether handing over the law breaks answers that were right, which decides whether O's gain on the missed items survives on the whole set. K's did not: it gained 4.5 correct answers on 23 missed items and lost 4 elsewhere.

## What Changes

- **Items.** The 134 items of MC-101's frozen manifest.
- **Evidence.** MC-100's frozen records for its 56 items, unchanged. For the 78 others, provisions located as MC-100 located its own.
- **Arms.** B and O, two fresh draws each, on MC-100's prompts, engine, route and limits.
- **Analysis.** Fixed before data, run once: O against B over the 134 items.
- **Card.** MC-120, registered before the first request.

## Capabilities

### New Capabilities
- `diagnostic-legal-oracle-full`: the evidence of the 78 new items, the 134-item manifest, the runner gates and the registered whole-set analysis.

### Modified Capabilities
- None. MC-100's and MC-101's files are read, checked against their registrations and not changed.

## Impact

- New code: `code_benchmark/{diagnostic_legal_oracle_full,run_legal_oracle_full,analyze_legal_oracle_full,test_diagnostic_legal_oracle_full}.py`.
- New data in `data/diagnostic_legal_oracle_full/`; outputs in `all_res/diagnostic_legal_oracle_full/` (gitignored).
- About 530 requests to Qwen3.5-9B over the VPN.
- O stays a ceiling: the provision is located with the gold known. VLSP 2025 LegalSLM forbids external access at inference, so O is a diagnostic condition outside the benchmark's rules.
