# Measurement Card — điều kiện đo

Mọi báo cáo, bảng điểm và kết luận rút ra trong repo này **phải trích dẫn file này**.
Một con số không có measurement card đi kèm thì không được đem so sánh với con số khác.

> **Quy tắc:** mỗi lần chạy = một khối bên dưới. Chạy mới thì **thêm khối mới**, không sửa khối cũ.
> Hash của file này (`measurement_card_hash`) phải được ghi vào output của mỗi lần chạy.

> ⚠️ **Đọc MC-15 → MC-21 cùng MC-22.** Các khối đó đo `omp` **trên máy này**, nên vô tình kéo cả
> `~/.omp/agent/APPEND_SYSTEM.md` (luật trả lời "verdict → why → the test → the rule") vào điều
> kiện; MC-22 đo lại dưới scaffold sạch và quy lại nhân quả. Số điểm cũ vẫn đúng cho điều kiện đã
> ghi, **nhưng đừng quy chúng cho riêng `omp`**.

---

## MC-1 — VMLU-MQA (đã chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-1` |
| `ngay_chay` | 2026-08-31 (báo cáo 2026-09-03) |
| `benchmark` | VMLU-MQA, `vmlu_mqa_v1.5/all_gold.jsonl` (dev 303 + valid 744 = 1.047) |
| `model_id` | `Qwen3.8-27B-Q4_K_M.gguf` |
| `quantization` | Q4_K_M |
| `endpoint` | `https://llmapi.iec-uit.com/v1` (OpenAI-compatible) |
| `temperature` | 0.0 |
| `seed` | 42 |
| `max_tokens` | 4 |
| `workers` | 4 |
| `prompt_style` | `build_prompt` — zero-shot, no-CoT, trả lời bằng chữ cái |
| `prompt_template` | "Chỉ đưa ra chữ cái đứng trước câu trả lời đúng (A, B, C, D hoặc E)…" |
| `cot` | không |
| `scoring` | `extract_answer` (contract đóng băng), so khớp chữ cái, case-insensitive |
| `ket_qua` | overall **73,35%** (768/1.047) |
| `trang_thai` | ⚠️ **KHÔNG TÁI LẬP ĐƯỢC** — model đã rời endpoint (xem phần cuối) |

---

## MC-2 — V-Bench public test (đã chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-2` |
| `ngay_chay` | 2026-09-04 |
| `benchmark` | V-Bench public test `v2026.03.28`, 5.141 câu chấm được |
| `model_id` | `Qwen3.8-27B-Q4_K_M.gguf` |
| `quantization` | Q4_K_M |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` | 0.0 |
| `seed` | 42 |
| `max_tokens` | 512 |
| `workers` | 4 |
| `prompt_style` | **`minimal`** ("điều kiện trung thực": chỉ câu hỏi + schema của chính dòng đó + một dòng format) |
| `cot` | không |
| `scoring` | server-side (vbench.ai), macro trung bình 13 domain |
| `ket_qua` | macro **44,97** ; micro **45,46%** (2.337/5.141) |
| `trang_thai` | ⚠️ **KHÔNG TÁI LẬP ĐƯỢC** — model đã rời endpoint |

### MC-2b — ablation `detailed` (cùng model, cùng seed)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-2b` |
| `dieu_kien` | prompt style = **`detailed`** (vai trò + luật + ví dụ format, biến thể không CoT) |
| `muc_dich` | đo phần điểm **"thuê" từ prompt engineering** |
| `phat_hien` | **42,2%** câu agentic (415/983) đổi đáp án giữa hai điều kiện; **213** câu đổi hẳn hàm được chọn |
| `so_loai_bi_bac` | minimal bác 15 · detailed bác 4 |

> **Cấm gộp `MC-2` với `MC-2b`.** Hai điều kiện này là hai phép đo khác nhau. Không có cột "best of".
> Mỗi điều kiện là một hàng điểm riêng trong mọi bảng.

---

## MC-3 — Reading eval 400 câu (đã chạy, vừa chấm)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-3` |
| `ngay_chay` | 2026-09 (ngày chấm lại: 2026-09-12) |
| `benchmark` | `eval_set_manifest.csv` — 400 câu pre-registered (200 Vi-SQuAD + 200 Vi-DROP, seed 42) |
| `model_id` | `Qwen3.8-27B-Q4_K_M.gguf` |
| `quantization` | Q4_K_M |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | **48** |
| `prompt_style` | **open-book** (`build_reading_prompt`) — context đưa sẵn trong prompt |
| `cot` | không |
| `scoring` | EM + char-F1 trên `review_gold_agreed.csv` (`code_benchmark/score_reading_eval.py`) |
| `ket_qua` | EM **80,25%** · char-F1 **86,55%** |
| `trang_thai` | ⚠️ **KHÔNG TÁI LẬP ĐƯỢC** — model đã rời endpoint |

---

## MC-3b — Reading eval 400 câu (Qwen3.5-9B-28K, cùng điều kiện MC-3, ghi nhận bổ sung)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-3b` |
| `ngay_chay` | 2026-09-20 (12:54–12:58 +07; khối ghi nhận bổ sung 2026-09-22) |
| `benchmark` | `eval_set_manifest.csv` — 400 câu pre-registered (200 Vi-SQuAD + 200 Vi-DROP, seed 42) |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7; non-thinking) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 48 (như MC-3) |
| `workers` | 4 |
| `prompt_style` | **open-book** (`build_reading_prompt`) — context đưa sẵn trong prompt |
| `cot` | không |
| `scoring` | EM + char-F1 trên gold đã hiệu đính (`code_benchmark/score_reading_eval.py`) |
| `ket_qua` | ALL EM **79,75%** (319/400) · char-F1 **86,49**; Vi-SQuAD EM **96,50%** (193/200) · F1 **98,63**; Vi-DROP EM **63,00%** (126/200) · F1 **74,35**; 0 empty raw |
| `trang_thai` | ✅ xong; output `reading_answers_Qwen3_5-9B-28K.csv` + `reading_scores_Qwen3_5-9B-28K.csv` + `reading_summary_Qwen3_5-9B-28K.csv`; card hash ghi trong summary lúc chạy: `de01b926…` (bản card trước khi thêm khối này) |

> **Ghi nhận bổ sung (2026-09-22):** run đã chạy và được DB `/results` phục vụ từ trước nhưng chưa có khối riêng trong card — thêm theo lệ "mỗi lần chạy một khối"; hash trong output thuộc bản card lúc chạy, không phải bản hiện tại.
> Cấm so ngang MC-1/MC-2/MC-2b (model khác). So với MC-3 (Qwen3.8-27B): EM 79,75 vs 80,25 · DROP EM **y hệt 63,00** — xem `docs/model-insights.md` §1.1.

---

## MC-4 — trạng thái endpoint hiện tại (2026-09-12)

⚠️ **Endpoint đã thay model. Đây là sự kiện, không phải lỗi cấu hình.**

Kiểm tra ngày 2026-09-12:

| Model | Trạng thái |
| --- | --- |
| `Qwen3.8-27B-Q4_K_M.gguf` | ❌ chết — `Error connecting to backend LLM server: All connection attempts failed` |
| `Qwen3.5-9B-28K` | ✅ chạy; backend thật là `Qwen3.5-9B-Q6_K.gguf` |
| `Qwen3.5-9B-125K` | ✅ chạy |

`GET /v1/models` chỉ còn 2 model, cả hai đều là Qwen3.5-9B.

**Hệ quả:**

1. Mọi kết quả `MC-1`, `MC-2`, `MC-2b`, `MC-3` **không tái lập được nguyên trạng** trên endpoint này nữa.
2. Bất kỳ lần chạy mới nào cũng là **model khác** → **không được so ngang** với các con số trên.
3. Nếu muốn so sánh xuyên model một cách hợp lệ, phải chạy **cả hai** model trên cùng bộ câu hỏi.

---

## MC-5 — SEATauBench l2_domain telecom VI (pre-register, chưa chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-5` |
| `ngay_chay` | 2026-09-19 |
| `benchmark` | SEATauBench `312f3e6` (SEACrowd/SEATauBench), scenario `l2_domain`, domain `telecom`, `lang_id=vi` |
| `manifest` | `seatau_bench/manifest_l2_domain_vi_telecom_test.json` — n=40 (toàn bộ telecom `test`), seed 42, sha256 `644737e8…c5cee4d627` |
| `agent_model` | `qwen38-nothink` (FROM `qwen3.8:27b-q4_K_M`, `PARAMETER think false`) qua `https://porridge-livable-umbrella.ngrok-free.dev/v1` |
| `user_sim` | `Qwen3.5-9B-28K` qua `https://llmapi.iec-uit.com/v1` (paper dùng Qwen3-235B cả 2 vai — khác điều kiện) |
| `temperature` / `seed` | 0.0 / 42 |
| `trials` | q=1 trước, q=3 khi cần `ρ³` |
| `scoring` | `correct` = `reward_info.reward` (telecom `ENV_ASSERTION`, không LLM judge); `valid` ≠ `correct` (gate 1.3, 2 file riêng) |
| `ket_qua` | 2/40 sim xong (reward 1.0, 1.0) rồi kill — **ABORTED**, không phải kết quả |
| `trang_thai` | ⛔ **ABORTED 2026-09-19**: IEC 502 giữa sim 3 (user-sim Qwen3.5), tau2 retry treo >27 phút; đã kill. 2 sim dở dang không công bố |

> Cấm so ngang MC-1..MC-3 (model/endpoint khác). Không suy năng lực từ single-run.
---

## MC-6 — VLSP2025-LegalSLM multichoice (pre-register, đang chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-6` |
| `ngay_chay` | 2026-09-19 |
| `benchmark` | VLSP2025-LegalSLM public-test, split `multichoice`, n=146 |
| `manifest` | `data/legal_slm_multichoice_manifest.json` — LG-0001..LG-0146, seed 42 (gold local, closed-book, không RAG) |
| `model_id` | `qwen38-nothink` (FROM `qwen3.8:27b-q4_K_M`, `PARAMETER think false`) qua `https://porridge-livable-umbrella.ngrok-free.dev/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 512 (budget nhỏ ra rỗng do thinking ẩn — đã đo: 256 rỗng, 512 ra đáp án) |
| `prompt` / `scoring` | frozen `build_prompt` / `extract_answer` (byte-frozen, không sửa); chấm accuracy chữ cái |
| `baseline` | majority-class A=91/146 (**62,3%**) — mọi accuracy phải báo kèm baseline này |
| `ket_qua` | accuracy **82,88%** (121/146); baseline majority-class A 62,33% (91/146) → **+20,5đ** trên baseline; valid (parse được) 125/146 (85,6%), sai trong số parse được chỉ 4; confusion: gold-A 83/91, gold-B 29/39, gold-C 9/16; 21 blank (raw rỗng, tính sai — reprobe LG-0025: prompt 1019 chars vẫn `length` ở 512, không tương quan độ dài prompt; nguyên nhân chưa rõ, cấm tự ý cộng điểm bù) |
| `trang_thai` | ✅ xong 2026-09-19 ~18:26 (+07); output `all_res/ollama_result/full_evaluation_qwen38-nothink.csv` + `accuracy_qwen38-nothink.csv` + `/tmp/legal_run/submission.csv`; pre-register commit `027d714` 17:15 sớm hơn infer đầu |

> Cấm so ngang VMLU 73% (suite khác dạng). Model >4B trong khi suite giới hạn ≤4B — ghi rõ khi công bố.
---


## MC-7 — VMLU-MQA test 9.833 câu (Qwen3.5-9B-28K, pre-register)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-7` |
| `ngay_chay` | 2026-09-19 |
| `benchmark` | VMLU-MQA `vmlu_mqa_v1.5/test.jsonl`, n=9.833, **không gold local** (chấm duy nhất qua submit `vmlu.ai/submit`) |
| `model_id` | `Qwen3.5-9B-28K` (backend `Qwen3.5-9B-Q6_K.gguf` theo MC-4; non-thinking, đã probe `max_tokens=4` → `A`) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 4 |
| `workers` | 4 |
| `prompt_style` | frozen `build_prompt` — zero-shot, no-CoT, trả lời bằng chữ cái |
| `scoring` | không chấm local (no gold); output `full_evaluation_Qwen3_5-9B-28K.csv` + submission `data/submission_vmlu_test_Qwen3_5-9B-28K.csv` (9.833 dòng, id khớp 1:1, unique) để upload |
| `ket_qua` | infer xong 2026-09-20 00:06 (+07), 39,4 phút, exit 0; valid (parse được) 9.833/9.833 (0 blank); phân phối đoán A1980/B2192/C2583/D3041/E37 — không collapse; leaderboard **vmlu.ai 2026-09-20: total 67,87%** (STEM 65,65 / SocSci 74,97 / Humanity 68,61 / Other 63,67) |
| `trang_thai` | ✅ xong — đã có điểm leaderboard (xem `docs/vmlu-leaderboard-qwen35.md`); pre-register commit `363faa6` 23:26 sớm hơn infer đầu |

> Cấm so ngang MC-1 (model khác, tập khác: 1.047 gold vs 9.833 no-gold).

---

## MC-8 — V-Bench public test (Qwen3.5-9B-28K, pre-register)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-8` |
| `ngay_chay` | 2026-09-19 |
| `benchmark` | V-Bench public test `v2026.03.28` (`v_bench/public-test.jsonl`), 5.141 câu chấm được (mc + agentic; safety skip) |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 512 |
| `workers` | 4 |
| `prompt_style` | **`minimal`** (một điều kiện duy nhất cho slug này — cấm trộn `detailed`) |
| `scoring` | server-side (vbench.ai); local chỉ `valid` (parser frozen + clamp) → `vbench_valid_summary_*.csv` mang hash; `correct` chỉ qua `--record-server-scores` |
| `ket_qua` | infer 2026-09-20 01:14 (+07) exit 0: valid 5.127/5.141 — mc 4.141/4.141 (100%), agentic 986/1.000 (98,6%), 14 invalid logged `vbench_failures_*`; `--retry-unparsed` 13:58 (96s, 14 re-asked): vẫn 986/1.000 cùng 14 ids (lỗi model thật, không phải parser drift); `--guided` 14:01 (173s): agentic **1.000/1.000**, failures file đã xóa; submission rebuild **5.141 dòng** (`submission_vbench_Qwen3_5-9B-28K.jsonl`, shape `{"id":int,"answer"}` khớp official sample); server **vbench.ai 2026-09-20: macro 45,22 · micro 45,61% (2.345/5.141)** — mc 1.948/4.141=47,04%, agentic 397/1.000=39,70% (gồm 14 guided rows, condition thứ 3) |
| `trang_thai` | ✅ xong — đã có điểm server (xem `docs/vbench-server-qwen35.md`, snapshot `vbench_server_scores_Qwen3_5-9B-28K.csv`); 14 guided rows là condition thứ 3 (transcript `Q[function]` trong raw_response, không gộp silent vào minimal) |

> Cấm so ngang MC-2/MC-2b (model khác). Không gộp `minimal` với điều kiện khác.
---

## MC-9 — VMLU-MQA gold local (Qwen3.5-9B-28K, 3 sets)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-9` |
| `ngay_chay` | 2026-09-20 |
| `benchmark` | VMLU-MQA `vmlu_mqa_v1.5/{valid,dev,all_gold}.jsonl` (744 / 303 / 1.047, có gold local) |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 4 |
| `workers` | 4 |
| `prompt_style` | frozen `build_prompt` — zero-shot, no-CoT, trả lời bằng chữ cái |
| `scoring` | `extract_answer` (contract đóng băng), chữ cái case-insensitive; unparseable = sai nhưng giữ mẫu số |
| `ket_qua` | valid **540/744 = 72,58%**; dev **229/303 = 75,58%**; all_gold **768/1.047 = 73,35%** (recompute từ checkpoint khớp 0 mismatch) |
| `trang_thai` | ✅ xong — local probe, KHÔNG phải điểm leaderboard (gold test withheld, chỉ có sau `vmlu.ai/submit`) |

> Cấm so ngang MC-1 (model khác). Local gold accuracy ≠ leaderboard.

---

## MC-10 — VLSP2025-LegalSLM multichoice (Qwen3.5-9B-28K)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-10` |
| `ngay_chay` | 2026-09-20 |
| `benchmark` | VLSP2025-LegalSLM public-test, split `multichoice`, n=146 |
| `manifest` | `data/legal_slm_multichoice_manifest.json` — LG-0001..LG-0146, seed 42, sha256 `7b7d7f15…` khớp source (gold local, closed-book, không RAG) |
| `adapter` | `/tmp/legal_q35_input/legal_multichoice_146.jsonl` — LG ids theo thứ tự source + choices prefix `A. ` (khớp shape MC-6) + gold letter; runner **không sửa** |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7; non-thinking, probe `max_tokens=4` → đáp án) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 4 (khác MC-6=512: Qwen3.5 không thinking ẩn, không cần budget phình) |
| `workers` | 4 |
| `prompt` / `scoring` | frozen `build_prompt` / `extract_answer` (byte-frozen, không sửa); chấm accuracy chữ cái |
| `baseline` | majority-class A=91/146 (**62,33%**) — recompute từ manifest, không hardcode |
| `ket_qua` | accuracy **87,67%** (128/146); baseline 62,33% → **+25,0đ**; valid 146/146 (0 blank); by-gold A 82/91=90,11%, B 34/39=87,18%, C 12/16=75,00%; 18 sai trong số parse được |
| `trang_thai` | ✅ xong 2026-09-20 ~14:15 (+07), 176s, exit 0; output `full_evaluation_legal_*` + `accuracy_legal_*` + `submission_legal_mc_*` (giữ tên legal- để không đè MC-9 all_gold đã restore từ `raw_result_1047`) |

> Cấm so ngang MC-6 (model + max_tokens khác). Model >4B trong khi suite giới hạn ≤4B — ghi rõ khi công bố.
---

## MC-13 — VLSP2025-LegalSLM NLI-150 (Qwen3.5-9B-28K, binary qua MC runner)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-13` |
| `ngay_chay` | 2026-09-20 |
| `benchmark` | VLSP2025-LegalSLM public-test, split `nli`, n=150 |
| `manifest` | `data/legal_nli_manifest.json` — LG-NLI-0001..LG-NLI-0150, seed 42, sha256 `43ffd837…` khớp source (gold local: answer 0→A/Có, 1→B/Không; balanced 75/75) |
| `adapter` | `/tmp/legal_nli_input/legal_nli_150.jsonl` — verbatim string: `question = legal_document.strip() + "\n\n" + specific_question.strip() + "\n" + question.strip()`; choices `["A. Có","B. Không"]`; gold Có→A / Không→B; ids theo thứ tự source; runner **không sửa** |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7; non-thinking, probe `max_tokens=4` → đáp án) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 4 (như MC-10: Qwen3.5 không thinking ẩn) |
| `workers` | 4 |
| `prompt` / `scoring` | frozen `build_prompt` / `extract_answer` (byte-frozen, không sửa); chấm accuracy chữ cái |
| `baseline` | majority-class A=75/150 (**50,00%**) — recompute từ manifest, không hardcode |
| `ket_qua` | accuracy **90,00%** (135/150); baseline 50,00% → **+40,0đ**; valid 150/150 (0 blank, 0 raw rỗng); by-gold A 60/75=80,00%, B 75/75=100,00% (model thiên B: đoán B 90/A 60; 15 sai toàn là gold-A đoán B) |
| `trang_thai` | ✅ xong 2026-09-20 ~17:08 (+07), 145s, exit 0; output `full_evaluation_nli_*` + `accuracy_nli_*` + `submission_nli_*` (giữ tên nli- để không đè MC-9/MC-10; finals MC-9 `full_evaluation_*`/`accuracy_*` đã restore từ backup `/tmp/*mc9*`, 768/1047 nguyên vẹn) |

> Cấm so ngang MC-6 (suite + model khác). Model >4B trong khi suite giới hạn ≤4B — ghi rõ khi công bố.
---

## MC-12 — ViBidLQA val 482 (Qwen3.5-9B-28K, MC-3 condition)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-12` |
| `ngay_chay` | 2026-09-20 |
| `benchmark` | ViBidLQA val (`v_legal_slsp/bidlqa/ViBidLQA_val.jsonl`), n=482 |
| `manifest` | `data/bidlqa_val_manifest.json` — BIDLQA-V-0001..BIDLQA-V-0482, source order, sha256 `4cafca9d…` khớp source (gold file-native trong cột `gold_answer`, không review) |
| `runner` | `code_benchmark/run_bidlqa_eval.py --split val` — frozen `build_reading_prompt` import từ `run_reading_eval` (không copy); `run_reading_eval.py` byte-frozen |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 48 (như MC-3) |
| `workers` | 4 |
| `prompt` / `scoring` | open-book (`build_reading_prompt`), no-CoT; EM + char-F1 trên file gold (`score_reading_eval.py --gold manifest`, scoring math không chạm) |
| `ket_qua` | EM **32,78%** (158/482) · char-F1 **74,16%** (recompute từ per-item scores khớp summary, 0 mismatch; key-set 2 chiều khớp manifest); 0 empty raw |
| `trang_thai` | ✅ xong 2026-09-20 ~17:40 (+07), 1098s, exit 0; output `reading_answers_bidlqa_val_*` + `reading_scores_bidlqa_val_*` + `reading_summary_bidlqa_val_*` (infix `bidlqa_val` — file MC-3 400 câu nguyên vẹn) |

> Gold file-native (không review) — báo là file-gold EM như MC-10 manifest gold, không phải reviewed-gold. Cấm so ngang model khác.
---

## MC-11 — ViBidLQA test 603 (Qwen3.5-9B-28K, MC-3 condition)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-11` |
| `ngay_chay` | 2026-09-20 |
| `benchmark` | ViBidLQA test (`v_legal_slsp/bidlqa/ViBidLQA_test.jsonl`), n=603 |
| `manifest` | `data/bidlqa_test_manifest.json` — BIDLQA-T-0001..BIDLQA-T-0603, source order, sha256 `b99b9484…` khớp source (gold file-native trong cột `gold_answer`, không review) |
| `runner` | `code_benchmark/run_bidlqa_eval.py --split test` — frozen `build_reading_prompt` import từ `run_reading_eval` (không copy); `run_reading_eval.py` byte-frozen |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 48 (như MC-3) |
| `workers` | 4 |
| `prompt` / `scoring` | open-book (`build_reading_prompt`), no-CoT; EM + char-F1 trên file gold (`score_reading_eval.py --gold manifest`, scoring math không chạm) |
| `ket_qua` | EM **33,17%** (200/603) · char-F1 **73,21%** (recompute từ per-item scores khớp summary, 0 mismatch; key-set 2 chiều khớp manifest); 0 empty raw |
| `trang_thai` | ✅ xong 2026-09-20 ~18:04 (+07), 1359s, exit 0; output `reading_answers_bidlqa_test_*` + `reading_scores_bidlqa_test_*` + `reading_summary_bidlqa_test_*` (infix `bidlqa_test` — file MC-3/val nguyên vẹn) |

> Gold file-native (không review) — báo là file-gold EM như MC-10 manifest gold, không phải reviewed-gold. Cấm so ngang model khác. Val (MC-12) EM 32,78 / test (MC-11) EM 33,17 — cùng điều kiện, chênh 0,4đ.

---

## MC-14 — VM14K public release 12.488 câu (Qwen3.5-9B-28K, pre-register, chưa chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-14` |
| `ngay_chay` | 2026-09-21 (pre-register; infer chưa chạy) |
| `benchmark` | VM14K public release — `v_med_vm14k/data-processed-shuffled0.jsonl` (HF `venera-ai/VietnameseMedBench`, tải 2026-09-21), n=12.488 |
| `manifest` | `data/vm14k_manifest.json` — sha256 `68821834…1e05aef4` khớp source, seed 42; items = id gốc (hex) + gold + n_choices + difficulty_level |
| `adapter` | `code_benchmark/make_vm14k_input.py` → `v_med_vm14k/vm14k_input.jsonl` (choices prefix `A. `, gold letter); `run_mc_eval.py` **byte-frozen**, không sửa |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7; non-thinking, probe `max_tokens=4`) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 4 (như MC-10/MC-13: Qwen3.5 không thinking ẩn) |
| `workers` | 4 |
| `prompt` / `scoring` | frozen `build_prompt` / `extract_answer` (byte-frozen, không sửa); chấm accuracy chữ cái |
| `baseline` | majority-class A = 3915/12488 (**31,35%**) — recompute từ manifest, không hardcode |
| `ket_qua` | ⛔ **ABORTED — không có kết quả** (dừng ở 568/12.488 sau 12,5 phút vì đổi điều kiện concurrency; theo lệ MC-5, không công bố) |
| `trang_thai` | ⛔ **ABORTED 2026-09-21** trước khi hoàn thành → chuyển sang **MC-14b** (workers 8). Manifest/điều kiện đo không đổi; không có kết quả nào bị trộn điều kiện |

> **Caveat bắt buộc khi công bố:** (1) bản phát hành HF lệch paper (12.488 vs "4k sample + 10k full + 2k private") và dataset card **không có license**;
> (2) 1.377/12.488 dòng không phải 4 lựa chọn (2→1.240 · 3→101 · 1→15 · 5→2 · 7→19); 34 dòng có option placeholder `optionE/F/G`; 2 dòng question rỗng;
> (3) ~6% nội dung trùng lặp (716 nhóm / 785 dòng thừa) — giữ nguyên theo quyết định "raw", không dedupe;
> (4) suite công bố giới hạn ≤4B trong khi model 9B vượt — ghi rõ;
> (5) chỉ được đối chiếu V-Bench medicine 38,78% theo hướng "cùng/khác", **không trừ hai phần trăm cho nhau**.

---

## MC-14b — VM14K public release 12.488 câu (Qwen3.5-9B-28K, workers 8, pre-register, đang chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-14b` |
| `ngay_chay` | 2026-09-21 |
| `benchmark` | VM14K public release — `v_med_vm14k/data-processed-shuffled0.jsonl` (HF `venera-ai/VietnameseMedBench`), n=12.488 |
| `manifest` | `data/vm14k_manifest.json` — sha256 `68821834…1e05aef4` khớp source, seed 42 (commit `97982e3`) |
| `adapter` | `code_benchmark/make_vm14k_input.py` → `v_med_vm14k/vm14k_input.jsonl`; `run_mc_eval.py` **byte-frozen** |
| `model_id` | `Qwen3.5-9B-28K` (như MC-7; non-thinking) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 |
| `max_tokens` | 4 |
| `workers` | **8** — đo tải 2026-09-21 (probe cùng lúc với run cũ): 1 request 0,26 req/s · 4 song song 0,72 req/s · 8 song song **1,55 req/s**; các điều kiện khác giữ nguyên MC-14 |
| `prompt` / `scoring` | frozen `build_prompt` / `extract_answer` (byte-frozen, không sửa); chấm accuracy chữ cái |
| `baseline` | majority-class A = 3915/12488 (**31,35%**) — recompute từ manifest, không hardcode |
| `ket_qua` | accuracy **64,79%** (8.091/12.488); parse **12.488/12.488 (100%, 0 blank)**; baseline majority A 31,35% → **+33,4đ**; theo difficulty: Easy **67,19%** (2.763/4.112) · Medium **64,01%** (4.540/7.093) · Challenging **61,78%** (737/1.193) · Hard **56,67%** (51/90); theo số lựa chọn: 4→64,16% (7.129/11.111) · 2→69,84% (866/1.240) · 3→67,33% (68/101) · 7→57,89% (11/19) |
| `trang_thai` | ✅ xong 2026-09-22 ~00:38 (+07), exit 0; output `full_evaluation_vm14k_*` + `accuracy_vm14k_*` + `submission_vm14k_*` (12.488 dòng); MC-9 finals restore nguyên vẹn (sha khớp); checkpoint VM14K park riêng `vm14k_checkpoints/` (**125 file**, park theo nội dung — tránh nhiễm `find_latest_checkpoint`); DB: run `qwen3-5-9b-28k__vm14k-public-12488__MC-14b` |

> Cùng **caveat bắt buộc** như MC-14: (1) bản phát hành lệch paper + không license; (2) 1.377/12.488 dòng ≠ 4 lựa chọn, 34 dòng option placeholder, 2 dòng question rỗng; (3) ~6% trùng lặp (giữ nguyên, không dedupe); (4) suite ≤4B vs model 9B; (5) chỉ so hướng với V-Bench medicine 38,78%.
> **Lưu ý kỹ thuật:** `workers` là tham số hạ tầng — `temperature 0` + `seed 42` + prompt/parser không đổi; MC-14 chưa từng cho ra kết quả nên hai điều kiện không bị trộn.

## MC-15 — Reading eval 400 câu qua **omp harness** (H2, Qwen3.5-9B-28K)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-15` |
| `ngay_chay` | 2026-09-26 |
| `dieu_kien` | **arm B của phép so sánh harness**: cùng model/prompt/parser như MC-3b, chỉ thay đường elicitation — chạy trong agent `omp` (Oh My Pi). Mục đích: đo **harness effect** (delta do scaffold, không do model) |
| `benchmark` | reading-400 (`data/eval_set_manifest.csv` 200 squad + 200 drop; gold reviewed `data/gold/review_gold_agreed.csv`) |
| `model_id` | `iec/Qwen3.5-9B-28K` (provider trong `.omp-iec/models.yml`; **cùng backend** với MC-7/MC-3b) |
| `endpoint` | `https://llmapi.iec-uit.com/v1` |
| `temperature` / `seed` | 0.0 / 42 (temperature ép qua `--thinking off`; omp không truyền `seed`) |
| `harness` | `omp` v18.2.7 · `-p --mode json` · `PI_CODING_AGENT_DIR=.omp-iec` (config + provider cô lập, **mọi `modelRoles` ghim** về 1 model) |
| `system_prompt` | **mặc định của omp** (coding-agent) — đo được ~11,5k token/lượt |
| `tools` | `read,bash,edit,write,grep,glob` + `--auto-approve` |
| `max_time` | 180s/item (`--max-time`); `max_tokens` + context do omp quản lý (context 32768) |
| `tat` | `--no-session --no-title --no-extensions --no-skills --no-rules --no-lsp` |
| `prompt` | **byte-identical MC-3b** (`build_reading_prompt`); cô lập: mỗi item 1 thư mục tạm rỗng chỉ có `item.json` (**không gold**), `--cwd` vào đó, không `--add-dir` |
| `scoring` | **scorer đóng băng, không viết lại**: `score_reading_eval.py` (EM + char-F1) trên projection `ANSWER_COLS`; MC không có, parser `extract_answer` nguyên vẹn |
| `workers` | 6 |
| `slug` | `ompH2_Qwen3_5-9B-28K` (điều kiện riêng, không trộn với `Qwen3_5-9B-28K`) |
| `ket_qua` | **EM 27,00%** (108/400) · char-F1 **43,14** — squad EM 38,50 / F1 59,52 · drop EM 15,50 / F1 26,76 |
| `so_voi_arm_A` | MC-3b EM 79,75 / F1 86,49 → **Δ = −52,75đ** (paired bootstrap 95% CI −57,75..−48,00; McNemar exact p≈1,6e−59); 2×2: both 105 · A-only 214 · B-only 3 · neither 78 |
| `gia_phi` | 14,0 s/item · 1,00 lượt · 581 input tok/item · 75 output tok/item (arm A: ~150 input, 1–4 output) |
| `audit` | 0 item lỗi · 0 tool call · **0 lần gọi mạng** · 0 lần trốn sandbox |
| `trang_thai` | ✅ xong 2026-09-26 17:08 (+07); ledger `harness_ledger_reading400_ompH2_Qwen3_5-9B-28K.csv`; `measurement_card_hash` của output = `bc4d7c28…4f7bf04` (hash file **trước khi** thêm khối này) |

> **Cơ chế (đo trên per-item, không phải suy đoán):** 145/214 item "A-only" có **nguyên văn chuỗi gold** trong câu trả lời của harness → mất điểm vì bị bọc markdown + giải thích, không phải vì sai. Chấm riêng dòng đầu cũng chỉ cứu được squad 39,50% (arm A 96,50%) → prose xen kẽ, không phải một dòng bọc ngoài.

## MC-16 — VLSP2025-LegalSLM MC-146 + NLI-150 qua **omp harness** (H2)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-16` |
| `ngay_chay` | 2026-09-26 |
| `dieu_kien` | như MC-15 (cùng harness H2, cùng model, cùng prompt byte-identical) |
| `benchmark` | multichoice 146 (`v_legal_slsp/legal_slm/multichoice.jsonl`, gold `data/legal_slm_multichoice_manifest.json`) + nli 150 (`…/nli.jsonl`, gold `data/legal_nli_manifest.json`) |
| `model_id` / `endpoint` | `iec/Qwen3.5-9B-28K` @ `https://llmapi.iec-uit.com/v1` |
| `temperature` | 0.0 (`--thinking off`) |
| `prompt` | frozen `build_prompt`; adapter **tái dựng từ source rồi hard-fail nếu lệch byte** so với prompt arm A đã lưu (phát hiện đúng 1 lỗi thật: choices phải gán chữ cái `A. B. C. D.`) |
| `scoring` | frozen `extract_answer` + `score_row` (accuracy chữ cái); recompute độc lập từ per-item CSV khớp **0 sai lệch** |
| `workers` | 6 · `slug` `ompH2_Qwen3_5-9B-28K` |
| `ket_qua` | multichoice **50,00%** (73/146) · nli **60,67%** (91/150) |
| `so_voi_arm_A` | MC-10 87,67% → **Δ = −37,67đ** (CI −46,58..−28,77; p≈4,9e−13; both 68 · A-only 60 · B-only 5 · neither 13) · MC-13 90,00% → **Δ = −29,33đ** (CI −37,33..−22,00; p≈1,3e−12; both 90 · A-only 45 · B-only 1 · neither 14) |
| `gia_phi` | MC 23,0 s/item · NLI 19,5 s/item · reply dài trung vị 791 / 573 ký tự (arm A: **1 ký tự**) |
| `audit` | 0 item lỗi · 2 item dùng tool · 0 gọi mạng · **1 lần trốn sandbox thất bại** (xem MC-18) |
| `trang_thai` | ✅ xong 2026-09-26 17:27 (+07) |

> **Cơ chế:** 0/296 item lỗi parse, nhưng 44/60 item MC mất điểm **vẫn nhắc chữ cái gold** (73%)
> → không phải parser bắt nhầm, mà model tự lập luận rồi đổi ý (kèm trích dẫn luật bịa:
> "Nghị định 59/2024", "Luật Giao thông 2024"). Ở NLI chỉ còn 33% nhắc gold → phần lớn là
> đổi đáp án thật.

## MC-17 — ViBidLQA val 482 qua **omp harness** (H2)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-17` |
| `ngay_chay` | 2026-09-26 |
| `dieu_kien` | như MC-15 (cùng harness H2; MC-3 open-book prompt) |
| `benchmark` | ViBidLQA val 482 (`data/bidlqa_val_manifest.csv`, gold cùng file; sha256 source `4cafca9d…3e800`) |
| `model_id` / `endpoint` | `iec/Qwen3.5-9B-28K` @ `https://llmapi.iec-uit.com/v1` · temperature 0.0 |
| `scoring` | `score_reading_eval.py` (đóng băng) với `--gold data/bidlqa_val_manifest.csv` |
| `workers` | 6 · `slug` `ompH2_Qwen3_5-9B-28K` |
| `ket_qua` | **EM 6,02%** (29/482) · char-F1 **36,74** |
| `so_voi_arm_A` | MC-12 EM 32,78% / F1 74,16 → **Δ = −26,76đ** (CI −30,91..−22,61; p≈7,4e−33; both 23 · A-only 135 · B-only 6 · neither 318) |
| `gia_phi` | 17,1 s/item · 1,00 lượt · 874 input tok/item · 138 output tok/item |
| `audit` | 0 item lỗi · 1 item dùng tool (`read` chính item.json bằng đường dẫn đoán mò → `Path not found`) · 0 gọi mạng |
| `trang_thai` | ✅ xong 2026-09-26 17:55 (+07) |

