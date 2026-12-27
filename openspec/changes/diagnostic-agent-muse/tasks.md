Model and endpoint for every request task below: `muse-spark-1.3-contributor` through OpenCode Go (`https://opencode.ai/zen/go/v1`, chat completions), `reasoning_effort: "xhigh"`, temperature 1.0, cap 16,000. Agent arms go through dsh 0.2.2-rc.1 or omp 18.0.0 and MC-112's loopback proxy, then the MC-119 effort relay. Direct arms use the direct request of design §2. No VPN.

## 0. Owner decisions

- [x] 0.1 The owner asks for Muse Spark again, without the step-by-step prompt and with effort at its maximum, on the runs Qwen and MiMo had in the past two weeks.

  (2026-11-29: "thử test thêm model muse spark xem ta có bị chặn bởi các ToS không … không đề cập đến prompt 'miêu tả từng bước' … set effort của nó lên max". Scope chosen: "Luật + đọc hiểu". Refusal rule chosen: "Dừng, chờ bạn quyết".)
- [x] 0.2 The owner approves this design (route on chat completions, cap 16,000, smoke probes, analysis).

  (2026-11-29: "duyệt".)

## 1. Build (offline)

- [x] 1.1 `dsh_profile_muse_v1.yml` and `omp_config_muse_v1.json`: MC-116's files with only the model id and display name replaced. Selftest capture against a scripted server: neither harness sends an effort field, the proxy adds `reasoning_effort: "xhigh"` and temperature 1.0, cap 16,000, omp's body keys, and both first system messages. Store dsh's Muse system prompt as `dsh_system_prompt_muse.txt`.

  (2026-11-29: profile ac8176aa…, config 7f1eb6ef…; self-test 10/10 PASS: neither harness sends an effort field, every forwarded body carries `reasoning_effort: "xhigh"`, temperature 1.0 and cap 16,000. dsh's prompt is MiMo's with the model id replaced, 453 chars, d59d77bb…; pins OMPF 682df126… (8,655 chars) and OMPS 0cd5737f… (1,130 chars), kernel-blind, the same in both parts.)
- [x] 1.2 `diagnostic_agent_muse.py`: protocol loader, harness overlays (dsh, omp, OMPS), legal and reading manifests checked against MC-116, MC-117 and MC-118, with tests.

  (2026-11-29: legal 646 items / 5,168 attempts (B 492, C 800, DSHF/OMPF/OMPS 1,292 each), MC-116's and MC-117's rebuilt manifests equal their frozen files; reading = MC-118's 4,000 rows unchanged.)
- [x] 1.3 `run_agent_muse.py`: Muse route, `EffortRelay`, refusal guard and pause file, per-item lock, provider errors, direct request, gates, condition, self-test and smoke test (with `smoke_probes_v1.json`), with tests on a mocked transport, including a scripted refusal mid-attempt.

  (2026-11-29: built as a loopback relay instead of a proxy subclass (design §2). 26 tests; the self-test's scripted refusal on request 2 of a DSHF attempt gives `refused`, the pause file, and an OMPF attempt that ends locally (`halted_paused`) with no upstream request.)
- [x] 1.4 `analyze_agent_muse.py`: the registered analysis (design §7), with tests on synthetic cells and a dry run on MiMo's MC-116 to MC-118 data relabelled, only to exercise the code.

  (2026-11-29: 4 tests. MiMo relabelled reproduces MC-116 M1 +5.69 and S1 +7.36, MC-118 R +(−0.47) and F1 +5.07; the gap against Qwen gives +14.63 (Part M) and −2.89 (reading), as registered; the gap against MiMo is 0.)
- [x] 1.5 Checks: the new tests, `test_suite`, `test_parsing`, the MC-116 to MC-118 tests, ruff and bandit on the new files, the self-test and the offline preflight (`endpoint_calls=0`).

  (2026-11-29: 30 new tests OK; test_suite 287 OK; test_parsing OK; MC-116/117/118 tests 51 OK; ruff and bandit clean; preflight of both parts endpoint_calls=0, waiting on card, budget, smoke, response-model pin and frozen manifests.)

## 2. Smoke test (OpenCode Go; ask the owner first)

- [x] 2.1 Run `--smoke --execute`: 34 attempts, one at a time, no benchmark item (design §6). Record the report and its SHA-256.

  (2026-11-29, owner's go "okay": 34 of 34 complete, no refusal, no pause; 112 relay requests, all 200, all with xhigh added, none with a harness effort field; the three Penal Code probes answered from the statute in both harnesses; report `595f757f…`.)
- [x] 2.2 From the report: response-model pin, system-prompt pins (DSHF, OMPF, OMPS for both parts), cap check, budget guards. A refusal stops here for the owner.

  (2026-11-29: response model `muse-spark-1.3-contributor`; every system message matched the self-test pins; largest completion 4,492 of 16,000, so the cap stays; budgets 700,000,000 (legal) and 590,000,000 (reading) from MiMo's real tokens × the smoke ratios × 1.5; projected cost about USD 19 + 16.)

## 3. Registration

- [x] 3.1 Freeze both manifests; write `registration.json`, the detail card and the root block MC-119; full preflight passes every gate for both parts.

  (2026-11-30: legal `6549936c…`, reading `7b6e35c9…`; protocol `8323fdae…`; legal preflight 10/10 gates PASS; reading 9/10, `part_order` waits for the legal run, by design.)
- [x] 3.2 Commit `pre-register MC-119` with the owner's go, before the first benchmark-item request.

  (2026-11-30: f80c4c9, owner "chạy đi".)

## 4. Run (ask the owner before each launch)

- [x] 4.1 Legal part as a `systemd-run --user` unit; `--resume` after technical stops; a refusal pauses for the owner.
- [x] 4.2 Reading part, after the legal part is final.

  (2026-11-30 00:25: amendment A1 (owner: 'nếu ổn thì bắt đầu chạy luôn'): the reading part starts while legal launch 1 runs; both at once.)

  (2026-11-30 01:12: first refusal, Vi-DROP 1467 O-r1 (direct, own passage); both parts paused. Amendment A2 (owner): hold out only O of 1467; tool_choice 'none' 400s in omp compaction kept as is and recorded.)

  (2026-11-30 08:59: second refusal, Vi-DROP 7624 O-r2 (direct, own passage); both paused. Amendment A3 (owner): no further O attempt; the completed O attempts stay descriptive.)
- [x] 4.3 Run record (launches, pauses, amendments, tokens, cost) appended to the detail card.

## 5. Analysis and write-up

- [x] 5.1 Run `analyze_agent_muse` once per part; record each report's SHA-256 in the card.

  (2026-11-30: legal `93302d20…`, reading `ec945009…`. Within Muse, only S1 (OMPF − DSHF, −1.93) and the three agent-versus-baseline tests on Part S and reading are detected. Run record appended to the detail card: both parts complete, 2 refusals (both direct O), amendments A1–A3, the tool_choice and max_output_tokens route errors, USD 11.5.)
- [x] 5.2 Thesis Chapter 5 and Notion, with the owner's go.

  (2026-11-30, owner "yes": Chapter 5 Markdown gains §5.9 MC-119 with Bảng 5.7 (discussion becomes §5.10), Chapter 7 one paragraph, Bảng 5.1 one row; backups in `kltn_draft/luu_tru/`. The Open Prism (LaTeX) copy is not yet updated. Notion core page §23 MC-119 (appendix now §24) and the plan page's 06/12 row. Strict letter-only recount committed fb3dc63.)
