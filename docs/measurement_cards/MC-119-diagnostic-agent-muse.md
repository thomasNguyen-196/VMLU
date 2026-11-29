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