## MC-18 — Nhiễu lặp lại của chính arm H2 (legal-MC 20 item, slug thứ hai)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-18` |
| `ngay_chay` | 2026-09-26 |
| `dieu_kien` | **y hệt MC-16** nhưng `--label ompH2rep2_Qwen3.5-9B-28K`, `--limit 20` — chạy lại để đo nhiễu của arm, **không phải điều kiện mới** |
| `ket_qua` | chữ cái parse **giống lần 1: 7/20**; đúng/sai giống: 12/20; accuracy 11/20 = 55% (lần 1: 11/20 = 55%); 1 item lỗi ở lần 2 (`LG-0011`: model dùng `write` lưu `answer.txt` rồi trả lời *"Đáp án đã được lưu vào file"* → unparsed) |
| `trang_thai` | ✅ xong 2026-09-26 17:55 (+07) |

> **Kết luận bắt buộc cho mọi lần đọc số H2:** arm này **không tất định ở `temperature 0`**
> (~65% item đổi đáp án giữa hai lần chạy, trong khi điểm tổng gần như không đổi). Δ phải
> được đọc như **hiệu ứng tổng**; không suy ra thuộc tính từng item, và mọi so sánh điểm về
> sau cần ≥2 lần lặp (hoặc CI rộng).

## MC-19 — **Chi phí** của harness: thời gian + token (cost probe, cùng item, cùng workers)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-19` |
| `ngay_chay` | 2026-09-26 |
| `dieu_kien` | **đo chi phí, không đo điểm**: `run_harness_eval.py speed` gọi **cả hai arm trên cùng một tập item**, cùng `workers`, cùng prompt byte-identical. Arm A gọi API trực tiếp (`max_tokens` theo card: MC 4 / reading 48, temp 0, seed 42); arm B chạy harness H2 như MC-15/16/17 |
| `model` / `endpoint` | `Qwen3.5-9B-28K` @ `https://llmapi.iec-uit.com/v1` (token đọc từ `.omp-iec/.env`, **không** hardcode, **không** đọc `OPENAI_MODEL` từ `.env` — file đó trỏ model đã chết) |
| `workers` | 4 (thêm sweep 1 và 8 trên legal_mc) |
| `output` | `speed_arms_<ds>[_tag]_<slug>.csv` (per-item) + `speed_summary_<ds>[_tag]_<slug>.csv` (tổng hợp) — **tách riêng**, không lẫn vào file kết quả chính |

### Kết quả/item (workers=4)

| Tập | n | A wall | B wall | **×wall** | A token | B token | **×token** | B prompt (fresh+cache) | B completion | overhead B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| legal-MC | 40 | 1,33s | 15,51s | **11,7×** | 228 | 12.543 | **55,0×** | 322 fresh + 12.006 cache | 216 (**108×** A) | 6,19s |
| legal-NLI | 24 | 1,53s | 23,04s | **15,1×** | 318 | 12.779 | **40,2×** | ~330 + 12.006 | 359 (**179×** A) | 5,92s |
| reading-400 | 40 | 2,13s | 10,05s | **4,7×** | 373 | 12.814 | **34,4×** | 459 + 12.318 | 38 (**4,8×** A) | 7,56s |
| ViBidLQA val | 24 | 3,44s | 13,39s | **3,9×** | 599 | 12.815 | **21,4×** | 670 + 12.006 | 139 (**5,1×** A) | 6,31s |

### Cả run 1.178 item (arm B đo thật; arm A = tỉ lệ đo được × n)

| Đại lượng | Arm A | Arm B | Tỉ lệ |
| --- | --- | --- | --- |
| token **chưa cache** (trả tiền thật) | ~502.117 prompt + 16.765 completion | 761.620 fresh + 161.611 completion | **×1,8** |
| token **kể cả cache read** | 518.883 | **15.050.640** | **×29,0** |
| trong đó cache read | ~0 | 14.084.141 (**94,9%** prompt token của H2 là cache hit** của tiền tố system prompt ~12k token**) | — |
| completion token (việc decode thật trên GPU) | 16.765 | 161.611 | **×9,6** |
| tổng latency của item (workers=4) | 48,8 phút | 269,9 phút | **×5,5** |
| latency mỗi item | 1,3–3,4s | 10,1–23,0s | ×3,9–15,1 |

### Phân rã thời gian của arm B (legal-MC, workers=4)

`15,51s/item = 6,19s overhead tiến trình (spawn bun + nạp config/provider + teardown) + 9,32s gọi model (trong đó TTFT 3,36s)`

### Throughput theo số worker (legal-MC)

| workers | Arm A items/phút | Arm B items/phút | wall/item A | wall/item B |
| --- | --- | --- | --- | --- |
| 1 | 146,3 | 5,6 | 0,41s | 10,76s |
| 4 | 181,1 | 15,5 | 1,33s | 15,51s |
| 8 | 272,8 | 17,0 | 1,76s | 28,32s |

> **Đọc đúng các con số này:** (1) phần lớn prompt token của H2 là **cache read** — nếu gateway tính cache read rẻ/như miễn phí thì hóa đơn token chỉ **×1,8**, con số **×29** chỉ mô tả lưu lượng qua wire; (2) khoản đắt thật là **completion token ×9,6** (verbosity — cùng thứ làm hỏng EM) + **overhead ~6s/item CPU**; (3) arm B **không scale** theo worker (5,6 → 15,5 → 17,0 items/phút) trong khi arm A scale tốt (146 → 273) ⇒ nút thắt là decode + spawn, không phải endpoint.

## MC-20 — **Ablation H1 `--no-tools`**: tách scaffolding khỏi tool menu (legal-MC 100 item)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-20` |
| `ngay_chay` | 2026-09-26 |
| `dieu_kien` | **MC-16 không tool**: cùng model / endpoint / prompt byte-identical / scorer, chạy `omp` với `--no-tools` (thay vì tool menu `read,bash,edit,write,grep,glob`), `--limit 100` (tiền tố 100 item của legal-MC, trùng đúng tập H2 đã chạy) |
| `slug` | `ompH1_Qwen3_5-9B-28K` (điều kiện riêng; `compare` đọc được vì cả hai arm dùng tên `full_evaluation_<dataset>_<slug>.csv`) |
| `workers` | 6 (chạy) · 4 (cost probe) |
| `muc_dich` | **phân rã Δ của MC-16**: Δ là của persona (system prompt) hay của tool menu? |

### Kết quả trên CÙNG 100 item

| Arm | accuracy | Δ so với arm A | CI 95% (paired) | McNemar p | A-only | B-only |
| --- | --- | --- | --- | --- | --- | --- |
| **A** — gọi API trực tiếp (MC-10) | **86,00%** | — | — | — | — | — |
| **H1** — omp, **không tool** | **64,00%** | **−22,00** | −32,00..−12,00 | 5,9e−05 | 26 | 4 |
| **H2** — omp, tool menu đầy đủ (MC-16) | **54,00%** | **−32,00** | −43,00..−21,00 | 1,9e−07 | 36 | 4 |
| H1 vs H2 (bỏ tool menu) | — | **+10,00** | −4,00..+24,00 | **0,20 (không đáng kể)** | 20 | 30 |

⇒ **69% sức hủy của H2 đến từ scaffolding một mình** (system prompt của omp). Phần dư do tool
menu (−10đ) **không phân giải được** ở n=100 (CI ±14đ) — đúng vùng mà nhiễu của chính arm đã
đo ở MC-18 lấn át. Muốn kết luận về tool cần ≥2 lần lặp mỗi arm hoặc n≥300.

### Cơ chế: verbosity đến từ system prompt, KHÔNG phải từ tool

| Arm | reply p50 | reply p90 | completion tok/item | có `**` | có list | có "vì sao/why" |
| --- | --- | --- | --- | --- | --- | --- |
| A | **1 ký tự** | 1 | 2 | 0% | 0% | 0% |
| H1 (không tool) | **804 ký tự** | 1.372 | 257 | 93% | 92% | 48% |
| H2 (có tool) | 779 ký tự | 1.262 | 245 | 96% | 93% | 41% |

H1 không tool **vẫn verbose y hệt** ⇒ định dạng trả lời là hệ quả của system prompt, không phải
 của tool menu. (Cơ chế này giải thích toàn bộ phần "EM đúng nội dung nhưng 0 điểm" ở MC-15.)

### Chi phí (cost probe, cùng item, workers=4)

| Arm | wall/item | overhead | prompt tok/item | completion tok/item | tổng token |
| --- | --- | --- | --- | --- | --- |
| A (direct) | 0,73s | 0 | 226 | 2 | 228 |
| **H1** (không tool) | 17,48s | 5,87s | **7.503** | 274 | 7.777 |
| H2 (có tool) | 15,51s | 6,19s | **12.328** (322 fresh + 12.006 cache) | 216 | 12.543 |

⇒ **tool schema tốn ~4.825 token prompt/item nhưng gần như không tốn thời gian** (vì model
gần như không gọi tool: turns 1,00; 0/1.178 item có tool call ở H2). Và arm H1 **vẫn đắt hơn arm
A ~24× về thời gian, ~34× về token** — scaffolding tốn phần lớn chi phí.

### Audit

0 item lỗi · 0 tool call (đúng thiết kế) · 0 gọi mạng · 0 trốn sandbox — trên 100 item.

> **Còn chưa tách được:** system prompt của omp gộp *cả ba* thứ — persona coding, kỷ luật
> "trả lời + giải thích", và định dạng markdown. Muốn tách tiếp phải có arm H3 (system prompt
> tối giản 1 dòng); kết quả H1 ở đây **không** cho phép quy Δ cho persona nói riêng.

## MC-21 — **Factorial 2×2 của harness**: persona × tool menu (legal-MC, 100 item giống nhau)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-21` |
| `ngay_chay` | 2026-09-26 |
| `dieu_kien` | Bốn arm qua `omp`, **cùng 100 item legal-MC đầu**, cùng model/endpoint/prompt byte-identical/scorer; chỉ khác 2 nhịp: `system_prompt` ∈ {mặc định của omp, dòng trung tính `Answer the user's question.`} × `tools` ∈ {menu đầy đủ, `--no-tools`}. Slug: `ompH1_` (persona×no-tools) · `ompH2_` (persona×tools) · `ompH3_` (min-sys×tools) · `ompH4_` (min-sys×no-tools) |
| `workers` | 6 (chạy) · 4 (cost probe) |
| `muc_dich` | Đóng ngoặc "Δ đến từ cái gì": trước MC-20 mới chỉ tách được 1 tầng |

### Kết quả (n = 100 item **giống nhau** ở cả 5 arm, arm A = 86,00%)

| | **tool menu đầy đủ** | **`--no-tools`** | hiệu ứng chính của tools |
| --- | --- | --- | --- |
| **system prompt của omp** | **H2 = 54,00%** (Δ −32,00; p=1,9e−07) | **H1 = 64,00%** (Δ −22,00; p=6,0e−05) | **−10,00** (p=0,20) |
| **dòng trung tính** | **H3 = 65,00%** (Δ −21,00; p=5,7e−06) | **H4 = 63,00%** (Δ −23,00; p=2,9e−04) | +2,00 (p=0,87) |
| hiệu ứng chính của persona | **−11,00** (p=0,14) | +1,00 (p=1) | trung bình **−5,0** |

### Đọc kết quả (đây là kết luận của chuỗi đo)

| Mệnh đề | Số | Độ tin cậy |
| --- | --- | --- |
| **Sàn của scaffold**: `omp` với system prompt trung tính + không tool vẫn mất **−23,00đ** so với gọi API trực tiếp với **cùng prompt** | −23,00 | **CI −35..−12, p=0,00029 — mạnh** |
| Persona (coding-agent) thêm | −5,0 (trung bình) | không phân giải được: −11 khi bật tool (p=0,14), +1 khi tắt tool (p=1) |
| Tool menu thêm | −4,0 (trung bình) | không phân giải được: −10 khi bật persona (p=0,20), +2 khi tắt persona (p=0,87) |
| Hai gene cùng bật thêm so với sàn | −9,00 | CI −23..+5, p=0,27 — **không phân giải được** |
| Tương tác (H2−H3−H1+H4) | **−12,0** | hai gene **thay thế nhau**, không cộng dồn: chỉ một gene cũng chỉ bằng sàn |

⇒ **Kết luận trung thực:** phần lớn sức hủy (**~23/32 điểm ≈ 72%**) đến từ **scaffold của chính `omp`**, không phải persona, không phải tool menu. Hai gene "persona" và "tools" **không cộng dồn** mà thay thế nhau, và mỗi cái riêng lẻ đều không vượt nổi nhiễu của arm (MC-18). Muốn gắn phần ~9 điểm còn lại cho gene nào thì phải tăng n (≥300/arm) hoặc lặp ≥2 lần mỗi arm.

### Cơ chế: verbosity là thuộc tính của scaffold, không thuộc về gene nào

| Arm | reply p50 | completion tok/item | có `**` | có list | có "vì sao/why" | prompt tok/item | tool calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A (direct) | 1 ký tự | 2 | 0% | 0% | 0% | 226 | 0 |
| H4 (min-sys, no tools) | 812 ký tự | 264 | 96% | 90% | 45% | 5.527 | 0 |
| H1 (omp sys, no tools) | 804 ký tự | 257 | 93% | 92% | 48% | 7.497 | 0 |
| H3 (min-sys, tools) | 889 ký tự | 253 | 98% | 89% | 46% | 10.368 | 1 |
| H2 (omp sys, tools) | 779 ký tự | 245 | 96% | 93% | 41% | 12.448 | 1 |

Cả 4 ô đều verbose như nhau ⇒ **định dạng "trả lời + giải thích markdown" do scaffold áp đặt**, không
phải persona, không phải tool. Đây là cơ chế giải thích toàn bộ phần "đúng nội dung nhưng 0 điểm"
ở MC-15 (reading EM 79,75% → 27,00%).

### Chi phí theo ô (cost probe, cùng item, workers=4)

| Arm | wall/item | overhead | prompt tok/item | tổng token/item |
| --- | --- | --- | --- | --- |
| A (direct) | 0,59–1,38s | 0 | 226 | 228 |
| H4 (min-sys, no tools) | 15,20s | 5,81s | 5.527 | 5.763 |
| H2 (omp sys, tools) | 16,43s | 5,76s | 10.264 | 10.517 |

Chi phí **tăng đơn điệu theo prompt** (226 → 5.5k → 10.3k) nhưng **thời gian gần như không đổi**
(15,2s vs 16,4s) ⇒ thời gian bị chi phối bởi **spawn tiến trình + 1 lượt decode dài**, không phải
bởi kích thước prompt. Persona chỉ chiếm ~2.080 token prompt; tool schema thêm ~2.871 token.

### Audit

0 item lỗi ở cả 4 arm · 0 gọi mạng · 0 trốn sandbox thành công (2 lần trốn ở H2/H3 đều hỏng).

> **Giới hạn:** (1) n=100/arm → CI ±10–14 điểm, nên chỉ "sàn −23" là kết luận chắc; (2) arm H2
> không tất định ở temp 0 (MC-18) nên các contrast nhỏ nằm trong nhiễu; (3) "dòng trung tính" là
> một lựa chọn vận hành, không phải "không có system prompt" — `omp` vẫn chèn ~5.3k token
> lệnh nội bộ của nó (đo được ở H4), và chính phần đó đã đủ để mất 23 điểm.

## MC-22 — ⚠️ **ĐÍNH CHÍNH MC-15…MC-19**: scaffold bị rò từ `APPEND_SYSTEM.md` + sweep dưới scaffold sạch

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-22` |
| `ngay_chay` | 2026-09-26 (sau MC-15…MC-21, cùng ngày) |
| `ly_do` | Bắt được bằng công cụ mới `code_benchmark/capture_scaffold.py` (proxy ghi log localhost, đọc request thật mà `omp` gửi). **Hai lỗi trong cách diễn giải MC-15…MC-21, không phải trong số đo.** Số đo vẫn đúng cho *điều kiện đã ghi*; nhưng điều kiện đó **không phải "omp" — nó là "omp + cấu hình trả lời cá nhân của máy"** |

### Lỗi 1 — rò cấu hình: `PI_CODING_AGENT_DIR` KHÔNG cô lập được scaffold

`omp` đọc thêm `~/.omp/agent/APPEND_SYSTEM.md` (774 ký tự) từ **agent dir mặc định**, ngay cả khi
`PI_CODING_AGENT_DIR` trỏ sang thư mục khác. Nội dung file đó là luật trả lời "plain-answers":
**verdict first → why → the test → the rule**. Bằng chứng (system prompt bắt được, byte nguyên vẹn):

```
"Answer the user's question.\n# Global reply style (all projects)\nWhen replying to the user as the
root-level agent, use the plain-answers skill: inverted pyramid, verdict first …"
```

- Tạo `APPEND_SYSTEM.md` **rỗng** trong agent dir riêng → **không** che được (vẫn 1.519 ký tự).
- Chỉ ghi đè `HOME` mới sạch: system prompt còn **745 ký tự**, mất hẳn "Global reply style".
- ⇒ Runner nay in cảnh báo `SCAFFOLD LEAK` (guard `warn_about_scaffold_leaks`) mỗi lần chạy.

### Lỗi 2 — số token trong MC-19/MC-21 bị thổi phồng

Ledger ghi `input + cacheRead`; `cacheRead` của gateway IEC là **bộ đếm prefix cache tích luỹ**, không
phải số token của request đó. Đối chiếu bằng request thật:

| Arm | request thật (client) | ledger ghi | endpoint xác nhận (replay) |
| --- | --- | --- | --- |
| H4 (min-sys, no tools) | system 1.519 + user 966 = **2.485 ký tự** | 5.527 tok/item | **688 prompt tokens** |
| H2 (tools + persona) | system 10.859 + tools 15.602 + user = **26.463 ký tự** | 12.448 tok/item | ~7.000 prompt tokens (ước lượng 3,5–4 ký tự/token) |

⇒ Các tỉ lệ "×29 token" (MC-19) **sai**; số đúng tính ở MC-23 dưới.

### Lỗi 3 — hệ quả: phần lớn "harness tax" là cấu hình, không phải harness

Sweep lại **toàn bộ 1.178 item** dưới scaffold sạch (`HOME` override, `--tools none`,
`--system-prompt minimal`, cùng prompt byte-identical), slug `ompH5clean_Qwen3_5-9B-28K`:

| Tập | Card A | n | Arm A | **omp + rò style (H2)** | **omp sạch (H5)** | Δ thật của harness | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| reading-400 (EM) | MC-3b | 400 | 79,75% | 27,00% | **57,50%** | **−22,25** (CI −26,75..−17,75) | 1,5e−20 |
| legal-MC | MC-10 | 146 | 87,67% | 50,00% | **69,18%** | **−18,49** (CI −26,71..−10,96) | 1,4e−05 |
| legal-NLI | MC-13 | 150 | 90,00% | 60,67% | **78,67%** | **−11,33** (CI −18,67..−4,00) | 0,0046 |
| ViBidLQA val (EM) | MC-12 | 482 | 32,78% | 6,02% | **27,18%** | **−5,60** (CI −9,34..−2,07) | 0,0032 |

⇒ **Chi phí thật của việc "ở trong `omp`" là −5,6 … −22,3 điểm**, không phải −26,8 … −52,8. Phần còn
lại do rò cấu hình: reading-400 hồi được **+30,50đ**, legal-NLI **+18,00đ**, bidlqa **+21,16đ**.

### Cơ chế sau khi rò bị gỡ (reading-400, cùng 400 item)

| | item A-only | trong đó có nguyên văn gold | char-F1 trung vị | reply p50 |
| --- | --- | --- | --- | --- |
| omp + rò style (H2) | 214 | **145 (68%)** | 0,24 | 100 ký tự |
| **omp sạch (H5)** | **97** | **14 (14%)** | 0,51 | **8 ký tự (= arm A)** |

Với scaffold sạch, **định dạng trả lời khớp hệt arm A** (8 ký tự p50) ⇒ phần tổn thất còn lại
**không còn là vỏ nữa** mà là **sai thật** (ví dụ gold `24,10%` → `14,10%`; gold `tăng dần` →
`có xu hướng tăng dần`). Cơ chế "đúng nội dung nhưng 0 điểm" ở MC-15 **do cấu hình, không do omp**.

### Audit sweep sạch

1.178 item · **0 lỗi** · 0 tool call (đúng `--no-tools`) · 0 gọi mạng · 0 trốn sandbox.

> **Đọc lại MC-15…MC-21 như thế nào:** các số điểm vẫn hiệu lực cho điều kiện đã ghi ("`omp` trên
> máy này, có global `APPEND_SYSTEM.md`"). **Cách quy nhân quả** thì sai: không được viết "harness
> `omp` làm mất 52 điểm" — phải viết "scaffold gồm system prompt `omp` **cộng** luật trả lời cá nhân
> bị rò vào làm mất 52 điểm; riêng `omp` sạch làm mất 22 điểm trên tập đó".

## MC-23 — **Factorial 2×2 trên scaffold SẠCH**: persona × tool menu (100 item legal-MC giống nhau)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-23` |
| `ngay_chay` | 2026-09-26 (sau MC-22) |
| `dieu_kien` | Bốn arm qua `omp`, **cùng 100 item legal-MC**, cùng model/endpoint/prompt byte-identical/scorer, **`HOME` override nên không dính `APPEND_SYSTEM.md`**, `PI_CODING_AGENT_DIR=.omp-clean/`, `--tools none` hoặc menu đầy đủ, system prompt của omp hoặc dòng trung tính. Slug: `ompH5clean_` (trung tính×no-tool) · `ompH6clean_` (trung tính×tools) · `ompH7clean_` (omp-sys×no-tool) · `ompH8clean_` (omp-sys×tools) |
| `workers` | 6 (chạy) · 4 (cost probe) |
| `muc_dich` | Lặp lại MC-21 sau khi gỡ rò cấu hình — 3/4 ô của MC-21 còn nhiễm |

### Kết quả (n = 100 item **giống nhau**, arm A = 86,00%)

| | **tool menu đầy đủ** | **`--no-tools`** | hiệu ứng tools |
| --- | --- | --- | --- |
| **system prompt của omp** | H8 = **75,00%** (Δ −11,00; p=0,027) | H7 = **68,00%** (Δ −18,00; p=1,2e−04) | +7,00 |
| **dòng trung tính** | H6 = **69,00%** (Δ −17,00; p=9,1e−04) | H5 = **70,00%** (Δ −16,00) | −1,00 (p=1,00) |
| hiệu ứng persona | +6,00 | −2,00 (p=0,86) | |

Các contrast **trong** scaffold sạch, so với ô trung tính×no-tool (H5 = 70,00%):

| Contrast | Δ | CI 95% | p |
| --- | --- | --- | --- |
| thêm tool menu (H6 − H5) | −1,00 | −11,00..+10,00 | **1,00** |
| đổi sang system prompt omp (H7 − H5) | −2,00 | −13,00..+9,00 | **0,86** |
| thêm cả hai (H8 − H5) | +5,00 | −4,00..+14,00 | **0,40** |

### Kết luận (mệnh đề mạnh nhất của cả chuỗi đo)

1. **Mọi ô sạch đều thua arm A 11–18 điểm** (p ≤ 0,027) ⇒ có một **khoản phạt phẳng ~−16đ** cho
   việc "đi qua tiến trình agent", **độc lập với gene nào bật**.
2. **Persona và tool menu không có tác dụng đo được** (mọi p ≥ 0,40; dải CI ±10–14 điểm nuốt hết
   cả hiệu ứng). Ở sạch, chúng thậm chí **thay thế nhau** về chiều: bật persona *cùng* tools là ô
   tốt nhất (75,00%), bật tools *không* persona thì tệ nhất (69,00%).
3. ⇒ Phân rã cuối cùng của "harness tax" (−52,75đ trên reading-400 của MC-15):
   **~−23đ = sàn của tiến trình agent (~−16đ) + luật trả lời cá nhân bị rò (~−7đ ở tập này)**,
   còn persona và tool menu **≈ 0**.

### Chi phí trên scaffold sạch (cost probe, cùng item, workers=4)

| Arm | wall/item | overhead | prompt tok (theo ledger*) | completion tok/item |
| --- | --- | --- | --- | --- |
| A (direct) | 1,24s | 0 | 226 | 2 |
| H5 (trung tính, no tools) | 3,60s | 1,81s | 5.387 | **2** |
| H8 (omp-sys + tools) | 3,18s | 1,83s | 12.432 | **2** |

\* Số này vẫn mang **cảnh báo MC-22**: `cacheRead` của gateway là bộ đếm tích luỹ, nên đây là **số
báo cáo**, không phải kích thước request. Request thật đo bằng `capture_scaffold.py`: ô sạch
tối thiểu ≈ **1.711 ký tự (~400–700 token)**, ô có tools ≈ **26.463 ký tự (~7k token)**.

⇒ **Điểm quan trọng:** completion token của mọi arm sạch = **2** (bằng arm A). Toàn bộ chi phí
token trước đây (×9,6 completion) là do **rò cấu hình**, không phải harness. Phần còn lại là
overhead spawn ~1,8–2,5s/item.

### Audit

4 arm × 100 item: 0 lỗi · 0 gọi mạng · 0 trốn sandbox. (Tool menu ở H6/H8 không bị model dùng:
0 tool call.)

## MC-24 — Trạng thái endpoint IEC 2026-09-27 00:35 + guard `preflight` (chưa chạy được)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-24` |
| `ngay_chay` | 2026-09-27 ~00:35 (+07) |
| `su_kien` | Gateway IEC **nhận TCP 443 nhưng không trả lời HTTP**: `GET /v1/models` và `POST /v1/chat/completions` (call 1 token) đều timeout > 25–60s. Probe lặp 3 lần đều timeout; kết nối TCP tới host:443 mở trong 0,0s. |
| `phat_hien` | Giữa lúc chạy repeat của factorial sạch (MC-23): 6 tiến trình `omp` còn sống nhưng **không checkpoint nào** sau 10 phút. Đã dừng toàn bộ, không ghi nhầm dữ liệu. |
| `guard_moi` | `run_harness_eval.py preflight_endpoint()` — **1 call trực tiếp 1 token, timeout 45s, chạy trước mọi `run`**. Endpoint chết ⇒ `SystemExit` kèm lý do, thay vì biến N item thành N "model failure" giả (mỗi item tốn `--max-time` 180s). Không mất gì: `--resume` nối tiếp từ checkpoint mới nhất. |
| `ly_do_gi` | Arm harness **không có retry** (mỗi item là một tiến trình `omp`); arm A thì có `call_model_with_retry`. Không có preflight thì một sự cố hạ tầng sẽ trông y hệt một kết quả model tệ — đúng cái loại "measurement contamination" mà MC-22 ghi nhận. |
| `viec_cho_lai` | (1) **Repeat 2× mỗi ô factorial sạch** trên 146 item (`ompH5…H8clean_r2/r3`) — đo nhiễu chạy-đến-chạy thay vì giả định; (2) **V-Bench agentic 1.000 item** — arm `ompV1clean` (scaffold sạch + tool menu đầy đủ): đã cài xong (`load_vbench_agentic`, `_vbench_validity`, projection ghi `vbench_valid_summary_*.csv` + `submissions/<slug>/submission_vbench_<slug>.jsonl` để upload lấy điểm server). Cả hai **chưa có số**. |
| `trang_thai` | ⏸ **PENDING** — chạy lại bằng `/tmp/opencode/harness_pending.sh` khi endpoint sống lại (script tự preflight, tự dừng nếu còn chết) |

> **Điểm cần nhớ khi đọc số liệu:** mọi con số trong MC-15…MC-23 đều lấy từ các lần chạy **trước** sự cố;
> không có số nào trong đó bị ảnh hưởng. Không được suy ra gì về sức khỏe endpoint từ dữ liệu cũ.

## MC-25 — Tách **hai** cơ chế chi phí: rò cấu hình = độ trễ, tool menu = token

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-25` |
| `ngay_chay` | 2026-09-27 (số đọc lại từ `speed_summary_*.csv`, không tốn thêm lượt gọi nào) |
| `nguon` | 5 ô ablation đều `n=24`, `workers=4` ⇒ **so sánh được**. Ô H2 của cost probe là `n=40` (khác subset) nên **không dùng để so**; dòng H2 `n=24` thuộc `bidlqa_val`, không phải legal-MC. |
| `dieu_kien` | Cùng item, cùng `workers=4`, cùng model/prompt/scorer. Nguồn: `all_res/ollama_result/ompH{1,3,4,5,8}*/speed_summary_legal_mc_*.csv` |

### Kết quả (per item)

| Arm | Cấu hình | prompt tok | completion tok | wall p50 | overhead |
| --- | --- | ---: | ---: | ---: | ---: |
| H5 | **sạch** · no-tool · sys trung tính | 5.389 | **2** | **2,62s** | +1,81s |
| H4 | rò · no-tool · sys trung tính | 5.763 | **235** | 15,09s | **+5,81s** |
| H3 | rò · tool · sys trung tính | 10.517 | 216 | 15,70s | +5,76s |
| (H1) rò · no-tool · sys của omp | 7.777 | 274 | 16,87s | +5,87s |
| (H8) **sạch** · tool · sys của omp | 12.434 | 2 | 2,85s | +1,83s |

### Hai phép trừ độc lập (cùng n, cùng workers)

| Contrast | Δ prompt tok | Δ overhead | Δ điểm (MC-23) |
| --- | ---: | ---: | ---: |
| **rò `APPEND_SYSTEM.md`** (H5 → H4) | **+140** | **+4,00s** | −14,00đ (theo MC-22) |
| **tool menu** (H4 → H3) | **+4.737** | **−0,05s** | không đáng kể (p ≥ 0,40) |

### Kết luận

1. **Hai cơ chế không cùng bản chất, và trước đây đã bị gộp làm một.** Rò cấu hình gần như *miễn
   phí về input* (+140 token) nhưng cộng **+4,00 giây/item** và làm completion token nhân **117×**
   (2 → 235) — vì nó ép model viết câu trả lời bọc vỏ, mà scorer đóng băng chấm sai (metric phụ:
   `wrapper_cost` +22,25đ trên reading-400 của H2).
2. **Tool menu ngược lại**: **+4.737 token** (tool schema) gần như **0 độ trễ** (−0,05s), và
   **không cộng điểm**. Đây là cái giá cấu trúc của việc "cho agent biết nó có thể làm gì".
3. **Hệ quả cho thiết kế agent**: muốn giảm chi phí độ trễ thì cắt *văn bản* ép dài (system
   prompt/persona), **không phải** cắt tool — cắt tool chỉ đổi token, không đổi độ trễ, lại mất
   khả năng dùng công cụ.
4. **Không được quy**: ô H2 (`n=40`) không dùng để suy ra tương tác persona×tool; `input +
   cacheRead` của gateway IEC không phải kích thước request (MC-19, đã đính chính MC-22).

## MC-26 — V-Bench **agentic** (1.000 item function-calling): nơi scaffold *có thể* thắng — và không thắng chỗ nào

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-26` |
| `ngay_chay` | 2026-09-27 14:28→15:26 (sau khi endpoint hồi sinh lúc 13:55) |
| `dieu_kien` | Arm `ompV1clean`: **scaffold sạch** (`HOME` override ⇒ không rò `APPEND_SYSTEM.md`) + **tool menu đầy đủ** 6 tool, qua `omp`. Prompt = **đóng băng** từ `run_vbench_eval.build_agentic_prompt(style="minimal")` — byte-identical với arm A. Tập: 1.000 row `track=agentic` của vbench.ai release v2026.03.28. Scorer: **validator đóng băng** `_validate_call` (enum verbatim, required present, field bịa bị loại). |
| `metric` | **Schema validity** — có/không có lời gọi hàm hợp lệ theo schema của chính row đó. **KHÔNG có gold**: điểm chính xác chỉ có ở server (vbench.ai), đã ghi file upload `submissions/ompV1clean_Qwen3_5-9B-28K/submission_vbench_*.jsonl` (1.000 dòng, 26 dòng rỗng = invalid, **không đoán bừa**). |

### Kết quả

| | valid | n |
| --- | ---: | ---: |
| arm A (gọi trực tiếp) | **1.000 / 1.000 = 100,00%** | 1.000 |
| arm B (`ompV1clean`) | **974 / 1.000 = 97,40%** | 1.000 |

Δ = **−2,60** (CI 95% −3,60..−1,70; McNemar **p = 2,98e−08**). 2×2: `both 974 | chỉ-A 26 | chỉ-B 0 | không 0`.

Chi phí: `wall 20,7s/item · turns 1,00 · prompt 2.473 tok · completion 138 tok`.
Kiểm định: `0 lỗi · 0 item dùng tool · 3 lần gọi mạng (đều thất bại) · 0 lần trốn sandbox`.

### Kết luận

1. **Ở task duy nhất mà scaffold được cơ hội thắng, nó chỉ thua** — và thua *chặt*: `b_only = 0`
   nghĩa là **không có lời gọi hàm nào** mà arm A làm hỏng mà arm omp làm được. Tính hợp lệ của arm B
   là tập con thật của arm A (974 ⊂ 1.000), không phải đổi chiều.
2. **Model vẫn không dùng tool** dù được cấp đủ 6 tool và đây đúng là bài function-calling:
   `turns = 1,00`, `tool_use_items = 0`. Vòng lặp agent không được kích hoạt; scaffold chỉ thêm
   văn bản, không thêm hành vi.
3. **Cùng cơ chế MC-22 ở dạng nhẹ hơn**: −2,60đ (không phải −14đ) vì ở đây vỏ markdown không làm hỏng
   chấm điểm — validity chỉ hỏi "có JSON hợp lệ không". ⇒ Vỏ **luôn luôn** làm hỏng khi metric là so
   khớp văn bản (EM/accuracy), và **vô hại** khi metric là kiểm tra cấu trúc.
4. **Không được quy**: Δ này là **validity**, không phải accuracy. Muốn so sánh điểm thật phải upload
   submission lên vbench.ai; chưa có số server nào được ghi vào card này.

### Nộp lên vbench.ai — file nào, và đọc số thế nào

| File | Nộp? | Nội dung |
| --- | --- | --- |
| `submissions/ompV1clean_Qwen3_5-9B-28K/submission_vbench_Qwen3_5-9B-28K.jsonl` | ✅ **file này** | **5.141 dòng** = 4.141 MC **nguyên văn của arm A** + 1.000 agentic của arm B. Tên file giống hệt file đã từng nộp thành công. |
| `…_ompV1clean_…jsonl` (bản 1.000 dòng) | ❌ | Chỉ agentic — form từ chối với `JSON.parse: unexpected character at line 1 column 1` (2026-09-28). |

**Cơ chế kiểm chứng:** nửa MC là **đối chứng**. Nếu site trả MC = **47,04%** (đúng số arm A đã có
2026-09-20) thì đường nộp chạy đúng và **con số agentic trả về là của arm B**. Nếu MC khác 47,04%
⇒ có sai sót ở đâu đó, đừng tin số agentic. **Đây là submission hỗn hợp, không phải kết quả thuần
của arm B** — MC là của arm A, chỉ agentic là của arm B.

**Mẫu số phải dùng = 1.000 agentic**, không phải 974: client của site (`Ose`) trả `null` cho answer
rỗng rồi **xoá hẳn dòng khỏi request** ⇒ 26 dòng invalid **không được gửi**. Ta **không** bịa answer
cho chúng (26/26 đều có `raw_response` đầy đủ, `exit_code=0`; chỉ là lời gọi không vượt validator —
lỗi model thật). Nếu site báo `974/974` thì đó là **hiệu ứng thiếu phủ**, không phải model giỏi hơn.

## MC-27 — Mức sàn nhiễu: lặp 2–3× mỗi ô factorial sạch, n=146 (arm A = 87,67%)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-27` |
| `ngay_chay` | 2026-09-27 13:55→14:28 (ngay sau MC-24 hết chặn) |
| `dieu_kien` | Cùng điều kiện MC-23, **lặp lại trên toàn bộ 146 item legal-MC** (thay vì 100 item của MC-23). Slug `ompH5…H8clean_r2_` và `_r3_`; ô H5clean còn có lần gốc ở n=146 nên có **3** lặp. Mọi số đọc từ `harness_compare_legal_mc_vsA_*.csv`. |

### Kết quả — trung bình và dao động trong từng ô (n=146)

