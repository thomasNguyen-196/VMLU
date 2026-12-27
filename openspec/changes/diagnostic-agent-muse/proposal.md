## Why

The legal agent cards measured two models. With Qwen3.5-9B, omp scored below dsh (MC-115); with MiMo-V2.6-Flash, omp scored above dsh (MC-116). So the harness gap depends on the model. MC-117 showed that omp's default system prompt carries most of that interaction. On general reading (MC-118) the interaction did not recur. With two models, "depends on the model" rests on one pair. A third model shows whether the legal reversal is a Qwen-versus-MiMo quirk or a pattern.

On 2026-11-25 the owner declined Muse Spark as the third model, for fear of Meta's account block: MC-108 got the account blocked after about 4 refusals in 10 minutes. On 2026-11-29 the owner asked to test it again ("thử test thêm model muse spark xem ta có bị chặn bởi các ToS không"). The owner's hypothesis is that the refusals came from the step-by-step prompt, not from the content, and asked for:
- no step-by-step prompt;
- reasoning effort at its maximum;
- the same runs Qwen and MiMo had in the past two weeks.

The owner chose both designs, legal and reading ("Luật + đọc hiểu"). The owner also chose to pause at the first refusal and decide before going on ("Dừng, chờ bạn quyết").

The record supports the hypothesis. Every Muse refusal so far was an S prompt ("Hãy phân rã … thành các bước nhỏ, kiểm tra từng bước …"):
- **MC-108:** 0 of 2,209 completed B prompts were refused; 4–6 S prompts were.
- **Other Muse cards (MC-76 to MC-98):** they sent tens of thousands of requests, including Legal MC and Vi-DROP items, direct and through omp. Their outputs hold no `content_policy_violation`.

What remains untested is the agent case. Here the model reads statute text through tools, including the Penal Code and the drug laws, plus Vi-DROP war passages in the reading corpus. No earlier Muse request carried such tool results.

## What Changes

- **One card, MC-119, two parts, model Muse Spark 1.3 Contributor**:
  - **Legal (L).** MC-115's 646 items and folders. Arms: DSHF, OMPF and OMPS, plus the no-tool baseline of each part (B on Part M, C on Part S). Two draws: 5,168 attempts.
  - **Reading (R).** MC-118's 400 items and long-file corpus. Arms: DSHF, OMPF, OMPS, C and O. Two draws: 4,000 attempts.
- **The route is the one MiMo used:** OpenCode Go chat completions, streamed for the agents. It was checked on 2026-11-29 with harmless prompts, and it serves Muse with tools, tool results, temperature 1.0 and `reasoning_effort`.
- **Reasoning effort `xhigh` on every request.** This is the highest level the model list offers; the provider's default is `high`. The proxies add the field the way they add temperature, and they refuse a harness request that carries another value. The direct arms send it themselves.
- **No new prompts.** Every task, instruction, system prompt and scorer is the frozen one of MC-115, MC-117 or MC-118. No S prompt is sent.
- **Refusal guard.** A 400 whose body names a content policy is a refusal:
  - The attempt is recorded as `refused`.
  - The prompt is never re-sent.
  - Every runner pauses at once. The proxies turn away further requests, so no in-flight attempt sends another, and no runner launches while a pause file exists.
  - The owner decides what happens next, in an amendment.
- **Per-item lock:** at most one attempt per item in flight, so the same statute or passage is not sent from several arms at once.
- **Smoke test before registration**, with the owner's go:
  - the registered smoke questions of each design (DSHF, OMPF, OMPS and the direct arms);
  - three legal probe questions written for this card on sensitive but lawful topics (drugs, military weapons, murder), each through DSHF and OMPF;
  - the reading smoke's weapon question (OTs-14 Groza).

  It sets the response-model and system-prompt pins, the cap check and the budget. It is also the first real ToS test on agent content.
- **Analysis,** fixed before data and run once per part:
  - **Within Muse:** OMPF − DSHF, the agent versus its baseline, and OMPS − OMPF, Holm over three per family.
  - **Beside, not tested:** Qwen's and MiMo's numbers, and Muse's gap minus each other model's.

## Capabilities

### New Capabilities
- `diagnostic-agent-muse`: the legal and reading agent designs on Muse Spark 1.3 through OpenCode Go chat completions with reasoning effort `xhigh`, the refusal guard, and the registered within-Muse analysis with Qwen and MiMo beside.

### Modified Capabilities
- None. Reused and not edited: the modules, frozen inputs, manifests and score files of MC-112 to MC-118; the frozen prompts and scorers; and Muse's registry entry.

## Evaluation regime

Muse Spark 1.3 Contributor (`muse-spark-1.3-contributor`) through OpenCode Go (`opencode.ai`, chat completions), reasoning effort `xhigh`. The model is closed-weight, which is outside the thesis's ≤8B open-weight scope. Like MC-112 to MC-118, this is a diagnostic condition with external tools, outside VLSP 2025's rules. On the Contributor tier, the provider trains on inputs and outputs (`training: true`, no zero data retention). The card states this as a contamination note.

## Non-goals

- No new items, arms, folders or prompts. DSH and the legal O arm are not run.
- No Muse 1.2. MC-108 stopped it for good.
- No routing around a block, and no re-sending a refused prompt.
- No use of Muse outputs to train any model. OpenCode's terms (restriction 7) bar using Output to develop competing models.

## Impact

- **New code** (offline, tested):
  - `code_benchmark/diagnostic_agent_muse.py`: protocol, harness overlays and manifests.
  - `code_benchmark/run_agent_muse.py`: runner, refusal guard, self-test and smoke test.
  - `code_benchmark/analyze_agent_muse.py`: analysis.
  - One test module for each.
- **New data** in `data/diagnostic_agent_muse/`: `protocol.json`, `dsh_profile_muse_v1.yml`, `omp_config_muse_v1.json`, Muse's OMPS prompt file, `smoke_probes_v1.json`, `manifest_legal_v1.json`, `manifest_reading_v1.json` and `registration.json`.
- **Outputs** go to `all_res/diagnostic_agent_muse/` (gitignored).
- **Requests:**
  - Legal: 3,876 agent attempts and 1,292 direct requests.
  - Reading: 3,200 agent attempts and 800 direct requests.
  - No VPN.
- **Money.** MiMo used 176M tokens (USD 8.94) on the legal design and 205M (USD 10.96) on the reading design. Muse's listed prices are about 0.7× MiMo's (USD 0.10 per million input, 0.002 cached, 0.20 output). Adding OMPS to the legal part and running at `xhigh` push the cost up, so the estimate is about USD 20–30 for both parts. The smoke test sets the budget guards. Go's limit is USD 60 a month, shared by every model; the current window runs to about 2026-12-12.
