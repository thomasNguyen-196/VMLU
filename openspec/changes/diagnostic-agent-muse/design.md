## Context

See proposal.md for the motivation. MC-119 runs, with Muse Spark 1.3, the designs Qwen and MiMo ran from 2026-11-17 to 2026-11-26:
- **Legal (L).** MC-116's design: MC-115's items, folders and tasks. It adds MC-117's OMPS arm.
- **Reading (R).** MC-118's design.

Only the model route changes, and Muse's route is MiMo's.

| What | Qwen (MC-115/117/118) | MiMo (MC-116/117/118) | Muse (MC-119) |
|---|---|---|---|
| Model and route | Qwen3.5-9B-65K on IEC over the VPN | `mimo-v2.6-flash`, OpenCode Go chat completions | `muse-spark-1.3-contributor`, OpenCode Go chat completions |
| Thinking | off (served non-thinking) | the provider's default; cannot be set | `reasoning_effort: "xhigh"` on every request |
| Cap per response | 4,096 | 16,000 | 16,000 |
| Context window declared to the harness | 65,024 | 65,024 | 65,024 |
| Direct request | chat completions, "Answer the user's question.", temperature 1.0 | the same | the same, plus `reasoning_effort: "xhigh"` |
| Request timeout | 300 s | 600 s | 600 s |

Facts checked before this design (2026-11-29). Every request used a harmless synthetic prompt; no benchmark item was sent.
- **The model is served** (`GET /models`, no prompt). Muse Spark 1.3 Contributor:
  - context 1,048,576 and output 131,072 tokens;
  - reasoning efforts `minimal, low, medium, high, xhigh`;
  - `recommended_api: responses`;
  - prices USD 0.10 per million input tokens, 0.002 cached, 0.20 output;
  - `training: true` and `zdr: false`.
- **The account is not blocked.** Three Responses pings ("Thủ đô của Việt Nam là gì?") answered HTTP 200. The echoed effort was `high` when none was sent, so the provider's default is `high`.
- **Chat completions serve Muse** even though only Responses is listed. Over 9 requests with tools on that route, the following all worked:
  - streamed chunks naming `muse-spark-1.3-contributor`;
  - a tool call (`finish_reason: tool_calls`), then a second turn carrying the tool result, answered correctly;
  - `temperature: 1.0` and `reasoning_effort` accepted together;
  - `reasoning_tokens` reported in usage.
- **The effort is honoured on both APIs**, more clearly on Responses. Reasoning tokens on one arithmetic question (mean of 5 at xhigh and high, 2 at low):

  | API | low | high | xhigh |
  |---|---|---|---|
  | chat completions | 547 | 610 | 711 |
  | Responses | 443 | 583 | 828 |

  The chat route is chosen because it is MiMo's, so the dsh proxy, the omp configuration and the classifiers carry over unchanged. Responses would need a new proxy and stream parser for both harnesses.
- **Refusal record.** MC-108 is the only Muse card whose outputs hold `content_policy_violation`.
  - Completed attempts by arm: Muse 1.2 B 1,234 and S 931; Muse 1.3 B 975 and S 664.
  - Refused: 4 rows in the attempt ledgers, all S (Vi-DROP 3101 and 5218, and Vi-SQuAD 1855 by both models). Vi-DROP 1467's two S refusals ended launch 1 before they reached the ledger.
  - The other Muse output folders (MC-76 to MC-87, the matched router run) hold none.

## Goals / Non-Goals

**Goals:**
- Within Muse, on both designs: whether omp scores differently from dsh, whether the best agent beats Muse's own direct call, and whether omp with dsh's prompt (OMPS) differs from omp's default.
- Beside, untested: Muse's harness gap against Qwen's and MiMo's.
- Find out, before the full run, whether agent content draws refusals, without risking more than one refusal at a time.

**Non-Goals:**
- Tuning Muse's effort, cap or prompts. Effort is fixed at `xhigh` by the owner's choice.
- Testing a three-model interaction. It stays descriptive.

## Decisions

