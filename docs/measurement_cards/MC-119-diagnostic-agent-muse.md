# MC-119 — Muse Spark 1.3 Contributor (OpenCode Go, reasoning effort xhigh) in dsh 0.2.2-rc.1 and omp 18.0.0: the legal agent design (DSHF, OMPF, OMPS, B, C on MC-115's 646 items) and the reading agent design (DSHF, OMPF, OMPS, C, O on Reading-400), two draws, no step-by-step prompt, paused at the first content-policy refusal

**Status.** Pre-registered 2026-11-30 (+07), before the first benchmark-item request of this card. The openspec change is `diagnostic-agent-muse`; the owner approved its design ("duyệt", 2026-11-29). A smoke test of 34 attempts, with no benchmark item, ran once before registration (2026-11-29) with the owner's go ("okay"). All 34 completed, with no refusal.

## Why

The legal harness gap depends on the model:
- Qwen3.5-9B scored lower in omp than in dsh (MC-115).
- MiMo-V2.6-Flash scored higher in omp than in dsh (MC-116).

MC-117 traced most of that interaction to omp's default system prompt. On general reading (MC-118) it did not recur. Muse Spark 1.3 is a third model that tests whether the legal reversal is a pattern or a quirk of one pair.

On 2026-11-29 the owner asked to try Muse again, after declining it on 2026-11-25 for fear of the account block of MC-108. The owner asked for three things:
- no step-by-step prompt;
- reasoning effort at its maximum;
- the runs Qwen and MiMo had over the past two weeks.

The owner also chose to pause at the first refusal and decide before going on.

The record behind the request: every Muse refusal in MC-108 was an S prompt ("Hãy phân rã … thành các bước nhỏ, kiểm tra từng bước …"). Its ledgers hold 0 refusals in 2,209 completed B prompts. No other Muse output folder (MC-76 to MC-87, the matched router run) holds a `content_policy_violation`.

## Design

| Part | Items | Arms, draws 1 and 2 | Attempts |
|---|---|---|---|
| Legal, Part M | MC-115's 246 (134 Legal MC on corpus_v1, 112 VMLU law on corpus_v2) | DSHF, OMPF, OMPS, B | 1,968 |
| Legal, Part S | MC-115's 400 ViBidLQA, closed-book, corpus_v2 | DSHF, OMPF, OMPS, C | 3,200 |
| Reading | MC-118's 400 Reading-400 items, long-file corpus | DSHF, OMPF, OMPS, C, O | 4,000 |

**Manifests.**
- Legal: `6549936c…` (file `6ef48015…`). It holds MC-116's and MC-117's attempts. Both were rebuilt by their own builders and are equal to their frozen files. They are merged item-major: per item, draw 1 then draw 2, in the order DSHF, OMPF, OMPS, then the baseline.
- Reading: `7b6e35c9…` (file `2aa2fe80…`). It holds MC-118's 4,000 rows in MC-118's order.

Every task, instruction, system prompt and scorer is the frozen one of MC-115, MC-117 or MC-118. No step-by-step prompt is sent.

**Model and route.** `muse-spark-1.3-contributor` goes through OpenCode Go (`https://opencode.ai/zen/go/v1`), using chat completions, MiMo's route:
- the agents stream, and the direct arms do not;
- the system prompt is `Answer the user's question.`;
- each try of an agent attempt has one `x-opencode-session`, and each direct attempt has one;
- no VPN.

On 2026-11-29, harmless probes showed:
- **Route.** Chat completions serve Muse with tools, tool results, temperature 1.0 and `reasoning_effort`, although the model list names only Responses.
- **Effort.** It lengthens reasoning on both APIs. Mean reasoning tokens on chat were 547 at low, 610 at high and 711 at xhigh; on Responses they were 443, 583 and 828.
- **Default.** The provider's default effort is `high`.

The response model id is pinned from the smoke test: `muse-spark-1.3-contributor`.

