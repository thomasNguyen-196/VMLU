## 1. Evidence (offline)

- [x] 1.1 Protocol, pool checks and batches in `code_benchmark/diagnostic_legal_oracle_full.py`: 134 items, 56 of MC-100, 78 new.
- [x] 1.2 Locate the provisions of the 78 new items with six agents; store every source page with its SHA-256.

  (2026-12-28: 101 provisions from 61 documents, 133 pages stored; `supports_gold` 69, `unclear` 7, `contradicts_gold` 1, `not_found` 1.)
- [x] 1.3 Freeze `oracle_evidence_v1.jsonl` for the new items.

  (SHA-256 `2325599f…`. One locator corrected by code: LG-0010 names a chapter of the document itself, which MC-100's reader would call an attachment.)

## 2. Manifest, runner and analysis (offline)

- [x] 2.1 Freeze `manifest_v1.json`. Verify that B prompts are the frozen ones and MC-100's O prompts are unchanged.
- [x] 2.2 `run_legal_oracle_full.py`, `analyze_legal_oracle_full.py` and the offline tests.
- [x] 2.3 Preflight with `endpoint_calls=0`: four gates pass, 528 attempts (B 268, O 260).

## 3. Registration and run (MC-120)

- [x] 3.1 Root block, detail card and `registration.json`; commit as `pre-register MC-120`.
- [ ] 3.2 Run with the VPN on; every attempt complete, one response model; append the run record.
- [ ] 3.3 Run the analysis once and record it here.