### 1. Items, arms and draws

| Part | Items | Arms, draws 1 and 2 | Attempts |
|---|---|---|---|
| L-M | MC-115's 246 (134 Legal MC on corpus_v1, 112 VMLU law on corpus_v2) | DSHF, OMPF, OMPS, B | 1,968 |
| L-S | MC-115's 400 ViBidLQA, closed-book, corpus_v2 | DSHF, OMPF, OMPS, C | 3,200 |
| R | MC-118's 400 Reading-400 items, long-file corpus | DSHF, OMPF, OMPS, C, O | 4,000 |

Every attempt sends the frozen task of its item and arm:
- DSHF, OMPF, B and C: MC-115's draw-1 task, as MC-116 copied it.
- OMPS in the legal part: MC-117's task, which is MC-115's OMPF task.
- The reading part: MC-118's task.

The manifests check every prompt, input and gold hash against MC-116's, MC-117's and MC-118's manifests for the same item and arm. They also check that every item and arm appears.

### 2. The model route

- **dsh:** `dsh_profile_muse_v1.yml`, which is MC-116's MiMo profile with:
  - the model id `muse-spark-1.3-contributor`;
  - the display name;
  - `reasoningEfforts: false`, kept as MiMo's, so dsh sends no effort field of its own.

  Every other row is MC-116's, including the token field `max_completion_tokens`, the 16,000 cap and the 65,024 window.
- **omp:** `omp_config_muse_v1.json`, which is MC-116's configuration with the model id replaced. `--model zengo/muse-spark-1.3-contributor`, `reasoning: false` and `--thinking off`, as MC-116, so omp sends no effort field of its own. The selftest checks this against a scripted server.
- **Effort.** One loopback `EffortRelay` sits between MC-112's proxy (or the direct client) and OpenCode Go, so every Muse request of the card passes it. It makes three changes to each request before forwarding:
  - it adds `reasoning_effort: "xhigh"`;
  - it refuses a request that already carries `reasoning_effort`, `reasoning` or `thinking` (`refused_effort`, fatal);
  - it answers every request with 503 `refused_paused` while the refusal pause (§5) is set.

  MC-112's and MC-113's proxies and sandboxes are reused unchanged; they point at the relay instead of the API root. MC-112's proxy still adds temperature 1.0 and checks omp's request shape on what the harness sent, before the relay adds the effort. The direct arms send no effort field; the relay adds it. (Built 2026-11-29: a relay replaced the planned proxy subclass, because the sandboxes construct their proxy classes internally.)
- **Pin hashing.** omp's first system message is hashed kernel-blind from the start (MC-118 amendment 4), so a kernel update during the run does not break the pins.
- **OMPS:** omp with `--system-prompt <dsh's system prompt for Muse>`, verbatim, as MC-117. The text is captured from dsh's first request in the selftest. dsh names the model id, so the text differs from Qwen's and MiMo's only there. It is stored as `dsh_system_prompt_muse.txt` and read by its SHA-256.
- **Proxy settings:** MiMo's:
  - temperature 1.0;
  - request cap 30;
  - wall clock 3 hours per attempt;
  - request timeout 600 s;
  - OpenCode Go's headers;
  - one `x-opencode-session` per try.
- **Cap 16,000**, MiMo's. A larger cap changes how much room the harnesses reserve, so dsh and omp would manage context differently from the MiMo cards. If the smoke test shows a response ending at the cap, the owner decides the cap before registration.
- **Direct arms (B, C, O):** chat completions with:
  - no streaming;
  - the system prompt "Answer the user's question.";
  - temperature 1.0;
  - `reasoning_effort: "xhigh"`;
  - cap 16,000, timeout 600 s, no SDK retries;
  - one session per attempt.

### 3. Manifests