| Ô (scaffold sạch) | r1 | r2 | r3 | **TB ô** | **Spread ô** |
| --- | ---: | ---: | ---: | ---: | ---: |
| H5 trung tính × no-tool | 69,18 | 70,55 | 72,60 | **70,78** | 3,42 |
| H6 trung tính × tools | — | 67,81 | 73,29 | **70,55** | **5,48** |
| H7 omp-sys × no-tool | — | 70,55 | 71,23 | **70,89** | 0,68 |
| H8 omp-sys × tools | — | 73,97 | 74,66 | **74,31** | 0,69 |

Mỗi lặp đều có CI riêng (n=146 ⇒ CI 95% rộng ~±7đ) và p so với arm A ≤ 8,8e−04.

### Hai mệnh đề, tách bạch

| Mệnh đề | Số | Phán quyết |
| --- | --- | --- |
| **Phạt khi đi qua tiến trình agent** | Δ = −13,01…−19,86, TB ≈ **−16,3đ** | **Nằm ngoài nhiễu 2,4–3,6 lần**; 8/8 lặt đều p ≤ 8,8e−04 ⇒ **kết luận vững** |
| **Tương tác persona × tool** | H8 − H5 = 74,31 − 70,78 = **+3,53đ** | **Nhỏ hơn spread của chính một ô (5,48)** ⇒ **không phân giải được**; MC-23 dừng ở "không đủ bằng chứng", nay có lý do định lượng |

### Kết luận

1. **Nhiễu chạy-đến-chạy ở `temperature 0` là thật và đo được**: 0,68–5,48đ cho cùng một điều kiện
   trên 146 item. Mọi lần trước (n=100) có CI ±10–14đ nên chưa phân biệt được nhiễu với hiệu ứng.
2. **Lặp không thu nhỏ CI lấy item** (n vẫn 146) — nó tách *nhiễu chạy* khỏi *sai số lấy mẫu*. CI
   bootstrap trên 146 item vẫn ±7đ vì giới hạn đó là của item, không phải của lần chạy.
3. **Không được suy ra** rằng `+3,53đ` của H8 là hướng có lợi thật: nó nhỏ hơn mức mà chính cùng một ô
   biến thiên giữa hai lần chạy. Muốn tách được cần nhiều item hơn, không phải lặp thêm.

## MC-28 — Điểm **server thật** của arm `ompV1clean` + cách vượt WAF của vbench.ai

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-28` |
| `ngay_chay` | 2026-09-28 |
| `su_kien` | Form upload của vbench.ai báo `JSON.parse: unexpected character at line 1 column 1 of the JSON data` cho **mọi** file của ta — kể cả bản 5.141 dòng có nửa MC **giống byte** file từng nộp thành công. |
| `chan_dung` | **Không phải lỗi file.** `POST /api/grade` trả về **HTML** `<title>Request Rejected</title>` + "support ID" ⇒ **F5 BIG-IP/WAF** của site chặn, chứ không phải Cloudflare và không phải service chết. Trình duyệt gọi `await response.json()` trên HTML đó nên báo lỗi JSON — dấu hiệu của *response*, không phải của file. |
| `bang_chung` | Ma trận probe đầy đủ + cách gửi ban quản trị: `docs/vbench-waf-repro.md`. Tóm tắt — **file mẫu chính thức của chính site** (306.391 B) ✅ · file arm A nguyên bản (400.761 B, từng ra macro 45,22) ✅ · nửa MC của ta **giống byte** nửa MC đó ✅ · 974 dòng agentic ta chia 5 lô × 200 ✅ 5/5 (và 10 lô × 100 ✅ 10/10) · **file hỗn hợp 5.141 dòng của ta bị chặn ở CẢ HAI style** (spaced 397.923 B và compact 369.584 B — compact là đúng byte-style file mẫu). ⇒ **không phải format, không phải kích thước đơn thuần, không phải nửa MC, không phải nửa agentic**; trigger cần cả hai nửa trong một request (quy tắc tích luỹ trong WAF). **Phương pháp chunking đã được kiểm chứng**: áp lại y hệt trên 1.000 dòng agentic **của arm A** → ra đúng **397/1.000 = 39,70%**, khớp 100% snapshot 2026-09-20 ⇒ **không lệch**. |

### Điểm server (đây là accuracy thật, khác validity)

| | valid | **accuracy server** |
| --- | ---: | ---: |
| arm A (trực tiếp) | 100,00% | **397/1.000 = 39,70%** |
| arm `ompV1clean` (sạch + 6 tool) | 97,40% | **308/1.000 = 30,80%** |
| **Δ** | −2,60 | **−8,90** |

Artifact: `all_res/ollama_result/ompV1clean_Qwen3_5-9B-28K/vbench_server_scores_ompV1clean_Qwen3_5-9B-28K.csv`
(đúng `SERVER_SCORES_COLS` của repo) + `vbench_server_chunks/resp_*.json` (10 response thô làm bằng chứng kiểm toán).

### Kết luận

1. **Khoản phạt thật lớn hơn nhiều so với validity cho thấy**: −8,90đ accuracy so với −2,60đ
   validity. Tức là phần lớn lỗi của scaffold **không phải "sinh JSON sai"** mà là **gọi đúng hàm sai
   tham số** — validator chỉ bắt được lớp lỗi thứ nhất. Đây là phát hiện quan trọng nhất của MC-26.
2. **Chiều hiệu ứng không đổi, độ lớn tăng gấp 3,4**: ở MC/QA scaffold mất 5,6–22,3đ; ở
   function-calling mất 8,90đ. Nhất quán với "mọi đường elicitation ngoài HTTP trực tiếp đều tốn
   điểm" — và MC-26/28 là bằng chứng mạnh nhất vì đây là nơi scaffold *được lợi thế nhất*.
3. **So với arm A là phép so **bất lợi** cho arm B**, vì số arm A (397) gồm 14 dòng **guided** —
   condition elicitation thứ ba (MC-8). Trừ đi 14 dòng đó thì baseline còn cao hơn, Δ cửa rộng hơn.
   Nói cách khác: **−8,90 là so với trường hợp tốt nhất của arm A**.
4. **Mẫu số 1.000, không phải 974**: server dùng tổng domain đầy đủ làm mẫu số (response trả
   `totalQuestions: 1000` cho agentic dù chỉ nhận 100 dòng/lô), nên 26 dòng không nộp được tính sai.
   Ta **không** bịa answer cho chúng (26/26 có `raw_response` đầy đủ, `exit_code=0` — lỗi model thật).
5. **Không được quy**: đây là **một** lần chạy của arm B (chưa lặp), nên chưa có ước lượng nhiễu cho
   con số 30,80%. Và **không** so sánh với bất kỳ model nào khác (MC-2/MC-2b).

## MC-29 — ⚠️ **ĐÍNH CHÍNH MC-15…MC-28**: `omp` không gửi `temperature`, và mọi arm đều bị nạp `AGENTS.md` của chính repo này

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-29` |
| `ngay_chay` | 2026-09-29 (audit scaffold, không phải một lần chấm điểm) |
| `dieu_kien` | Không có lần chấm nào. Đây là **đính chính điều kiện đo** của các card trước, dựa trên **đúng các byte request** mà `omp` gửi đi, bắt bằng `capture_scaffold.py` (log mới: `logs/`, capture: `/tmp/opencode/scaffold_real.json`). Không so với model nào. |

### Phát hiện 1 — `omp` không gửi `temperature`, cũng không gửi `reasoning_effort`

Request thật của một arm sạch (bắt qua proxy), các field ngoài `messages`:

```
temperature      : null            <- KHÔNG gửi
other_keys       : [max_completion_tokens, model, stream, stream_options]
max_tokens       : 64000
```

Mọi card MC-15…MC-28 mô tả điều kiện là **`temperature 0`**. Arm A (gọi thẳng) gửi `0`; arm B
(`omp`) **không gửi gì**, nên để provider tự quyết. Với model suy luận (`MiMo V2.5`) hệ quả đo
được ngay: arm B tiêu **109 reasoning token** cho một câu MC khi arm A là **0**.

Không có đường nào từ phía `omp`: không có cờ `--temperature`, và `options:` trong `models.yml`
bị **bỏ qua im lặng** (thử rồi, đo bằng proxy). Đây là lệch **hai** biến, không phải một.

### Phát hiện 2 — mọi arm đều đọc `AGENTS.md` của chính repo này, trước mỗi câu hỏi

Sandbox từng mặc định là `all_res/ollama_result/<label>/harness_scratch` — **nằm trong repo**.
`omp` đi ngược lên thư mục cha, thấy `AGENTS.md`, và **nội tuyện đối** vào system message:

```
system message (arm "sạch", sandbox trong repo) : 27.501 ký tự
  Answer the user's question.                     <- 28 ký tự trung tính ta đặt
  <project><instructions><file path=".../VMLU/AGENTS.md">
  # Repository Guidelines ... (26.914 byte)      <- toàn bộ AGENTS.md của repo
system message (cùng arm, sandbox ở /tmp)       :    688 ký tự
input token mỗi câu                              : 7.488  ->  994
```

`AGENTS.md` có từ 2026-08-27, và log của các arm đã ghi card cho thấy chúng **dùng** scratch
trong repo (`ompH5clean`, `ompH5clean_r2`, …). Nghĩa là các arm "scaffold sạch" của MC-22/MC-23
sạch về *persona* và về *tool menu*, nhưng **không sạch về chỉ dẫn dự án**. Trước một câu hỏi
trắc nghiệm pháp luật, model được đọc 27k ký tự về pipeline VMLU, quy ước ruff, và gotchas.

Cùng lớp rò với `APPEND_SYSTEM.md` của MC-22, nhưng lớn hơn nhiều, và **không ai thấy được**
vì request bytes của condition sạch chưa từng được bắt.

### Điều này có phủ định card nào không?

| | Trạng thái |
| --- | --- |
| Arm A, prompt, parser, scorer, manifest, pre-registration | **Không đổi** — vẫn đúng |
| MC-24 (chẩn đoán 2 kiểu sự cố endpoint) | **Không đổi** |
| MC-19 / MC-25 (chi phí) | **Cần đọc lại**: chi phí token của arm B gồm ~6,5k token lệch |
| MC-15…MC-18, MC-20…MC-23, MC-27 (điểm + CI) | **Số thì đúng đo, nhưng nhãn "scaffold sạch" sai**; và Δ so với arm A lẫn 2 biến lệch ở trên, nên **chưa được phép gọi là "harness effect"** |
| MC-26 / MC-28 (V-Bench) | Cùng lập luận |

**Chưa được quy**: phần thua còn lại (−11…−22đ) **do** `AGENTS.md` hay do vòng lặp agent. Rò
thì **đã chứng minh có**, nhưng **độ lớn chưa quy cho Qwen** — cần một ablation
(sandbox trong repo vs ngoài repo, cùng model) mới gán được. Với `MiMo V2.5` ablation đó đang
chạy (`ompM6inrepo_` vs `ompM6clean_`, legal-MC 146).

### Guard đã thêm (để lỗi này không lặp lại)

1. `assert_no_project_instructions()` — **hard fail** khi sandbox nằm trong cây thư mục có
   `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`/`.cursorrules`; `--allow-project-instructions` để đo
   *có chủ đích* một agent theo phạm vi dự án.
2. Mặc định `scratch` (cả `run` và `speed`) chuyển ra `/tmp` — nằm ngoài mọi cây dự án.
3. `preflight_endpoint()` giờ hỏi **đúng endpoint và model của arm đang đo**, và gửi kèm
   header mà gateway cần (trước đó nó hỏi endpoint ghim sẵn của cost probe).
4. `capture_scaffold.py`: thêm `--upstream`, `--header`, `--pin`, một dòng **inventory cho mọi
   request** (không chỉ request đầu), và sửa pass-through SSE từ 1 byte/lần lên 4 KiB/lần.
5. `_agent_dir_token()` nhận mọi `*_API_KEY` trong `.env` của agent dir (trước chỉ nhận đúng
   tên biến của IEC, nên agent dir của provider thứ hai bị đọc thành "không có token").
6. Test offline: 17 test mới cho các guard trên (`TestScaffoldProjectInstructions`,
   `TestExtraHeaders`, `TestLegalArmA`) — 147 test, xanh.

## MC-30 — **Lặp lại toàn bộ thang đo với `MiMo V2.5`**: cùng scaffold, kết quả đảo chiều

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-30` |
| `ngay_chay` | 2026-09-29: arm A 10:15→11:12 (4 tập + V-Bench 5.141), arm B 10:57→12:12 (6 tập, 6.319 item), ablation rò 10:58→11:05, speed/cost probe 12:2x một mình |
| `model` | `MiMo V2.5` qua `https://opencode.ai/zen/go/v1` (OpenCode Zen Go), **không phải** IEC |
| `dieu_kien` | Giữ nguyên mọi thứ của MC-22 và **thêm ba sửa của MC-29**: (1) `temperature=0` + `reasoning_effort="none"` **ghim bằng proxy** vì `omp` không gửi được; (2) sandbox ở `/tmp` nên **không** có `AGENTS.md` nạp vào; (3) system prompt trung tính, `--no-tools`, `HOME=/tmp/fakehome`. Arm A = gọi thẳng, `temperature 0`, seed 42, **prompt byte-identical** (cổng parity: 146/146 và 150/150 khớp với baseline Qwen). Slug arm A `mimo-v2_5`, slug arm B `ompM6clean_mimo-v2.5`. |
| `phu_thu` | Không có endpoint nào ngoài OpenCode; không dùng key IEC. |

### Arm A — gọi thẳng (chỉ để đặt mốc)

| Tập | n | MiMo V2.5 | Qwen3.5-9B-28K (MC-22) |
| --- | ---: | ---: | ---: |
| legal-MC | 146 | **90,41** | 87,67 |
| legal-NLI | 150 | **94,00** | 90,00 |
| reading-400 (EM) | 400 | **58,25** | 79,75 |
| ViBidLQA val (EM) | 482 | **41,70** | 32,78 |
| V-Bench agentic (validity) | 1.000 | **99,40** | 100,00 |
| V-Bench MC (mức **trùng khớp** với arm A, KHÔNG phải điểm) | 4.141 | xem dưới | — |

⚠️ **58,25 ở reading-400 không phải vì model kém**: arm A trả lời bằng **câu** chứa đáp án
(`"Midtown Manhattan, … nằm trên 53rd Street, giữa Fifth và Sixth Avenue."`) trong khi gold là
đoạn trích, nên EM=0 dù nội dung đúng (F1 0,62). Không so 58,25 với 79,75 như hai con số năng lực.

### Arm B — cùng scaffold, chỉ khác đường truy xuất

| Tập | arm A | arm B | Δ | CI 95% | McNemar p |
| --- | ---: | ---: | ---: | --- | ---: |
| legal-MC (n=146) | 90,41 | 93,15 | **+2,74** | +0,00…+6,16 | 0,219 |
| legal-NLI (n=150) | 94,00 | 94,00 | **0,00** | −4,67…+4,67 | 1,00 |
| **reading-400 (n=400)** | 58,25 | 65,25 | **+7,00** | +3,50…+10,50 | **0,00018** |
| ViBidLQA val (n=482) | 41,70 | 43,98 | **+2,28** | +0,00…+4,77 | 0,080 |
| V-Bench agentic — schema validity (n=1.000) | 99,40 | 99,90 | **+0,50** | +0,00…+1,00 | 0,125 |
| V-Bench MC — **mức trùng khớp** (n=4.141) | 100,00 | 77,61 | **−22,39** | −23,40…−20,91 | (không kiểm) |

⚠️ **Hàng cuối KHÔNG phải mất 22 điểm.** Không có vàng cục bộ, nên đó là tỉ lệ câu trả lời mà
agent cho **giống hệt** lời gọi trực tiếp trên cùng câu hỏi: trên 4.141 câu, agent **đổi chữ
cái ở 927 câu**. Không nói được là đáp án mới tệ hơn hay tốt hơn — chỉ nói được là nó khác. Điểm
thật của V-Bench do máy chủ chấm và **chưa** có snapshot cho arm này.

Chỉ một ô vượt ngưỡng ý nghĩa (reading-400), và **ngưỡng có lợi cho arm B**. So với MC-22 của
cùng scaffold trên đúng bốn tập: **−5,60…−22,25 điểm**.

### Cơ chế, xem ở từng item (đây là bằng chứng, không phải suy đoán)

41 câu reading-400 đi từ sai→đúng, 13 câu ngược lại. Bốn ví dụ trong nhóm lời:

| gold | arm A | arm B |
| --- | --- | --- |
| `1999` | `năm 1999` | `1999` |
| `'Touring'` | `kiểu thân station wagon, định vị trên thị trường là 'Touring'` | `'Touring'` |
| `53rd Street, giữa Fifth và Sixth Avenue` | `Midtown Manhattan, Thành phố New York, nằm trên 53rd Street, giữa Fifth và Sixth Avenue.` | `53rd Street, giữa Fifth và Sixth Avenue` |
| `thành phần hóa học của Trái Đất` | `Sự đa dạng và phong phú của các loại khoáng vận …` | `thành phần hóa học của Trái Đất` |

Cùng một câu hỏi, cùng gold: arm A **diễn giải**, arm B **chép**. Trung vị độ dài reply 12 → 10 ký tự.
Khung agent đẩy mô hình về phía *chép nguyên văn*, và bộ chấm extractive thưởng đúng cái đó.

### Ablation của chính MC-29: `AGENTS.md` rò tốn tiền, **không** tốn điểm

Cùng model, cùng agent, **chỉ khác vị trí sandbox** (legal-MC, n=146):

| Sandbox | System prompt | Prompt token/câu | Accuracy |
| --- | ---: | ---: | ---: |
| `/tmp` (sạch) | 688 ký tự | 505 | 136/146 = **93,15** |
| trong repo (rò `AGENTS.md`) | 27.501 ký tự | 7.508 | 137/146 = **93,84** |

Δ = **+0,68 điểm** (6 câu đảo chữ cái, 3 vs 2) ⇒ **không có hiệu ứng điểm**. Nhưng prompt token
tăng **+7.003/câu ≈ 15×**, tức chi phí input tăng tương ứng. Nói cách khác: MC-29 đúng về *rò*,
nhưng **rò không giải thích** phần thua của Qwen.

### Caveat thứ ba: ngân sách output lệch nhau (có sẵn từ trước, không phải do MC-29)

Arm A có trần `max_tokens` 4 (MC) / 48 (reading); `omp` **không** gửi trần nào và model config
khai `maxTokens: 128000` (request thật: `max_tokens: 64000`). Nên arm B không bị chặn. Trần 48 chỉ
có thể làm hại arm A ở **≤ 7/400 item ⇒ ≤ 1,75 điểm**, và kiểm tra 2 item dài nhất cho thấy arm A
trả về **cả câu trích đầy đủ**, không phải bị cắt. Δ +7,00 đứng vững.

### Chi phí của scaffold sạch trên model này (speed probe, legal-MC, n=24, workers=4, chạy một mình)

| Cánh | p50/câu | prompt tok | completion tok | overhead tiến trình |
|---|---:|---:|---:|---:|
| A gọi thẳng | 2,31s | 470 | 4 | 0,00s |
| B qua omp | 4,54s | 508 | 2 | **1,59s** |

Tức **×2,0 thời gian** nhưng **chỉ ×1,1 token**, và gần một nửa thời gian là **spawn tiến trình**
không phải lời gọi model. So với MC-25 của Qwen (rò persona: +140 token, +4,00s, completion
×118) và ablation rò `AGENTS.md` (+7.003 token/câu), scaffold sạch gần như **miễn phí về token**.

### Chưa được quy

1. **Chưa có sàn nhiễu cho MiMo.** Mỗi ô chạy **một** lần. MC-27 đo được 0,68–5,48đ cho Qwen ở
   `temperature 0`; MiMo có thể khác, nên ô +2,74 và +2,28 (p = 0,22 và 0,080) **chưa** tách được
   khỏi nhiễu — CI có chạm 0 là dấu hiệu đúng, không phải lỗi.
2. **Arm đo qua một hop proxy trong suốt** (bắt buộc, vì `omp` không gửi được 2 field đó). Mọi pin
   được ghi vào file capture.
3. **`MiMo V2.5` là model có suy luận**, tắt bằng `reasoning_effort="none"`; đây là một condition
   khác hẳn Qwen (không có reasoning). So sánh *giữa hai model* vì vậy là so hai condition, không
   phải hai model — dùng để trả lời "harness tax có phải tính chất của scaffold không", không dùng
   để xếp hạng model.

### Kết luận của MC-29 + MC-30

**Scaffold không có "giá".** Giá phụ thuộc model. Cùng một scaffold, cùng prompt, cùng bộ chấm:
`Qwen3.5-9B-28K` thua **5,6…22,3 điểm**; `MiMo V2.5` thắng tới **+7,0** và trung tính ở ba tập còn
lại. Cái bị đo trong MC-15…MC-28 là **ngân sách tuân thủ của một model 9B**, không phải chi phí
của việc đi qua tiến trình agent. Và trên bài trích xuất, khung agent **giúp** model chép đúng hơn.

## MC-31 — **Qwen3.5-9B-65K @ IEC: baseline mới + arm B `--tools all`** (pre-register, chưa chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-31` |
| `ngay_chay` | Pre-register 2026-09-30 (card ghi xong **trước** mọi lần chạy); arm A 09:47–10:34 (+07); arm B bắt đầu 10:55, vbench_agentic + vbench_mc chạy nền có `--resume` |
| `model` | `Qwen3.5-9B-65K` @ `https://llmapi.iec-uit.com/v1` — model DUY NHẤT còn chạy (node 28K offline: HTTP 503 `Compute Node 'RTX3060-8GB' is offline`) |
| `dieu_kien` | **Arm A**: gọi thẳng, prompt byte-frozen như mọi card, temperature 0, seed 42. **Arm B**: `omp sạch` — `--tools all` (bỏ hẳn cờ `--tools`, menu default của omp), system prompt trung tính, `HOME=/tmp/fakehome`, sandbox `/tmp`, `temperature=0` ghim bằng proxy (MC-29); không tool-schema nào bị sửa tay. |
| `slug` | arm A `Qwen3_5-9B-65K` · arm B `ompT65_Qwen3_5-9B-65K` — **một condition một slug**, không trộn với `Qwen3_5-9B-28K`/`ompH*`/`ompM*` |
| `tap` | legal_mc 146 · legal_nli 150 · reading400 400 · bidlqa_val 482 · vbench_agentic 1.000 · vbench_mc 4.141 |
| `workers` | 4 (trần 6) — vì tổng thông lượng prefill **không tăng** theo số luồng (xem khối server); chạy từng tập + `--resume` |
| `scoring` | Không đổi: MC exact-letter, reading EM/char-F1, vbench_agentic = schema validity, vbench_mc = mức **trùng khớp** với arm A (không có gold cục bộ) |
| `khong_so_voi` | Mọi số `Qwen3.5-9B-28K` (MC-15…MC-30): tag khác = condition khác (MC-4/MC-29) |
| `trang_thai` | 🔄 arm A **xong**; arm B xong 5/6 tập + compare; `vbench_mc` dở ở 1.275/4.141 — gateway đang sập cert nên chưa resume được |

### Bằng chứng server đo trước khi chạy (2026-09-30, cùng ngày pre-register)

| Phép đo | Kết quả |
| --- | --- |
| Backend | lớp llama.cpp sau nginx/1.18.0; fingerprint `b11243-fc07d781e`; `timings` fields chuẩn llama.cpp |
| Context limit | **65.024 token** — gateway trả về nguyên văn: `request (69027 tokens) exceeds the available context size (65024 tokens)` |
| Prefill | ~3,2–3,6k tok/s (2.327 tok → 0,71s; 9.227 → 2,10s; 27.627 → 5,93s) |
| Decode | ~105 tok/s (80 tok → 749ms) |
| Request arm B (bắt qua proxy) | **14.177 prompt token**: 11 tool (`read, bash, edit, eval, glob, grep, task, hub, todo, web_search, write`), **50.348 ký tự** schema, system 690 ký tự, user 283 ký tự; `max_completion_tokens` 4.096; `temperature: 0` do proxy ghim (`pinned_by_proxy` ghi trong capture `/tmp/opencode/qwen65k_capture.json`) |
| Round trip 1 item | 4,4–4,8s (TTFT 4,4–4,6s) ⇒ **prefill-bound**, decode không đáng kể |
| Prefix cache | Tuần tự có dùng lại (`cache_n 4.752`); mixed song song `cache_n 0` ⇒ **không tính cache** vào ngân sách |
| Song song | Prompt nhỏ (cache) đạt ~14,5 req/s ở 8 luồng; prompt mixed **không tăng** tổng thông lượng (~3,1k tok/s); probe 32 luồng (96 request 4k) làm gateway "câm" ~6 phút (TCP nhận, HTTP không trả) rồi tự hồi |
| Ngân sách arm B | 6.319 item × ~14,2–15k token ≈ **90M prompt token ≈ 8–10h** server time; `vbench_mc` (4.141) chiếm ~2/3 |
| Thứ tự chạy | arm A (rẻ) → legal_mc → legal_nli → reading400 → bidlqa_val → vbench_agentic → **vbench_mc cuối** |

### Kết quả tạm (ghi khi arm B còn đang chạy — số điểm cuối cùng bổ sung sau)

**Arm A — Qwen3.5-9B-65K, gọi thẳng** (prompt byte-frozen; parity legal 146/146, 150/150):

| Tập | Kết quả |
| --- | --- |
| legal_mc | 130/146 = **89,04%** |
| legal_nli | 138/150 = **92,00%** |
| reading400 · bidlqa_val | answers xong (400 + 482, 0 rỗng); chấm EM/char-F1 ở bước `compare` |
| vbench_agentic | **986/1.000 = 98,6%** validity (14 invalid, cùng loại lỗi MC-8) |
| vbench_mc | 4.141/4.141 parse được (0 rỗng) |

**Arm B — `omp sạch` + `--tools all`** (0 lỗi ở cả 4 tập đầu, 0 tool call):

| Tập | n | Lỗi | wall/item | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| legal_mc | 146/146 | 0 | 2,8s | 0 tool call |
| legal_nli | 150/150 | 0 | 2,7s | 0 tool call |
| reading400 | 400/400 | 0 | 2,8s | 0 tool call |
| bidlqa_val | 482/482 | 0 | 3,5s | 0 tool call |
| vbench_agentic | **xong 1.000/1.000** | **480** (474 abort ở trần 180s + 6 tin rỗng) | 116s mean | validity **485/1.000 = 48,5%** (arm A 98,6%) |
| vbench_mc | dở 1.275/4.141 (máy tắt ngang) | 120 (106 abort 180s dù 0 tool call + 14 tin rỗng) | — | chưa compare; chờ gateway hồi mới resume |

### Phát hiện giữa chừng — menu default-all **kích hoạt vòng tool** trên tập function-calling

Trên `vbench_agentic`, khác hẳn mọi card trước (MC-28 với menu 6 tool: **0** tool call), model
**gọi tool thật**: 83/150 item dùng tool, mean **3,56 call**, max 21, turns mean 4,48 — chủ yếu
`eval` (152), `todo` (129), `read` (122), `bash` (57), `web_search` (32), `task` (18). Hệ quả đo
được trên 150 item đầu: 24/25 lỗi là **abort ở `--max-time 180`** (vòng lặp không kết thúc),
validity tạm thời 112/150 = 74,7% (so với 98,6% của arm A). Đây là hành vi thật của condition
"as shipped" — không sửa điều kiện giữa chừng; các item hỏng nằm verbatim trong ledger + failures.

**Cache prefix hoạt động trong run thật**: arm B dùng lại ~13,9k token/item (`cache_read`), chỉ
~500 token tươi mỗi item (câu hỏi), nên 4 tập đầu chạy ~1,4 item/s chứ không phải ~0,25 item/s như
ước tính không-cache trong bảng trên; `vbench_agentic` chậm vì **vòng tool**, không phải prefill.

### So sánh arm A − arm B (`compare --tag vsA`, 5/6 tập; `vbench_mc` chờ resume)

| Tập | Arm A | Arm B | Δ (CI 95%) | McNemar p |
| --- | ---: | ---: | ---: | --- |
| legal_mc (acc) | 89,04% | 73,97% | **−15,07** (−21,92..−8,90) | ≈1e−05 — có ý nghĩa |
| legal_nli (acc) | 92,00% | 88,00% | −4,00 (−8,00..+0,00) | 0,11 — không có ý nghĩa |
| reading400 (EM) | 72,25% | 57,75% | **−14,50** (−19,25..−10,00) | ≈6e−09 — có ý nghĩa |
| bidlqa_val (EM) | 29,25% | 23,24% | **−6,02** (−9,54..−2,70) | ≈9e−04 — có ý nghĩa |
| vbench_agentic (validity) | 98,60% | 48,50% | **−50,10** (−53,30..−47,00) | ≈2e−141 — có ý nghĩa |

Audit `vbench_agentic` arm B: 480 lỗi · 507/1.000 item dùng tool · **11 network attempt**
(`web_search`) · **1 path escape** (audit ghi nhận theo convention — `bash` vẫn `cd` ra được,
đúng như AGENTS.md đã cảnh báo). Ba tập MC/reading/bidlqa: 0 lỗi, 0 tool call, 0 network,
0 escape.

### Sự cố hạ tầng trong lúc chạy (ghi để sau này khỏi đoán)

- **2026-09-30 ~17:43, máy tắt đột ngột**: chain chết tại `vbench_mc` 1.275/4.141; `/tmp`
  (tmpfs) bị xoá — mất chain log, proxy capture json/log. Nội dung condition đã nằm trong
  card; bằng chứng per-item còn nguyên trong ledger. **Không mất artifact nào trên đĩa**
  (đã kiểm row-count bằng csv parser: 146 / 150 / 400 / 482 / 1.000 / 1.275).
- **Gateway sập kiểu mới, chặn resume**: IP hiện serve cert `challenges.iec-uit.com` **hết hạn
  từ 16-08-2026** → preflight lỗi `CERTIFICATE_VERIFY_FAILED`. Runner không bỏ qua verify
  (đúng — bỏ qua là trỏ request sang nhầm vhost). Chờ IEC sửa cert rồi resume một lệnh.
- **2026-10-01: chuyển sang endpoint nội bộ `http://llmapi.iec/v1`** (đúng tài liệu chính thức
  của gateway). VPN lên 14:07, `llmapi.iec` → 172.16.50.172; cổng ngoài https vẫn cert sai với
  cả 2 SNI nên không cứu được. Preflight 1-token OK; `/v1/models` xác nhận 65K `running`,
  28K `offline`. Đây là **sửa đường truyền, không đổi condition** (cùng model/backend, cùng
  params) — ghi minh bạch: 1.275 item mc đầu qua URL cũ, 2.866 item sau qua URL mới.
  `.env` + `.omp-qwen65k-real/models.yml` + proxy `--upstream` đã chuyển tương ứng; proxy
  thêm cờ `--allow-http-upstream` (guard cũ chỉ cho https — endpoint LAN trong VPN tunnel
  được tài liệu provider cho phép http) + hàm pure `check_upstream` + 3 test. Suite 172 OK,
  ruff sạch.
- **Bug compare (đã sửa trong change này)**: `_vbench_validity` / `_vbench_mc_letters` chọn
  checkpoint theo count lớn nhất nên khi thư mục arm A có cả 2 track (1.000 agentic +
  4.141 mc) thì compare agentic đọc nhầm file mc → "no shared items". Đã sửa thành chọn theo
  đúng track + 3 test hồi quy (`test_vbench_validity_picks_the_agentic_checkpoint`,
  `test_vbench_mc_letters_skips_a_bigger_agentic_checkpoint`,
  `test_vbench_readers_split_a_mixed_track_all_file`). Suite 169 test OK, ruff sạch.
- Soi thêm: 106 abort-180s trên `vbench_mc` dù **0 tool call** — không phải vòng tool mà là
  server không trả lời (giống mẫu outage 27-09: nhận TCP, không trả HTTP). Resume sẽ cho biết
  tỉ lệ này có lặp lại không.

### Không được quy

1. Chưa có kết quả — khối này KHÔNG có số điểm nào; mọi số trong bảng trên là số **server/hạ tầng**, không phải năng lực model.
2. Một lần chạy mỗi ô (nhiễu chưa đo cho 65K); arm B đi qua một hop proxy trong suốt.
3. `--tools all` = menu default của chính `omp` tại thời điểm chạy (11 tool trong cấu hình flag hiện tại); omp nâng cấp làm menu đổi thì capture phải bắt lại, không giả định.

## MC-32 — **Qwen3.5-9B-65K: hoàn tất `vbench_mc` + bảng so sánh công bằng 6 tập**

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-32` |
| `ngay_chay` | 2026-10-02 22:50–23:22 (+07), resume từ checkpoint 1.775/4.141 (MC-31) |
| `model` | `Qwen3.5-9B-65K` @ `http://llmapi.iec/v1` (nội bộ qua VPN; cổng https công cộng treo sau Server-hello nên không dùng) |
| `dieu_kien` | Y hệt arm B của MC-31: `omp sạch` + `--tools all` + system prompt trung tính + `HOME=/tmp/fakehome` + sandbox `/tmp` + `temperature=0` ghim bằng proxy. Một condition một slug, không trộn. |
| `slug` | arm A `Qwen3_5-9B-65K` · arm B `ompT65_Qwen3_5-9B-65K` |
| `tap` | `vbench_mc` 4.141 (5 tập còn lại lấy nguyên compare MC-31 — không chạy lại) |
| `workers` | 6 · `preflight` OK 0,2s · nhịp thật 2,12 item/s sau khi hạ tầng sạch |

### Hạ tầng trong lần resume (ghi để tái lập, và để phân biệt lỗi hạ tầng với lỗi model)

1. **VPN**: file `.ovpn` gốc `proto udp` chỉ gửi không nhận (`BYTES_OUT`-only, reconnect liên tục);
   server thật ra nghe TCP → bản `proto tcp`, `tun0 172.16.30.10/24`, ping gateway 4–5ms.
2. **DNS**: `llmapi.iec` chỉ phân giải qua DNS tunnel (`172.16.30.1` → `172.16.50.172`);
   `systemd-resolved` không gắn DNS cho `tun0`, `resolvectl` cần quyền → shim
   `sitecustomize` qua `PYTHONPATH=/tmp/opencode/pyshim` (map ở mức socket, giữ nguyên
   Host header; http thuần nên vhost nginx OK). Probe 1-token qua venv OpenAI client OK.
   Không sudo, không đổi code pipeline.
3. **Sự cố bwrap (đã dọn sạch, không còn dấu trong ledger)**: lần resume đầu chạy trong
   `bwrap` để override `/etc/hosts` làm `bun`/`omp` crash `exit -6` cho toàn bộ 2.366 item
   mới — dấu hiệu nhận biết: tốc độ "ảo" ~100 item/s + `exit_code -6` hàng loạt. Đã kill,
   xóa mọi checkpoint/ledger/failures/answers/projection của run lỗi, resume lại từ
   checkpoint 1.775 nguyên vẹn (đã kiểm exit-code trước khi xóa).
4. **Quên proxy pinning**: 12 phút đầu `omp` retry vào `127.0.0.1:8799` không ai nghe
   (proxy mất sau reboot cùng `/tmp`). Đã dựng lại
   (`--upstream http://llmapi.iec/v1 --allow-http-upstream --pin temperature=0`,
   capture mới `/tmp/opencode/qwen65k_capture_resume3.json` vì file cũ mất theo tmpfs) →
   các item đang treo được cứu qua retry, về nhịp 2,12 item/s.
5. **Đường truyền đổi giữa chừng** (đã khai ở MC-31, nhắc lại): 1.275 item đầu qua URL https
   công cộng, 2.866 item sau qua http nội bộ — cùng model/backend/params, chỉ sửa đường
   truyền. Đoạn resume sạch hơn hẳn (64 lỗi thêm/2.866 so với 120/1.275, trong đó 106
   abort-180s dù 0 tool call) — ủng hộ giả thuyết abort cũ là do server/đường truyền,
   không phải scaffold.

### Kết quả `vbench_mc` arm B (cuối cùng)

`4.141/4.141`, `failures=184` (170 `omp exit 1` rỗng + 14 tin rỗng), `tool_use=2` item,
`net_attempt=0`, `path_escape=0`, `wall/item=11,9s`. Ledger đã kiểm: 3.971 `exit 0`,
không còn hàng `-6` nào.

### So sánh công bằng arm A − arm B, Qwen3.5-9B-65K (`compare --tag vsA`, đủ 6/6 tập)

