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
- [x] 3.2 Run with the VPN on; every attempt complete, one response model; append the run record.

  (2026-12-28 22:30 +07, one launch: 528/528 complete, finish reason `stop` throughout, the registered model id in every row, none unparsed, 314,594 tokens. VPN closed after the run.)
- [x] 3.3 Run the analysis once and record it here.

  (2026-12-28, report SHA-256 `2070b1fd…`. O against fresh B, percent correct over two draws:
  - **All 134 items (primary): B 85.07, O 92.91, +7.84 points** (95% bootstrap +2.61 to +13.06; sign-flip p = 0.0056); 114.0 to 124.5 correct answers; 22 items better, 6 worse; 7 clear rescues, 2 clear regressions. **Reading rule met:** the provision raises Legal MC accuracy as a whole.
  - `wrong` (28): 44.64 to 73.21, +28.57 (p = 0.018). `right` (28): 94.64 to 94.64. `new` (78): 96.15 to 99.36, +3.21 (p = 0.125), no item worse.

  Descriptive:
  - On the 117 `supports_gold` items: 84.62 to 95.73. On the 13 items whose gold the law contradicts or does not decide: 11.5 to 9.0 correct answers.
  - MC-100's primary groups again: 23 `wrong` items 36.96 to 82.61 (MC-100: 37.0 to 82.6); 25 `right` items 96.0 to 96.0.
  - Next to MC-101: the gain of BM25 on the same items was +0.37 points; O's gain is 7.46 points larger (+2.24 to +13.06; p = 0.0095). BM25 kept 5% of the whole-set gain.
  - Mean tokens per attempt: B 235, O 968.)
