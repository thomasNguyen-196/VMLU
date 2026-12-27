## Purpose

Run the legal agent design (MC-115's items and folders: DSHF, OMPF and OMPS plus each part's no-tool baseline) and the reading agent design (MC-118: DSHF, OMPF, OMPS, C and O) with Muse Spark 1.3 Contributor. Each runs two draws through OpenCode Go chat completions with reasoning effort `xhigh`, and only the model route changes. A refusal guard pauses every run at the first content-policy refusal. The registration is fixed before the first benchmark-item request.

## ADDED Requirements

### Requirement: Frozen tasks only
Every MC-119 attempt SHALL send the frozen task of its item and arm, from MC-116 (legal DSHF, OMPF, B, C), MC-117 (legal OMPS) or MC-118 (reading), with replicate id `<arm>-r1` or `<arm>-r2`. No step-by-step (S) prompt SHALL be sent. The manifest build SHALL fail when any attempt's prompt, input, gold or task kind differs from its source manifest for the same item and arm, or when a source item and arm is missing.

#### Scenario: A task drifted
- **WHEN** a rebuilt attempt's prompt SHA-256 differs from its source manifest's for the same item and arm
- **THEN** the manifest build fails and no manifest is written

#### Scenario: Counts
- **WHEN** both manifests are built
- **THEN** the legal manifest holds 646 items and 5,168 attempts (DSHF 1,292, OMPF 1,292, OMPS 1,292, B 492, C 800) and the reading manifest 400 items and 4,000 attempts (800 per arm)

### Requirement: Muse route with effort xhigh
Every request SHALL go to OpenCode Go chat completions for `muse-spark-1.3-contributor` with `reasoning_effort: "xhigh"` and temperature 1.0, through one loopback effort relay that adds the effort. The context window declared to both harnesses SHALL stay 65,024 tokens and the cap per response 16,000.

#### Scenario: Who adds which field
- **WHEN** an agent or direct request is sent
- **THEN** MC-112's proxy (agent arms) or the direct client sets temperature 1.0, and the relay adds `reasoning_effort: "xhigh"`

#### Scenario: The harness sends its own effort
- **WHEN** a dsh or omp request body carries `reasoning_effort`, `reasoning` or `thinking`
- **THEN** the relay refuses it with `refused_effort` before forwarding and the run halts

#### Scenario: Forwarded body
- **WHEN** the relay forwards an agent request
- **THEN** the forwarded body carries `reasoning_effort: "xhigh"` and `temperature: 1.0`, and the relay log records the effort added

### Requirement: Harness specifications differ only in the model route
The dsh and omp specifications SHALL be MC-116's, each read by its registered SHA-256, with only the model id and display name replaced, each read by its own registered SHA-256. OMPS SHALL be omp with `--system-prompt` set to dsh's system prompt for Muse, verbatim, read by its SHA-256.

#### Scenario: A changed profile
- **WHEN** the dsh profile, the omp configuration or the OMPS prompt file does not hash as registered
- **THEN** the specification fails to load and no request is sent

#### Scenario: Another system prompt
- **WHEN** a harness's first system message does not hash as the registered pin of its arm
- **THEN** the proxy refuses the request before forwarding and the run pauses

### Requirement: Refusal guard
A non-200 reply whose body names a content policy SHALL be recorded as a terminal `refused` attempt, never re-sent, and SHALL pause every MC-119 run: the pause file `all_res/diagnostic_agent_muse/PAUSED.json` is written; the relay answers further requests with `refused_paused`; the engine schedules nothing new; direct arms send nothing more. No launch and no smoke test SHALL start while the pause file exists. Only a committed amendment may remove it.

#### Scenario: A refusal in an agent attempt
- **WHEN** the upstream answers 400 with error code `content_policy_violation` to request 3 of a DSHF attempt
- **THEN** the attempt is recorded `refused` with request number 3 and the code, the pause file is written, the other in-flight attempts' next requests are refused locally, and the launch exits without sending another request

#### Scenario: Launch while paused
- **WHEN** `--execute` or `--smoke --execute` starts while `PAUSED.json` exists
- **THEN** the runner exits before any request with a message naming the pause file

#### Scenario: Resume never re-sends a refusal
- **WHEN** `--resume` runs after an amendment removed the pause file
- **THEN** the `refused` attempt is not re-sent, and attempts the amendment held out are not sent

#### Scenario: Account blocked
- **WHEN** any request answers 403 with `user_blocked`
- **THEN** the pause file is written and the run pauses as for a refusal

### Requirement: One attempt per item in flight
The runner SHALL keep at most 4 attempts in flight and at most one attempt per item (`dataset:item_id`). It SHALL run the legal part and the reading part one at a time.

#### Scenario: Two arms of one item
- **WHEN** a DSHF attempt of an item is in flight
- **THEN** no other attempt of that item is started until it ends

### Requirement: Smoke test before registration
Before registration, with the owner's go, the runner SHALL send the 34 smoke attempts of design §6 one at a time and write a smoke report. Registration SHALL wait for the report and SHALL NOT proceed after a smoke refusal without the owner's decision.

#### Scenario: Smoke contents
- **WHEN** the smoke test runs
- **THEN** it sends the legal smoke questions with DSHF, OMPF, OMPS and the direct arms, the three sensitive legal probes with DSHF and OMPF, and MC-118's four smoke questions with all five arms

#### Scenario: Smoke report
- **WHEN** the smoke test ends
- **THEN** the report records status, HTTP statuses, body keys, the effort sent, response-model ids, first-system-message hashes, tokens and the largest completion of every attempt

#### Scenario: A probe is refused
- **WHEN** a smoke probe attempt is refused
- **THEN** the smoke test stops at once, the pause file is written, and the report names the probe and the code

### Requirement: Registered analysis
The analysis SHALL be fixed before data and run once per part: Part L-M M1 OMPF − DSHF, M2 DSHF − B and M3 OMPS − OMPF (margin 2.24, correctness); Part L-S S1, S2 (DSHF − C) and S3 (no margin, vi-reading-v3 token-F1); Part R R1, R2 (DSHF − C) and R3 in the token-recall family and the token-F1 family (no margin). Holm SHALL adjust over the three tests of each family. Qwen's and MiMo's numbers and the cross-model gap differences SHALL be reported beside, without tests.

#### Scenario: Reading a test
- **WHEN** M1 is −3.0 with a Holm-adjusted p of 0.01
- **THEN** the report reads "OMPF worse than DSHF"

#### Scenario: Scores read by hash
- **WHEN** a Qwen or MiMo score file named beside does not hash as registered
- **THEN** the analysis fails and writes no report

### Requirement: Registration before the first benchmark request
MC-119 SHALL be registered as a root block in `measurement_card.md`, a detail card and `data/diagnostic_agent_muse/registration.json` with every frozen input hashed, in a commit titled `pre-register MC-119`, before the first benchmark-item request. The card SHALL state the Contributor tier's training on inputs and outputs, that Muse is outside the ≤8B open-weight scope, and the refusal guard.

#### Scenario: Unregistered launch
- **WHEN** `--execute` runs and the MC-119 heading, the detail card or a frozen hash is missing or differs
- **THEN** a preflight gate fails and no request is sent