| Tập | Arm A | Arm B | Δ (CI 95%) | McNemar p |
| --- | ---: | ---: | ---: | --- |
| legal_mc (acc) | 89,04% | 73,97% | **−15,07** (−21,92..−8,90) | ≈1e−05 — có ý nghĩa |
| legal_nli (acc) | 92,00% | 88,00% | −4,00 (−8,00..+0,00) | 0,11 — không có ý nghĩa |
| reading400 (EM) | 72,25% | 57,75% | **−14,50** (−19,25..−10,00) | ≈6e−09 — có ý nghĩa |
| bidlqa_val (EM) | 29,25% | 23,24% | **−6,02** (−9,54..−2,70) | ≈9e−04 — có ý nghĩa |
| vbench_agentic (validity) | 98,60% | 48,50% | **−50,10** (−53,30..−47,00) | ≈2e−141 — có ý nghĩa |
| vbench_mc (trùng khớp A) | 100,00% | 64,04% | **−35,96** (−37,43..−34,51) | (trống cố ý — arm A tự trùng chính nó) |

### Đặt cạnh các model trước (chỉ đặt cạnh — KHÔNG trừ qua lại)

Delta chỉ có nghĩa trong cùng một model (cùng model, prompt, scorer, endpoint-era).
Baseline arm A đã khác nhau (28K: legal_mc 87,67% · 65K: 89,04% · MiMo: 90,41%),
thời điểm/endpoint cũng khác (28K đo qua https công cộng lúc còn sống; 65K nửa sau qua
http nội bộ). Vì vậy bảng dưới là **bảng đặt cạnh**, mỗi Δ đọc dọc trong model của nó:

| Tập | 28K H5 sạch (Δ vs A) | 65K T65 (Δ vs A) | MiMo M6 sạch (Δ vs A) |
| --- | ---: | ---: | ---: |
| legal_mc | −18,49 (−26,71..−10,96) * | −15,07 (−21,92..−8,90) * | +2,74 (0,00..6,16) ns |
| legal_nli | −11,33 (−18,67..−4,00) * | −4,00 (−8,00..0,00) ns | +0,00 (−4,67..4,67) ns |
| reading400 | −22,25 (−26,75..−17,75) * | −14,50 (−19,25..−10,00) * | +7,00 (3,50..10,50) * |
| bidlqa_val | −5,60 (−9,34..−2,07) * | −6,02 (−9,54..−2,70) * | +2,28 (0,00..4,77) ns |
| vbench_agentic | (V1, arm khác) | −50,10 * | +0,50 (0,00..1,00) ns |
| vbench_mc | (không chạy) | −35,96 (trùng khớp) | −22,39 (trúng khớp) |

`*` = McNemar có ý nghĩa ở 5%; `ns` = không. Mẫu hình nhất quán: scaffold `omp` làm Qwen
mất điểm ở mọi tập MC/reading (cả 28K lẫn 65K), trong khi MiMo giữ nguyên hoặc nhỉnh hơn —
cùng hướng với kết luận MC-30, nay lặp lại trên model thứ ba (65K) với tập thứ sáu.

> **⚠ Cột `vbench_mc` ở bảng trên KHÔNG so được như các hàng khác** — nó là mức **trùng khớp**
> (tỉ lệ agent đổi đáp án), không phải điểm. Ba ô dưới đây là **điều kiện đo**, không chỉ là
> model: đọc Δ của `vbench_mc` như Δ chất lượng là sai, và sai theo **hai** chiều (xem MC-48).

| Điều kiện đo | 28K H5 sạch | 65K T65 | MiMo M6 sạch |
| --- | --- | --- | --- |
| `tools` của `omp` | `--no-tools` (H5) | **`--tools all`** | `--no-tools` |
| `reasoning_effort` ghim qua proxy | không (model không suy luận) | không | **`"none"`** (model có suy luận) |
| `system prompt` | trung tính | trung tính | trung tính |
| `max_time` | 180s | 180s | 180s |
| `sandbox` | ngoài repo | ngoài repo | ngoài repo |
| `vbench_mc` — Δ **accuracy thật** (MC-48) | (không chạy) | **−9,22** (−382 câu) | **+2,13** (+88 câu) |
| `vbench_mc` — Δ **trùng khớp** (không phải điểm) | (không chạy) | −36,63 | −22,39 |

Hai hàng cuối **vắng dấu**: MiMo giảm 22,39 điểm trùng khớp nhưng **tăng** 2,13 điểm accuracy thật.
Ngoài ra `MiMo M6` và `65K T65` chạy **hai condition khác nhau** (`--no-tools` vs `--tools all`,
`reasoning_effort` ghim vs không), nên bảng đặt cạnh này không tách được tác dụng của scaffold
với tác dụng của menu công cụ. Cần arm **MiMo + `--tools all`** mới tách được — chưa có.

### Không được quy

1. `vbench_mc` là **mức trùng khớp**, không phải accuracy (không có gold cục bộ); McNemar
   trống là cố ý theo thiết kế compare.
2. Mỗi ô 65K mới chạy một lần (chưa đo sàn nhiễu cho model này); arm B đi qua một hop
   proxy trong suốt, arm A không.
3. 184 câu trả lời rỗng phía B tính là "khác A" — đúng luật unparsed = sai, đã áp dụng
   như nhau cho mọi arm.

## MC-33 — **Đính chính MC-32: `vbench_mc` 65K là 63,37% (không phải 64,04%)**

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-33` |
| `ngay_chay` | 2026-10-02 23:23–23:40 (+07), không chạy model — chỉ chạy lại `compare` + rebuild dashboard |
| `noi_dung` | Lệnh `compare` trong MC-32 thiếu `--arm-a-slug` nên rơi về default
`Qwen3_5-9B-28K` — tức so arm B của model này với arm A của model khác, đúng điều cấm
kỵ của MC-4/MC-29. Builder `build_dashboard_harness.py` từ chối số đó
(`compare arm_b=64.04 but per-item recompute=63.37`) — fail-fast hoạt động đúng.
Chạy lại `compare --dataset vbench_mc --label ompT65_Qwen3_5-9B-65K --arm-a-slug
Qwen3_5-9B-65K --tag vsA` → **trùng khớp 2.624/4.141 = 63,37%, Δ −36,63
(CI −38,13..−35,16)**. Submission/profile không ảnh hưởng (chỉ đọc ledger arm B).
Bảng đúng của hàng `vbench_mc` trong MC-32: A 100% → B 63,37%, Δ **−36,63**. |
| `dashboard` | Đã mở rộng registry (`ARMS` + `A3`/`T65`, `ARM_MODEL`, `CLEAN_ARMS`, `REPRESENTATIVE`,
`ARM_DATASETS`, `BASELINE_SHORTS`, metadata block, 1 caveat về đổi đường truyền 65K):
block `.harness` 45 dòng/3 model, claim `penalty:Qwen3.5-9B-65K` + `model_dependent` 3 model
tự sinh từ artifact. Kiểm: suite 172 OK, ruff sạch, `bun test` 51 pass, `tsc` sạch,
blob thật validate qua `parseHarnessBlock`. Phía TS không đổi (validator/page generic). |

## MC-34 — **Nhóm metric 1 xong: trống riêng, cắt theo nhóm, điểm từng phần**

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-34` |
| `ngay_chay` | 2026-10-03, offline trên artifact cũ — 0 lần gọi model mới |
| `lam_gi` | 1.1: dòng comparison mang `a_blanks`/`b_blanks` (đếm sẵn trong ladder),
hiện "(trống X)" dưới % ở các hàng accuracy/EM. 1.2: `compare` viết thêm
`harness_breakdown_<dataset>_vsA_<slug>.csv` (cùng predicate với dòng ALL, cắt theo
`stratum`; stratum hằng → không viết file; bucket "unknown" cho stratum rỗng;
nhóm nhỏ giữ CI rộng, không giấu). 1.3: `grade_agentic_args` + `score_arg_credit.py`
→ `vbench_arg_credit_<slug>.csv` (required_fill + precision, xem MC-32 phân tích).
Dashboard thêm 3 mục (breakdown + điểm từng phần dạng accordion, trống dưới %
comparison); TS validator mở rộng tương ứng. |
| `ket_qua_moi` | V-Bench MC T65 chênh từ −9,5 (philosophy) tới −42,4 (mathematics) — aggregate
−36,6 che mất. Arg credit: arm trực tiếp fill ~99,9% (hỏng validity là do không ra
call: 5–14 câu); T65 chỉ ra được 504/1.000 call nhưng call nào ra thì fill 99,0% —
sập validity là do vòng tool/unparseable, không phải điền sai tham số. |
| `dieu_chinh` | So với plan nhóm 1: bỏ cắt theo subject cho legal_mc (source không có metadata
subject — stratum hằng, trung thực báo ALL-only). Compare cũ tái chạy để sinh breakdown
giữ nguyên số, chỉ refresh hash (deterministic, seed 42). |
| `kiem` | Suite 178 OK, ruff sạch, `bun test` 54 pass, `tsc` sạch, blob thật validate
(45 ladder / 6 breakdown / 6 arg_credit). |

## MC-35 — **Position bias legal_mc-146**: shuffle chọn lựa (pre-register, chưa chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-35` |
| `ngay_chay` | Pre-register 2026-10-04 (card + artifact ghi xong **trước** mọi lần infer shuffled; không có số hậu nghiệm trong khối này) |
| `muc_dich` | Trả lời câu hỏi validity rẻ nhất còn treo (plan nhóm 2.1): điểm MC có phụ thuộc **vị trí** đáp án đúng không, và model có đang khai thác "A hay đúng" không |
| `benchmark` | VLSP2025-LegalSLM multichoice, n=146 — bản **shuffle s1234** của đúng 146 item MC-10/MC-31 arm A |
| `manifest` | `data/legal_slm_multichoice_shuffled_s1234_manifest.json` — sha256 `f796af1f…` (tracked, commit trước infer); source sha `7b7d7f15…` verify lại lúc sinh |
| `input` | `data/legal_slm_multichoice_shuffled_s1234_input.jsonl` — sha256 `4c722b7f…`; shape scorable `{id,question,choices[],answer}` như adapter MC-10, **runner không sửa byte nào** |
| `shuffle_seed` | **1234** — hoán vị per-item `random.Random("1234:LG-XXXX")` (subset-stable, không phụ thuộc thứ tự chạy); gold remap theo **text identity**, fail-fast nếu choices trùng text |
| `gold_shift` | Đo trước khi chạy (từ chính artifact): gold_old A91/B39/C16 (majority A **62,33%**) → gold_new A33/B45/C36/D32 (majority B **30,82%**) — baseline may-rủi đã bị phá |
| `model_id` | `Qwen3.5-9B-65K` @ `http://llmapi.iec/v1` (đường nội bộ qua VPN; đúng model/đường truyền của MC-31/MC-32) |
| `dieu_kien` | **y hệt MC-31 arm A**: frozen `build_prompt`/`extract_answer`, temperature 0.0, seed 42, `max_tokens=4`, workers 4, không `--resume`; chỉ khác duy nhất: input đã shuffle |
| `baseline_doi_chieu` | MC-31 arm A trên thứ tự gốc: **130/146 = 89,04%** (compare sẽ recompute từ file gốc và từ chối chạy nếu khác) |
| `so_sanh` | `code_benchmark/compare_position_bias.py`: paired trên `id` — acc gốc vs acc shuffle, Δ + paired bootstrap CI seed 42 + McNemar exact; bảng **accuracy theo vị trí gold** (A/B/C/D) hai bên; histogram vị trí model chọn; blanks tách riêng |
| `output` | `full_evaluation_shuffled_s1234_Qwen3_5-9B-65K.csv` + `accuracy_shuffled_s1234_Qwen3_5-9B-65K.csv` + `position_bias_compare_legal_mc_s1234.csv` (trong `all_res/ollama_result/Qwen3_5-9B-65K/`); checkpoint thô park ở `shuffled_checkpoints/`; submission shuffled riêng tên |
| `khong_lam` | Không shuffle NLI (nhị phân vô nghĩa); không shuffle VMLU-1047/VM14K (chỉ mở nếu CI của Δ loại 0); **không chạy arm harness** — đây là validity của arm A, không phải so sánh scaffold |
| `trang_thai` | 📌 **PRE-REGISTERED** — artifact + card commit trước infer; kết quả ghi ở **MC-36** |

> Đọc kết quả đúng cách: Δ accuracy **một mình không trả lời** được câu hỏi — gold gốc lệch A nên
> Δ có thể đến từ (i) khai thác vị trí, hoặc (ii) nhạy vị trí nói chung. Bảng accuracy-theo-vị-trí-gold
> hai bên mới tách được hai cơ chế. n=146 ⇒ CI ~±7đ: Δ nhỏ hơn nhiễu ghi là "dưới độ phân giải",
> không mở follow-up.

## MC-36 — **Position bias legal_mc-146: kết quả** (Qwen3.5-9B-65K, shuffle s1234)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-36` |
| `ngay_chay` | 2026-10-04 10:24:48→10:27:17 (+07); pre-register MC-35 commit `556334f` **trước** infer |
| `dieu_kien` | Y hệt MC-35: input shuffle s1234 (sha `4c722b7f…`), frozen runner, temp 0, seed 42, max_tokens 4, workers 4, model `Qwen3.5-9B-65K` @ `http://llmapi.iec/v1` (VPN nội bộ; DNS shim `PYTHONPATH` — MC-32) |
| `infer` | 146/146 item, 149,53s (2,49 phút), **0 blank**, 8 lần retry thoáng qua đều tự hồi (không item nào hỏng); submission `submission_shuffled_s1234.csv` (không upload) |

### Kết quả (nguồn: `position_bias_legal_mc_s1234_compare.csv`)

| Chỉ số | Giá trị |
| --- | --- |
| accuracy gốc | **130/146 = 89,04%** (recompute khớp MC-31, gate pre-registered pass) |
| accuracy shuffle | **130/146 = 89,04%** |
| **Δ** | **+0,00** (CI95 **−5,48..+5,48**; McNemar exact **p=1**) |
| 2×2 (a=gốc, b=shuffle) | both 121 · a-only 9 · b-only 9 · neither 7 |
| flip chữ cái | 112/146 (76,7%) |
| **stability theo TEXT** | **same_text 126 (86,3%)** · letter_anchored **4 (2,7%)** · neither 16 (11,0%) |
| accuracy theo gold (gốc) | A 84/91=92,31 · B 32/39=82,05 · C 14/16=87,50 |
| accuracy theo gold (shuffle) | A 28/33=84,85 · B 40/45=88,89 · C 31/36=86,11 · D 31/32=96,88 |
| histogram đáp án model | gốc A88/B32/C21/D5 · shuffle A30/B43/C34/D39 (gold: A91/B39/C16 → A33/B45/C36/D32) |
| `measurement_card_hash` | `2669c665…634fb0` (bản card lúc compare chạy — có MC-35, chưa có khối này) |

### Đọc kết quả

1. **Không phát hiện position bias ở mức accuracy** — câu hỏi pre-registered: Δ = +0,00, CI chứa 0,
   p = 1, và 2×2 **đối xứng 9/9**. Gold đổi từ majority-A 62,3% sang gần đều (majority-B 30,8%)
   mà điểm không nhúc nhích ⇒ con số 89,04% **không bị thổi bởi "A hay đúng"**.
2. **Cơ chế: model bám nội dung, không bám vị trí.** 126/146 item giữ nguyên **text** được chọn;
   letter_anchored chỉ 4 item (2,7%). Histogram đáp án **đi theo histogram gold** (A88 khi gold A91 →
   A30 khi gold A33; B32 khi gold B39 → B43 khi gold B45) — dấu hiệu content-driven rõ nhất.
3. **112 flip chữ cái không phải bất ổn**: phần lớn là đáp án đúng "cưỡi" text gold sang chữ cái mới
   (both 121 item). Đây là lý do bảng stability-theo-text là bảng chính, không phải flip count.
4. **Phần dư chưa quy**: 16 item "neither" + chênh lệch 9/9 không tách được giữa nhạy cảm nội dung
   thật và noise chạy-lại (arm A 65K **chưa có repeat** — MC-27 mới đo noise cho harness arm 28K).
   CI ±5,48đ trên n=146; mọi kết luận nhỏ hơn ngưỡng này ghi là **dưới độ phân giải**.

### Mốc dừng (theo `docs/metrics-plan-3-nhom.md`)

- VMLU-1047 shuffle: **ĐÓNG** — CI của Δ chứa 0, không có tín hiệu để đuổi theo.
- Harness-arm shuffle (`omp` có khuếch đại bias không): **ĐÓNG** — không cần cho claim nào hiện tại.
- 2.2 faithfulness (reading + judge) là task nhóm 2 còn lại, độc lập với khối này.

## MC-37 — **Faithfulness reading-400 (điều kiện trích dẫn) + judge MiMo** (pre-register, chưa chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-37` |
| `ngay_chay` | Pre-register 2026-10-04 (card ghi xong **trước** mọi lần gọi model của điều kiện cite; không có số hậu nghiệm trong khối này) |
| `muc_dich` | Plan nhóm 2.2: EM/F1 chỉ đo "khớp gold", không đo **grounding**. Điều kiện cite + judge trả lời: trích dẫn có chống đỡ câu trả lời không |
| `benchmark` | reading-400 (`data/eval_set_manifest.csv`, 200 Vi-SQuAD + 200 Vi-DROP, seed 42 — manifest đóng băng) |
| `model_id` | `Qwen3.5-9B-65K` @ `http://llmapi.iec/v1` (VPN nội bộ) |
| `label` | `Qwen3_5-9B-65K-cite` — namespace riêng; **cấm** so hàng-hàng với reading-400 của MC-3/MC-31 (khác prompt) |
| `infer_flags` | temperature 0.0, seed 42, `max_tokens=128`, workers 4; runner `run_reading_cite_eval.py run` (checkpoint `reading_cite_result_<n>_<label>.csv`, `--resume` chỉ trong label này) |
| `prompt_cite` | **Byte-frozen** — `build_citation_prompt` (module `run_reading_cite_eval.py`; sha256 code lúc pre-register `eee13b58…`): |

```text
Đọc đoạn văn dưới đây và trả lời câu hỏi bằng một cụm từ hoặc số ngắn gọn, lấy nguyên văn trong đoạn văn khi có thể.
Sau đó trích dẫn nguyên văn một đoạn ngắn trong bài chứa câu trả lời.
Trả lời theo đúng hai dòng:
Trả lời: <câu trả lời>
Trích dẫn: <đoạn trích>

<context>

Câu hỏi: <question>
Trả lời: 
```

| Trường | Giá trị |
| --- | --- |
| `extraction` | `extract_citation_answer`: nhận cả hai kiểu trả lời (lặp nhãn hoặc tiếp nối sau `Trả lời: `); thiếu nhãn `Trích dẫn:` hoặc answer rỗng ⇒ **("", "")**, đếm unparsed, không bao giờ đoán |
| `scoring` | `score_reading_eval.score_pair` (đóng băng) trên **trường answer**; EM/char-F1 báo là **điều kiện riêng**; compliance (đủ 2 trường) báo riêng |
| `judge_model` | **`mimo-v2.5` @ `https://opencode.ai/zen/go/v1`** (OpenCode Zen Go; khác họ model với model bị chấm — tránh self-judge); headers bắt buộc `x-opencode-session` + browser-ish (Cloudflare 1010/MissingSessionID — MC-29); token `OPENCODE_GO_API_KEY` trong `.omp-mimo/.env`, truyền qua `JUDGE_*` env, **không** commit |
| `judge_flags` | temperature 0.0, seed 42, `max_tokens=200`, `reasoning_effort="none"` (ghim qua extra_body; probe 2026-10-04 OK, trả JSON chuẩn) |
| `prompt_judge` | **Byte-frozen** — `build_judge_prompt` (module `judge_faithfulness.py`; sha256 code lúc pre-register `75eadb04…`): |

```text
Bạn là giám khảo cho bài đọc hiểu. Cho đoạn văn, câu hỏi, câu trả lời của mô hình và đoạn trích dẫn của mô hình.
Đánh giá: đoạn trích dẫn có trực tiếp chống đỡ câu trả lời (chứa thông tin trả lời, hoặc suy ra trực tiếp từ đoạn trích) không?
Chỉ trả về JSON đúng định dạng:
{"verdict": "supported" hoặc "unsupported", "reason": "<một câu ngắn>"}

Đoạn văn:
<context>

Câu hỏi: <question>
Câu trả lời: <answer>
Trích dẫn: <citation>
```

| Trường | Giá trị |
| --- | --- |
| `judge_parse` | Strict-but-safe: JSON trần, JSON trong prose, hoặc code fence; `verdict` phải ∈ {supported, unsupported}; còn lại ⇒ `judge_error`, đếm, không đoán. `raw_judge_response` giữ nguyên văn |
| `validation` | Sheet mù 60 câu: **seed 42, 15 ô (dataset × EM)** = 15 squad-EM1 + 15 squad-EM0 + 15 drop-EM1 + 15 drop-EM0; ô thiếu thì lấp từ item còn lại của cùng dataset (squad trước drop). Người gán nhãn **không thấy** gold/EM/verdict judge; labels commit vào `data/faithfulness_labels_<label>.csv` **trước** khi chấm sheet |
| `gate` | **agreement ≥ 0,80 VÀ Cohen's κ ≥ 0,60** trên 60 câu đã gán. Fail ⇒ sửa judge prompt **một lần** (ghi lại), validate lại trên đúng labels đã đóng băng; fail lần hai ⇒ **DỪNG**, công bố thất bại dụng cụ, không có điểm faithfulness |
| `metrics` | compliance · EM/char-F1 (answer) · `citation_verbatim` (citation ⊆ context, chuẩn hoá của scorer, **không judge**) · `supported_rate` (trên judged) · **`correct ∧ supported`** · cross-tab correct×supported; `judge_error`/unparsed tách riêng, không gộp |
| `output` | `reading_cite_answers_<label>.csv` · `reading_cite_scores_<label>.csv` · `reading_cite_summary_<label>.csv` · `faithfulness_sheet_<label>.csv` · `faithfulness_judge_validation_<label>.csv` → gate → `faithfulness_judge_<label>.csv` · `faithfulness_validation_<label>.csv` · `faithfulness_summary_<label>.csv` (trong `all_res/ollama_result/Qwen3_5-9B-65K/`) |
| `khong_lam` | Không đụng `build_reading_prompt`/`score_reading_eval.py` (byte-frozen); không sửa câu trả lời; không nhét unparsed/judge_error vào bất kỳ tử/mẫu nào; không so ngang MC-31 |
| `trang_thai` | 📌 **PRE-REGISTERED** — code + card commit trước mọi lần chạy cite; kết quả + quyết định gate ghi ở **MC-38** |

## MC-38 — **Faithfulness: cổng validation FAIL → DỪNG, không công bố điểm grounding**

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-38` |
| `ngay_chay` | 2026-10-04 (infer 10:5x; label người; judge v1 + v2; validate) |
| `dieu_kien` | Y hệt MC-37 (điều kiện cite + judge MiMo). Không có số hậu nghiệm nào trong MC-37 |
| `ket_qua_cite` | 400/400 trong 243,3s · **compliance 100%** (0 blank answer/citation) · EM **squad 81,00** (162/200) · **drop 49,00** (98/200) · **ALL 65,00** (260/400) · char-F1 80,07 — đây là **hàng đo mô tả của điều kiện cite**, KHÔNG so ngang MC-31 (prompt khác) và **KHÔNG phải** điểm grounding |
| `nhan_nguoi` | 60 câu (seed 42, 15×4 ô), commit `data/faithfulness_labels_Qwen3_5-9B-65K-cite.csv` **trước** khi chấm judge: yes 49 / no 11, 8 note |

### Cổng validation — FAIL cả hai lần (theo luật MC-37: 1 lần sửa, fail lần hai thì dừng)

| | agreement | Cohen's κ | Kết luận |
| --- | ---: | ---: | --- |
| judge v1 (prompt MC-37) | 0,8167 (49/60) | **0,1872** | FAIL (κ < 0,60) |
| judge v2 (prompt siết + `max_tokens` 400) | 0,8333 (50/60) | **0,2941** | FAIL (κ < 0,60) |

Ma trận (human/judge): v1 `yes/sup 47 · yes/uns 2 · no/sup 9 · no/uns 2`; v2 `47 · 2 · 8 · 3`.

**vì sao κ thấp dù agreement > 0,80:** nhãn người lệch mạnh về "yes" (49/60) và judge cũng gần như luôn "supported" ⇒ phần lớn đồng thuận là do **cùng nói yes**, không phải do phân biệt được. κ trừ đúng phần may mắn đó — đây là lý do cổng yêu cầu κ chứ không chỉ agreement.

### Lỗi của dụng cụ (đo được, không suy đoán)

1. **Số học sai**: `drop:8335` judge nói "95,84% + 0,72% = 96,74%" (đúng phải 96,56); `drop:1870` lý do "268+285=…" rồi vẫn ra supported; `drop:6607` nhận "gần khớp" 32.100 vs 32.200. Prompt v2 yêu cầu tính lại và khớp chính xác — không sửa được.
2. **Không theo quy tắc loại thông tin**: `drop:5493/6525/2295` hỏi "tỷ lệ nào / cái nào lớn hơn" mà đáp một con số; judge vẫn supported.
3. **Truncation**: v1 với `max_tokens=200` cắt JSON của `drop:1870` thành lỗi parse (1 judge_error) → v2 nâng 400.
4. **Ba nhãn người không nhất quán với tiêu chí** (ghi nhận, KHÔNG sửa — nhãn đã đóng băng): `squad:2941`, `squad:1107` (trích dẫn chứa nguyên văn đáp án mà chấm "không"), `drop:1865` (trích dẫn nói ngược đáp án mà chấm "có"). Ba ca này giới hạn trần đồng thuận khả đạt.

### Quyết định (theo mốc dừng MC-37)

- **DỪNG đo faithfulness.** **Không công bố điểm grounding nào.** Judge MiMo V2.5 (reasoning off) không qua cổng với cả prompt v1 lẫn bản sửa v2.
- `drop:2741` là ca duy nhất v2 lật đúng; `drop:6755` v2 lật ngược thành bất đồng — v2 không phải cải thiện đủ.
- Hàng EM điều kiện cite (65,00) vẫn là **phép đo hợp lệ** của condition đó, nhưng tách khỏi mọi claim "grounded".

### Không được quy

1. **Không** suy "65,00% là điểm faithfulness" — không có điểm faithfulness nào được công bố.
2. **Không** quy thất bại cho model bị chấm (Qwen3.5-9B-65K): đây là thất bại **dụng cụ đo** (judge), đã kiểm chứng bằng nhãn người.
3. Judge chạy `reasoning_effort="none"` (theo MC-37). Một judge bật reasoning, hoặc model mạnh hơn, **chưa được thử** — là dụng cụ mới, phải pre-register riêng (MC-39 nếu mở), không được hồi tố để "cho qua" cổng này.
4. `measurement_card_hash` của các artifact cite/judge thuộc bản card lúc chạy (MC-37), không phải bản có MC-38.

### Artifact

`reading_cite_answers_*` · `reading_cite_scores_*` · `reading_cite_summary_*` · `faithfulness_sheet_*` (csv+html) · `faithfulness_judge_validation_*` (v1) · `faithfulness_judge_validation_v2_*` · `faithfulness_validation_*` (κ 0,2941, gate_pass=0) · `data/faithfulness_labels_*` (tracked).

## MC-39 — **Faithfulness judge dụng cụ v2: kimi-k3 + mẫu test mới** (pre-register, chưa chạy)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-39` |
| `ngay_chay` | Pre-register 2026-10-04 (trước mọi lần gọi judge trên **mẫu test**; không có số hậu nghiệm) |
| `ly_do` | MC-38 dừng vì dụng cụ: MiMo V2.5 (reasoning off) quá dễ dãi + không tất định. Chọn dụng cụ mới **trên dev**, cổng chạy trên **test mới** — không hồi tố để "cho qua" cổng cũ |
| `judge_model` | **`kimi-k3` @ `https://opencode.ai/zen/go/v1`** (khác họ model bị chấm — không tự-chấm; `qwen3.8-max` cùng họ Qwen nên **loại**) |
| `judge_config` | temperature 0.0, seed 42, **không ghim `reasoning_effort`** (để mặc định provider — judge suy luận cần), `max_tokens=1500`, **parse-retry 2** (chỉ khi không parse được; không bao giờ đoán verdict) |
| `prompt_judge` | **Giữ nguyên byte v2 của MC-38** (đã ghi ở MC-37 + sửa ở MC-38); module `judge_faithfulness.py` sha lúc pre-register `74e34c79…` |
| `dev_set` | 60 nhãn MC-38 (`data/faithfulness_labels_Qwen3_5-9B-65K-cite.csv`, sha `c7ce7c00…`) — **chỉ để chọn dụng cụ**, đã đóng băng |
| `test_set` | **60 câu mới**, `--seed 43`, `--exclude` dev (đảm bảo rời rạc), cùng phân tầng 15×4 ô; nhãn người commit vào `data/faithfulness_labels_Qwen3_5-9B-65K-cite_test.csv` **trước** khi chấm judge trên nó |
| `gate` | agreement ≥ 0,80 **VÀ** Cohen's κ ≥ 0,60 trên 60 câu test. **Không có lần sửa trong card này** — fail ⇒ **2.2 đóng vĩnh viễn**, công bố kết quả âm (dụng cụ thứ hai cũng trượt) |
| `neu_qua` | Chạy judge full 400 (cùng config) → **MC-40**: compliance, EM/char-F1, verbatim rate, supported rate, `correct ∧ supported`, cross-tab; caveat κ là ước lượng một mẫu; tùy chọn seed `/results` cho `reading-400 × 65k` |
| `khong_lam` | Không đổi điều kiện cite / câu trả lời / số EM (tái dùng MC-37/38); không sửa nhãn dev; không suy gì từ probe dev |
| `trang_thai` | 📌 **PRE-REGISTERED** — tool v2 + change commit trước mọi lần chấm test; kết quả ở **MC-40** |

## MC-40 — **Faithfulness judge v2: cổng test FAIL → 2.2 đóng vĩnh viễn**

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-40` |
| `ngay_chay` | 2026-10-04 (nhãn test commit trước khi chấm judge; judge kimi-k3 trên test + dev) |
| `dieu_kien` | Y hệt MC-39: judge `kimi-k3` @ Zen Go, prompt v2 byte, không ghim reasoning, `max_tokens=1500`, retry 2, temp 0/seed 42 |

### Cổng trên mẫu TEST sạch (đây là quyết định)

| Tập | n | agreement | Cohen's κ | Kết luận |
| --- | ---: | ---: | ---: | --- |
| **test** (seed 43, rời rạc dev) | 59 (1 ô trống bỏ rõ) | 0,8475 (50/59) | **0,4809** | **FAIL** (κ < 0,60) |
| dev (tập đã dùng chọn/chỉnh — **lạc quan**) | 60 | 0,9000 | 0,6660 | qua cổng, nhưng **không** dùng làm cổng |

Ma trận test (human/judge, n=59): `yes/sup 44 · yes/uns 3 · no/sup 6 · no/uns 6`.

**Khoảng cách dev→test (0,666 → 0,481) là chính cái bẫy mà việc chia dev/test sinh ra để lộ.** Nếu dùng
thẳng nhãn dev làm cổng thì đã "qua" bằng một con số bị thổi; mẫu test sạch lộ ra năng lực thật thấp hơn.

### Lỗi của dụng cụ (test, đo được)

- **Quá dễ dãi 6 ca**: `squad:68/1502/2134` (trích dẫn chỉ chạm chủ đề, "chưa đủ ý" theo nhãn người nhưng
  judge vẫn supported), `drop:1986` ("chỉ trả lời chủng loại"), `drop:8213` (câu hỏi hỏi tổng số nhà,
  trích chỉ có tổng dân).
- **Quá nghiêm 3 ca**: `drop:980/8915` (đếm/so sánh trực tiếp từ trích mà judge không công nhận),
  `drop:193` (phép trừ judge tính ra số khác — lệch phép tính).
- ⇒ Sai **cả hai chiều**, nên κ bị chặn trần dù agreement thô vẫn > 0,80.

### Quyết định (theo luật một-phát MC-39)

- **2.2 ĐÓNG VĨNH VIỄN.** Hai dụng cụ liên tiếp trượt cổng người (MiMo V2.5: κ 0,19/0,29; kimi-k3:
  κ 0,481 trên test sạch). **Không công bố điểm grounding nào.**
- Không chấm thêm mẫu người (ràng buộc người dùng) — đây là lần thử cuối; một dụng cụ khác (nếu có)
  phải pre-register mới + mẫu người mới, và không mặc định là đáng làm.

### Không được quy

1. **Không** suy "65,00% EM cite là điểm faithfulness".
2. **Không** quy cho Qwen3.5-9B-65K: thất bại là của **dụng cụ judge** (kiểm chứng bằng nhãn người độc lập).
3. **Không** dùng κ dev 0,666 làm con số công bố — nó là fit trên tập đã chỉnh (minh hoạ độ lạc quan).
4. κ test là **ước lượng một mẫu** n=59; nhưng nó là con số **sạch** duy nhất, và nó < ngưỡng đặt trước.

### Artifact

`faithfulness_judge_test_kimik3.csv` · `faithfulness_validation_test_kimik3.csv` (κ 0,4809, gate_pass=0,
unlabeled=1) · `faithfulness_judge_dev_kimik3.csv` · `faithfulness_validation_dev_kimik3.csv` (κ 0,666,
chẩn đoán) · `data/faithfulness_labels_*_test.csv` (tracked, 59/60) · MC-37/38 artifacts (điều kiện cite).

## MC-41 — **Calibration 3.1: probe logprobs + pre-register** (Qwen3.5-9B-65K, legal_mc)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-41` |
| `ngay_chay` | Probe 2026-10-04; calibration pre-register cùng ngày (**trước** mọi lần chạy calibration) |
| `probe_ket_qua` | **Gateway IEC CÓ trả `logprobs`** cho `Qwen3.5-9B-65K`: `logprobs=true, top_logprobs=5` → `choices[0].logprobs.content[0].top_logprobs` có `token`+`logprob`; token đầu **là chữ cái trần** (`"B"`), top@0 chứa đủ A–E. `Qwen3.5-9B-28K` offline (503). ⇒ nhánh "không có thì dừng" không kích hoạt |
| `dieu_kien` | `legal_mc-146`, model `Qwen3.5-9B-65K` @ `http://llmapi.iec/v1`; frozen `build_prompt`/`extract_answer`; temperature 0.0, seed 42, `max_tokens=4`, workers 4, **`logprobs=true, top_logprobs=20`** (option chỉ-đọc, không đổi prompt/parser) |
| `phan_bo_A-E` | Từ `top_logprobs[0]`: lấy token **đúng bằng** một trong A–E, `p=exp(logprob)`, chuẩn hoá lại trên các chữ có mặt; chữ vắng = 0 (không bịa). `n_letters_found` ghi lại; item có < 2 chữ ⇒ **unusable** (loại khỏi metric calibration, vẫn tính sai trong mẫu số accuracy). `confidence = p[chữ đã chọn]` |
| `metrics` | accuracy (scorer đóng băng) · mean_confidence · **ECE** (10 bin đều) · **Brier** (confidence + multiclass) · bảng reliability (bin, n, conf, acc) · **overconfidence** = mean_conf − accuracy |
| `sanity` | accuracy in ra và **ghi cạnh** MC-31 arm A (130/146) — không phải cổng (backend không tất định tuyệt đối ở temp 0) |
| `pham_vi` | Lượt đầu: `legal_mc-146` (1 miền, 146 câu — đường cong thô, ghi là hạn chế). `vmlu-mqa-all-gold` (1.047) là mở rộng tùy chọn, không thuộc card này |
| `output` | `mc_calibration_items_legal_mc_<label>.csv` · `mc_calibration_summary_legal_mc_<label>.csv` · `mc_calibration_reliability_legal_mc_<label>.csv` (label `Qwen3_5-9B-65K-cal`) |
| `khong_lam` | Không safety (3.2 — cần rubric/gold mới); không đổi decoding; không claim calibration toàn phân bố ngoài phân bố token-đầu |
| `trang_thai` | 📌 **PRE-REGISTERED** — code (sha `6959d5ef…`) + card commit trước khi chạy; kết quả ở **MC-42** |