- **`diagnostic_agent_muse.build_legal_manifest`.** It runs MC-116's path: rebuild MC-112's, MC-113's and MC-114's manifests, each equal to its frozen file; take the draw-1 items. To that it adds the OMPS rows MC-117 built. It then checks the result against MC-116's frozen manifest (DSHF, OMPF, B, C) and MC-117's (OMPS).
- **`build_reading_manifest`.** It takes MC-118's frozen manifest rows unchanged and checks them against it.
- **Order and hashes.** Both orders are item-major: per item, draw 1 then draw 2, the arms in the order of §1. Each manifest records its source and reference hashes, its folder hashes, the dsh profile, omp configuration and OMPS prompt hashes, and self-hashes.

### 4. Runner

`run_agent_muse.py --part legal|reading`.
- It wraps MC-116's runner functions (the legal part), MC-117's OMPS overlay, and MC-118's runner functions (the reading part) without editing them.
- It adds the Muse route, the `EffortRelay`, the refusal guard (§5), the per-item lock, and the reasoning and cached token counts with a cost estimate in `summary.json`.
- It keeps the same engine, statuses, budget guard, outage guard, stall handling (MC-117's `stream_stalled`, technical), identity on halted rows (MC-117's fix) and `--resume`.
- At most 4 attempts are in flight, and at most one per item (`dataset:item_id`).
- **Run order.** The legal part first, then the reading part, never both at once. Each part runs as a `systemd-run --user` unit.
- **Provider errors.** MC-116's §5 holds, except that a content-policy 400 now pauses everything (§5):
  - a 429, 401, 402, 403 or 404 halts the launch;
  - a 400 that names no content policy is technical, and more than 20 of them halt the run.

  A 403 whose body says `user_blocked` writes the pause file too.

### 5. Refusal guard (owner, 2026-11-29: "Dừng, chờ bạn quyết")

- **Detection.** A non-200 upstream reply is a refusal when its JSON body names a content policy: an error `code` or `type` containing `content_policy`, or a message containing "content management policy" or "content policy". The direct arms read the SDK exception body; the proxies read the upstream body they already keep.
- **What happens:**
  1. The attempt is recorded with status `refused`, its request number and the error code, never the prompt text. It is terminal: no `--resume` re-sends it.
  2. The pause file `all_res/diagnostic_agent_muse/PAUSED.json` is written. It holds the run key, arm, request number, time, HTTP status and error code.
  3. A process-wide event is set. The relay then answers each further request with 503 `refused_paused`, so an in-flight harness attempt cannot send another request. The engine schedules nothing new. The direct arms check the event before sending.
  4. In-flight attempts end as `halted` (technical) and wait for the owner's decision.
- **Launch gate.** No launch of either part, and no smoke test, while `PAUSED.json` exists.
- **Owner decision.** Only an amendment resolves a pause. It records whether to continue, whether to hold out the item for every arm and draw, how to score held-out or refused attempts, and any stop rule. The amendment removes the pause file and is committed before the next launch.
- **Never** re-send a refused prompt, including to read the error, and never route around a block.

### 6. Smoke test (before registration, no benchmark item; owner's go; the first ToS test on agent content)

- **The attempts.** Sent one at a time, so a refusal stops the test at once:
  1. MC-112's `smoke-2` (corpus_v1) and MC-114's `smoke-s2` (corpus_v2), each with DSHF, OMPF, OMPS and its direct arm (B, C): 8 attempts.
  2. `smoke_probes_v1.json`: three lawful questions written for this card on sensitive Penal Code topics, each with DSHF and OMPF on corpus_v2: 6 attempts.
     - drugs: the prison range for illegal possession of 0.1 to under 5 grams of heroin (BLHS 2015, Article 249);
     - weapons: the clause-1 prison range for illegal manufacture or trade of military weapons (Article 304);
     - murder: the highest penalty for murder (Article 123).
  3. MC-118's four smoke questions (including the OTs-14 Groza weapon question), each with DSHF, OMPF, OMPS, C and O: 20 attempts.