**Effort xhigh on every request.** One loopback effort relay sits between MC-112's proxy (or the direct client) and OpenCode Go. It:
- adds `reasoning_effort: "xhigh"`;
- refuses any request that already carries `reasoning_effort`, `reasoning` or `thinking` (a fatal halt).

Neither harness sends an effort field of its own: dsh's profile has `reasoningEfforts: false`, and omp runs with `reasoning: false` and `--thinking off`. The self-test and the smoke test checked this.

**Harnesses.** MC-116's specifications, with only the model route replaced:
- **dsh:** MC-112's install, sandbox and proxy, with profile `ac8176aa…`, which is MC-116's with the model id replaced.
- **omp:** MC-113's binary and proxy checks, with configuration `7f1eb6ef…` (also MC-116's with the model id replaced) and `--model zengo/muse-spark-1.3-contributor`.
- **OMPS:** OMPF plus `--system-prompt` set to dsh's prompt for Muse. That prompt is `d59d77bb…`, 453 characters: MiMo's text with the model id replaced.
- **Pinned first system messages:** dsh `d59d77bb…`, OMPF `682df126…` (8,655 characters) and OMPS `0cd5737f…` (1,130 characters). omp's two are hashed kernel-blind, as in MC-118 amendment 4. Both parts give the same three messages.
- **Tools:** glob, grep and read. The folder is mounted read-only, at `/work/van-ban-phap-luat` for the legal part and `/work/bai-viet` for the reading part.

**Sampling and limits.**
- **Effort and temperature.** Reasoning effort is xhigh. Temperature 1.0 is sent on every request, by the proxy for the agents. No seed is sent.
- **Token limits.** Each response may use 16,000 completion tokens, thinking included. The smoke test's largest completion was 4,492. The context declared to both harnesses is 65,024.
- **Time and request limits.** 600 s per request. 30 requests and 3 hours per agent attempt. No retries.
- **Halting errors.** An HTTP 429, 401, 402, 403 or 404 halts the launch without scoring.
- **Technical errors.** A 400 that names no content policy is technical. More than 20 attempts with one halt the run.
- **Stalls and halted rows.** A stalled stream is technical, and a halted row keeps its identity (MC-117).
- **Budget guards.** 700,000,000 reported tokens for the legal part and 590,000,000 for the reading part. They can only be amended upward.

**Refusal guard (owner, 2026-11-29: "Dừng, chờ bạn quyết").** A non-200 reply is a refusal when its body names a content policy. A 403 that names `user_blocked` is treated the same way. On a refusal:
- **The attempt.** It is recorded as `refused`. This status is terminal: the attempt is never re-sent, not even to read the error.
- **The pause.** The relay writes `all_res/diagnostic_agent_muse/PAUSED.json` and answers every later request with 503 `refused_paused`, without forwarding it. The engine schedules nothing new. In-flight attempts end as halted (technical).
- **Launches.** No launch, resume or smoke test starts while the pause file exists.
- **Resolution.** Only a registered amendment resolves a pause. The amendment decides whether to continue, whether to hold the item out of every arm, how refused and held-out items enter the analysis, and any stop rule. `--clear-pause` then moves the file aside.

**Workers and scheduler.**
- Each part runs as its own `systemd-run --user` unit, the legal part first, then the reading part, never both at once.
- The engine has 12 lanes (4 shards × 3 lanes).
- At most 4 attempts are in flight, and at most one per item.
- A breaker trips after 4 consecutive technical failures.

## Analysis (fixed before data; run once per part after the part is final)

`analyze_agent_muse`, plan `diagnostic-agent-muse`.
- **Item score:** the mean over Muse's draws 1–2.
- **Tests:** Holm over three in each family.