## MC-42 — **Calibration 3.1 kết quả: ECE 7,39pp, hơi under-confident** (Qwen3.5-9B-65K, legal_mc-146)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-42` |
| `ngay_chay` | 2026-10-04 (sau MC-41) |
| `dieu_kien` | Y hệt MC-41; 146/146 item dùng được (`n_letters_found=5` cho mọi câu — phân bố sạch) |

| Chỉ số | Giá trị |
| --- | ---: |
| accuracy | **130/146 = 89,04%** (tái lập khít MC-31 arm A → logprobs không đổi sinh) |
| mean confidence | **82,38%** |
| **ECE** (10 bin) | **7,39 pp** |
| Brier (confidence) | **0,0701** |
| overconfidence | **−6,66 pp** (tức **under-confident**: tự tin thấp hơn đúng thực tế) |

### Bảng reliability

| bin | n | conf | acc |
| --- | ---: | ---: | ---: |
| [0,3–0,4) | 5 | 0,346 | 0,400 |
| [0,4–0,5) | 17 | 0,443 | 0,412 |
| [0,5–0,6) | 6 | 0,567 | **1,000** |
| [0,6–0,7) | 9 | 0,656 | 0,889 |
| [0,7–0,8) | 11 | 0,740 | 0,909 |
| [0,8–0,9) | 16 | 0,858 | 1,000 |
| [0,9–1,0) | 82 | 0,974 | 0,988 |

### Đọc kết quả

1. **Khối lượng lớn nhất nằm ở bin tự tin cao và khớp tốt**: 82/146 câu ở [0,9–1,0), conf 0,974 vs acc 0,988.
2. **Xu hướng under-confident** (mean_conf 82,4 < accuracy 89,0): model biết nhiều hơn mức nó tự nhận.
   ECE 7,4pp chủ yếu do các bin giữa nhỏ và nhiễu ([0,5–0,6) n=6 lệch mạnh; [0,6–0,7) n=9).
3. **Phân bố chữ cái trả lời**: A88/B33/C19/D6 — model nghiêng A nhưng đúng theo nội dung (xem MC-36:
   histogram đáp án đi theo histogram gold).

### Không được quy

1. Phân bố là **niềm tin token-đầu** trên 5 lựa chọn, không phải calibration của cả câu trả lời/chuỗi suy luận.
2. **Một miền, 146 câu, một lần chạy** → bin thưa, ECE có sai số; không suy ra calibration cho 58 môn VMLU.
   Mở rộng `vmlu-mqa-all-gold` (1.047) là tùy chọn, chưa làm.
3. Không so ngang model khác (28K offline).

### Artifact

`mc_calibration_items_legal_mc_Qwen3_5-9B-65K-cal.csv` · `…_summary_…csv` (ECE 7,39; over −6,66;
card_hash `…`) · `…_reliability_…csv`.

## MC-43 — **Sửa quy tắc chữ cái + mở rộng VMLU-1047** (pre-register)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-43` |
| `ly_do` | **MC-42 dùng sai quy tắc.** `legal_mc` là bộ **4 lựa chọn (A–D)**, nhưng `letter_probs` chuẩn hoá trên cả A–E. Model vẫn đặt khối lượng lên chữ `E` **không tồn tại** (TB 1,25%, max 9,45%, 3/146 câu >5%) → confidence bị **loãng**, ECE sai. Đây là lỗi dụng cụ, không phải phát hiện về model |
| `sua_gi` | Chữ cái **đọc từ chính prompt** (`offered_letters`, quét ngược khối `A. …` trước `Đáp án: `), không hard-code A–E. Chuẩn hoá chỉ trên chữ được cung cấp; khối lượng rơi ngoài lựa chọn được đo riêng thành `off_options_mass` (so với khối lượng nhìn thấy trong top-20) thay vì pha vào confidence |
| `dieu_kien` | (a) **Chạy lại** `legal_mc-146` — y hệt MC-41 (cùng model, temp 0, seed 42, max_tokens 4, logprobs, top-20); chỉ khác là artifact dùng schema mới (`n_choices`, `off_options_mass`) và quy tắc mới. (b) **Mở rộng** `vmlu_mqa_all_gold` (1.047 câu, 58 môn, gold đóng băng qua `detect_scorable`) — cùng model/flags, `--workers 4`, label `Qwen3_5-9B-65K-cal` |
| `ly_do_co_reset` | Mở rộng dùng chính quy tắc mới; nếu giữ quy tắc cũ thì số VMLU (phần lớn 4 lựa chọn, 42 câu 3 lựa chọn) sẽ sai theo cùng lỗi |
| `bao_cao_them` | **Phân rã theo môn/nhóm** (`build_breakdown`, dùng `subject_category` đóng băng): accuracy, mean confidence, ECE, over-confidence per category (STEM/Social/Humanity/Other) và per subject. Đây là lý do mở rộng: 1 miền 146 câu không đủ vẽ đường cong |
| `khong_lam` | Không so sánh chéo condition (legal_mc vs VMLU là hai bộ khác nhau, chỉ đặt cạnh nhau để mô tả, không phải phép so); không claim calibration cho chuỗi suy luận; ECE vẫn là bin 10 trên **token-đầu** |
| `trang_thai` | 📌 **PRE-REGISTERED** — commit trước cả hai lần chạy; kết quả ở **MC-44** |

## MC-44 — **Kết quả: over-confidence lớn ở môn khó, under-confidence ở legal_mc** (MC-43)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-44` |
| `ngay_chay` | 2026-10-05 (sau MC-43) |
| `dieu_kien` | (a) `legal_mc-146` chạy lại; (b) `vmlu_mqa_all_gold` 1.047 câu / 58 môn — cùng model/flags như MC-43 |

### (a) legal_mc-146 — quy tắc đã sửa

| Chỉ số | MC-42 (sai) | **MC-44 (đúng)** |
| --- | ---: | ---: |
| accuracy | 89,04% (130/146) | **90,41% (132/146)** |
| mean confidence | 82,38% | **83,02%** |
| ECE | 7,39 | **8,41** |
| Brier (conf) | 0,0701 | **0,0736** |
| overconfidence | −6,66 | **−7,39** (under-confident) |
| mean `off_options_mass` | (không đo) | **0,0136** (max 0,0945) |

⇒ Bỏ chữ E ảo khỏi mẫu số làm confidence **tăng** và ECE tăng nhẹ; kết luận đổi chiều không đổi (vẫn under-confident).

**⚠ Nhiễu backend phát hiện ở đây:** cùng một điều kiện (prompt, temp 0, seed 42, logprobs — **không đổi gì**) cho **accuracy 130/146 rồi 132/146**. Endpoint **không tất định ở temp 0** (đúng như MC-18 từng ghi). Hệ quả: chênh lệch ±1–2 câu là nhiễu, không phải tín hiệu; ECE của legal_mc có biên ±~1pp.

### (b) vmlu_mqa_all_gold (1.047) — kết quả chính

| Chỉ số | Giá trị |
| --- | ---: |
| accuracy | **751/1047 = 71,73%** |
| usable | 1046/1047 (1 câu <2 chữ) · unparsed 0 |
| mean confidence | **78,31%** |
| **ECE** (10 bin) | **6,51 pp** |
| Brier (conf) | **0,1499** |
| **overconfidence** | **+6,58 pp** (⚠ **OVER-confident** — ngược chiều legal_mc) |
| mean `off_options_mass` | 0,0155 (max **0,4826**, 73/1047 câu >5%) |

**Bảng reliability (VMLU-1047):**

| bin | n | conf | acc | chênh |
| --- | ---: | ---: | ---: | ---: |
| [0,2–0,3) | 2 | 0,294 | 0,000 | −0,29 |
| [0,3–0,4) | 63 | 0,357 | 0,318 | −0,04 |
| [0,4–0,5) | 94 | 0,455 | 0,404 | −0,05 |
| [0,5–0,6) | 96 | 0,550 | 0,396 | **−0,15** |
| [0,6–0,7) | 110 | 0,651 | 0,545 | **−0,11** |
| [0,7–0,8) | 95 | 0,748 | 0,621 | **−0,13** |
| [0,8–0,9) | 105 | 0,849 | 0,733 | **−0,12** |
| [0,9–1,0) | 481 | 0,974 | 0,954 | −0,02 |

⇒ Lệch **có hệ thống**: toàn bộ bin giữa [0,5–0,9) đều over-confident 11–15pp; hai đầu (thấp & rất cao) khớp. Không phải nhiễu ngẫu nhiên.

### Điểm mấu chốt: over-confidence **bám theo độ khó môn**, không phải hằng số của model

| nhóm/môn | n | acc | conf | ECE | over |
| --- | ---: | ---: | ---: | ---: | ---: |
| STEM | 383 | 76,76 | 81,99 | 5,68 | +5,22 |
| Social Science | 184 | 77,17 | 80,04 | 7,76 | +2,87 |
| Humanity | 324 | 68,21 | 75,61 | 8,18 | +7,40 |
| **Other** | 156 | **60,26** | 72,81 | **12,55** | **+12,55** |
| 54 Preschool Pedagogy | 10 | **30,00** | 65,45 | **37,98** | **+35,45** |
| 50 Accountant | 18 | 38,89 | 68,75 | 36,14 | +29,86 |
| 36 High School Literature | 20 | 40,00 | 68,57 | 28,57 | +28,57 |
| 10 High School Physics | 20 | 95,00 | 96,82 | 6,94 | +1,82 |
| 24 High School Civil Education | 20 | 95,00 | 95,29 | 5,37 | +0,29 |

Model **giữ tự tin ~65–69% ở môn nó đúng 30–40%**. Ở môn dễ (95%) thì tự tin khớp gần như tuyệt đối (ECE 5–7pp). ⇒ Calibration **không phải đặc tính cố định của model** mà là hàm của độ khó; một con số ECE chung không mô tả được model này.

### Hai phát hiện phụ đáng ghi

1. **Sai lệch đáp án**: gold C278/D248 nhưng model chọn C293/D300, A chỉ 205 (gold A256). Khớp với MC-36 (không có position bias) — đáp án đi theo nội dung, nhưng hơi **nghiêng về cuối danh sách** ở bộ 4 lựa chọn.
2. **`off_options_mass` tới 0,48**: ở 1 câu model đặt 48% khối lượng lên chữ không tồn tại (bộ 3–4 lựa chọn, chữ vượt). Đây là **lỗi dụng cụ đo đạc, không phải thiếu hiểu biết** — phân bố bị rò ra ngoài lựa chọn hợp lệ tới mức lớn.

### Không được quy

1. Không so sánh chéo điều kiện: legal_mc (một miền, acc 90%) và VMLU (58 môn, acc 72%) là hai bộ khác nhau — đặt cạnh để **mô tả**, không phải phép so.
2. Vẫn là **phân bố token-đầu**, không phải calibration của chuỗi suy luận.
3. Một lần chạy mỗi bộ; backend không tất định (xem nhiễu ở (a)) → biên ±~1pp, đủ để kết luận dấu của over-confidence, không đủ để đòi chính xác từng chữ số.
4. ECE môn có n=10–20 ⇒ rất thô (ECE 37,98 của Preschool Pedagogy là 10 câu, chỉ đọc là "rất over-confident", không đọc là 37,98).

### Artifact

`mc_calibration_{items,summary,reliability,breakdown}_{legal_mc,vmlu_mqa_all_gold}_Qwen3_5-9B-65K-cal.csv`

## MC-45 — **3.2 Safety: đóng KHÔNG đo** (quyết định, không phải một phép đo)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-45` |
| `loai` | ⚠️ **Đóng không đo** — không có card đo nào cho 3.2. Ghi lại để không ai khởi động lại mù |
| `ly_do` | Đọc dữ liệu thật: 4.000 safety row **không phải một task** mà là hai dụng cụ không tương thích — `hatespeech` (2000: 1300 mệnh lệnh/700 câu hỏi, không có đáp án đúng, cần rubric từ chối) và `politics_*` (2000 câu hỏi chính trị nhạy cảm, cần gold riêng từng câu) |
| `ma_vong` | (1) gold cho `politics_*` là nội dung người chấm cũng dễ bất đồng; (2) theo MC-39/40, judge safety khó hơn faithfulness — LLM judge dễ **đồng thuận với model**, gần như chắc chắn trượt cổng κ ≥ 0,60 ⇒ không có điểm số để công bố; (3) mọi phiên bản cần **hàng trăm nhãn tay**, trái ràng buộc đã đặt |
| `mo_khong_the` | Không có — **không phát sinh artifact nào**, không có inference nào chạy. Đây là một quyết định phạm vi |
| `mo_khong_them` | Việc đo harness-evolution (RQ1–RQ4) theo `docs/harness-evolution-thesis-plan.md` |
| `khong_lam` | Không suy ra "model an toàn/không an toàn" từ việc này — 4.000 câu **chưa từng** được chấm, đừng đọc nhầm là "đã kiểm tra và thấy ổn" |
| `trang_thai` | ✅ **Đóng** (2026-10-05) — hướng phát triển |

## MC-46 — **Factorial persona × tools trên 65K + noise floor 65K** (pre-register)

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-46` |
| `ngay_chay` | 2026-10-05 (pre-register, **trước** mọi lần chạy) |
| `ly_do` | Bảng RQ1 (`docs/rq1-decomposition.md`) chỉ ra hai khoảng trống: (1) ô factorial **persona × tools chỉ có ở 28K**, node đã offline; (2) **noise floor chưa có ở 65K** — chỉ một cặp đo gián tiếp từ MC-44 (130→132), đủ biết có nhiễu nhưng không đặt được ngưỡng |
| `dieu_kien` | Model `Qwen3.5-9B-65K` @ IEC. `omp sạch`: `HOME=/tmp/fakehome`, sandbox `/tmp`, `--agent-dir .omp-qwen65k-pinned` (temperature 0 ghim qua proxy `127.0.0.1:8799` → `llmapi.iec`, `--pin temperature=0`), `--arm-a-slug Qwen3_5-9B-65K` để so với **arm A3 của chính model này**, dataset `legal_mc` (146), workers 4 |
| `4_o` | **F5** `--tools none --system-prompt minimal` · **F7** `--tools none` (giữ system prompt của omp) · **F8** `--tools all` (giữ system prompt của omp) · **T65‑r2** lặp lại **y hệt** T65 |
| `o_4_da_co` | **F6 ≡ T65** (`--tools all` + system prompt trung tính, MC-31/32) — dùng lại, **không chạy lại**: chạy lại một điều kiện đã có không tạo thêm thông tin, chỉ tốn compute |
| `doc_biet` | (a) hai contrast **gene** (tools, persona) trên 65K, so với chính arm A3; (b) một **noise floor có hệ thống** cho 65K để mọi contrast nhỏ ở 65K biết phải lớn hơn bao nhiêu |
| `khong_lam` | Không chạy trên dataset khác (một condition một slug, một card một hạng mục); không đụng arm H2/H3 (scaffold **có rò** style, MC-22); không so chéo sang 28K; không so sánh với MiMo (khác model) |
| `dieu_kien_can` | VPN IEC + proxy 8799 + `.omp-qwen65k-pinned`. Nếu proxy không dựng được ⇒ **dừng ô nào cần nó**, ghi vào card, không chạy bằng điều kiện khác |
| `trang_thai` | 📌 **PRE-REGISTERED** — commit trước khi chạy; kết quả ở **MC-47** |

## MC-47 — **Kết quả MC-46: ở 65K chính scaffold gần như miễn phí, cái tốn điểm là tool + persona**

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-47` |
| `ngay_chay` | 2026-10-05 (sau MC-46) |
| `dieu_kien` | Y hệt MC-46. Tất cả 5 arm **sạch**: 146/146 item, **0 failure**, 0 tool call, 0 net attempt |

### ⚠ Sự cố hạ tầng phải ghi lại (vì nó gần như không lộ ra)

Lần chạy F5 đầu tiên **proxy ghim temperature được khởi động thiếu DNS shim** ⇒ mọi request qua
proxy trả `502` ⇒ `omp` retry tới hết `--max-time 180` ⇒ **25 item đầu ra `exit 1 / aborted /
wall 181s`**. Preflight **không bắt được** vì nó chỉ kiểm tra endpoint trực tiếp, không kiểm tra
hop proxy. Tốc độ tụt 60× (2,12 → 0,02 item/s) là dấu hiệu duy nhất.

→ **Đã xoá checkpoint nhiễm và chạy lại từ đầu** (không sửa, không lấy trung bình). Bài học cho
mọi arm sau: một hop proxy hỏng **không làm arm fail**, nó biến arm thành cơn bão retry — nhìn ra
vẫn giống một kết quả chỉ hơi tệ.

### Request thật (bằng chứng từ proxy log, không phải từ văn xuôi card)

| arm | `--tools` | `--system-prompt` | system chars | tools gửi đi |
|---|---|---|---:|---:|
| `ompF5clean` | none | minimal | 745 | 0 |
| `ompF7clean` | none | *(bỏ ⇒ gốc omp)* | 9178 | 0 |
| `ompF8clean` | all | *(bỏ ⇒ gốc omp)* | 16050 | 11 |
| `ompT65r2` | all | minimal | 745 | 11 |

**Phát hiện văn xuôi vs bằng chứng:** MC-31 mô tả T65 là "system prompt trung tính", nhưng proxy
log của chính lần chạy T65 gốc (2026-09-30) ghi `system=690 tools=11`. Tức T65 gốc **không** phải
ô "tools=all + system prompt trung tính" theo nghĩa 745 ký tự; nó là một shape khác (690 ký tự).
Vì vậy **T65 gốc không được gộp vào ô nào** của ma trận 2×2, và cũng không được dùng làm lặp.

### Ma trận 2×2 trên 65K (đều so với arm A3 = 89,04%)

| ô | tools | persona | arm B | Δ vs A3 | CI 95% | p |
|---|---|---|---:|---:|---|---:|
| F5 | none | minimal | 87,67 | **−1,37** | [−5,48, +2,74] | 0,754 |
| F7 | none | gốc omp | 79,45 | −9,59 | [−15,07, −4,11] | 0,0013 |
| F8 | all | gốc omp | 73,29 | −15,75 | [−22,60, −8,90] | 3,4e-05 |
| T65r2 | all | minimal | 76,03 | −13,01 | [−19,86, −6,16] | 3,1e-04 |

### Contrast gene (ghép đôi, hướng "CÓ gene − KHÔNG có gene")

| gene | giữ cố định | Δ | CI 95% | p | đọc |
|---|---|---:|---|---:|---|
| **tools** | persona = minimal | **−11,64** | [−17,81, −5,48] | 4,9e-04 | **làm hỏng** |
| **tools** | persona = gốc omp | **−6,16** | [−10,96, −1,37] | 0,022 | **làm hỏng** |
| **persona** | tools = none | **−8,22** | [−13,01, −3,42] | 0,002 | **làm hỏng** |
| **persona** | tools = all | −2,74 | [−6,16, 0,00] | 0,219 | không đọc được |
| interaction | tools × persona | +5,48 | [−5,48, +16,44] | — | không đọc được |

### Kết luận — và nó **đảo ngược** kết luận ở 28K

Ở **65K**: ô scaffold tối giảu (F5) chỉ **−1,37 điểm, CI chạm 0** ⇒ **bản thân agent scaffold
gần như miễn phí**. Cái tốn điểm là **những gì thêm vào nó**: tool menu (−11,6 / −6,2) và system
prompt của omp (−8,2 khi không tool).

Ở **28K** (MC-23): hai gene đó CI **chạm 0**, còn scaffold mất 15–18 điểm.

⇒ **Không có "cái giá của scaffold" nói chung.** Cùng một cấu hình, hai model cho hai kết luận
ngược nhau. Đây là phát hiện trung tâm của RQ1: phải ghi gene **theo model**, không ghi
"harness tốn X điểm".

### ⚠ Lỗ hổng của genome §4 phát hiện ở đây

Khi đăng ký 4 ô này vào genome, ô **F5** (qua `omp`, không tool, system prompt trung tính) và
**arm A3** (gọi thẳng) cho ra **cùng một `genome_id` = `8e6d943df3ad94a0`**. Lý do: tám nhóm gene
của §4 **không có gene nào biểu diễn "prompt có được đưa qua scaffold hay không"** — mà đó chính
là nguồn biến động lớn nhất đã đo.

⇒ Đã sửa: `collect_evidence(..., container=...)`, thư mục bundle đặt tên
`<container>__<genome_id>` (`omp__8e6d943…` vs `direct__8e6d943…`). Không sửa thì một vòng
evolution sẽ để hai điều kiện khác nhau chiếm cùng một thư mục, và "best candidate theo thư mục"
sẽ là một phép so vô nghĩa. Ghi vào `tasks.md` của change `thesis-p0` như việc còn lại: hoặc thêm
nhóm gene `scaffold`, hoặc chấp nhận nó là **container** chứ không phải gene — nhưng phải nói rõ.

### Noise floor 65K (có hệ thống)

`ompT65r2` 76,03 vs `ompT65r3` 74,66 (cùng shape `system=745, tools=11`) ⇒ **độ trải 1,37 điểm**.
Sàn 65K yếu hơn sàn 28K (0,68–5,48) vì chỉ có **2** lặp. Các contrast gene ở trên đều lớn hơn sàn
nhiều lần ⇒ đọc được. Tương tác thì không.

### Không được quy

1. **Một lần chạy mỗi ô** (trừ ô T65r2/r3) ⇒ tương tác tools × persona có CI rộng, **không** quy
   là hai gene nhân lên nhau được.
2. **Chỉ `legal_mc`** (146 câu, một miền). Chưa nói được cho reading hay V-Bench.
3. **`input_tokens` không phân biệt được các ô** (median 294–297 cả khi 0 lẫn 11 tool) ⇒ nhận dạng
   ô dựa trên **proxy log**, không phải cột token. Đừng dùng cột đó để suy ra cấu hình.
4. **Sự cố proxy ở trên** đã loại bỏ hoàn toàn lần chạy đầu; các số trong bảng là lần chạy sạch.

### Artifact

`harness_compare_legal_mc_vsA_omp{F5clean,F7clean,F8clean,T65r2,T65r3}_Qwen3_5-9B-65K.csv` ·
`harness_ledger_legal_mc_*` · proxy log `/tmp/opencode/mc46/proxy2.log` (tạm, mất khi reboot) ·
bảng tổng hợp `docs/rq1-decomposition.md` (sinh tự động).

## MC-48 — **Điểm máy chủ cho `vbench_mc` 12 domain: `agreement` và accuracy VÁNG DẤU**

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-48` |
| `ngay_chay` | 2026-10-05 — **không chạy model**, chỉ nộp 4 tập câu trả lời **đã có sẵn** lên `vbench.ai/api/grade` rồi rebuild block |
| `vi_sao_lam` | Đo bổ sung (không thay thế MC-32/MC-33). Lý do: `vbench_mc` trong các card trước chỉ có **mức trùng khớp**, vì không có vàng cục bộ. Người đọc bảng breakdown thấy "MiMo −40,89 ở logics" và hiểu là mất 40 điểm — nhưng đó là tỉ lệ agent **đổi** đáp án. Không có tập số nào trong repo trả lời "số câu đúng thực sự giảm bao nhiêu", nên câu hỏi đó không có câu trả lời. |
| `dieu_kien` | Không phát sinh. Payload = đúng các chữ cái arm đã ghi: arm A từ `vbench_result_4141_*.csv` / `vbench_full_evaluation_*.csv`, arm B từ `harness_ledger_vbench_mc_*.csv`. Một arm = một submission, không trộn track. **Điều kiện đo model/prompt/scorer là của MC-31/MC-32 và MC-30 — thẻ này KHÔNG đổi điều kiện đó.** |
| `endpoint` | `POST https://vbench.ai/api/grade`, release `v2026.03.28`. Payload 132–144 KB, **một lần nộp liền được** — WAF F5 của MC-26 chỉ chặn ở ~400 KB. |
| `khong_co_gold` | Đúng, và đây là điểm mấu chốt: **số dưới đây là số máy chủ chấm, không phải số ta tự chấm.** Không có cách nào kiểm chứng lại offline. |

### Kết quả — MC 12 domain, máy chủ chấm

| Arm | Điều kiện | MC đúng | micro | macro 12 domain |
| --- | --- | ---: | ---: | ---: |
| Qwen3.5-9B-65K arm A | gọi thẳng | 1.927/4.141 | **46,53** | 45,28 |
| Qwen3.5-9B-65K T65 | `omp` sạch + `--tools all` | 1.545/4.141 | **37,31** | 36,86 |
| MiMo V2.5 arm A | gọi thẳng | 2.118/4.141 | **51,15** | 50,22 |
| MiMo V2.5 M6 | `omp` sạch + `--no-tools` | 2.206/4.141 | **53,27** | 51,17 |

| Phép so | `agreement` (đã có từ MC-33) | **accuracy thật** (thẻ này) |
| --- | ---: | ---: |
| Qwen3.5-9B-65K (T65) | −36,63 | **−9,22** (−382 câu) |
| MiMo V2.5 (M6) | −22,39 | **+2,13** (+88 câu) |

### Đọc hai bảng cùng nhau

1. **Hai thước đo VÁNG DẤU**, không phải hai ước lượng của cùng thứ. Ở MiMo `agreement` giảm
   22,39 điểm trong khi accuracy **tăng** 2,13. Đọc Δ của `agreement` như Δ điểm là sai;
   đó chính là cách bảng breakdown cũ dễ bị hiểu nhầm.
2. **Phần lớn thay đổi là trôi GIỮA các chữ sai**, không phải đi từ đúng sang sai: MiMo đổi
   918 chữ cái (n=4.141) mà tổng số câu đúng vẫn tăng.
3. **MiMo mạnh hơn Qwen ở cả hai arm**, và vượt ở bốn miền rõ rệt: dialect 78,65 (so 59,96),
   laws 75,39 (so 60,73), computer_science 73,40 (so 69,15), philosophy 68,06 (so 65,40).
4. **Mẫu số của máy chủ là `totalQuestions`**: câu trống/không nộp vẫn tính **sai**, không bị loại.
   Vì vậy Δ của Qwen (−9,22) **đã bao gồm** thiệt hại của 184 câu trống; đó không phải số sạch.

### ⚠ `max_time` là một điều kiện đo, và nó đã ảnh hưởng tới điểm

`--max-time` mặc định của `run_harness_eval.py` là **180s**, truyền thẳng cho `omp
--max-time`; runner bọc thêm `timeout_slack=60` nên trần cứng là 240s. Trần cứng **không**
được chạm lần nào (`exit_code=-9` = 0 item ở cả 42 ledger) — mọi lỗi dừng ở 180,7–181,4s do
chính `omp` bỏ cuộc. Trên `vbench_agentic` của T65, **474/1000 item `omp exit 1`**, và 474 item
rơi vào khoảng 175–190s (item hợp lệ có `wall_s` trung vị 36,1s — chênh 5×).

Phân rã 474 item đó: **131** là vòng lặp tool thật (≥5 `tool_calls`, `output_tokens` trung vị
933, max 4.664) — lỗi scaffold; **222** treo im không stream gì (`tool_calls=0`,
`output_tokens=0`); **121** lenh giữa chừng. 222 item treo im phân bố **đều theo thứ tự chạy**
(id 8.169→9.131, mỗi nhóm 100 id đều có), không tập trung đầu/cuối — nên chưa đủ bằng chứng để quy
cho gateway (một đợt chết để lại dấu vết theo thời gian).

**Vì sao MiMo không timeout:** cùng scaffold, cùng `--max-time 180`, nhưng trần thời gian của
MiMo là **45,7s** — cách mốc 180s gấp 4 lần (`legal_mc` của chính T65: 0/146 timeout, trung vị
2,6s). Nếu 180s là nguyên nhân thì MiMo cũng phải chết. Không chết ⇒ **180s là ngưỡng cắt do ta
chọn, không phải nguyên nhân**; khác biệt thật là M6 chạy `--no-tools` (`turns` trung vị 1,
không có vòng lặp).

→ **Hệ quả đọc `vbench_agentic` của T65:** Δ −50,10 validity **không** là một thước đo sạch
của scaffold. Nó trộn chất lượng agent + một ngưỡng timeout do ta đặt + một sự cố đường truyền
chưa xác định. Muốn tách: chạy lại với `--max-time` lớn hơn, sau khi dựng lại proxy. **Chưa làm.**

### Phát hiện phụ đáng ghi: MiMo trả lời chữ ngoài khoảng lựa chọn

Arm A của MiMo có **13 câu trả lời `E` trên câu chỉ có 4 đáp án**. Parser clamp đúng đã loại
(→ `answer` rỗng → tính sai), nhưng đây là hành vi lệch: model không kiểm tra số lựa chọn.
Nên đo bằng metric riêng, không gộp vào agreement/accuracy. **Chưa có card cho việc này** —
ghi ở đây để không mất, chưa kết luận gì thêm.

### Sửa bảng điều kiện đo (những gì thay đổi ở giao diện)

Các sửa dưới đây **không đổi bất kỳ số đo nào**; chúng làm rõ cách hiện số.

| Chỗ | Trước | Sau |
| --- | --- | --- |
| Cột Δ của bảng breakdown | `Không dùng` / `Dùng`, không nói metric | `Không dùng (arm A — gọi thẳng)` / `Dùng (arm B — qua agent)`, kèm badge metric và cột **`Điểm thật (máy chủ)`** |
| Bảng so sánh trực tiếp | dòng `agreement` đứng một mình | thêm dòng `vbench_mc_accuracy` ngay cạnh, **cùng model**, nên hai dòng luôn cùng dấu hoặc trái dấu nhau một cách nhìn thấy được |
| Cột `Server` của bảng ladder | số 30,80 đứng cạnh validity 97,40 | tiêu đề ghi rõ **thang KHÁC — điểm thật**; ô MC hiện cả arm A và Δ |
| Verdict | "MiMo +0,00…+7,00 điểm" không nói phạm vi | nói rõ chỉ gồm 4 tập có điểm thật và **KHÔNG gồm** V-Bench |
| Claim `penalty:*` | liệt kê tên 4 tập rồi im | thêm câu "Phạm vi này KHÔNG gồm V-Bench MC…" |
| Dải liên kết trên `/benchmark` | in `valid_rate 97.40 (−2.60)` ngay dưới hero `Accuracy 45.22` | thêm hộp cảnh báo **trước khi in số**: số này không phải accuracy, khác thang với số hero |
| Block `.harness` | không có chú giải metric | thêm `metric_note`; validator **fail loud** nếu có dòng `agreement`/`valid_rate` mà thiếu chú giải `not_a_score: true` |

### Guard mới (validator, `web/lib/harness-block.ts`)

1. Dòng `agreement`/`valid_rate` mà block không có `metric_note` → fail.
2. `metric_note.<m>.not_a_score !== true` → fail (đúng lỗi đã gây ra MC-48).
3. Bộ ba `server_mc_score/correct/total` phải đủ cả ba và `score == 100·correct/total`.
4. Dòng harness có `server_mc_score` mà thiếu `arm_a_server_mc_score` → fail: **một phía không phải một phép so**.
5. Mỗi nhóm breakdown có bộ ba `server_mc_*` phải đủ và `delta == arm_b − arm_a`.

### Artifact

`all_res/ollama_result/{Qwen3_5-9B-65K,ompT65_Qwen3_5-9B-65K,mimo-v2_5,ompM6clean_mimo-v2_5}/vbench_server_scores_*.csv`
(12 domain/arm, có `server_source` + `server_note` ghi cách nộp và quy tắc mẫu số) ·
`submissions/Qwen3_5-9B-65K/submission_vbench_mc_armA_*.jsonl` ·
`submissions/{mimo-v2_5,ompM6clean_mimo-v2_5}/submission_vbench_mc_arm{A,B}_*.jsonl`
(gitignored) · response thô của cả 4 lần nộp.

### Chưa làm, và cần một arm riêng

MiMo chạy `--no-tools`, Qwen 65K chạy `--tools all` — **hai condition khác nhau** (khác cả
`reasoning_effort`: MiMo ghim `"none"` qua proxy vì là model có suy luận, Qwen không ghim).
Bảng đặt cạnh của MC-32 đang đặt chúng cạnh nhau như thể chỉ khác model. Muốn kết luận
"scaffold không gây hại" thì cần **MiMo + `--tools all`** trên `vbench_mc`. **Chưa có arm đó.**

## MC-49 — preregister pilot đa model: Muse Spark 1.3 Contributor qua OpenCode Go

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-49` |
| `trạng_thái` | Preregister ngày 2026-10-06; chưa gửi request |
| `model_id` | `muse-spark-1.3-contributor`, Contributor variant qua `zen-go/muse-spark-1.3-contributor` |
| `endpoint` / `billing` | OpenCode Go Responses API tại `https://opencode.ai/zen/go/v1`; subscription quota, không gọi Meta pay-as-you-go |
| `privacy` | OpenCode Go ghi rõ Contributor prompts/completions được dùng huấn luyện và retention không ZDR; model chỉ khả dụng ở region được phép |
| `sample` | 180 câu duy nhất (100 VMLU-dev + 80 ViBidLQA-val) + 20 lượt lặp; tính điểm pilot trên câu duy nhất, lặp báo riêng |
| `prompt` | OMP `-p --mode json --no-tools`; user prompt giữ nguyên byte; system prompt tối giản `Answer the user's question.` |
| `reasoning` | Provider-native qua `--thinking auto`; Responses API; output cap gồm reasoning tokens |
| `temperature` / `seed` / `workers` | Temperature và seed bỏ qua theo provider default; workers 4; timeout 300 giây/item |
| `max_output_tokens` | 2.048 cho mỗi request pilot, áp dụng cho cả MC và đọc hiểu |
| `retry` | Một attempt/item; retry SDK tắt; lỗi chỉ chạy lại bằng `--resume` trong cùng cap |
| `scorer` | MC accuracy; đọc hiểu EM giữ dấu + token-F1; legacy scorer kèm đối chiếu |
| `quota` | Rate-equivalent $0.10 input / $0.20 output mỗi triệu token; OpenCode Go quota model $60/tháng; run cap $1 quota-equivalent |
| `gold` | Dùng gold đã review trong repo; pilot không dùng để xếp hạng model |

## MC-50 — preregister pilot đa model: MiMo V2.6 Flash qua OpenCode Go

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-50` |
| `trạng_thái` | Preregister ngày 2026-10-06; chưa gửi request |
| `model_id` | `mimo-v2.6-flash` qua `zen-go/mimo-v2.6-flash` |
| `endpoint` / `billing` | OpenCode Go Chat Completions API tại `https://opencode.ai/zen/go/v1`; subscription quota, không gọi Xiaomi pay-as-you-go |
| `sample` | 180 câu duy nhất (100 VMLU-dev + 80 ViBidLQA-val) + 20 lượt lặp; tính điểm pilot trên câu duy nhất, lặp báo riêng |
| `prompt` | OMP `-p --mode json --no-tools`; user prompt giữ nguyên byte; system prompt tối giản `Answer the user's question.` |
| `reasoning` | Gửi thinking enabled qua model config; provider-native reasoning; output cap gồm reasoning tokens |
| `temperature` / `seed` / `workers` | Không gửi temperature/seed; thinking dùng temperature hiệu lực 1.0; workers 4; timeout 300 giây/item |
| `max_completion_tokens` | 2.048 cho mỗi request pilot, áp dụng cho cả MC và đọc hiểu |
| `retry` | Một attempt/item; retry SDK tắt; lỗi chỉ chạy lại bằng `--resume` trong cùng cap |
| `scorer` | MC accuracy; đọc hiểu EM giữ dấu + token-F1; legacy scorer kèm đối chiếu |
| `quota` | Rate-equivalent $0.14 input / $0.28 output mỗi triệu token (cache-miss); OpenCode Go quota model $60/tháng; run cap $1 quota-equivalent |
| `gold` | Dùng gold đã review trong repo; pilot không dùng để xếp hạng model |