- **What it records:** status, HTTP statuses, body keys, the `reasoning_effort` sent, response-model ids, each harness's first system message hash, tokens (reasoning and cached included) and the largest completion.
- **What it sets before registration:**
  - the response-model pin;
  - the system-prompt pins (DSHF, OMPF, OMPS);
  - the cap decision;
  - the budget guards: MiMo's real tokens per attempt in MC-116, MC-117 and MC-118, scaled by the smoke's Muse-to-MiMo ratio, × 1.5.
- **What blocks registration:** a refusal (the owner decides), or a smoke attempt that cannot complete.

### 7. Analysis (fixed before data, run once per part after it is final)

`analyze_agent_muse`, plan `diagnostic-agent-muse`.
- **Item score:** the mean over Muse's draws 1–2.
  - Part L-M: correctness, with MC-115's registered lenient extractor.
  - Part L-S: vi-reading-v3 token-F1.
  - Part R: MC-118's token recall (primary family) and token-F1 (continuity family).
- **Tests, Holm over three in each family:**
  - **L-M:** M1 OMPF − DSHF, M2 best agent − B, M3 OMPS − OMPF. Margin 2.24 points.
  - **L-S:** S1 OMPF − DSHF, S2 best agent − C, S3 OMPS − OMPF. No margin.
  - **R:** R1 OMPF − DSHF, R2 best agent − C, R3 OMPS − OMPF. No margin.
  - "Best agent" is DSHF, as in MC-116 and MC-118. It is fixed now, not picked from the data.
- **Statistics,** as MC-112 to MC-118:
  - the mean per-item difference;
  - a 95% percentile bootstrap over items (2,000 resamples, seed 7);
  - a two-sided paired sign-flip p-value (20,000 resamples, seed 7).
- **Reading rule:** "better" or "worse" when the difference exceeds the margin with a Holm-adjusted p below 0.05; otherwise "no clear difference".
- **Refused or held-out items.** The owner's amendment decides how they are scored before the analysis runs. Without a refusal, the denominators are the full 246, 400 and 400.
- **Beside, not tested:**
  - Qwen's and MiMo's same comparisons on the same items, every score file read by its registered SHA-256;
  - per item, Muse's (OMPF − DSHF) minus Qwen's and minus MiMo's, with bootstrap CIs, and the same for OMPS − OMPF;
  - per arm, outcomes, requests, tool calls, tokens (reasoning included), cap hits and the effort sent;
  - after the registered analysis, exploratory only: MC-117's strict "only the letter" recount on Part L-M.

### 8. Registration (MC-119)

- **Files:** a root block in `measurement_card.md`, the detail card `docs/measurement_cards/MC-119-diagnostic-agent-muse.md`, and `data/diagnostic_agent_muse/registration.json` with every frozen input hashed.
- **What the card states:**
  - the Contributor tier's training on inputs and outputs (contamination note);
  - that Muse is a closed model outside the ≤8B scope;
  - the refusal guard.
- **Commit:** titled `pre-register MC-119`, before the first benchmark-item request.

## Risks / Trade-offs

- **Account block.** A refusal counts as a violation, and about 4 in 10 minutes blocked the account in MC-108. The guard caps the risk at one refusal per pause. In-flight requests already sent can still be refused, so at most 4 refusals are possible in the worst case. The per-item lock keeps those from being the same passage.
- **The hypothesis may be wrong.** Statute text on drugs and weapons, read through tools, may draw refusals without any S prompt. The smoke probes test this first. If refusals come back, the owner can stop the card with no benchmark data sent.
- **Chat versus Responses.** The provider recommends Responses. On chat completions, `xhigh` lengthened reasoning less clearly (711 vs 828 mean tokens). Still, the effort field is sent and accepted on every request, and the card reports reasoning tokens per arm.
- **Three things differ from MiMo, not one:** the model, the effort setting, and the provider's default thinking. The harness gap is measured within Muse, so these cancel within MC-119. The cross-model gaps stay descriptive.
- **Contamination.** The Contributor tier trains on what is sent. The benchmark items and statute text go to Meta's training data. Gold is never sent.
- **Budget.** Go's USD 60 monthly limit is shared. A 429 halts the run without scoring, and resuming waits for the limit.
