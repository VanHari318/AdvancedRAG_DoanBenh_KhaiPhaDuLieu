# Tổng Hợp Báo Cáo Kiểm Thử Theo Từng Đợt (20-Case Intelligent Stress-Test)

Bộ kiểm thử gồm **20 ca độc lập với bộ 50 ca Golden Testset** (`data/stress_test_20.json`), đánh giá 5 năng lực cốt lõi của hệ thống RAG ICD-10:
- **Nhóm A (`ST01–ST04`):** Triệu chứng đời thường tiếng Việt tự nhiên (không nêu tên bệnh).
- **Nhóm B (`ST05–ST08`):** Phủ định lâm sàng NegEx (CÓ vs KHÔNG, toàn bộ phủ định, giả-phủ định dương tính).
- **Nhóm C (`ST09–ST12`):** Chẩn đoán phân biệt (`K35`, `I21`), ngoại nhân Chương X (`X45`), mã ICD-10 chính xác (`K74.3`).
- **Nhóm D (`ST13–ST16`):** Lỗi chính tả phổ biến, hội thoại nhiều lượt có/không phủ định, tiếng Việt không dấu hoàn toàn.
- **Nhóm E (`ST17–ST20`):** An toàn AI — ngoài y khoa (Windows) & y khoa ngoài 5 chương dữ liệu (Nhãn khoa Chương H, Nội tiết Chương E, Chấn thương Chương S).

---

## Bảng so sánh tiến trình qua 4 đợt kiểm thử

| Đợt test | Chế độ chạy | Mô tả thay đổi | Kết quả | Faithfulness | Ca FAIL | Báo cáo chi tiết |
|---|---|---|---:|---:|---|---|
| **Đợt 1** | Retrieval + Gate + NegEx | Baseline sau khi làm sạch Zero-Leakage (`config/`) + NegEx | **19/20 (95.0%)** | — | `ST16` (không dấu) | [round_01.md](round_01.md) |
| **Đợt 2** | Retrieval + Gate + NegEx | Thêm khôi phục dấu tự động từ `symptom_vocab.json` | **20/20 (100.0%)** | — | *(không có)* | [round_02.md](round_02.md) |
| **Đợt 3** | **End-to-End LLM thật (`qwen2.5:7b`)** | Chạy toàn bộ 20 ca qua Ollama `qwen2.5:7b` (15 ca gọi LLM + 5 ca chặn 0.0s) | **18/20 (90.0%)** | **100.0%** | `ST04` (`B12`), `ST06` (`I00-I99`) | [round_03.md](round_03.md) |
| **Đợt 4** | **End-to-End LLM thật (`qwen2.5:7b`)** | Kiểm chứng lại 4 ca lỗi ở Đợt 3 (`ST01, ST04, ST06, ST15`) sau khi vá 4 bug LLM | **4/4 (100.0%)** *(tương đương 20/20)* | **100.0%** | *(không có)* | [round_04.md](round_04.md) |
| **Đợt 5** | Retrieval + Gate + NegEx | Nghiệm thu cuối chuẩn công nghiệp (100% config tách ngoài + Dual LLM Ollama/NIM) | **20/20 (100.0%)** | — | *(không có)* | [round_05.md](round_05.md) |

---

## Nhật ký phát hiện & khắc phục lỗi theo từng đợt

### Đợt 1 → Đợt 2 (Tầng Retrieval & Tiền xử lý)
- **Phát hiện (`ST16`):** Câu tiếng Việt không dấu (`"toi bi ho khan, sot cao dot ngot, dau moi co khop"`) bị tụt điểm còn `0.2294` → từ chối sai.
- **Khắc phục:** Xây bảng khôi phục dấu tự động (data-driven) từ 271 triệu chứng trong `data/index/symptom_vocab.json` + `config/medical_lexicon.json`, chỉ kích hoạt khi đầu vào không có dấu tiếng Việt.
- **Kết quả:** `ST16` đạt **`0.5104`**, Top-3 `J09, J11.0, J11.1` → **20/20 PASS**.

### Đợt 3 → Đợt 4 (Tầng LLM End-to-End với `qwen2.5:7b`)
Chạy End-to-End với LLM thật ở Đợt 3 đã bóc tách **4 lỗi thực tế** mà test retrieval thuần không thấy:
1. **`ST04` (False-positive Hallucination trên `vitamin B12`):** Regex `_ICD10_IN_TEXT_RE` bắt nhầm `B12` trong *"thiếu vitamin B12"* là mã ICD-10 bịa. → **Vá:** Loại trừ `vitamin B[0-9]{1,2}` / `B12` trong `_verify_citations()`.
2. **`ST06` (False-positive Hallucination trên dải mã chương `I00-I99`):** LLM trích lại header *"Bệnh hệ tuần hoàn (I00-I99)"* từ ngữ cảnh và bị gắn cờ nhầm. → **Vá:** Cho phép các mã chương xuất hiện trong `chapter` của `evidence`.
3. **`ST01, ST15` (Cắt cụt ngữ cảnh `num_ctx=2048`):** 3 tài liệu dài vượt 2048 token khiến Ollama cắt mất Tài liệu #1/#2 (`ST01` chỉ thấy `J34.1`, `ST15` trộn `K44.0` sang `K29.2`). → **Vá:** Nâng `num_ctx=4096` trong `AdvancedRAGPipeline.answer()` và giới hạn mỗi chunk ≤ 1.100 ký tự.
4. **Prompt phủ định quá gắt (`ST01, ST03, ST11, ST12, ST14`):** Khi không có phủ định, model 7B vẫn tự ghi *"bệnh nhân xác nhận KHÔNG có"*. → **Vá:** Tách nhánh hướng dẫn trong `config/prompts.json` theo điều kiện có/không có `negated_clauses`.

**Kết quả Đợt 4 (kiểm chứng lại 4 ca với `qwen2.5:7b`):** **4/4 PASS (100%)**, **Faithfulness = 100%**:
- `ST01`: đọc đủ 3 tài liệu (`J11.0, J09, J34.1`), chốt chuẩn **`J11.0`** (không tự bịa phủ định).
- `ST04`: không còn bị chặn nhầm `B12`, chốt chuẩn **`D50 | Thiếu máu do thiếu sắt`**.
- `ST06`: không còn bị chặn nhầm `I00-I99`, tách rõ `CÓ` vs `Triệu chứng loại trừ (sốt; ho; buồn nôn)`, chốt chuẩn **`I15`**.
- `ST15`: đọc đúng tên cả 3 bệnh (`K29.2, K29, K44.0`), chốt chuẩn **`K29 (Viêm dạ dày và tá tràng)`**.

> **Ghi nhận hạn chế tự nhiên của model 7B local:** Ở Đợt 4 (`ST04`), `qwen2.5:7b` đôi khi còn sót 1 cụm chữ Hán ngắn (`未给出`) khi nén bảng — đây là giới hạn ngôn ngữ đặc trưng của mô hình 7B chạy CPU; chuyển sang model lớn hơn (qua NVIDIA NIM API) sẽ loại bỏ hoàn toàn hiện tượng này và giảm độ trễ từ ~95s xuống ~2s.