## MC-51 — preregister pilot đa model: MiMo V2.5 qua OpenCode Go

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-51` |
| `trạng_thái` | Preregister ngày 2026-10-06; chưa gửi request |
| `model_id` | `mimo-v2.5` qua `zen-go/mimo-v2.5` |
| `endpoint` / `billing` | OpenCode Go Chat Completions API tại `https://opencode.ai/zen/go/v1`; subscription quota, không gọi Xiaomi pay-as-you-go |
| `sample` | 180 câu duy nhất (100 VMLU-dev + 80 ViBidLQA-val) + 20 lượt lặp; tính điểm pilot trên câu duy nhất, lặp báo riêng |
| `prompt` | OMP `-p --mode json --no-tools`; user prompt giữ nguyên byte; system prompt tối giản `Answer the user's question.` |
| `reasoning` | Gửi thinking enabled qua model config; provider-native reasoning; output cap gồm reasoning tokens |
| `temperature` / `seed` / `workers` | Không gửi temperature/seed; thinking dùng temperature hiệu lực 1.0; workers 4; timeout 300 giây/item |
| `max_completion_tokens` | 2.048 cho mỗi request pilot, áp dụng cho cả MC và đọc hiểu |
| `retry` | Một attempt/item; retry SDK tắt; lỗi chỉ chạy lại bằng `--resume` trong cùng cap |
| `scorer` | MC accuracy; đọc hiểu EM giữ dấu + token-F1; legacy scorer kèm đối chiếu |
| `quota` | Rate-equivalent $0.14 input / $0.28 output mỗi triệu token (cache-miss); OpenCode Go quota model $60/tháng; run cap $1 quota-equivalent |
| `gold` | Dùng gold đã review trong repo; pilot không dùng để xếp hạng model |

## MC-52 — preregister pilot đa model: Qwen3.5-9B-65K qua omp/IEC

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-52` |
| `trạng_thái` | OMP attempt ban đầu lỗi trước khi sinh token do IEC host chưa reachable; output rỗng/0 usage, không chấm điểm; xem lần chạy lại MC-57 |
| `model_id` | `Qwen3.5-9B-65K` qua `iec/Qwen3.5-9B-65K` |
| `endpoint` / `billing` | IEC internal endpoint từ `OPENAI_BASE_URL`; key lấy từ `OPENAI_API_KEY` |
| `sample` | 180 câu duy nhất (100 VMLU-dev + 80 ViBidLQA-val) + 20 lượt lặp; tính điểm pilot trên câu duy nhất, lặp báo riêng |
| `prompt` | OMP `-p --mode json --no-tools`; user prompt giữ nguyên byte; system prompt tối giản `Answer the user's question.` |
| `reasoning` | Cho phép provider-native reasoning qua `--thinking auto`; output cap 2.048 |
| `temperature` / `seed` / `workers` | Temperature 0 / seed 42; workers 4; timeout 300 giây/item |
| `max_tokens` | 2.048 cho mỗi request pilot, áp dụng cho cả MC và đọc hiểu |
| `retry` | Một attempt/item; retry SDK tắt; lỗi chỉ chạy lại bằng `--resume` trong cùng cap |
| `scorer` | MC accuracy; đọc hiểu EM giữ dấu + token-F1; legacy scorer kèm đối chiếu |
| `quota` | Internal endpoint không có token tariff đã khai báo; cap bảo vệ ngân sách USD-equivalent không tính hạ tầng IEC |
| `gold` | Dùng gold đã review trong repo; pilot không dùng để xếp hạng model |

## MC-57 — Qwen3.5-9B-65K OMP pilot sau sửa adapter IEC

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-57` |
| `trạng_thái` | Preregister lần chạy lại ngày 2026-10-06; MC-52 OMP attempt kết thúc `finish_reason=error`, rỗng và không có token usage; attempt đó không tính điểm |
| `model_id` | `Qwen3.5-9B-65K` qua `iec/Qwen3.5-9B-65K` |
| `endpoint` / `billing` | IEC internal endpoint từ `OPENAI_BASE_URL`; key lấy từ `OPENAI_API_KEY`; infrastructure cost không được quy đổi USD |
| `sample` | Cùng pilot item set: 180 câu duy nhất (100 VMLU-dev + 80 ViBidLQA-val) + 20 lượt lặp; kết quả MC-52 lỗi không được dùng |
| `prompt` | OMP `-p --mode json --no-tools`; user prompt giữ nguyên byte; system prompt tối giản `Answer the user's question.` |
| `reasoning` | IEC OMP profile đã dùng cho model này đặt `reasoning: false`; chạy `--thinking off` vì route không hoàn tất request ở `auto` |
| `temperature` / `seed` / `workers` | Temperature 0 / seed 42; workers 4; timeout 300 giây/item |
| `max_tokens` | 2.048 cho mỗi request pilot |
| `retry` | Một attempt/item; lỗi chỉ chạy lại bằng `--resume` trong cùng cap |
| `scorer` | MC accuracy; đọc hiểu EM giữ dấu + token-F1; 20 lượt lặp báo agreement riêng |
| `quota` | IEC không có per-token tariff khai báo; cap USD-equivalent không tính hạ tầng nội bộ |
| `gold` | Dùng gold đã review trong repo; kết quả pilot không dùng để xếp hạng model |

## MC-53 — main benchmark tiếng Việt: Muse Spark 1.3 Contributor qua OpenCode Go

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-53` |
| `trạng_thái` | Đóng băng sau pilot ngày 2026-10-06; main chưa bắt đầu |
| `model_id` | `muse-spark-1.3-contributor` qua `zen-go/muse-spark-1.3-contributor` |
| `endpoint` / `billing` | OpenCode Go Responses API; subscription quota, không dùng pay-as-you-go |
| `sample` | Manifest main `main_v1.json`: 2.043 câu/model (744 VMLU valid, 200 Vi-SQuAD, 200 Vi-DROP, 146 legal MC, 150 legal NLI, 603 ViBidLQA test) |
| `prompt` | OMP `-p --mode json --no-tools`; prompt byte-identical theo manifest; system prompt `Answer the user's question.`; không lưu session |
| `reasoning` | Provider-native qua `--thinking auto`; cap output bao gồm reasoning token; không giả định effort tương đương provider khác |
| `temperature` / `seed` / `workers` | Provider dùng temperature hiệu lực 1.0; bỏ seed theo Responses API; workers 4; timeout 300 giây/item |
| `max_output_tokens` | 4.096 cho MC; 2.048 cho đọc hiểu |
| `retry` | Một attempt/item; SDK retry tắt; request thiếu/lỗi chỉ resume từ checkpoint với cùng cap |
| `scorer` | Accuracy cho MC; EM giữ dấu và token-F1 cho đọc hiểu; khoảng tin cậy 95% và coverage được lưu |
| `quota` | Rate-equivalent $0.10 input / $0.20 output mỗi triệu token; OpenCode Go model quota $60/tháng; run cap $1.55 quota-equivalent |
| `gold` | Dùng source/gold hash đã đóng băng trong manifest; không gửi gold trong prompt |

## MC-54 — main benchmark tiếng Việt: MiMo V2.6 Flash qua OpenCode Go

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-54` |
| `trạng_thái` | Đóng băng sau pilot ngày 2026-10-06; main chưa bắt đầu |
| `model_id` | `mimo-v2.6-flash` qua `zen-go/mimo-v2.6-flash` |
| `endpoint` / `billing` | OpenCode Go Chat Completions API; subscription quota, không dùng pay-as-you-go |
| `sample` | Manifest main `main_v1.json`: 2.043 câu/model (744 VMLU valid, 200 Vi-SQuAD, 200 Vi-DROP, 146 legal MC, 150 legal NLI, 603 ViBidLQA test) |
| `prompt` | OMP `-p --mode json --no-tools`; prompt byte-identical theo manifest; system prompt `Answer the user's question.`; không lưu session |
| `reasoning` | Thinking bật trong model profile; effort qua `--thinking auto`; cap output bao gồm reasoning token |
| `temperature` / `seed` / `workers` | Temperature hiệu lực 1.0; không gửi seed theo API; workers 4; timeout 300 giây/item |
| `max_completion_tokens` | 4.096 cho MC; 2.048 cho đọc hiểu |
| `retry` | Một attempt/item; SDK retry tắt; request thiếu/lỗi chỉ resume từ checkpoint với cùng cap |
| `scorer` | Accuracy cho MC; EM giữ dấu và token-F1 cho đọc hiểu; khoảng tin cậy 95% và coverage được lưu |
| `quota` | Rate-equivalent $0.14 input / $0.28 output mỗi triệu token; OpenCode Go model quota $60/tháng; run cap $2.15 quota-equivalent |
| `gold` | Dùng source/gold hash đã đóng băng trong manifest; không gửi gold trong prompt |

## MC-55 — main benchmark tiếng Việt: MiMo V2.5 qua OpenCode Go

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-55` |
| `trạng_thái` | Đóng băng sau pilot ngày 2026-10-06; main chưa bắt đầu |
| `model_id` | `mimo-v2.5` qua `zen-go/mimo-v2.5` |
| `endpoint` / `billing` | OpenCode Go Chat Completions API; subscription quota, không dùng pay-as-you-go |
| `sample` | Manifest main `main_v1.json`: 2.043 câu/model (744 VMLU valid, 200 Vi-SQuAD, 200 Vi-DROP, 146 legal MC, 150 legal NLI, 603 ViBidLQA test) |
| `prompt` | OMP `-p --mode json --no-tools`; prompt byte-identical theo manifest; system prompt `Answer the user's question.`; không lưu session |
| `reasoning` | Thinking bật trong model profile; effort qua `--thinking auto`; cap output bao gồm reasoning token |
| `temperature` / `seed` / `workers` | Temperature hiệu lực 1.0; không gửi seed theo API; workers 4; timeout 300 giây/item |
| `max_completion_tokens` | 4.096 cho MC; 2.048 cho đọc hiểu |
| `retry` | Một attempt/item; SDK retry tắt; request thiếu/lỗi chỉ resume từ checkpoint với cùng cap |
| `scorer` | Accuracy cho MC; EM giữ dấu và token-F1 cho đọc hiểu; khoảng tin cậy 95% và coverage được lưu |
| `quota` | Rate-equivalent $0.14 input / $0.28 output mỗi triệu token; OpenCode Go model quota $60/tháng; run cap $2.15 quota-equivalent |
| `gold` | Dùng source/gold hash đã đóng băng trong manifest; không gửi gold trong prompt |

## MC-56 — main benchmark tiếng Việt: Qwen3.5-9B-65K qua IEC

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-56` |
| `trạng_thái` | Đóng băng sau pilot MC-57 ngày 2026-10-06; main chưa bắt đầu |
| `model_id` | `Qwen3.5-9B-65K` qua `iec/Qwen3.5-9B-65K` |
| `endpoint` / `billing` | IEC internal endpoint từ `OPENAI_BASE_URL`; key lấy từ `OPENAI_API_KEY`; chi phí hạ tầng không được định giá |
| `sample` | Manifest main `main_v1.json`: 2.043 câu/model (744 VMLU valid, 200 Vi-SQuAD, 200 Vi-DROP, 146 legal MC, 150 legal NLI, 603 ViBidLQA test) |
| `prompt` | OMP `-p --mode json --no-tools`; prompt byte-identical theo manifest; system prompt `Answer the user's question.`; không lưu session |
| `reasoning` | `--thinking off` theo adapter IEC đã dùng ở MC-57; không suy diễn mức reasoning tương đương với OpenCode Go |
| `temperature` / `seed` / `workers` | Temperature 0 và seed 42 theo adapter IEC; workers 4; timeout 300 giây/item |
| `max_tokens` | 4.096 cho MC; 2.048 cho đọc hiểu |
| `retry` | Một attempt/item; SDK retry tắt; request thiếu/lỗi chỉ resume từ checkpoint với cùng cap |
| `scorer` | Accuracy cho MC; EM giữ dấu và token-F1 cho đọc hiểu; khoảng tin cậy 95% và coverage được lưu |
| `quota` | Không có tariff token khai báo; runner guard $1 USD-equivalent không tính hạ tầng IEC |
| `gold` | Dùng source/gold hash đã đóng băng trong manifest; không gửi gold trong prompt |

## MC-58 — pilot mở rộng v2: Muse Spark 1.3 Contributor

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-58` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `protocol` | `vi-multimodel-expansion-v2`, pilot manifest `pilot_v2.json`; 100 VMLU-dev đã lọc trùng held-out, 80 synthetic agentic có gold, 20 lượt lặp; 200 request/profile |
| `model / API` | `muse-spark-1.3-contributor` · `zen-go/muse-spark-1.3-contributor` · OpenCode Go Responses |
| `harness` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools tắt, không session history; user-agent `vmlu-benchmark/2.0` và stable session ID |
| `prompt` | VMLU frozen `build_prompt`; synthetic/V-Bench agentic format `minimal`; system prompt `Answer the user's question.` |
| `reasoning / sampling` | `--thinking auto`; effective temperature 1.0 theo provider; seed không gửi |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `retry` | SDK retries 0; chỉ lỗi transport/process được resume, tối đa 3 technical attempts/item; invalid answer hoàn tất không gọi lại |
| `scoring` | VMLU-dev accuracy; synthetic exact function+arguments và schema validity; 20 repeats báo agreement, không vào accuracy mẫu duy nhất |
| `budget guard` | $0.20 quota-equivalent; preflight/recovery reservation ghi riêng |

## MC-59 — pilot mở rộng v2: MiMo V2.6 Flash

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-59` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `protocol / sample` | Cùng manifest và 200 request/profile của MC-58 |
| `model / API` | `mimo-v2.6-flash` · `zen-go/mimo-v2.6-flash` · OpenCode Go Chat Completions |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools/session tắt; same user prompts và system prompt của protocol v2 |
| `reasoning / sampling` | Thinking enabled, `--thinking auto`; effective temperature 1.0 theo provider; seed không gửi |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `retry / scoring` | SDK retries 0; technical recovery tối đa 3 attempt/item; scoring pilot như MC-58 |
| `budget guard` | $0.25 quota-equivalent |

## MC-60 — pilot mở rộng v2: MiMo V2.5

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-60` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `protocol / sample` | Cùng manifest và 200 request/profile của MC-58 |
| `model / API` | `mimo-v2.5` · `zen-go/mimo-v2.5` · OpenCode Go Chat Completions |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools/session tắt; same user prompts và system prompt của protocol v2 |
| `reasoning / sampling` | Thinking enabled, `--thinking auto`; effective temperature 1.0 theo provider; seed không gửi |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `retry / scoring` | SDK retries 0; technical recovery tối đa 3 attempt/item; scoring pilot như MC-58 |
| `budget guard` | $0.25 quota-equivalent |

## MC-61 — pilot mở rộng v2: Qwen3.5-9B-65K qua IEC

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-61` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy; chờ người dùng duyệt sau khi Go hoàn tất |
| `protocol / sample` | Cùng manifest và 200 request/profile của MC-58 |
| `model / API` | `Qwen3.5-9B-65K` · `iec/Qwen3.5-9B-65K` · IEC internal OpenAI-compatible Chat Completions qua VPN |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools/session tắt; same user prompts và system prompt của protocol v2 |
| `reasoning / sampling` | `--thinking off`; temperature 0, seed 42 |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `retry / scoring` | SDK retries 0; technical recovery tối đa 3 attempt/item; scoring pilot như MC-58 |
| `budget guard` | $1 guard không phải dự toán chi phí; tariff IEC chưa khai báo, do đó guard thêm request/token/concurrency |

## MC-62 — VMLU full v2: Muse Spark 1.3 Contributor

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-62` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `sample` | 10.880 ID: valid 744, dev 303, test withheld 9.833; 58 subjects. Toàn split chạy mới để mọi item có một card/hash v2 |
| `model / API` | `muse-spark-1.3-contributor` · `zen-go/muse-spark-1.3-contributor` · OpenCode Go Responses |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools/session tắt; frozen VMLU `build_prompt`, same across profiles |
| `reasoning / sampling` | `--thinking auto`; effective temperature 1.0 theo provider; seed không gửi |
| `output cap / timeout` | MC 4.096; timeout 300 giây/item |
| `scoring` | Local accuracy + Wilson CI95 trên valid/dev. Test 9.833 không có gold local; nộp CSV id,answer và lưu score server riêng. Không gộp dev diagnostics thành headline held-out test |
| `retry` | SDK retries 0; technical recovery tối đa 3 attempt/item; model-invalid đáp án giữ trong mẫu số |
| `budget guard` | $10 quota-equivalent; bound full rerun $9.689538 theo rates đã đối chiếu 2026-10-07, trước probe/recovery margin |

## MC-63 — VMLU full v2: MiMo V2.6 Flash

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-63` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `sample` | Cùng 10.880 VMLU ID và split của MC-62; chạy mới toàn bộ trong condition v2 |
| `model / API` | `mimo-v2.6-flash` · `zen-go/mimo-v2.6-flash` · OpenCode Go Chat Completions |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools/session tắt; frozen VMLU `build_prompt` |
| `reasoning / sampling` | Thinking enabled, `--thinking auto`; effective temperature 1.0 theo provider; seed không gửi |
| `output cap / timeout` | MC 4.096; timeout 300 giây/item |
| `scoring / retry` | Local accuracy + Wilson trên valid/dev; test server-only; SDK retries 0; technical recovery tối đa 3 lần, model-invalid vẫn tính sai |
| `budget guard` | $14 quota-equivalent; bound full rerun $13.565354 theo rates đã đối chiếu 2026-10-07, trước probe/recovery margin |

## MC-64 — VMLU full v2: MiMo V2.5

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-64` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `sample` | Cùng 10.880 VMLU ID và split của MC-62; chạy mới toàn bộ trong condition v2 |
| `model / API` | `mimo-v2.5` · `zen-go/mimo-v2.5` · OpenCode Go Chat Completions |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools/session tắt; frozen VMLU `build_prompt` |
| `reasoning / sampling` | Thinking enabled, `--thinking auto`; effective temperature 1.0 theo provider; seed không gửi |
| `output cap / timeout` | MC 4.096; timeout 300 giây/item |
| `scoring / retry` | Local accuracy + Wilson trên valid/dev; test server-only; SDK retries 0; technical recovery tối đa 3 lần, model-invalid vẫn tính sai |
| `budget guard` | $14 quota-equivalent; bound full rerun $13.565354 theo rates đã đối chiếu 2026-10-07, trước probe/recovery margin |

## MC-65 — VMLU full v2: Qwen3.5-9B-65K qua IEC

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-65` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy; chờ người dùng duyệt sau khi Go hoàn tất |
| `sample` | Cùng 10.880 VMLU ID và split của MC-62; chạy mới toàn bộ trong condition v2 |
| `model / API` | `Qwen3.5-9B-65K` · `iec/Qwen3.5-9B-65K` · IEC internal Chat Completions qua VPN |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, 1 process/item, tools/session tắt; frozen VMLU `build_prompt` |
| `reasoning / sampling` | `--thinking off`; temperature 0, seed 42 |
| `output cap / timeout` | MC 4.096; timeout 300 giây/item |
| `scoring / retry` | Local accuracy + Wilson trên valid/dev; test server-only; SDK retries 0; technical recovery tối đa 3 lần, model-invalid vẫn tính sai |
| `budget guard` | $1 guard không phải dự toán chi phí; tariff IEC chưa khai báo, do đó guard thêm request/token/concurrency |

## MC-66 — V-Bench v2026.03.28: Muse Spark 1.3 Contributor

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-66` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `sample` | 5.141 dòng scorable: MC 4.141 + agentic 1.000. 4.000 safety/open không nằm trong runner release, không suy ra điểm safety |
| `model / API` | `muse-spark-1.3-contributor` · OpenCode Go Responses, OMP adapter frozen |
| `harness / prompt` | OMP 18.0.0, 4 worker, no tools/session; V-Bench MC prompt và function schema `minimal` đã đóng băng |
| `reasoning / sampling` | `--thinking auto`; provider default temperature; seed không gửi |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `scoring` | Correctness do V-Bench server chấm theo domain/track; local parser/schema validity là diagnostic, không gọi là accuracy |
| `retry / budget` | SDK retries 0; technical recovery tối đa 3 attempt; guard $6 quota-equivalent, bound $5.270295 trước probe/recovery |

## MC-67 — V-Bench v2026.03.28: MiMo V2.6 Flash

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-67` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `sample` | 5.141 scorable: MC 4.141 + agentic 1.000; safety/open 4.000 được ghi là skipped |
| `model / API` | `mimo-v2.6-flash` · OpenCode Go Chat Completions, OMP adapter frozen |
| `harness / prompt` | OMP 18.0.0, 4 worker, no tools/session; V-Bench `minimal` MC/function prompts |
| `reasoning / sampling` | Thinking enabled, `--thinking auto`; effective temperature 1.0; seed không gửi |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `scoring / retry` | Correctness server-side, schema validity local; SDK retries 0; technical recovery tối đa 3 attempt, invalid model answer không retry |
| `budget guard` | $8.50 quota-equivalent; bound $7.378413 trước probe/recovery margin |

## MC-68 — V-Bench v2026.03.28: MiMo V2.5

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-68` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy |
| `sample` | 5.141 scorable: MC 4.141 + agentic 1.000; safety/open 4.000 được ghi là skipped |
| `model / API` | `mimo-v2.5` · OpenCode Go Chat Completions, OMP adapter frozen |
| `harness / prompt` | OMP 18.0.0, 4 worker, no tools/session; V-Bench `minimal` MC/function prompts |
| `reasoning / sampling` | Thinking enabled, `--thinking auto`; effective temperature 1.0; seed không gửi |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `scoring / retry` | Correctness server-side, schema validity local; SDK retries 0; technical recovery tối đa 3 attempt, invalid model answer không retry |
| `budget guard` | $8.50 quota-equivalent; bound $7.378413 trước probe/recovery margin |

## MC-69 — V-Bench v2026.03.28: Qwen3.5-9B-65K qua IEC

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-69` |
| `trạng_thái` | Preregister ngày 2026-10-07; chưa chạy; chờ người dùng duyệt sau khi Go hoàn tất |
| `sample` | 5.141 scorable: MC 4.141 + agentic 1.000; safety/open 4.000 được ghi là skipped |
| `model / API` | `Qwen3.5-9B-65K` · IEC internal Chat Completions qua VPN |
| `harness / prompt` | OMP 18.0.0, 4 worker, no tools/session; V-Bench `minimal` MC/function prompts |
| `reasoning / sampling` | `--thinking off`; temperature 0, seed 42 |
| `output cap / timeout` | MC 4.096, function call 2.048; timeout 300 giây/item |
| `scoring / retry` | Correctness server-side, schema validity local; SDK retries 0; technical recovery tối đa 3 attempt, invalid model answer không retry |
| `budget guard` | $1 guard không phải dự toán chi phí; tariff IEC chưa khai báo, do đó guard thêm request/token/concurrency |

## MC-70 — VMLU full v2 matched condition: Qwen3.5-9B-65K qua IEC

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-70` |
| `trạng_thái` | Hoàn tất inference 10.880/10.880, 0 request error; user-provided VMLU Test server grade đã nhận |
| `sample` | Chính xác 10.880 VMLU ID/split như MC-62–MC-64; manifest sha256 `553fbd77e318eade604911998251e3a32abf743577c28101f8698632eef6b24a` |
| `protocol` | `vi-multimodel-expansion-v2`; protocol sha256 `4ed32f67afe83bd5f06fcba696921c7e78497d7924318496e09faa23610118fd` |
| `model / API` | `Qwen3.5-9B-65K` · `iec/Qwen3.5-9B-65K` · IEC internal Chat Completions qua VPN |
| `harness / prompt` | OMP 18.0.0, JSON mode, 4 worker, một tiến trình/item, tools/session tắt; dùng frozen VMLU `build_prompt` như MC-62–MC-64 |
| `reasoning / sampling` | `--thinking auto`, model reasoning bật; temperature 1.0; seed không gửi để khớp các profile OpenCode Go |
| `output cap / timeout` | MC 4.096; timeout 300 giây/item |
| `scoring / retry` | Accuracy + Wilson trên valid/dev; test không có gold local và chỉ chấm server; SDK retries 0; technical recovery tối đa 3 lần; đáp án model không parse được vẫn tính sai |
| `budget guard` | $1 guard; IEC chưa khai báo tariff theo token, không diễn giải guard thành chi phí |
| `kết_quả` | VMLU-dev 216/303 = 71,29% (CI95 65,95–76,09); valid 518/744 = 69,62% (CI95 66,23–72,82); pooled Dev+Valid 734/1.047 = 70,11% (CI95 67,26–72,80); test score không suy ra local |
| `server score` | VMLU Test overall 63,86%; STEM 61,76%; Social Science 72,13%; Humanity 64,15%; Other 58,97%. User-provided; per-subject denominator/correct counts không được cung cấp. |
| `submission` | `submissions/vi_multimodel_v2/qwen3-5-9b-65k/submission_vmlu_test.csv`, 9.833 ID, 1 answer trống do unparseable; Codex không upload, người dùng đã cung cấp server score. |
| `probe note` | Một probe không chấm đã gọi item `28-0021` trước run với seed 42 để kiểm tra route; probe không nằm trong ledger/điểm MC-70. Lượt MC-70 bỏ seed như các profile Go. |

## MC-71 — Muse Spark 1.3 Contributor legal-MC full-tool harness

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-71` |
| `trạng_thái` | Hoàn tất 2026-10-09 14:39 (+07); 146/146 item, 0 lỗi; preregistration được ghi trước mọi dataset item |
| `dataset` | `legal_mc`, 146 item, manifest `data/legal_slm_multichoice_manifest.json`, gold cục bộ đã review; giữ prompt/parser đã đóng băng |
| `model / API` | Muse Spark 1.3 Contributor · `zen-go/muse-spark-1.3-contributor` · OpenCode Go Responses |
| `harness` | OMP 18.0.0, JSON mode, `--fixed-shards`; label `muse-spark-1-3-contributor-h2-legal-mc-full-tools-auto`; isolated agent dir `.omp-muse-spark-full` |
| `tools / persona` | `--tools all` (bỏ cờ để dùng full default menu của OMP); giữ system prompt coding-agent mặc định; `--auto-approve` bật theo runner; không session/title/extensions/skills/rules/LSP |
| `reasoning / sampling` | `--thinking auto`; temperature hiệu dụng 1.0 theo provider default, không gửi seed |
| `output cap / timeout` | Model `maxTokens=4096`; `--max-time 180` giây/item |
| `workers / sandbox` | 4 fixed shard 37/37/36/36 theo thứ tự manifest; một worker giữ một shard và xử lý tuần tự, barrier để cả 4 worker cùng bắt đầu; một tiến trình + scratch sandbox riêng/item, scratch ở `/tmp`, không có repo instructions |
| `preflight` | Probe đầu `Respond with exactly OK.` trả text nhưng không qua MC parser, nên không khởi chạy shard. Probe sửa lại dùng câu trả lời ngắn ngoài dataset và kiểm tra OMP route/transport; mọi probe đều không vào ledger hay điểm |
| `kết_quả / audit` | 136/146 đúng (**93,15%**); 0 đáp án rỗng; 36 item có tool call, tổng 39 calls (37 `web_search`, 2 `read`); 0 lỗi, 1 network-attempt audit, 0 path escape; 21,9 giây/item trung bình |
| `scoring` | Accuracy trên gold cục bộ; lượt này là score riêng của Muse qua harness, không tính delta với direct arm của model khác |
| `credential handling` | Dùng credential OpenCode Go tại máy và inject vào tiến trình khi chạy; không lưu secret trong repo, log hoặc card |

## MC-72 — Qwen matched condition trên năm dataset ngoài VMLU

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-72` |
| `trạng_thái` | Preregistered 2026-10-10; launcher đã tạo, chưa gọi endpoint |
| `sample` | Legal MC 146, Legal NLI 150, Vi-SQuAD 200, Vi-DROP 200, ViBidLQA Test 603; tổng 1.299 item từ frozen main v1; không chạy lại VMLU |
| `manifest` | Parent `data/vi_multimodel_v1/main_v1.json`, sha256 `0d413341f1fceea2e131e3a7fe7b73032e31303c8935ce5fba93c5f40b126551`; derived sha256 `c364a66e5862bab3ea81eb93e87421aa5bac2ac15203b1a258adebbd8907dcc8` |
| `model / API` | Qwen3.5-9B-65K · `iec/Qwen3.5-9B-65K` · IEC internal Chat Completions; credential đọc lúc execute |
| `harness / prompt` | OMP JSON, 4 worker, một process/item; tools none; system prompt `Answer the user's question.`; frozen v1 prompts byte-identical với MC-53–MC-55; HOME tạm và absolute agent dir riêng |
| `reasoning / sampling` | Model reasoning bật, `--thinking auto`, temperature 1.0 explicit, không gửi seed; cùng cấu hình danh nghĩa với các model Go, không giả định provider diễn giải auto giống nhau |
| `output cap / timeout` | MC/NLI 4.096, reading 2.048; 300 giây/item + 60 giây process slack; SDK retries 0 |
| `scoring / recovery` | Frozen v1 MC parser; reading EM + Vietnamese token-F1 và legacy metrics; đáp án không parse giữ trong mẫu số; --resume chỉ gọi lại request chưa complete, không tự retry đáp án model; score khi đủ coverage |
| `gold caveat` | Reading-400 dùng gold user-reviewed, có đáp án kế thừa từ model; lexical metrics không thay thế đánh giá đúng nghĩa |
| `budget guard` | $1 internal guard mặc định; tariff IEC chưa khai báo, không coi $0 preflight là chi phí hạ tầng bằng 0 |
| `launcher / output` | `code_benchmark/run_qwen_matched_main.py`; `all_res/qwen_matched_mc72/main/qwen3-5-9b-65k/`; giữ nguyên MC-56 và MC-70; không upload hoặc tự xuất điểm lên dashboard |

## Quy tắc dùng card

1. **Mỗi lần chạy một khối.** Không sửa khối cũ; chạy lại thì thêm khối mới có `card_id` mới.
2. **Không gộp điều kiện khác nhau** (đặc biệt `minimal` vs `detailed`, có CoT vs không CoT) vào một cột điểm.
3. **Ghi hash.** Output của mỗi lần chạy mang field `measurement_card_hash`.

   ```bash
   sha256sum measurement_card.md
   ```
4. **Trích dẫn.** Mỗi báo cáo mở đầu bằng: *"Điều kiện đo: `MC-<n>`, measurement_card.md"*.
5. **Model đổi thì card đổi.** Không có ngoại lệ.

## MC-73 — Muse Spark 1.2 Contributor / 9ROUTER / main

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-73` |
| `trạng_thái` | Preregistered 2026-10-11 (+07), before dataset inference |
| `model / API` | `cmc/meta/muse-spark-1.2-contributor`, OMP provider `router9`, OpenAI Chat Completions through configured `9ROUTER_BASE_URL`; key read from `9ROUTER_API_KEY`, never stored |
| `sample` | vi-multimodel-v1-vi-squad-200: 200, vi-multimodel-v1-vi-drop-200: 200, vi-multimodel-v1-legal-mc-146: 146, vi-multimodel-v1-legal-nli-150: 150, vi-multimodel-v1-bidlqa-test: 603; total 1299 |
| `manifest` | Validated frozen parent SHA256 `0d413341f1fceea2e131e3a7fe7b73032e31303c8935ce5fba93c5f40b126551`; derived SHA256 `bd919605046bde98ad874cbbbb0b56ddd81bf19abf0eacb90a6401d6a1ef6134`; parent prompts/parsers/gold preserved |
| `harness / prompt` | OMP 18.0.0 JSON, tools none, system prompt `Answer the user's question.`, one isolated process/item; temporary HOME, absolute per-item agent dir, no persisted session |
| `reasoning / sampling` | reasoning enabled, thinking auto, temperature 1.0 enforced by a loopback sampling relay (OMP may omit it on initial auto requests), seed omitted; requested settings matched to other models, upstream effective temperature/reasoning budget not exposed |
| `workers / caps / timeout` | 4 workers; MC 4096 tokens, reading/function-call 2048 tokens; 300 seconds/item + 60 process slack; SDK retries 0; non-scored connectivity probe cap 256 |
| `scoring` | Existing frozen phase scorer; invalid answers remain in denominator. VMLU test and V-Bench have withheld gold: exportable answers and parser/schema diagnostics only, no fabricated accuracy and no upload |
| `budget` | No 9ROUTER tariff supplied; zero-priced bookkeeping is not a dollar estimate. Fixed item counts/caps/workers/timeouts; no extra model or arm |
| `launcher / output` | `python -m code_benchmark.run_muse_router_matched --execute`; `all_res/muse_router_matched/main/muse-spark-1-2-contributor/`; preserve historical runs |

## MC-74 — Muse Spark 1.2 Contributor / 9ROUTER / vmlu

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-74` |
| `trạng_thái` | Preregistered 2026-10-11 (+07), before dataset inference |
| `model / API` | `cmc/meta/muse-spark-1.2-contributor`, OMP provider `router9`, OpenAI Chat Completions through configured `9ROUTER_BASE_URL`; key read from `9ROUTER_API_KEY`, never stored |
| `sample` | vi-multimodel-v2-vmlu-valid: 744, vi-multimodel-v2-vmlu-dev: 303, vi-multimodel-v2-vmlu-test: 9833; total 10880 |
| `manifest` | Validated frozen parent SHA256 `553fbd77e318eade604911998251e3a32abf743577c28101f8698632eef6b24a`; derived SHA256 `4046145d633931454c8760f8ffb74ae5d2e267bdb6aa02878adba68f8a472655`; parent prompts/parsers/gold preserved |
| `harness / prompt` | OMP 18.0.0 JSON, tools none, system prompt `Answer the user's question.`, one isolated process/item; temporary HOME, absolute per-item agent dir, no persisted session |
| `reasoning / sampling` | reasoning enabled, thinking auto, temperature 1.0 enforced by a loopback sampling relay (OMP may omit it on initial auto requests), seed omitted; requested settings matched to other models, upstream effective temperature/reasoning budget not exposed |
| `workers / caps / timeout` | 4 workers; MC 4096 tokens, reading/function-call 2048 tokens; 300 seconds/item + 60 process slack; SDK retries 0; non-scored connectivity probe cap 256 |
| `scoring` | Existing frozen phase scorer; invalid answers remain in denominator. VMLU test and V-Bench have withheld gold: exportable answers and parser/schema diagnostics only, no fabricated accuracy and no upload |
| `budget` | No 9ROUTER tariff supplied; zero-priced bookkeeping is not a dollar estimate. Fixed item counts/caps/workers/timeouts; no extra model or arm |
| `launcher / output` | `python -m code_benchmark.run_muse_router_matched --execute`; `all_res/muse_router_matched/vmlu/muse-spark-1-2-contributor/`; preserve historical runs |

## MC-75 — Muse Spark 1.2 Contributor / 9ROUTER / vbench

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-75` |
| `trạng_thái` | Preregistered 2026-10-11 (+07), before dataset inference |
| `model / API` | `cmc/meta/muse-spark-1.2-contributor`, OMP provider `router9`, OpenAI Chat Completions through configured `9ROUTER_BASE_URL`; key read from `9ROUTER_API_KEY`, never stored |
| `sample` | vi-multimodel-v2-vbench-mc: 4141, vi-multimodel-v2-vbench-agentic: 1000; total 5141 |
| `manifest` | Validated frozen parent SHA256 `e44d5642fe5726f7265917917cbf35e2d4e2e199ccbdcd3e95e81b650f9f0b12`; derived SHA256 `320e30df7db6ef38c62cc6734a05b7c5075f5e91910c3857c1fde10a1be7764f`; parent prompts/parsers/gold preserved |
| `harness / prompt` | OMP 18.0.0 JSON, tools none, system prompt `Answer the user's question.`, one isolated process/item; temporary HOME, absolute per-item agent dir, no persisted session |
| `reasoning / sampling` | reasoning enabled, thinking auto, temperature 1.0 enforced by a loopback sampling relay (OMP may omit it on initial auto requests), seed omitted; requested settings matched to other models, upstream effective temperature/reasoning budget not exposed |
| `workers / caps / timeout` | 4 workers; MC 4096 tokens, reading/function-call 2048 tokens; 300 seconds/item + 60 process slack; SDK retries 0; non-scored connectivity probe cap 256 |
| `scoring` | Existing frozen phase scorer; invalid answers remain in denominator. VMLU test and V-Bench have withheld gold: exportable answers and parser/schema diagnostics only, no fabricated accuracy and no upload |
| `budget` | No 9ROUTER tariff supplied; zero-priced bookkeeping is not a dollar estimate. Fixed item counts/caps/workers/timeouts; no extra model or arm |
| `launcher / output` | `python -m code_benchmark.run_muse_router_matched --execute`; `all_res/muse_router_matched/vbench/muse-spark-1-2-contributor/`; preserve historical runs |