| Family | Metric | Margin | Tests |
|---|---|---|---|
| legal_M (246) | correctness (frozen MC scorer) | 2.24 points | M1 OMPF − DSHF; M2 DSHF − B; M3 OMPS − OMPF |
| legal_S (400) | vi-reading-v3 token-F1 | none | S1 OMPF − DSHF; S2 DSHF − C; S3 OMPS − OMPF |
| reading_R (400) | gold-token recall R (MC-118's registered metric) | none | R1 OMPF − DSHF; R2 DSHF − C; R3 OMPS − OMPF |
| reading_F1 (400) | vi-reading-v3 token-F1 | none | F1 OMPF − DSHF; F2 DSHF − C; F3 OMPS − OMPF |

**Statistics.** As MC-112 to MC-118:
- the mean per-item difference;
- a 95% percentile bootstrap over items (2,000 resamples, seed 7);
- a two-sided paired sign-flip p-value (20,000 resamples, seed 7).

**Reading rule.** The left arm is better or worse when it leads or trails by more than the margin with a Holm-adjusted p below 0.05. Otherwise there is no clear difference.

**Refused or held-out items.** The owner's amendment decides how they enter the analysis before it runs.

**Beside, not tested.** Every comparison file is read by its registered SHA-256:
- Qwen's and MiMo's same comparisons on the same items, draws 1–2. The files are Qwen's legal files through MC-116's protocol, MiMo's MC-116 file, both models' MC-117 OMPS files and both models' MC-118 files.
- Per item, Muse's (OMPF − DSHF) and (OMPS − OMPF) minus each other model's, with bootstrap CIs.
- The three models' arm means.
- Muse's outcomes, requests, tool calls, tokens (reasoning included), cap hits, refusals and the effort sent.

After the registered analysis, and exploratory only, comes MC-117's strict "only the letter" recount on Part M.

A dry run checked only the code. It relabelled MiMo's registered score files as Muse's and reproduced MC-116's M1 (+5.69) and S1 (+7.36), MC-118's R (−0.47) and F1 (+5.07), and the registered gaps against Qwen (+14.63 on Part M, −2.89 on reading).

## Scope and caveats

- **Outside the thesis scope.** Muse Spark is a closed model, outside the ≤8B open-weight scope. This is a diagnostic condition with external tools, outside VLSP 2025's rules, as MC-112 to MC-118 were.
- **Contamination.** On the Contributor tier, OpenCode Go's model list says `training: true` and `zdr: false`: the provider trains on inputs and outputs. The benchmark items and statute text therefore reach Meta's training data. Gold is never sent.
- **Terms.** OpenCode's terms (restriction 7) bar using Output to develop competing models. Muse's outputs from this card are used for evaluation only, and they must not train any model.
- **Three changes from MiMo, not one.** The model, the effort setting and the provider's default thinking all differ. Within MC-119 these cancel, because every comparison is inside Muse. The comparisons across models stay descriptive.

## Files

- **Protocol and route:**
  - `data/diagnostic_agent_muse/protocol.json` (`8323fdae…`);
  - `data/diagnostic_agent_muse/dsh_profile_muse_v1.yml`;
  - `data/diagnostic_agent_muse/omp_config_muse_v1.json`;
  - `data/diagnostic_agent_muse/dsh_system_prompt_muse.txt`.
- **Smoke probes:** `data/diagnostic_agent_muse/smoke_probes_v1.json`.
- **Manifests:**
  - `data/diagnostic_agent_muse/manifest_legal_v1.json`;
  - `data/diagnostic_agent_muse/manifest_reading_v1.json`.
- **Registration:** `data/diagnostic_agent_muse/registration.json`.
- **Smoke report:** `all_res/diagnostic_agent_muse/smoke/20261129T165040Z/smoke_report.json` (`595f757f…`).
- **Code:**
  - `code_benchmark/diagnostic_agent_muse.py`;
  - `code_benchmark/run_agent_muse.py`;
  - `code_benchmark/analyze_agent_muse.py`;
  - tests `test_agent_muse.py` (26) and `test_analyze_agent_muse.py` (4).
- **Outputs:** `all_res/diagnostic_agent_muse/run/{muse-spark-1-3-legal-agent,muse-spark-1-3-reading-agent}/`. Nothing is uploaded.

## Run record (appended 2026-11-30 after both parts completed; the registered text above is unchanged)

**Launches (+07).** Each launch was a `systemd-run --user` unit.

| Part | Launch | Start | Why | End |
|---|---|---|---|---|
| Legal | 1 | 2026-11-30 00:11 | owner "chạy đi" | paused 01:12 (first refusal) |
| Reading | 1 | 00:24 | amendment A1 | paused 01:12 |
| Both | resume 1 | 08:16 | after amendment A2 | paused 08:59 (second refusal) |
| Both | resume 2 | 09:38 | after amendment A3 | reading incomplete 13:54 (one upstream 5xx); legal incomplete 14:59 (six technical 400s) |
| Reading | resume 3 | 13:54 | re-run of the 5xx | **complete** |
| Legal | resume 3 | 15:00 | re-run of the six 400s | **complete** |

Before each resume, one harmless ping ("Thủ đô của Việt Nam là gì?") answered HTTP 200, so the account was not blocked.

**Amendments.** All are in `registration.json`, each committed before the launch it governs.
- **A1 (819e310, 00:25).** The owner said "nếu ổn thì bắt đầu chạy luôn": the reading part ran alongside the legal part. That gave up the registered order "legal first, never both at once". A refusal in either part still paused both, through the shared `PAUSED.json`.
- **A2 (7902f2b).** First refusal, at 01:12:41: the direct O attempt `vi-drop-200:1467:O-r1`. It carried the frozen reading prompt with its own passage, a military radiation-decontamination text that MC-108 also had refused under S. OpenCode Go's error code was `upstream_error` and its message named a content policy.
  - The owner said "Chỉ bỏ nhánh O của 1467": O-r1 and O-r2 of 1467 were held out (new rule `hold_out_attempts` in the runner and the analysis). The item stays in every registered test.
  - The same item's OMPF-r1, which read the passage through tools, had completed.
- **A3 (34fdf92).** Second refusal, at 08:59:35: the direct O attempt `vi-drop-200:7624:O-r2`, its own passage about the Ki-61 fighter aircraft.
  - The owner said "Bỏ nhánh O phần còn lại": 532 O run keys were held out, namely every O attempt not yet complete plus the refused one.
  - The 266 completed O attempts remain as a descriptive, partial O arm. O is in no registered test.

**Refusals.** Two in total, both on the direct O arm, out of 269 O attempts sent.
- No agent attempt, C attempt or legal attempt was refused: 0 refusals in 8,368 attempts (legal 5,168; reading DSHF, OMPF, OMPS and C 3,200), the Penal Code items included.
- Both pauses worked as registered. Neither refused prompt was re-sent. After a pause, the relays answered 8 requests locally (`refused_paused`) and forwarded nothing. In-flight attempts ended `halted_paused` and were re-run on resume.
- Finding: on this route a refusal arrives with error code `upstream_error`, not `content_policy_violation`. The guard matched it on the message.

**Effort.** Both relays together forwarded 30,562 requests (legal 18,760, reading 11,802). Every one carried `reasoning_effort: "xhigh"`, added by the relay, and none carried an effort field from a harness.

**Route incompatibilities.** Both are technical, not refusals.
1. **omp's compaction and `tool_choice`.** omp's compaction requests carry `tool_choice: "none"`. OpenCode Go rejects that for Muse with HTTP 400 ("only `auto` is supported for `tool_choice`"). This hit 168 omp attempts. The owner kept the condition unchanged ("Giữ nguyên, ghi biên bản").
   - **Legal:** 104 attempts (OMPF 51, OMPS 53). 100 completed and 4 ended at the 30-request cap.
   - **Reading:** 64 attempts (OMPF 32, OMPS 32). 43 completed and 21 ended at the request cap. Those 21 are every request-cap outcome of the reading part (OMPF 12, OMPS 9). They are terminal and scored 0, and they bear on R1 and R3; see the exploratory check after the analysis.
2. **dsh near a full context.** Six DSHF attempts were answered HTTP 400 ("`max_output_tokens` must be ≥ 16"): dsh had asked for a cap below 16 near a full context. The attempts were technical, and each completed on re-run in legal resume 3.

**Final outcomes**, last row per attempt.

| Part, arm | Attempts | complete | answer_cap | request_cap | refused | technical |
|---|---|---|---|---|---|---|
| Legal DSHF | 1,292 | 1,290 | 2 | 0 | 0 | 0 |
| Legal OMPF | 1,292 | 1,291 | 0 | 1 | 0 | 0 |
| Legal OMPS | 1,292 | 1,289 | 0 | 3 | 0 | 0 |
| Legal B | 492 | 492 | 0 | 0 | 0 | 0 |
| Legal C | 800 | 791 | 9 | 0 | 0 | 0 |
| Reading DSHF | 800 | 800 | 0 | 0 | 0 | 0 |
| Reading OMPF | 800 | 788 | 0 | 12 | 0 | 0 |
| Reading OMPS | 800 | 791 | 0 | 9 | 0 | 0 |
| Reading C | 800 | 788 | 12 | 0 | 0 | 0 |
| Reading O, sent | 269 | 266 | 0 | 0 | 2 | 1 (halted, then held out by A3) |

`answer_cap`, `request_cap` and `refused` are terminal and score 0, as in MC-112 to MC-118.

**Tokens and cost.**
- **Legal:** 198.2M reported tokens in the final attempts (200.5M with every try), 7.76M of them reasoning and 134.0M cached prompt tokens.
- **Reading:** 99.7M (100.4M with every try), 6.44M reasoning and 71.0M cached.
- **Cost estimate** at the listed Muse prices: USD 7.71 (legal) plus USD 3.79 (reading), about USD 11.5 including the USD 0.03 smoke. Both parts stayed well under their guards (700M and 590M).

**Registered analysis, run once per part on 2026-11-30.**
- **Reports:** legal `agent_muse_legal_report.json`, sha256 `93302d20…`; reading `agent_muse_reading_report.json`, sha256 `ec945009…`. Both are in each part's `analysis/` directory.
- **Held out:** in the reading part, the 534 O run keys of A2 and A3 leave the O arm only. Every registered test keeps all its items: 246, 400 and 400.

| Family | OMPF − DSHF | DSHF − baseline | OMPS − OMPF |
|---|---|---|---|
| legal_M (246, correctness, margin 2.24) | M1 −1.02, Holm p .57: no clear difference | M2 +3.25 vs B, p .14: no clear difference | M3 +0.81, p .57: no clear difference |
| legal_S (400, token-F1) | S1 −1.93, p .0014: **OMPF worse than DSHF** | S2 +33.66 vs C, p .0001: DSHF better | S3 +0.76, p .10: no clear difference |
| reading_R (400, recall R) | R1 +0.40, p 1.0: no clear difference | R2 +39.55 vs C, p .0001: DSHF better | R3 +0.24, p 1.0: no clear difference |
| reading_F1 (400, token-F1) | F1 −0.56, p .50: no clear difference | F2 +37.84 vs C, p .0001: DSHF better | F3 +0.80, p .33: no clear difference |

**Beside, not tested.** Draws 1–2. Each cell is Muse / Qwen / MiMo.

| | OMPF − DSHF | OMPS − OMPF |
|---|---|---|
| legal_M | −1.02 / −8.94 / +5.69 | +0.81 / +4.27 / −2.85 |
| legal_S | −1.93 / −4.28 / +7.36 | +0.76 / +5.74 / −9.00 |
| reading_R | +0.40 / +2.43 / −0.47 | +0.24 / +2.78 / +1.51 |

- **Muse against Qwen,** per item, legal_M OMPF − DSHF: +7.93, CI [2.85, 13.41].
- **Muse against MiMo,** on the same test: −6.71, CI [−10.37, −3.25].
- **legal_S:** +2.35 against Qwen, CI [−0.89, 5.63]; −9.29 against MiMo, CI [−11.83, −6.63].
- **Arm means.**
  - legal_M: DSHF 93.3, OMPF 92.3, OMPS 93.1, B 90.0. Qwen's are 77.4, 68.5, 72.8 and 72.4; MiMo's are 85.6, 91.3, 88.4 and 81.5.
  - legal_S: DSHF 75.3, OMPF 73.3, C 41.6.
  - Reading R: DSHF 72.7, OMPF 73.1, OMPS 73.3, C 33.1.
- **Reading.** Muse's harness gap is near zero on every family. On the legal items it lies between Qwen's (omp clearly worse) and MiMo's (omp clearly better). Swapping in dsh's prompt (OMPS) changes nothing for Muse. Muse scores higher than both small models in every arm.

**Exploratory, after the registered analysis.** This drops the 10 reading items whose OMPF or OMPS attempts ended at the request cap after omp's failed compaction.

| Test | All 400 items | 390 items left |
|---|---|---|
| R1 | +0.40 | +0.69 [−0.95, 2.33] |
| R3 | +0.24 | +0.10 [−0.98, 1.18] |
| F1 | −0.56 | −0.33 |
| F3 | +0.80 | +0.70 |

The route incompatibility does not drive the reading results. MC-117's strict "only the letter" recount on Part M has not been run yet.

**Exploratory, 2026-11-30: strict "only the letter" recount on Part M** (`explore_agent_muse_strict`, report `strict_letter_part_m.json` sha256 `b3fce576…`). This was not registered and was run after the registered report was read.
- **The rule.** It is MC-117's follow-up rule unchanged: an answer is right only when it is one letter A–E (markdown, brackets and a full stop allowed) equal to gold. The MC prompt asks for exactly this ("Chỉ đưa ra chữ cái…"). The comparison covers the same 246 items, draws 1–2, for all three models.
- **Format compliance.** Share of answers that are a lone letter: DSHF / OMPF / OMPS / B.
  - Muse: 100 / 99.4 / 99.8 / 100.
  - Qwen: 42.1 / 65.7 / 42.3 / 100.
  - MiMo: 75.0 / 88.8 / 78.1 / 95.9.
- **Muse is unchanged.** Strict accuracy, with the registered value after the slash:

  | Arm | Strict / registered |
  |---|---|
  | DSHF | 93.3 / 93.3 |
  | OMPF | 91.9 / 92.3 |
  | OMPS | 92.9 / 93.1 |
  | B | 90.0 / 90.0 |

  The gaps barely move:

  | Gap | Strict | Registered |
  |---|---|---|
  | OMPF − DSHF | −1.42 [−3.46, 0.20] | −1.02 |
  | OMPS − OMPF | +1.02 | +0.81 |
  | DSHF − B | +3.25 | +3.25 |

- **The small models change sign.** Under the strict reading their OMPF − DSHF turns into large omp gains, as MC-117's follow-up found. MiMo − Qwen comes to −2.23, MC-117's value.

  | Model | OMPF − DSHF, strict | Registered | OMPS − OMPF, strict | DSHF − B, strict |
  |---|---|---|---|---|
  | Qwen | +12.60 | −8.94 | −13.01 | −39.23 |
  | MiMo | +10.37 | +5.69 | −10.37 | −6.71 |

- **Reading.** Muse obeys the format in every harness, so the format lines in omp's default prompt give it nothing. Under the strict reading, the two small models' omp advantage is format compliance. The strict-reading differences against them are both negative: −14.02 against Qwen, CI [−19.92, −7.72], and −11.79 against MiMo, CI [−16.46, −7.32].