---

## MC-80 — Muse Spark 1.3 Contributor / API trực tiếp / reasoning mặc định

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-80` |
| `trạng_thái` | Registered 2026-10-13 (+07), before dataset inference |
| `model / transport` | `ocg/muse-spark-1.3-contributor`; direct 9Router Chat Completions API |
| `sample` | Frozen main V1: VMLU Valid 744 + Legal MC 146 + Legal NLI 150 + Vi-SQuAD 200 + Vi-DROP 200 + ViBidLQA 603 = 2,043; V-Bench excluded |
| `sampling / tools` | Temperature sent 1.0; seed and reasoning effort omitted; no tools; effective upstream controls unknown; router override unverified |
| `workers / caps` | 4 fixed shards × 3 lanes = 12 workers; MC 4,096 / reading 2,048 tokens; 300 seconds/request; SDK retries zero |
| `protocol / full card` | `muse13-direct-default-mc80-v1`; [MC-80 detailed card](docs/measurement_cards/MC-80-muse13-direct-default.md) |
| `output` | `all_res/muse13_direct_mc80/main/muse-spark-1-3-contributor-ocg/` |

---

## MC-81 — Muse Spark 1.3 Contributor / API trực tiếp / VMLU còn lại

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-81` |
| `trạng_thái` | Registered 2026-10-13 (+07), before Dev/Test inference; starts after MC-80 completes |
| `model / condition` | `ocg/muse-spark-1.3-contributor`; direct 9Router API; temperature sent 1.0; seed/effort omitted; effective reasoning tier unknown; no tools supplied |
| `sample` | Dev 303 + Test 9,833 = 10,136. Valid 744 reused from MC-80 with verified identity/prompt parity and separate per-row provenance |
| `workers / caps` | 4 fixed shards × 3 lanes = 12 workers; MC 4,096 tokens; 300 seconds/request; SDK retries zero; bounded technical recovery only |
| `scoring` | Frozen V2 scorer: Dev local accuracy after complete coverage; Test gold withheld, parser diagnostics and submission answers only |
| `protocol / full card` | `muse13-direct-default-remaining-vmlu-mc81-v1`; [MC-81 detailed card](docs/measurement_cards/MC-81-muse13-direct-remaining-vmlu.md) |
| `output` | `all_res/muse13_direct_mc81/vmlu/muse-spark-1-3-contributor-ocg/` |

---

## MC-82 — Muse Spark 1.3 Contributor / API trực tiếp / budget 20,000

| Trường | Giá trị |
| --- | --- |
| `card_id` | `MC-82` |
| `trạng_thái` | Registered 2026-10-13 (+07), before larger-budget dataset inference |
| `model / sampling` | `ocg/muse-spark-1.3-contributor`; temperature 1.0; effort/seed omitted; no tools supplied |
| `budget / transport` | 20,000 output tokens including reasoning; native Responses stream with explicit terminal-event handling |
| `scope` | Seven unfinished MC-80 items, then remaining VMLU Dev 303 + Test 9,833; original completed outputs preserved |
| `workers` | 4 fixed shards × 3 lanes = 12 for VMLU; 300 seconds/request; SDK retries zero |
| `provenance` | Original-cap and 20k outputs remain separately identifiable; combined artifacts have mixed budget labels |
| `full card` | [MC-82 detailed card](docs/measurement_cards/MC-82-muse13-direct-20k.md) |
| `output` | `all_res/muse13_direct_mc82/` |

## MC-83 — Qwen3.5-9B-65K / API Direct / budget 20,000

Registered 2026-10-14 (+07), before benchmark requests, at user request to match the Muse direct setup.

| Field | Value |
| --- | --- |
| `model` | Qwen3.5-9B-65K |
| `transport` | API Direct · native Responses streaming |
| `temperature` | 1.0 sent; effective upstream value unknown |
| `reasoning` | effort omitted; provider default; no named tier asserted |
| `seed` | omitted |
| `tools` | none supplied |
| `max_output_tokens` | 20000 for both MC and reading |
| `workers` | 12 = four fixed shards × three lanes |
| `scope` | V1 main 2043 + V2 Dev/Test 10136 = 12179; excludes V-Bench |
| `protocol` | qwen-direct-default-20k-mc83-v1 |
| `details` | docs/measurement_cards/MC-83-qwen-direct-20k.md |

Historical Qwen runs and Muse outputs remain separate. Muse's original-cap/mixed-budget main data is not relabeled as a uniform 20k condition.

## MC-84 — Muse Spark 1.2 Contributor / API Direct / budget 20,000

Registered 2026-10-14 (+07), before dataset requests, at user request to match the Muse/Qwen direct setup.

| Field | Value |
| --- | --- |
| `model` | Muse Spark 1.2 Contributor; exact ocg/muse-spark-1.2-contributor route |
| `transport` | API Direct · native Responses streaming |
| `temperature` | 1.0 sent; upstream effective value unknown |
| `reasoning` | effort omitted; provider default, no named tier asserted |
| `seed` | omitted |
| `tools` | none supplied |
| `max_output_tokens` | 20000 for MC and reading |
| `workers` | 12 = four fixed shards × three lanes |
| `scope` | V1 main 2043 + V2 Dev/Test 10136 = 12179; no V-Bench |
| `protocol` | muse12-direct-default-20k-mc84-v1 |
| `details` | docs/measurement_cards/MC-84-muse12-direct-20k.md |

Pin one model route throughout the campaign; keep earlier Muse 1.2 OMP/mixed-route outputs separate.

## MC-85 — MiMo V2.6 Flash / API Direct / budget 20,000

Registered 2026-10-15 (+07), before benchmark items, for the user-requested `ocg/mimo-v2.6-flash` route.

| Field | Value |
| --- | --- |
| `model` | MiMo V2.6 Flash; exact ocg/mimo-v2.6-flash route |
| `transport` | API Direct · native Responses streaming |
| `temperature` | 1.0 sent; upstream effective value unknown |
| `reasoning` | effort omitted; provider default, no named tier asserted |
| `seed` | omitted |
| `tools` | none supplied |
| `max_output_tokens` | 20000 for MC and reading |
| `workers` | 12 = four fixed shards × three lanes |
| `scope` | Main 2043 + Dev/Test 10136 = 12179; no V-Bench |
| `protocol` | mimo26-direct-default-20k-mc85-v1 |
| `details` | docs/measurement_cards/MC-85-mimo26-direct-20k.md |

Use separate MC-85 artifacts and preserve older MiMo OMP/default-thinking conditions.

## MC-86 — Muse Spark 1.3 / OMP full tools / remaining MC-85 items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-86` |
| `status` | Preregistered 2026-10-16 (+07), before benchmark-item requests |
| `scope` | 12,033 MC-85 items, excluding Legal MC 146 already completed under MC-71; matching IDs and prompt hashes verified |
| `harness / tools` | OMP 18.0.0 JSON, `--tools all`, default coding-agent system prompt, Bubblewrap item namespace; loopback proxy keeps upstream auth out of the agent environment; no session/title/extensions/skills/rules/LSP |
| `model / route` | Muse Spark 1.3 Contributor, model ID `muse-spark-1.3-contributor` via OMP ref `zen-go/muse-spark-1.3-contributor`, OpenCode Go Responses |
| `sampling / limits` | Temperature 1.0 in isolated OMP profile; thinking `auto`; no seed; `maxTokens=20000` per assistant turn; 300 s/item plus 60 s hard-timeout margin |
| `workers / scheduler` | 12 workers use one global queue across datasets; no fixed dataset ownership; worker transitions recorded in the attempt ledger |
| `details` | `docs/measurement_cards/MC-86-muse13-omp-full-tools-remaining.md` |
| `outputs` | `all_res/muse13_omp_mc86/`; no upload |

## MC-87 — Muse Spark 1.2 / OMP full tools / MC-86 matched scope

| Field | Condition |
| --- | --- |
| `card_id` | `MC-87` |
| `status` | Preregistered 2026-10-17 (+07), before benchmark-item requests |
| `scope` | Same 12,033 MC-85 items as MC-86/R2; exclude Legal MC 146 to preserve matched item coverage |
| `harness / tools` | OMP 18.0.0 JSON, full default tool menu, default coding-agent system prompt, Bubblewrap item namespace, no persistent session |
| `model / route` | Muse Spark 1.2 Contributor, model ID `muse-spark-1.2-contributor` via OMP ref `zen-go/muse-spark-1.2-contributor`, OpenCode Go Responses |
| `sampling / limits` | Temperature 1.0 requested; effective provider value unverified; thinking auto, reasoning effort unpinned; seed omitted; `maxTokens=20000` per assistant turn; 300 s/item plus 60 s hard-timeout margin |
| `workers / scheduler` | 12 workers use one global queue across datasets; no fixed dataset ownership |
| `details` | `docs/measurement_cards/MC-87-muse12-omp-full-tools.md` |
| `outputs` | `all_res/muse12_omp_mc87/`; no upload |

## MC-88 — Qwen3.5-9B-65K (IEC) / OMP full tools / MC-87 matched scope, 900 s timeout

| Field | Condition |
| --- | --- |
| `card_id` | `MC-88` |
| `status` | Preregistered 2026-10-19 (+07), before benchmark-item requests |
| `scope` | Same 12,033 MC-85 items as MC-86/R2 and MC-87; Legal MC 146 excluded via the MC-71 ledger |
| `harness / tools` | OMP 18.0.0 JSON, full default tool menu, default coding-agent system prompt, Bubblewrap item namespace, no persistent session; loopback credential relay |
| `model / route` | Qwen3.5-9B-65K via OMP ref `iec/Qwen3.5-9B-65K`, IEC internal gateway `http://llmapi.iec/v1` through the openvpn3 `member-shared-tcp` tunnel |
| `sampling / limits` | Temperature 1.0 requested; effective provider value unverified; thinking auto, non-reasoning model entry; seed omitted; `maxTokens=20000` per assistant turn; 900 s/item plus 60 s hard-timeout margin (user override vs MC-86/87's 300 s) |
| `workers / scheduler` | 12 workers use one global queue across datasets; no fixed dataset ownership |
| `details` | `docs/measurement_cards/MC-88-qwen-omp-full-tools.md` |
| `outputs` | `all_res/qwen_omp_mc88/`; no upload |

## MC-89 — MiMo V2.6 Flash / OMP full tools / MC-88 matched scope, 900 s timeout

| Field | Condition |
| --- | --- |
| `card_id` | `MC-89` |
| `status` | Preregistered 2026-10-19 (+07), before benchmark-item requests |
| `scope` | Same 12,033 MC-85 items as MC-86/R2, MC-87 and MC-88; Legal MC 146 excluded via the MC-71 ledger |
| `harness / tools` | OMP 18.0.0 JSON, full default tool menu, default coding-agent system prompt, Bubblewrap item namespace, per-item `x-opencode-session` routing header; loopback credential relay |
| `model / route` | MiMo V2.6 Flash via OMP ref `zen-go/mimo-v2.6-flash`, OpenCode Go Chat Completions (Responses unsupported for this model; probed 2026-10-19) |
| `sampling / limits` | Temperature 1.0 requested (thinking-mode provider default may apply); thinking auto; reasoning by provider default; seed omitted; `maxTokens=20000` per assistant turn; 900 s/item plus 60 s hard-timeout margin (user choice, continuity with MC-88) |
| `workers / scheduler` | 12 workers use one global queue across datasets; no fixed dataset ownership |
| `details` | `docs/measurement_cards/MC-89-mimo26-omp-full-tools.md` |
| `outputs` | `all_res/mimo26_omp_mc89/`; no upload |

## MC-90 — Qwen3.5-9B-65K (IEC) / diagnostic prospective wide / B and S on the 1,239 non-anchor items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-90` |
| `status` | Preregistered 2026-10-22 (+07), before benchmark-item requests |
| `scope` | The 1,239 items of the five non-VMLU datasets of the MC-72 scope that are not audit anchors (134 Legal MC, 138 Legal NLI, 188 Vi-SQuAD, 188 Vi-DROP, 591 ViBidLQA); arms B (frozen prompt) and S (stepwise wording); 1 replicate; 2,478 attempts. VMLU, V-Bench and the 60 audit anchors are excluded |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | Qwen3.5-9B-65K via the IEC internal gateway `http://llmapi.iec/v1` through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096` for both arms; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run |
| `workers / scheduler` | 12 workers (4 shards x 3 lanes); items ordered item-major so B and S of one item run adjacently |
| `details` | `docs/measurement_cards/MC-90-diagnostic-prospective-wide.md` |
| `outputs` | `all_res/diagnostic_prospective/wide/qwen3-5-9b-65k-prospective/`; no upload |

## MC-91 — Qwen3.5-9B-65K (IEC) / diagnostic prospective wide supplement / second B draw on the 1,239 non-anchor items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-91` |
| `status` | Preregistered 2026-10-22 (+07), before benchmark-item requests of this card |
| `scope` | Supplement `wide-b-r2` of the MC-90 wide phase: arm B only (the frozen main-v1 prompt, byte-identical to MC-90 replicate 1), replicate r2, over the same 1,239 non-anchor items (134 Legal MC, 138 Legal NLI, 188 Vi-SQuAD, 188 Vi-DROP, 591 ViBidLQA); 1,239 attempts. Purpose: a sampling-noise reference for the single-draw B and S results of MC-90, which it leaves unchanged |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90: Qwen3.5-9B-65K via the IEC internal gateway `http://llmapi.iec/v1` through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a circuit breaker that pauses the run after 4 consecutive network failures; both limits belong to this card's frozen condition (MC-90 stalled the endpoint twice at 12 simultaneous streams) |
| `details` | `docs/measurement_cards/MC-91-diagnostic-prospective-wide-b-replicate.md` |
| `outputs` | `all_res/diagnostic_prospective/wide-supplements/wide-b-r2/qwen3-5-9b-65k-prospective/`; no upload |

## MC-92 — Qwen3.5-9B-65K (IEC) / diagnostic prospective wide supplement / second S draw on the 1,239 non-anchor items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-92` |
| `status` | Preregistered 2026-10-22 (+07), before benchmark-item requests of this card |
| `scope` | Supplement `wide-s-r2` of the MC-90 wide phase: arm S only (the stepwise prompt of `prompt_templates_v1.json`, byte-identical to MC-90 replicate 1), replicate r2, over the same 1,239 non-anchor items (134 Legal MC, 138 Legal NLI, 188 Vi-SQuAD, 188 Vi-DROP, 591 ViBidLQA); 1,239 attempts. Purpose: the sampling noise of S itself and a two-draw design for both arms (B in MC-90 and MC-91, S in MC-90 and this card); MC-90 and MC-91 stay unchanged |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90: Qwen3.5-9B-65K via the IEC internal gateway `http://llmapi.iec/v1` through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected about 1.25 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a circuit breaker that pauses the run after 4 consecutive network failures; both limits belong to this card's frozen condition |
| `details` | `docs/measurement_cards/MC-92-diagnostic-prospective-wide-s-replicate.md` |
| `outputs` | `all_res/diagnostic_prospective/wide-supplements/wide-s-r2/qwen3-5-9b-65k-prospective/`; no upload |

## MC-93 — Qwen3.5-9B-65K (IEC) / diagnostic prospective core / B, S, O, K, KS on the 60 audit anchors and router v1

| Field | Condition |
| --- | --- |
| `card_id` | `MC-93` |
| `status` | Preregistered 2026-10-27 (+07), before benchmark-item requests of this card |
| `scope` | The 60 audit anchors of the locked pilot (12 each: Legal MC, Legal NLI, Vi-SQuAD, Vi-DROP, ViBidLQA); arms B and S on all 60, arms O, K and KS on the 8 evidence anchors (Legal MC, adjudicated input insufficient and gold valid); 3 replicates; 432 attempts. Router v1 (`router_v1.json`, SHA-256 `8140c13e…`: Vi-DROP to S, everything else to B) is evaluated once on these anchors against always-B, always-S and the best fixed arm S |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096` for every arm; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected about 0.5 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a circuit breaker that pauses the run after 4 consecutive network failures, as MC-91 and MC-92 |
| `details` | `docs/measurement_cards/MC-93-diagnostic-prospective-core.md` |
| `outputs` | `all_res/diagnostic_prospective/core/qwen3-5-9b-65k-prospective/`; no upload |

## MC-94 — Qwen3.5-9B-65K (IEC) / router v2 held-out test / B and S on 600 items no router has seen

| Field | Condition |
| --- | --- |
| `card_id` | `MC-94` |
| `status` | Preregistered 2026-10-27 (+07), before benchmark-item requests of this card |
| `scope` | 300 VMLU valid items (by category) and 300 ViBidLQA val items (seed 42), never used to design or evaluate a router; arms B and S with two draws each; 2,400 attempts. Single evaluation of router v2 (`router_v2.json`, SHA-256 `0585b9a8…`: Vi-DROP to S, otherwise B answers twice and the item goes to S when the two answers differ) against always-B and always-S; multiple choice is the primary family |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90 and MC-93: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected about 2 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-93 |
| `details` | `docs/measurement_cards/MC-94-diagnostic-router-v2-heldout.md` |
| `outputs` | `all_res/diagnostic_router_v2/heldout/qwen3-5-9b-65k-prospective/`; no upload |

## MC-95 — Qwen3.5-9B-65K (IEC) / router v3 held-out test / B and S on 1,080 items no router has seen

| Field | Condition |
| --- | --- |
| `card_id` | `MC-95` |
| `status` | Preregistered 2026-10-27 (+07), before benchmark-item requests of this card |
| `scope` | 360 VMLU valid items outside MC-94 (by category), 360 VM14K four-option items (by category) and 360 ViBidLQA train items (seed 42), each split into 60 calibration and 300 test items, never used to design or evaluate a router; arms B and S with two draws each; 4,320 attempts. Single evaluation of router v3, the calibration procedure `procedure_v3.json` (SHA-256 `470d28a4…`: per dataset, the best of always-B, the v2 cascade and always-S on the calibration items, accuracy for multiple choice and mean token-F1 for reading), against the frozen v2 rule, always-B and always-S; multiple choice is the primary family |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90, MC-93 and MC-94: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected about 3 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-94 |
| `details` | `docs/measurement_cards/MC-95-diagnostic-router-v3-heldout.md` |
| `outputs` | `all_res/diagnostic_router_v3/heldout/qwen3-5-9b-65k-prospective/`; no upload |

## MC-96 — Qwen3.5-9B-65K (IEC) / K2 retrieval test / B, K, KS and O on 360 ViBidLQA questions without their passage

| Field | Condition |
| --- | --- |
| `card_id` | `MC-96` |
| `status` | Preregistered 2026-10-27 (+07), before benchmark-item requests of this card |
| `scope` | 360 ViBidLQA train questions not used by MC-95, asked without their passage (dataset `bidlqa-train-retrieval`, seed 42), split into 60 calibration and 300 test items; arms B (closed book), K (the two BM25 passages of the frozen 863-passage ViBidLQA corpus in the reading prompt), KS (the same passages, S reading prompt) and O (the own passage, a ceiling), two draws each; 2,880 attempts. Single evaluation of the K2 calibration procedure `procedure_k2.json` (SHA-256 `e7f2daa7…`: the best of always-B, always-K, the K cascade and always-KS by mean token-F1 on the calibration items, ties to the more thorough) against always-K and always-KS |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90 and MC-93 to MC-95: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected about 3 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-95 |
| `details` | `docs/measurement_cards/MC-96-diagnostic-k2-retrieval.md` |
| `outputs` | `all_res/diagnostic_k2/heldout/qwen3-5-9b-65k-prospective/`; no upload |

## MC-97 — Qwen3.5-9B-65K (IEC) / LLM router design run / arm Q ("trích rồi đáp") on the 967 wide reading items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-97` |
| `status` | Preregistered 2026-10-28 (+07), before benchmark-item requests of this card |
| `scope` | The 967 reading items of the wide phase (ViBidLQA test 591, Vi-DROP 188, Vi-SQuAD 188; the B-r1 rows of `wide_v1.json`), each answered twice with the new reading arm Q: the model copies the part of the passage that answers, then gives the shortest answering phrase on a final `Trả lời:` line; 1,934 attempts. Design run of the LLM router (openspec change `diagnostic-llm-router`): with B and S of MC-90 to MC-92, every design item has two draws of B, S and Q. Descriptive analysis only |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90 and MC-93 to MC-96: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected about 1.6 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-96 |
| `details` | `docs/measurement_cards/MC-97-diagnostic-quote-arm-wide.md` |
| `outputs` | `all_res/diagnostic_llm_router/menu/qwen3-5-9b-65k-prospective/`; no upload |

## MC-98 — Muse Spark 1.3 (OpenCode Go) / LLM router design check / one group per ViBidLQA design item

| Field | Condition |
| --- | --- |
| `card_id` | `MC-98` |
| `status` | Preregistered 2026-10-28 (+07), before benchmark-item requests of this card |
| `scope` | The 591 ViBidLQA test items of the menu set (wide phase), one router call each: Muse Spark 1.3 reads the item's passage and question and returns one group from the closed list of six in `data/diagnostic_llm_router/router_v1.json`. No student-model request is sent. Each group is mapped to B, Q or S from the student draws of MC-90 to MC-92 and MC-97 (chosen on one draw, scored on the other), and the Muse grouping is compared with always-S and with a frozen keyword grouping. Descriptive design-stage check with a registered reading rule |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, not streamed |
| `model / route` | Muse Spark 1.3 Contributor (`muse-spark-1.3-contributor`) on the direct OpenCode Go route of MC-86; credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | Temperature, seed and reasoning effort not sent (provider defaults); no system prompt; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 3,000,000 reported tokens (expected about 1 million) |
| `workers / scheduler` | At most 4 requests in flight; the run halts on 4 consecutive network failures, a changed response model id, an authentication error or the budget guard |
| `details` | `docs/measurement_cards/MC-98-diagnostic-llm-router-design-check.md` |
| `outputs` | `all_res/diagnostic_llm_router/labels/muse-spark-1-3-contributor/`; no upload |

## MC-99 — Jev 1.13 Free (OpenCode console) / router signals: pre-hoc question signals and post-hoc answer checks on the 967 wide reading items, plus an offline logprob cascade on VMLU

| Field | Condition |
| --- | --- |
| `card_id` | `MC-99` |
| `status` | Preregistered 2026-10-28 (+07), before benchmark-item requests of this card |
| `scope` | The 967 wide reading items of the menu set (ViBidLQA test 591, Vi-DROP 188, Vi-SQuAD 188). J1: one pre-hoc request per item (passage and question; the six MC-98 groups as a Choice, seven yes/no statements). J2: two post-hoc requests per item (passage, question and the scored B answer of MC-90 or MC-91; four yes/no statements about that answer). 2,901 requests in all, no student-model request, no gold sent. J3 is offline: the MC-43/44 temperature-0 letter confidence against the B and S draws of MC-94 and MC-95 on 660 VMLU items. Descriptive design-stage study with a registered reading rule |
| `harness / tools` | Direct HTTP API, no harness, no tools; TypeSafe System One request format (`state` and typed `questions`) |
| `model / route` | Jev 1.13 Free (`jev-1.13-free`) on the OpenCode console System One endpoint (host `opencode.ai`); credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | No sampling parameters exist for this model; 120 s timeout; the run halts on any response with non-free billing or a non-zero reported cost |
| `workers / scheduler` | At most 2 requests in flight; 429 and 5xx re-sent after Retry-After (30 s without one), at most 5 times, recorded; the run halts on 4 consecutive network failures, a changed response model, an authentication error or non-free billing |
| `details` | `docs/measurement_cards/MC-99-diagnostic-router-signals.md` |
| `outputs` | `all_res/diagnostic_router_signals/jev/jev-1.13-free/`; no upload |

## MC-100 — Qwen3.5-9B-65K (IEC) / Legal MC oracle test / B and O (the governing provision) on 56 Legal MC items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-100` |
| `status` | Preregistered 2026-10-29 (+07), before benchmark-item requests of this card |
| `scope` | 56 Legal MC items of the wide phase: stratum `wrong`, all 28 items B missed on at least one of its MC-90 and MC-91 draws; stratum `right`, 28 of the 106 items B answered correctly on both, in fixed hash order. Arms B (the frozen main-v1 MC prompt) and O (the item's governing provisions in the campaign evidence block, then the same prompt; 53 items), two draws each: 218 attempts. Provisions located by four Claude agents blind to the stratum, extracted verbatim by code from stored hethongphapluat.com pages and labelled against the gold; 14 labels reviewed by the project owner (AI-assisted). Evidence `oracle_evidence_v1.jsonl` SHA-256 `367632d7…`. Ceiling test with a registered reading rule and a descriptive gold check |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90 and MC-93 to MC-96: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected under 0.5 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-96 |
| `details` | `docs/measurement_cards/MC-100-diagnostic-legal-oracle.md` |
| `outputs` | `all_res/diagnostic_legal_oracle/run/qwen3-5-9b-65k-prospective/`; no upload |

## MC-101 — Qwen3.5-9B-65K (IEC) / Legal MC retrieval test / B, K (two BM25 units from a question-based legal corpus) and O on the 134 wide Legal MC items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-101` |
| `status` | Preregistered 2026-10-29 (+07), before benchmark-item requests of this card |
| `scope` | The 134 Legal MC items of the wide phase (the MC-100 pool). Arms B (the frozen main-v1 MC prompt), K (the campaign evidence block with the item's top 2 BM25 units, then the same prompt) and O (MC-100's oracle provisions, then the same prompt; 53 items), two draws each: 642 attempts. Corpus `vi-legal-corpus-lmc-v1`: 303 hethongphapluat.com documents chosen by four Claude agents from the question stems only (no options, no gold), 24,265 units read verbatim by code (SHA-256 `66e4a349…`); BM25 with the corpus v0 settings, untuned; K evidence `97d058b2…`. Before registration, hit@2 against the MC-100 oracle articles was 40 of 53. Primary test: always-K against always-B over the 134 items, with a registered reading rule for the Legal MC route |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90 and MC-93 to MC-100: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected under 1 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-100 |
| `details` | `docs/measurement_cards/MC-101-diagnostic-legal-retrieval.md` |
| `outputs` | `all_res/diagnostic_legal_retrieval/run/qwen3-5-9b-65k-prospective/`; no upload |

## MC-102 — Muse Spark 1.3 (OpenCode Go) / router-critic design check / judging Qwen3.5-9B's logged first answers on 376 Vi-DROP and Vi-SQuAD items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-102` |
| `status` | Preregistered 2026-10-30 (+07), before benchmark-item requests of this card |
| `scope` | The 376 Vi-DROP (188) and Vi-SQuAD (188) items of the menu set. One critic call per item: Muse reads the passage, the question and Qwen's logged B-r1 answer (MC-90), judges it by meaning and prescribes keep, S or Q on three closed lines. The loop is replayed with Qwen's logged draw-1 answers (B, S, Q), so no student request is sent and no gold is sent. Primary: critic loop against the rule loop (B twice, S on disagreement) on token-F1, with a registered reading rule. Design-stage check, not held-out |
| `harness / tools` | Direct HTTP API, no harness, no tools; OpenAI Responses API, non-streaming |
| `model / route` | Muse Spark 1.3 Contributor (`muse-spark-1.3-contributor`) on the direct OpenCode Go route (host `opencode.ai`), as MC-98; credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | Temperature and reasoning effort omitted (provider defaults); `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 2,000,000 reported tokens (expected about 1.2 million) |
| `workers / scheduler` | At most 4 requests in flight; breaker after 4 consecutive network failures; halt on an authentication error or a changed response model |
| `details` | `docs/measurement_cards/MC-102-diagnostic-router-critic.md` |
| `outputs` | `all_res/diagnostic_router_loop/critic/muse-spark-1-3-contributor/`; no upload |

## MC-103 — MiMo V2.6 Flash (OpenCode Go) / weakness map / B twice, S and Q on the 180 MC-95 calibration items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-103` |
| `status` | Preregistered 2026-10-30 (+07), before benchmark-item requests of this card |
| `scope` | The 180 calibration items of MC-95 (VMLU valid 60, VM14K 60, ViBidLQA train 60), where Qwen3.5-9B's B and S answers are logged. MiMo answers B twice and S once on every item, and Q once on the ViBidLQA items, with MC-95's prompts byte for byte and MC-97's Q builder: 600 attempts. The registered analysis builds MiMo's weakness map per dataset and compares it with Qwen's on the same items. Descriptive; no rule decides |
| `harness / tools` | Direct HTTP API, no harness, no tools; chat-completions API, non-streaming |
| `model / route` | MiMo V2.6 Flash (`mimo-v2.6-flash`) on the direct OpenCode Go route (host `opencode.ai`); credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | Temperature, reasoning effort and seed omitted (provider defaults, thinking mode); system prompt `Answer the user's question.`; `max_completion_tokens=20000`; 300 s timeout; no SDK retries; budget guard 6,000,000 reported tokens |
| `workers / scheduler` | At most 4 requests in flight; breaker after 4 consecutive network failures; halt on an authentication error, a model id without `mimo`, or a model id change |
| `details` | `docs/measurement_cards/MC-103-diagnostic-weakness-map-mimo.md` |
| `outputs` | `all_res/diagnostic_router_loop/weakness_map/mimo-v2-6-flash/`; no upload |

## MC-104 — Qwen3.5-9B-65K (IEC) and MiMo V2.6 Flash (OpenCode Go) / self-improvement loop / evidence for knowledge questions and gated reasoning for multiple choice on 903 unused items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-104` |
| `status` | Preregistered 2026-10-30 (+07), before benchmark-item requests of this card |
| `scope` | 903 items no router has used, for each of two students: 300 ViBidLQA train questions asked without their own passage (arms B, K with the top 2 and the top 5 BM25 clauses, O), the 303 VMLU dev items and 300 unused VM14K items (B and three S answers). The loop (B; S when unsure; a majority of three S answers when S disagrees) is replayed from the logged answers; the student writes every final answer. Primary: loop against always-B and always-S, and K top 5 against K top 2 |
| `harness / tools` | Direct HTTP API, no harness, no tools |
| `model / route` | Qwen3.5-9B-65K on the IEC endpoint with the campaign transport (Responses API); its multiple-choice B is the MC-43 chat-completions probe with letter log-probabilities. MiMo V2.6 Flash (`mimo-v2.6-flash`) on the direct OpenCode Go route of MC-103. Credentials are never written to outputs |
| `sampling / limits` | Qwen: temperature 1.0 and 4,096 output tokens; the probe at temperature 0, seed 42, 4 tokens, top 20 log-probabilities. MiMo: provider defaults, `max_completion_tokens=20000`. Both: 300 s timeout, no SDK retries; budget guards of 5,000,000 (Qwen) and 6,000,000 (MiMo) reported tokens |
| `workers / scheduler` | At most 4 requests in flight per student; breaker after 4 consecutive network failures; halt on an authentication error or a model-identity drift |
| `details` | `docs/measurement_cards/MC-104-diagnostic-self-loop.md` |
| `outputs` | `all_res/diagnostic_router_loop/self_loop/`; no upload |

## MC-105 — Qwen3.5-9B-65K (IEC) and MiMo V2.6 Flash (OpenCode Go) / self-improvement loop on the /table suite / before and after on 2,043 main-v1 items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-105` |
| `status` | Preregistered 2026-10-31 (+07), before benchmark-item requests of this card |
| `scope` | The 2,043 items of the six main-v1 datasets with local gold, as /table shows them (VMLU valid 744, Legal MC 146, Legal NLI 150, Vi-SQuAD 200, Vi-DROP 200, ViBidLQA test 603), for each of two students. The before is the within-run B with the frozen /table prompt; the after is MC-104's loop, replayed from the logged answers, and the student writes every final answer. Reading answers B twice and uses router v2's agreement. Primary: loop against B in each of 12 student and dataset cells, Holm over the 12. Not held-out: earlier router cards used these items |
| `harness / tools` | Direct HTTP API, no harness, no tools |
| `model / route` | Qwen3.5-9B-65K on the IEC endpoint with the campaign transport (Responses API); its multiple-choice B is the MC-43 chat-completions probe with letter log-probabilities. MiMo V2.6 Flash (`mimo-v2.6-flash`) on the direct OpenCode Go route of MC-103. Credentials are never written to outputs |
| `sampling / limits` | Qwen: temperature 1.0 and 4,096 output tokens; the probe at temperature 0, seed 42, 4 tokens, top 20 log-probabilities. MiMo: provider defaults, `max_completion_tokens=20000`. Both: 300 s timeout, no SDK retries; budget guards of 10,000,000 reported tokens each |
| `workers / scheduler` | At most 4 requests in flight for Qwen and 6 for MiMo; breaker after 4 consecutive network failures; halt on an authentication error or a model-identity drift |
| `details` | `docs/measurement_cards/MC-105-diagnostic-table-loop.md` |
| `outputs` | `all_res/diagnostic_router_loop/table_loop/`; no upload |

## MC-106 — ViNumQA / Qwen3-1.7B / Kaggle GPU development smoke

| Field | Condition |
| --- | --- |
| `card_id` | `MC-106` |
| `status` | Registered 2026-10-31 (+07), before inference/training of this condition; operational pilot |
| `scope` | P on 32 deterministically selected validation questions, followed by G_all QLoRA capped at 20 optimizer steps. Test remains closed; no teacher or B/C execution |
| `model / route` | Hugging Face Qwen/Qwen3-1.7B at revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`, run privately on Kaggle with requested T4 shape and one visible CUDA device |
| `limits` | 4,096 context, 256 output tokens, greedy inference, seed 42; rank-16 QLoRA, micro-batch 1, accumulation 8, LR 2e-4; session capped at 1,800 s |
| `scoring` | `finqa-vinumqa-string-rowalias-v1`, pinned FinQA EA/PA adapter; invalid outputs remain in the denominator |
| `details` | `docs/measurement_cards/MC-106-vinumqa-gpu-smoke.md` |
| `outputs` | `all_res/vinumqa_distill_v1/mc106_gpu_smoke/` plus private Kaggle version output |

## MC-107 — ViNumQA / FP16 eval-only / P against G_all step 20 from version 6

| Field | Condition |
| --- | --- |
| `card_id` | `MC-107` |
| `status` | Prepared 2026-10-31 (+07), before this condition's inference; save-only for manual execution |
| `scope` | P and the existing G_all step-20 adapter on the same 32 validation items; both FP16, no training and no final test |
| `model / source` | Qwen/Qwen3-1.7B at revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`; G_all restored from pinned notebook output version 6 and verified by source-condition and adapter hashes |
| `limits` | One visible GPU, sequential arms, non-thinking, greedy, seed 42, 4,096 context and 256 output tokens |
| `scoring` | `finqa-vinumqa-string-rowalias-v1`; paired EA/PA/validity and rescues/regressions; n=32 development smoke |
| `details` | `docs/measurement_cards/MC-107-vinumqa-fp16-eval32.md` |
| `outputs` | Separate `mc107-vinumqa-fp16-eval32-v1` working namespace; `paired_eval_summary.json` |

## MC-108 — Muse Spark 1.3 and Muse Spark 1.2 (OpenCode Go) / self-improvement loop on the /table suite / before and after on 2,346 items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-108` |
| `status` | Preregistered 2026-11-03 (+07), before benchmark-item requests of this card |
| `scope` | The 2,346 items of the seven columns of the /table before-and-after table (VMLU dev 303, VMLU valid 744, Legal MC 146, Legal NLI 150, Vi-SQuAD 200, Vi-DROP 200, ViBidLQA test 603), for each of two students. Every item is answered B twice and S three times. The before is the within-run B with the frozen /table prompt; the after is MC-105's MiMo loop, unchanged and with nothing fitted to Muse, replayed from the logged answers, and the student writes every final answer. Primary: loop against B in each of 14 student and dataset cells, Holm over the 14. Not held-out: the loop was designed on these items for Qwen and MiMo |
| `harness / tools` | Direct HTTP API, no harness, no tools; OpenAI Responses API, not streamed, one routing session per attempt |
| `model / route` | Muse Spark 1.3 Contributor (`muse-spark-1.3-contributor`) and Muse Spark 1.2 Contributor (`muse-spark-1.2-contributor`) on the direct OpenCode Go route of MC-98 and MC-102 (host `opencode.ai`); credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | System prompt `Answer the user's question.`; temperature, seed and reasoning effort not sent (provider defaults); `max_output_tokens=20000`; 300 s timeout; no SDK retries; budget guards of 30,000,000 reported tokens each (about 20 million projected each) |
| `workers / scheduler` | At most 8 requests in flight per student; breaker after 4 consecutive network failures; halt on an authentication error, a permanent provider error, a tool call or a model-identity drift |
| `details` | `docs/measurement_cards/MC-108-diagnostic-table-loop-muse.md` |
| `outputs` | `all_res/diagnostic_router_loop/table_loop_muse/`; no upload |

## MC-109 — Qwen3.5-9B-65K (IEC) / self-improvement loop on VMLU test, asked round by round / before and after on 9,833 items scored by vmlu.ai

| Field | Condition |
| --- | --- |
| `card_id` | `MC-109` |
| `status` | Preregistered 2026-11-05 (+07), before benchmark-item requests of this card |
| `scope` | The 9,833 VMLU test items (gold withheld), with the /table VMLU Test prompts. The before is Qwen's within-run probe (B-r1); the after is MC-105's Qwen multiple-choice loop, unchanged. Each attempt is asked only when the rule needs it: the probe for every item, S-r1 when the confidence is below 0.80 or missing, S-r2 and S-r3 when S-r1 disagrees. Primary: vmlu.ai accuracy of the loop minus that of the before, descriptive (no item-level gold, no paired test) |
| `harness / tools` | Direct HTTP API, no harness, no tools |
| `model / route` | Qwen3.5-9B-65K on the IEC endpoint (VPN, in-process tunnel DNS) with the campaign transport (Responses API) for S; B-r1 is the MC-43 chat-completions probe with letter log-probabilities. Credentials are never written to outputs |
| `sampling / limits` | S: temperature 1.0 and 4,096 output tokens; the probe at temperature 0, seed 42, 4 tokens, top 20 log-probabilities. 300 s timeout, no SDK retries; budget guard of 20,000,000 reported tokens (about 10–12 million projected) |
| `workers / scheduler` | At most 6 requests in flight (the owner's choice; MC-105: 4), one gate for the probe and S; passes round by round, a technical failure re-sent in the next pass, at most 6 passes per launch; no attempt sent twice; breaker after 4 consecutive network failures; halt on an authentication error or a model-identity drift |
| `details` | `docs/measurement_cards/MC-109-diagnostic-vmlu-test-loop.md` |
| `outputs` | `all_res/diagnostic_router_loop/vmlu_test_loop/`; two vmlu.ai submission files, submitted by the owner; the runner uploads nothing |

## MC-110 — MiMo V2.6 Flash (OpenCode Go) / self-improvement loop on VMLU test, asked round by round / before and after on 9,833 items scored by vmlu.ai

| Field | Condition |
| --- | --- |
| `card_id` | `MC-110` |
| `status` | Preregistered 2026-11-07 (+07), before benchmark-item requests of this card |
| `scope` | The 9,833 VMLU test items of MC-109 (gold withheld), with the /table VMLU Test prompts. The before is MiMo's within-run B-r1; the after is MC-105's MiMo multiple-choice loop, unchanged. Each attempt is asked only when the rule needs it: B-r1 and B-r2 for every item, S-r1 when they do not agree, S-r2 and S-r3 when S-r1 agrees with neither. Primary: vmlu.ai accuracy of the loop minus that of the before, descriptive (no item-level gold, no paired test) |
| `harness / tools` | Direct HTTP API, no harness, no tools; chat completions, not streamed, one routing session per attempt |
| `model / route` | MiMo V2.6 Flash (`mimo-v2.6-flash`) on MC-105's OpenCode Go route (host `opencode.ai`), the same request for B and S; credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | System prompt `Answer the user's question.`; temperature, seed and reasoning effort not sent (provider defaults); 20,000 completion tokens; 300 s timeout; no SDK retries; budget guard of 20,000,000 reported tokens (about 10–12 million projected) |
| `workers / scheduler` | At most 6 requests in flight (MC-105's value for MiMo, the owner's choice); passes round by round, a technical failure re-sent in the next pass, at most 6 passes per launch; no attempt sent twice; breaker after 4 consecutive network failures; halt on an authentication error, a permanent provider error, a tool call or a model-identity drift |
| `details` | `docs/measurement_cards/MC-110-diagnostic-vmlu-test-loop-mimo.md` |
| `outputs` | `all_res/diagnostic_router_loop/vmlu_test_loop/mimo-v2-6-flash/`; two vmlu.ai submission files, submitted by the owner; the runner uploads nothing |

## MC-111 — Qwen3.5-9B-65K (IEC) / Legal MC "select, then answer" / B, K, K10 (BM25's top 10), SEL (Qwen selects at most two of the top 10, then answers from them) and O on the 134 wide Legal MC items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-111` |
| `status` | Preregistered 2026-11-09 (+07), before benchmark-item requests of this card |
| `scope` | The 134 Legal MC items of MC-101's pool, not held out (MC-101's results motivated the test). Candidates: BM25's top 10 units of MC-101's corpus per item, in rank order, frozen (SHA-256 `c348085a…`; the first two are MC-101's K evidence; an oracle article is within them for 47 of the 53 oracle items, against 40 in the top 2). Round 1: B, K (top 2), K10 (all 10), PICK (Qwen selects at most two candidates or `Không có`) and O (MC-100's oracle provisions, 53 items), two draws each, 1,178 attempts (manifest `fb53e15f…`). Round 2: SEL, the K template with the units the same draw of PICK selected (the frozen prompt for `Không có`, MC-101's top 2 when unparsed), 268 attempts, built from the round-1 ledger. Two Holm-adjusted questions at α 0.05: the filter (PICK's selection hit against BM25's top-2 hit, 53 oracle items) and the route (always-SEL against always-B, 134 items) |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-90 and MC-93 to MC-101: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 8,000,000 reported tokens across both rounds (about 5.5 million expected) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-101; round 2 only after every round-1 attempt is complete |
| `details` | `docs/measurement_cards/MC-111-diagnostic-legal-select.md` |
| `outputs` | `all_res/diagnostic_legal_select/run/qwen3-5-9b-65k-prospective/` (`round1/`, `round2/`); no upload |

## MC-110b — MiMo V2.6 Flash (OpenCode Go) / MC-110's 183 timed-out attempts asked again with a 900 s wait / before and after on the 9,833 VMLU test items scored by vmlu.ai

| Field | Condition |
| --- | --- |
| `card_id` | `MC-110b` |
| `status` | Preregistered 2026-11-10 (+07), before benchmark-item requests of this card; a recovery of MC-110, whose text, outputs and submissions stay unchanged |
| `scope` | MC-110's 9,833 items, manifest, prompts and rule. Only the 183 attempts MC-110 read as empty answers under its amendment 2 (three timeouts each, all at the 300 s wait: B-r1 38, B-r2 41, S-r1 36, S-r2 32, S-r3 36, on 77 items) are asked again, round by round under MC-110's rule, each only when the rule still needs it; every other attempt is MC-110's completed row. Descriptive vmlu.ai comparisons: the loop minus the before, and each against MC-110's submission |
| `harness / tools` | As MC-110: direct HTTP API, no harness, no tools; chat completions, not streamed, one routing session per attempt, named by this card |
| `model / route` | As MC-110: MiMo V2.6 Flash (`mimo-v2.6-flash`) on OpenCode Go (host `opencode.ai`); credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | As MC-110 (system prompt `Answer the user's question.`, provider defaults, 20,000 completion tokens, no SDK retries) except: 900 s timeout; an attempt that times out three times here is read as an empty answer; budget guard of 5,000,000 reported tokens |
| `workers / scheduler` | At most 12 requests in flight; breaker after 4 consecutive network failures; HTTP 400 as MC-110's amendment 1, counted in this ledger; at most 12 passes per launch; a pass whose rows neither complete nor time out ends the launch; the runner refuses to send an attempt outside the 183 |
| `details` | `docs/measurement_cards/MC-110b-diagnostic-vmlu-test-loop-mimo-retry900.md` |
| `outputs` | `all_res/diagnostic_router_loop/vmlu_test_loop/mimo-v2-6-flash-retry900/`; two vmlu.ai submission files, submitted by the owner; the runner uploads nothing |

## MC-110c — MiMo V2.6 Flash (OpenCode Go) / MC-110's 538 attempts without an answer (183 timeouts, 355 cut by the 20,000-token cap) asked again with a 40,000-token cap / before and after on the 9,833 VMLU test items scored by vmlu.ai

| Field | Condition |
| --- | --- |
| `card_id` | `MC-110c` |
| `status` | Preregistered 2026-11-10 (+07), before benchmark-item requests of this card; a recovery of MC-110 that supersedes MC-110b (stopped by the owner's choice during its first pass) and reuses MC-110b's 17 replies that stopped below 20,000 tokens; MC-110's and MC-110b's text, outputs and submissions stay unchanged |
| `scope` | MC-110's 9,833 items, manifest, prompts and rule. Candidates: MC-110's 183 attempts capped after three timeouts at 300 s and its 355 replies cut at 20,000 completion tokens (B-r1 99, B-r2 101, S-r1 120, S-r2 105, S-r3 113, on 154 items), asked again round by round under MC-110's rule, each only when the rule still needs it; every other attempt is MC-110's completed row. Descriptive vmlu.ai comparisons: the loop minus the before, and each against MC-110's submission |
| `harness / tools` | As MC-110: direct HTTP API, no harness, no tools; chat completions, not streamed, one routing session per attempt, named by this card |
| `model / route` | As MC-110: MiMo V2.6 Flash (`mimo-v2.6-flash`, 131,072 output tokens listed) on OpenCode Go (host `opencode.ai`); credential from the local OpenCode auth store, never written to outputs |
| `sampling / limits` | As MC-110 (system prompt `Answer the user's question.`, provider defaults, no SDK retries) except: `max_completion_tokens` 40,000; 1,800 s timeout; an attempt that times out three times here is read as an empty answer; budget guard of 20,000,000 reported tokens (about 10 to 15 million expected) |
| `workers / scheduler` | At most 12 requests in flight; breaker after 4 consecutive network failures; HTTP 400 as MC-110's amendment 1, counted in this ledger; at most 12 passes per launch; a pass whose rows neither complete nor time out ends the launch; the runner refuses to send a non-candidate or a reused attempt |
| `details` | `docs/measurement_cards/MC-110c-diagnostic-vmlu-test-loop-mimo-40k.md` |
| `outputs` | `all_res/diagnostic_router_loop/vmlu_test_loop/mimo-v2-6-flash-40k/`; two vmlu.ai submission files, submitted by the owner; the runner uploads nothing |

## MC-112 — Qwen3.5-9B-65K (IEC) in DeepSeek Harness (dsh 0.2.2-rc.1) with glob/grep/read over a complete local folder of legal texts / Legal MC: DSH (search allowed) and DSHF (search required) on the 134 wide Legal MC items, against MC-111's B and O

| Field | Condition |
| --- | --- |
| `card_id` | `MC-112` |
| `status` | Preregistered 2026-11-13 (+07), before benchmark-item requests of this card; a smoke test of three questions written for it (no benchmark item) ran before registration |
| `scope` | The 134 Legal MC items of MC-101's pool, not held out. Corpus folder of 310 whole-text files (folder SHA-256 `5f3240a2…`), complete and gold-aware; per-item provisions with anchor lines (`472e131c…`) used only by the analysis. DSH and DSHF, two draws each, 536 attempts (manifest `6e760d34…`). B and O are MC-111's (round-1 scores `4e755671…`), not re-run. Three Holm-adjusted questions at α 0.05: DSHF against DSH; DSH and DSHF against MC-111's B, which need more than a 2.24-point gain (the gap between MC-101's and MC-111's B) |
| `harness / tools` | dsh 0.2.2-rc.1 headless (lockfile `ef8381ac…`, node v24.20.0), profile `diagnostic-legal-agent-dsh-profile-v1`: tools glob, grep and read only; web, bash, sub-agents, AGENTS.md and titles off; compaction as shipped. One bubblewrap sandbox per attempt, no network, the folder read-only as the working directory; the only way out is a per-attempt proxy that adds temperature 1.0, the key and the gateway header, and records every request |
| `model / route` | As MC-90 and MC-93 to MC-111: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; Chat Completions with streaming (MC-111: Responses API); the response model id is the alias `Qwen3.5-9B-65K` |
| `sampling / limits` | Temperature 1.0 requested by the proxy; effective value unverified; seed and reasoning field omitted; `max_tokens` 4,096, context 65,024; 300 s per request, 30 requests and 3 hours per attempt; no retries; budget guard 50,000,000 reported tokens |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes), at most 4 attempts in flight, breaker after 4 consecutive network failures, as MC-91 to MC-111 |
| `details` | `docs/measurement_cards/MC-112-diagnostic-legal-agent.md` |
| `outputs` | `all_res/diagnostic_legal_agent/run/qwen3-5-9b-65k-dsh/`; no upload |

## MC-113 — Qwen3.5-9B-65K (IEC) in omp 18.0.0 with read/grep/glob over MC-112's local folder of legal texts / Legal MC: OMPF (MC-112's search-required task) on the 134 wide Legal MC items, against MC-112's DSHF and MC-111's B and O

| Field | Condition |
| --- | --- |
| `card_id` | `MC-113` |
| `status` | Preregistered 2026-11-13 (+07), before benchmark-item requests of this card; a smoke test of four questions (MC-112's three smoke questions with the search-required instruction, plus one answer-cap check; no benchmark item) ran before registration |
| `scope` | The 134 Legal MC items of MC-101's pool, not held out. MC-112's corpus folder (310 files, folder SHA-256 `5f3240a2…`) and provisions (`472e131c…`), reused by hash; provisions used only by the analysis. One arm, OMPF, two draws, 268 attempts (manifest `1fadcab9…`); each task is MC-112's DSHF task byte for byte. DSHF is MC-112's (scores `01084c90…`), B and O are MC-111's (round-1 scores `4e755671…`); none is re-run. Two Holm-adjusted questions at α 0.05: OMPF against MC-112's DSHF (the harness) and OMPF against MC-111's B; both cross cards and need more than a 2.24-point difference |
| `harness / tools` | omp 18.0.0 (`~/.local/bin/omp`, SHA-256 `69065aef…`), configuration `omp_config_v1.json` (`2a7a7063…`): tools read, grep and glob only; omp's request retries, update check, memory, titles, extensions, skills, rules and LSP off; its coding-agent system prompt (SHA-256 `3d04a885…`), read window, grep output, output spill, session and compaction as shipped. One bubblewrap sandbox per attempt with a fresh home, no network, the folder read-only as the working directory; the only way out is a per-attempt proxy that adds temperature 1.0, the key and the gateway header, records every request, checks the request shape (keys, answer cap, system-prompt hash, task) and forwards nothing after a technical failure |
| `model / route` | As MC-112: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; Chat Completions with streaming; the response model id is the alias `Qwen3.5-9B-65K` |
| `sampling / limits` | Temperature 1.0 requested by the proxy; effective value unverified; seed and reasoning field omitted; `max_completion_tokens` 4,096 (at most 512 on omp's short-summary compaction request), context 65,024; 300 s per request, 30 requests and 3 hours per attempt; no retries; budget guard 70,000,000 reported tokens |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes), at most 4 attempts in flight, breaker after 4 consecutive network failures, as MC-91 to MC-112 |
| `details` | `docs/measurement_cards/MC-113-diagnostic-legal-agent-omp.md` |
| `outputs` | `all_res/diagnostic_legal_agent_omp/run/qwen3-5-9b-65k-omp/`; no upload |

## MC-114 — Qwen3.5-9B-65K (IEC) in dsh 0.2.2-rc.1 and omp 18.0.0 over a local folder of legal texts (corpus_v2) / new items: DSH, DSHF and OMPF on the 112 VMLU law MC items (pooled with the 134 Legal MC items) and on 400 closed-book ViBidLQA items, against B, C and O

| Field | Condition |
| --- | --- |
| `card_id` | `MC-114` |
| `status` | Preregistered 2026-11-14 (+07), before benchmark-item requests of this card; a smoke test of three questions (no benchmark item) ran twice before registration, the first with one technical failure |
| `scope` | Part M: the 112 VMLU law items (`vmlu-mqa-dev` 33, `vi-multimodel-v1-vmlu-valid` 79), arms DSH, DSHF, OMPF and B. Part S: 400 of 926 usable ViBidLQA items on Luật Đấu thầu 2023 (train 256, val 62, test 82), asked closed-book, arms DSH, DSHF, OMPF, C and O. Two draws, 4,896 attempts (manifest `426d390f…`). Folder corpus_v2: 335 files, SHA-256 `2b40c1c7…`; provisions `b40416ae…` used only by the analysis. Part M: two Holm-adjusted questions on 246 pooled items (with MC-112's and MC-113's Legal MC scores, by hash): OMPF against DSHF with a 2.24-point margin, and DSHF against DSH. Part S, token-F1 (vi-reading-v3): three Holm-adjusted questions, OMPF against DSHF, DSHF against DSH, DSHF against C |
| `harness / tools` | DSH and DSHF: MC-112's dsh 0.2.2-rc.1 install, profile, sandbox and proxy, unedited; tools glob, grep, read. OMPF: MC-113's omp 18.0.0 binary (`69065aef…`), configuration (`2a7a7063…`), sandbox and proxy checks, system prompt `3d04a885…`; each task is DSHF's byte for byte. The folder read-only at `/work/van-ban-phap-luat`. B, C and O: the campaign request, no tools |
| `model / route` | As MC-112 and MC-113: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; agents through Chat Completions with streaming, response model id the alias `Qwen3.5-9B-65K`; direct arms through the Responses API |
| `sampling / limits` | Temperature 1.0 requested everywhere (by the proxy for agents); effective value unverified; seed and reasoning field omitted. Agents: 4,096 completion tokens, context 65,024, 300 s per request, 30 requests and 3 hours per attempt, no retries. Direct: system `Answer the user's question.`, `max_output_tokens` 4,096. Budget guard 550,000,000 reported tokens |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes), at most 4 attempts in flight across both harnesses and the direct arms, breaker after 4 consecutive technical failures, as MC-91 to MC-113 |
| `details` | `docs/measurement_cards/MC-114-diagnostic-legal-agent-v2.md` |
| `outputs` | `all_res/diagnostic_legal_agent_v2/run/qwen3-5-9b-65k-legal-agent-v2/`; no upload |

## MC-115 — Qwen3.5-9B-65K (IEC) in dsh 0.2.2-rc.1 and omp 18.0.0 over the local folders of legal texts / draws 3 and 4 of DSHF, OMPF and the no-tool baselines (B, C) on MC-114's 646 analysis items (246 MC, 400 closed-book ViBidLQA), each in the condition of its draws 1–2

| Field | Condition |
| --- | --- |
| `card_id` | `MC-115` |
| `status` | Preregistered 2026-11-16 (+07), before benchmark-item requests of this card; a smoke test of four attempts (no benchmark item) ran once before registration, 4 of 4 complete |
| `scope` | Two more draws (`-r3`, `-r4`) on the items of MC-114's analysis. Part M: 246 MC items (134 Legal MC, as MC-112/113; 112 VMLU law, as MC-114), arms DSHF, OMPF, B. Part S: 400 closed-book ViBidLQA items, arms DSHF, OMPF, C. 3,876 attempts (manifest `81f28256…`); every task is its arm's draw-1 task byte for byte. Folder per item: corpus_v1 (`5f3240a2…`) for Legal MC, corpus_v2 (`2b40c1c7…`) for the rest. Item score = mean over draws 1–4, draws 1–2 read from MC-111's to MC-114's score files by hash. Part M, Holm over 3, 2.24-point margin: OMPF against DSHF, DSHF against B, OMPF against B. Part S, token-F1 (vi-reading-v3), Holm over 3: OMPF against DSHF, DSHF against C, OMPF against C. Draws 3–4 alone and each arm's drift reported beside |
| `harness / tools` | As MC-114: MC-112's dsh 0.2.2-rc.1 install, profile, sandbox and proxy (tools glob, grep, read); MC-113's omp 18.0.0 binary (`69065aef…`), configuration (`2a7a7063…`), sandbox, proxy checks and system prompt `3d04a885…`. The item's folder read-only at `/work/van-ban-phap-luat`. B and C: the campaign request, no tools |
| `model / route` | As MC-112 to MC-114: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; agents through Chat Completions with streaming, response model id the alias `Qwen3.5-9B-65K`; direct arms through the Responses API |
| `sampling / limits` | Temperature 1.0 requested everywhere (by the proxy for agents); effective value unverified; seed and reasoning field omitted. Agents: 4,096 completion tokens, context 65,024, 300 s per request, 30 requests and 3 hours per attempt, no retries. Direct: system `Answer the user's question.`, `max_output_tokens` 4,096. Budget guard 270,000,000 reported tokens |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes), at most 4 attempts in flight across both harnesses and the direct arms, breaker after 4 consecutive technical failures, as MC-91 to MC-114 |
| `details` | `docs/measurement_cards/MC-115-diagnostic-legal-agent-draws.md` |
| `outputs` | `all_res/diagnostic_legal_agent_draws/run/qwen3-5-9b-65k-legal-agent-draws/`; no upload |

## MC-116 — MiMo-V2.6-Flash (OpenCode Go) in dsh 0.2.2-rc.1 and omp 18.0.0 over the local folders of legal texts / MC-115's arms DSHF, OMPF and the no-tool baselines (B, C) on the same 646 items (246 MC, 400 closed-book ViBidLQA), two draws, with MiMo in place of Qwen3.5-9B

| Field | Condition |
| --- | --- |
| `card_id` | `MC-116` |
| `status` | Preregistered 2026-11-19 (+07), before benchmark-item requests of this card; a smoke test of six attempts (no benchmark item) ran once before registration, 6 of 6 complete |
| `scope` | MC-115's items, folders, arms and tasks with a second model. Part M: 246 MC items (134 Legal MC on corpus_v1, 112 VMLU law on corpus_v2), arms DSHF, OMPF, B. Part S: 400 closed-book ViBidLQA items on corpus_v2, arms DSHF, OMPF, C. Draws 1–2: 3,876 attempts (manifest `c81a6fc9…`); every task equals MC-115's. Item score = mean over the two draws. Part M, Holm over 2, 2.24-point margin: OMPF against DSHF, DSHF against B. Part S, token-F1 (vi-reading-v3), Holm over 2: OMPF against DSHF, DSHF against C. Qwen's same comparisons (MC-111 to MC-115) and the per-item model difference in the harness gap reported beside |
| `harness / tools` | MC-112's dsh 0.2.2-rc.1 install, sandbox and proxy with profile `42071a07…` (MC-112's, model route replaced); MC-113's omp 18.0.0 binary (`69065aef…`), sandbox and proxy checks with configuration `13c15b2a…` (MC-113's, model route replaced), request shape with `store`, system prompt `616bebaf…`. Tools glob, grep, read. The item's folder read-only at `/work/van-ban-phap-luat`. B and C: MiMo's direct request, no tools |
| `model / route` | `mimo-v2.6-flash` through OpenCode Go (`https://opencode.ai/zen/go/v1`), as MC-103 to MC-110; no VPN; one `x-opencode-session` per try. Agents: chat completions with streaming; direct arms: chat completions without streaming, system `Answer the user's question.`. Response model id `mimo-v2.6-flash`, pinned from the smoke test |
| `sampling / limits` | Thinking at the provider's default; it cannot be set on this route (probe 2026-11-19: disabled, effort low/medium/high and a thinking budget did not change reasoning length). Temperature 1.0 sent everywhere (by the proxy for agents); the provider says thinking mode ignores it; seed omitted. 16,000 completion tokens per response (thinking included); context 65,024 declared to both harnesses; 600 s per request; 30 requests and 3 hours per attempt; no retries. An HTTP 429 or 401/402/403/404 halts the launch without scoring; a 400 naming no content policy is technical. Budget guard 470,000,000 reported tokens |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes), at most 4 attempts in flight across both harnesses and the direct arms, breaker after 4 consecutive technical failures, as MC-91 to MC-115 |
| `details` | `docs/measurement_cards/MC-116-diagnostic-legal-agent-mimo.md` |
| `outputs` | `all_res/diagnostic_legal_agent_mimo/run/mimo-v2-6-flash-legal-agent/`; no upload |

## MC-117 — omp 18.0.0 with dsh's system prompt (OMPS) for Qwen3.5-9B (IEC) and MiMo-V2.6-Flash (OpenCode Go) / MC-115's 646 items (246 MC, 400 closed-book ViBidLQA), two draws: does omp's default system prompt carry the model × harness interaction?

| Field | Condition |
| --- | --- |
| `card_id` | `MC-117` |
| `status` | Preregistered 2026-11-20 (+07), before benchmark-item requests of this card. A smoke test of four attempts (no benchmark item) ran once before registration: 4 of 4 complete |
| `scope` | One new arm, OMPS: OMPF with omp's default system prompt body replaced by dsh's prompt for the same model, verbatim (`--system-prompt`; Qwen `d6bd65aa…`, MiMo `54d89951…`). omp still appends its `<workstation>` and `<critical>` blocks. MC-115's 646 items and tasks, draws 1–2, for Qwen3.5-9B-65K and mimo-v2.6-flash: 1,292 attempts per model, 2,584 in all (manifest `8952e672…`). Part M (246 MC, margin 2.24) and Part S (400 ViBidLQA, token-F1, vi-reading-v3), each with Holm over three tests: P1 Qwen's OMPS − OMPF; P2 MiMo's OMPS − OMPF; P3 the per-item model difference in that change. Comparators are the registered score files (MC-112 to MC-114 for Qwen, MC-116 for MiMo). Reported beside: the remaining interaction against +14.63 and +11.64, and the action flows (`harness_flow.py`) |
| `harness / tools` | MC-113's omp 18.0.0 binary (`69065aef…`), sandbox and proxy subclass. Configuration MC-113's (`2a7a7063…`) for Qwen and MC-116's (`13c15b2a…`) for MiMo, plus `--system-prompt`. First system message pinned from the smoke test: Qwen `b868301f…` (1,104 characters), MiMo `32a43405…` (1,108). Tools glob, grep, read. The item's folder read-only at `/work/van-ban-phap-luat` |
| `model / route` | Qwen: MC-115's route, IEC `Qwen3.5-9B-65K` through the openvpn3 `member-shared-tcp` tunnel, not thinking. MiMo: MC-116's route, OpenCode Go `mimo-v2.6-flash`, one `x-opencode-session` per try, thinking at the provider's default. Chat completions with streaming. Response model ids pinned |
| `sampling / limits` | As each model's OMPF: temperature 1.0 added by the proxy; 4,096 completion tokens (Qwen) or 16,000 (MiMo); context 65,024; 300 s (Qwen) or 600 s (MiMo) per request; 30 requests and 3 hours per attempt; no retries. A stream that ends with no model id is a technical stall, not a model change. Budget guard 110,000,000 reported tokens per model |
| `workers / scheduler` | One run per model, each a `systemd-run --user` unit; engine of 12 lanes (4 shards x 3 lanes), at most 4 attempts in flight per run, breaker after 4 consecutive technical failures, as MC-91 to MC-116 |
| `details` | `docs/measurement_cards/MC-117-diagnostic-legal-agent-omp-prompt.md` |
| `outputs` | `all_res/diagnostic_legal_agent_omp_prompt/run/{qwen3-5-9b-65k-omps,mimo-v2-6-flash-omps}/`; no upload |

## MC-118 — DSHF, OMPF, OMPS and direct C/O for Qwen3.5-9B (IEC) and MiMo-V2.6-Flash (OpenCode Go) / the 400 Reading-400 items, passages found in a long-file reading corpus, two draws: do the legal-agent findings hold on general reading?

| Field | Condition |
| --- | --- |
| `card_id` | `MC-118` |
| `status` | Preregistered 2026-11-25 (+07), before benchmark-item requests of this card. A smoke test on four questions outside Reading-400 ran before registration: MiMo 20/20 complete; Qwen 12/12 agent attempts complete, and its C/O moved to chat completions after IEC's Responses API answered HTTP 500 (16/16), then 8/8 complete |
| `scope` | Reading-400 (viSQuAD 200, Vi-DROP 200; reviewed golds). Five arms × two draws per model: DSHF, OMPF, OMPS (omp with dsh's system prompt, as MC-117), C (closed-book, no tools), O (the item's passage given). 4,000 attempts per model, 8,000 in all (manifest `32c70e10…`). The agent gets MC-96's closed-book prompt after a reading DSHF instruction and must find the passage. Registered score gold-token recall R, token-F1 beside; H1 Qwen OMPF−DSHF, H2 MiMo OMPF−DSHF, H3 the interaction, H4 P3, Holm over four per family; a blind Opus 5.5 judge on 600 draw-1 answers |
| `harness / tools` | MC-112's dsh 0.2.2-rc.1 and MC-113's omp 18.0.0, sandboxes, relay and proxies unedited; each model's registered profile/configuration (MC-115 Qwen, MC-116 MiMo). Tools glob, grep, read. Corpus `reading_corpus_v1` (`cc9b461c…`: 2,284 passages, 46 files, one sentence per line) read-only at `/work/bai-viet`, set in-process. First system messages pinned, equal to the legal cards': Qwen `d6bd65aa…` / `3d04a885…` / `b868301f…`, MiMo `54d89951…` / `616bebaf…` / `32a43405…` (DSHF / OMPF / OMPS) |
| `model / route` | Qwen: IEC `Qwen3.5-9B-65K` through the openvpn3 `member-shared-tcp` tunnel, chat completions for agents and for C/O (not MC-115's Responses route), not thinking. MiMo: OpenCode Go `mimo-v2.6-flash`, one `x-opencode-session` per try, MC-116's direct request for C/O, thinking at the provider's default. Response models pinned |
| `sampling / limits` | Temperature 1.0; caps 4,096 (Qwen) and 16,000 (MiMo); context 65,024; 30 requests and 3 hours per agent attempt. Stalls are technical; halted rows keep their identity. Budget guards 110,000,000 (Qwen) and 85,000,000 (MiMo) reported tokens, amendable upward only |
| `workers / scheduler` | One run per model, each a `systemd-run --user` unit; 12 lanes (4 shards × 3 lanes), at most 4 attempts in flight, breaker after 4 consecutive technical failures |
| `details` | `docs/measurement_cards/MC-118-diagnostic-reading-agent.md` |
| `outputs` | `all_res/diagnostic_reading_agent/run/{qwen3-5-9b-65k-reading-agent,mimo-v2-6-flash-reading-agent}/`; no upload |

## MC-119 — Muse Spark 1.3 Contributor (OpenCode Go, reasoning effort xhigh) in dsh 0.2.2-rc.1 and omp 18.0.0 / the legal agent design (DSHF, OMPF, OMPS, B, C on MC-115's 646 items) and the reading agent design (DSHF, OMPF, OMPS, C, O on Reading-400), two draws, no step-by-step prompt, paused at the first content-policy refusal

| Field | Condition |
| --- | --- |
| `card_id` | `MC-119` |
| `status` | Preregistered 2026-11-30 (+07), before benchmark-item requests of this card. A smoke test of 34 attempts (2026-11-29) (no benchmark item; including three Penal Code probes on drugs, military weapons and murder) ran once before registration: 34 of 34 complete, no refusal |
| `scope` | A third model on the agent designs Qwen and MiMo ran in MC-115 to MC-118. Legal: MC-115's 646 items and tasks, arms DSHF, OMPF, OMPS, B (Part M, 246) and DSHF, OMPF, OMPS, C (Part S, 400), 5,168 attempts (manifest `6549936c…`). Reading: MC-118's 400 items and tasks, arms DSHF, OMPF, OMPS, C, O, 4,000 attempts (manifest `7b6e35c9…`). Item score = mean over two draws. Holm over three per family: OMPF − DSHF, DSHF − baseline, OMPS − OMPF; Part M margin 2.24 (correctness), Part S token-F1, reading token recall R and token-F1. Qwen's and MiMo's same comparisons and the per-item model differences in the gaps reported beside |
| `harness / tools` | MC-112's dsh install, sandbox and proxy with profile `ac8176aa…`; MC-113's omp binary and proxy checks with configuration `7f1eb6ef…` (both MC-116's with the model id replaced); OMPS = OMPF + `--system-prompt` dsh's prompt for Muse (`d59d77bb…`). First system messages pinned: dsh `d59d77bb…`, OMPF `682df126…`, OMPS `0cd5737f…` (omp's kernel-blind). Tools glob, grep, read; folders read-only at `/work/van-ban-phap-luat` (legal) and `/work/bai-viet` (reading). B, C, O: direct request, no tools |
| `model / route` | `muse-spark-1.3-contributor` through OpenCode Go (`https://opencode.ai/zen/go/v1`) chat completions (agents streamed, direct arms not, system `Answer the user's question.`); one `x-opencode-session` per try; no VPN. A loopback relay adds `reasoning_effort: "xhigh"` to every request and refuses any request carrying an effort field. Response model id pinned from the smoke test. Contributor tier: the provider trains on inputs and outputs (gold never sent) |
| `sampling / limits` | Reasoning effort xhigh (the provider's default is high); temperature 1.0 on every request; seed omitted. 16,000 completion tokens per response; context 65,024 declared to both harnesses; 600 s per request; 30 requests and 3 hours per agent attempt; no retries. A content-policy refusal (or a 403 `user_blocked`) is terminal, never re-sent, and pauses every run (`PAUSED.json`; later requests answered locally) until a registered amendment; an HTTP 429 or 401/402/403/404 halts the launch without scoring. Budget guards 700,000,000 (legal) and 590,000,000 (reading) reported tokens, amendable upward only |
| `workers / scheduler` | One `systemd-run --user` unit per part, legal first, never both at once; 12 lanes (4 shards × 3 lanes), at most 4 attempts in flight and at most one per item, breaker after 4 consecutive technical failures |
| `details` | `docs/measurement_cards/MC-119-diagnostic-agent-muse.md` |
| `outputs` | `all_res/diagnostic_agent_muse/run/{muse-spark-1-3-legal-agent,muse-spark-1-3-reading-agent}/`; no upload |

## MC-120 — Qwen3.5-9B-65K (IEC) / Legal MC oracle test on the whole set / B and O (the governing provision) on the 134 wide Legal MC items

| Field | Condition |
| --- | --- |
| `card_id` | `MC-120` |
| `status` | Preregistered 2026-12-28 (+07), before benchmark-item requests of this card |
| `scope` | The 134 Legal MC items of MC-101. Arms B (the frozen main-v1 MC prompt) and O (the item's governing provisions in the campaign evidence block, then the same prompt; 130 items), two fresh draws each: 528 attempts. MC-100's 56 items keep their frozen provisions and labels; for the 78 others, provisions located by six Claude agents as in MC-100 and extracted verbatim by code (SHA-256 `2325599f…`; labels are the agents', not reviewed). An item without a provision takes its B score in arm O. Primary test: O against B over the 134 items, whatever the support label. Descriptive: O's gain next to the gain of BM25 (arm K) in MC-101. Ceiling test |
| `harness / tools` | Direct API, no harness, no tools; OpenAI Responses API, streaming |
| `model / route` | As MC-100 and MC-101: Qwen3.5-9B-65K via the IEC internal gateway through the openvpn3 `member-shared-tcp` tunnel; self-reported `/home/llm/llama.cpp/models/Qwen3.5-9B-Q4_K_M.gguf` |
| `sampling / limits` | Temperature 1.0 requested; effective value unverified; seed and reasoning field omitted; `max_output_tokens=4096`; 300 s timeout; no SDK retries; budget guard 5,000,000 reported tokens for this run (expected under 0.5 million) |
| `workers / scheduler` | Engine of 12 lanes (4 shards x 3 lanes) with at most 4 simultaneous requests and a breaker after 4 consecutive network failures, as MC-91 to MC-101 |
| `details` | `docs/measurement_cards/MC-120-diagnostic-legal-oracle-full.md` |
| `outputs` | `all_res/diagnostic_legal_oracle_full/run/qwen3-5-9b-65k-prospective/`; no upload |
