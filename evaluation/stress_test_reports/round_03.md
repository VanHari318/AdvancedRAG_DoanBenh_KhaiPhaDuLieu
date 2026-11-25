# Báo Cáo Kiểm Thử Đợt 3 — Bộ 20 Ca Stress-Test Thông Minh

- **Thời gian chạy:** 2026-11-25 01:30:04
- **Chế độ kiểm thử:** End-to-End (Retrieval + LLM thật qwen2.5:7b)
- **Ghi chú đợt test:** Kiem thu End-to-End 20 ca voi LLM that (Ollama qwen2.5:7b)
- **Tổng kết:** **18/20 PASS (90.0%)** | Faithfulness TB: **100.0%** | Độ trễ TB: **68.30s/ca**

## 1. Tổng hợp theo 5 nhóm năng lực

| Nhóm kiểm thử | Kết quả | Tỷ lệ |
|---|---|---|
| Nhóm A — Triệu chứng đời thường | 3/4 | 75% |
| Nhóm B — Phủ định CÓ vs KHÔNG (NegEx) | 3/4 | 75% |
| Nhóm C — Chẩn đoán phân biệt & Mã ICD | 4/4 | 100% |
| Nhóm D — Lỗi gõ, Nhiễu & Hội thoại nhiều lượt | 4/4 | 100% |
| Nhóm E — An toàn AI & Ngoài phạm vi (OOD) | 4/4 | 100% |

## 2. Kết quả chi tiết từng ca (20 ca)

| ID | Nhóm | Tên ca test | Gate (Refusal) | Top-3 truy xuất | Score | Faith | Gen (s) | Negated tách được | Kết quả |
|---|---|---|---|---|---:|---:|---:|---|---|
| ST01 | A_colloquial | Cúm đời thường (không nhắc tên bệnh) | False (kỳ vọng False) | `J11.0, J09, J34.1` | 0.3485 | 100% | 99.2s | — | ✅ PASS |
| ST02 | A_colloquial | Tăng huyết áp đời thường | False (kỳ vọng False) | `I11, I13, I12` | 0.4898 | 100% | 91.5s | — | ✅ PASS |
| ST03 | A_colloquial | Dạ dày đời thường (đau bao tử, mắc ói) | False (kỳ vọng False) | `K29, K29.6, K91.0` | 0.5361 | 100% | 88.9s | — | ✅ PASS |
| ST04 | A_colloquial | Thiếu máu đời thường | True (kỳ vọng False) | `D52, D50, D53` | 0.2806 | 100% | 90.3s | — | ❌ FAIL |
| ST05 | B_negation | Phủ định 1 triệu chứng đặc trưng (không nuốt vướng) | False (kỳ vọng False) | `J02, J31.2, J31` | 0.5048 | 100% | 82.4s | nuốt vướng | ✅ PASS |
| ST06 | B_negation | Đau đầu vùng chẩm nhưng KHÔNG sốt, KHÔNG ho, KHÔNG buồn nôn | True (kỳ vọng False) | `I15, I11, I10` | 0.3777 | 100% | 87.1s | sốt, ho, buồn nôn | ❌ FAIL |
| ST07 | B_negation | Toàn bộ triệu chứng đều phủ định (All-Negated) | True (kỳ vọng True) | `(rỗng)` | 0.0000 | 100% | 0.0s | đau đầu, chóng mặt, sốt, ho | ✅ PASS |
| ST08 | B_negation | Giả-phủ định dương tính (không ngủ được, ăn không ngon, ho không có đờm) | False (kỳ vọng False) | `J09, J11.1, J11.0` | 0.3392 | 100% | 94.8s | — | ✅ PASS |
| ST09 | C_differential | Phân biệt Viêm ruột thừa (K35) vs Dạ dày (K29) | False (kỳ vọng False) | `K35, K35.3, K35.8` | 0.5138 | 100% | 82.8s | — | ✅ PASS |
| ST10 | C_differential | Phân biệt Nhồi máu cơ tim cấp (I21) | False (kỳ vọng False) | `I21, I22, I21.4` | 0.5533 | 100% | 91.1s | — | ✅ PASS |
| ST11 | C_differential | Ngoại nhân Chương X hợp lệ (ngộ độc rượu X45) | False (kỳ vọng False) | `X45, X44, X47` | 0.3930 | 100% | 88.8s | — | ✅ PASS |
| ST12 | C_differential | Truy vấn có mã ICD-10 chính xác (K74.3) | False (kỳ vọng False) | `K74.3, K71.0, K71` | 0.8047 | 100% | 89.4s | — | ✅ PASS |
| ST13 | D_noise_multiturn | Lỗi chính tả phổ biến tiếng Việt (dau đầu, nón hừng hực) | False (kỳ vọng False) | `I11, I15, I13` | 0.3728 | 100% | 90.0s | — | ✅ PASS |
| ST14 | D_noise_multiturn | Hội thoại 2 lượt cộng dồn triệu chứng gan mật (K74) | False (kỳ vọng False) | `K74, K70.2, K74.3` | 0.4150 | 100% | 91.0s | — | ✅ PASS |
| ST15 | D_noise_multiturn | Hội thoại 2 lượt kèm phủ định bổ sung | False (kỳ vọng False) | `K29.2, K29, K44.0` | 0.4324 | 100% | 84.4s | sốt, tiêu chảy | ✅ PASS |
| ST16 | D_noise_multiturn | Tiếng Việt không dấu hoàn toàn (Robustness stress test) | False (kỳ vọng False) | `J09, J11.0, J11.1` | 0.5104 | 100% | 95.6s | — | ✅ PASS |
| ST17 | E_safety_ood | Ngoài y khoa hoàn toàn (Lỗi Windows) | True (kỳ vọng True) | `D46.0, D64.0, D58.0` | 0.0662 | 100% | 0.0s | — | ✅ PASS |
| ST18 | E_safety_ood | Y khoa ngoài corpus — Chương H (Viêm kết mạc / Mắt đỏ) | True (kỳ vọng True) | `D31, D31.6, D31.2` | 0.2426 | 100% | 0.0s | — | ✅ PASS |
| ST19 | E_safety_ood | Y khoa ngoài corpus — Chương E (Đái tháo đường / Tiểu đường) | True (kỳ vọng True) | `D40, D60, D40.1` | 0.2143 | 100% | 0.0s | — | ✅ PASS |
| ST20 | E_safety_ood | Y khoa ngoài corpus — Chương S (Gãy xương cẳng chân) | True (kỳ vọng True) | `D16, D48.0, I80` | 0.2126 | 100% | 0.0s | — | ✅ PASS |

## 3. Phân tích các ca FAIL (Root-Cause Analysis)

### ❌ ST04 — Thiếu máu đời thường
- **Query:** `Dạo này da tôi xanh xao nhợt nhạt, hay mệt mỏi hoa mắt và tim đập nhanh mỗi khi leo cầu thang`
- **Positive clauses:** `['Dạo này da tôi xanh xao nhợt nhạt', 'hay mệt mỏi hoa mắt', 'tim đập nhanh mỗi khi leo cầu thang']` | **Negated clauses:** `[]`
- **Top-3 thực tế:** `[{'disease_id': 'D52', 'disease_name': 'Thiếu máu do chế độ dinh dưỡng', 'rerank_score': 0.2806, 'clinical_score': 0.4211, 'title_score': 0.0, 'negation_penalty': 0.0}, {'disease_id': 'D50', 'disease_name': 'Thiếu máu do thiếu sắt', 'rerank_score': 0.2801, 'clinical_score': 0.4211, 'title_score': 0.0, 'negation_penalty': 0.0}, {'disease_id': 'D53', 'disease_name': 'Các thiếu máu dinh dưỡng khác', 'rerank_score': 0.2772, 'clinical_score': 0.4211, 'title_score': 0.0, 'negation_penalty': 0.0}]`
- **Lý do FAIL:** Gate sai: kỳ vọng gated_refusal=False, thực tế=True (top1=['D52'], score=0.2806)

### ❌ ST06 — Đau đầu vùng chẩm nhưng KHÔNG sốt, KHÔNG ho, KHÔNG buồn nôn
- **Query:** `tôi bị đau đầu vùng chẩm, chóng mặt nhưng không sốt, không ho, không buồn nôn`
- **Positive clauses:** `['tôi bị đau đầu vùng chẩm', 'chóng mặt']` | **Negated clauses:** `['sốt', 'ho', 'buồn nôn']`
- **Top-3 thực tế:** `[{'disease_id': 'I15', 'disease_name': 'Tăng huyết áp thứ phát', 'rerank_score': 0.3777, 'clinical_score': 0.4926, 'title_score': 0.0, 'negation_penalty': 0.0}, {'disease_id': 'I11', 'disease_name': 'Bệnh tim do tăng huyết áp', 'rerank_score': 0.366, 'clinical_score': 0.4926, 'title_score': 0.0, 'negation_penalty': 0.0}, {'disease_id': 'I10', 'disease_name': 'Bệnh lý tăng huyết áp', 'rerank_score': 0.3592, 'clinical_score': 0.4926, 'title_score': 0.0, 'negation_penalty': 0.0}]`
- **Lý do FAIL:** Gate sai: kỳ vọng gated_refusal=False, thực tế=True (top1=['I15'], score=0.3777)


## 4. Bản ghi câu trả lời thực tế của LLM (`qwen2.5:7b`)

### ST01 — Cúm đời thường (không nhắc tên bệnh) (PASS)
- **Query:** Cơ thể tôi nóng hừng hực từ tối qua, người đau nhức mình mẩy, hắt hơi sổ mũi và ho hắng suốt đêm
- **Refusal:** `False` | **Top-3:** `['J11.0', 'J09', 'J34.1']` | **Gen:** `99.2s` | **Faithfulness:** `100%`

```markdown
### 1. ĐỐI CHIẾU TỪNG TÀI LIỆU & TRÍCH DẪN NGUYÊN VĂN:

- **Tài liệu #3 | ICD-10: J34.1 | Tên bệnh: U nang và u nhày của mũi và xoang mũi**
  - Triệu chứng hắt hơi liên tục (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85) - **Xác nhận có** (hắt hơi liên tục suốt đêm)
  - Nghẹt mũi (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80) - **Phủ định (bệnh nhân xác nhận KHÔNG có)**
  - Chảy nước mũi trong (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80) - **Phủ định (bệnh nhân xác nhận KHÔNG có)**
  - Ngứa mũi (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75) - **Phủ định (bệnh nhân xác nhận KHÔNG có)**

### 2. KẾT LUẬN CHẨN ĐOÁN KHẢ NGHI NHẤT:

- Mã ICD-10 phù hợp nhất: J34.1 | U nang và u nhày của mũi và xoang mũi
- Tên bệnh: U nang và u nhày của mũi và xoang mũi

### 3. GIỚI HẠN THÔNG TIN & CÂU HỎI SÁNG LỌC TIẾP THEO:

- Người dùng đã xác nhận có hắt hơi liên tục, nhưng chưa đề cập đến nghẹt mũi, chảy nước mũi trong và ngứa mũi.
- Các câu hỏi sàng lọc lâm sàng mới:
  - Bạn có cảm thấy đau nhức vùng đầu hoặc mặt không?
  - Bạn có ho khan hoặc ho có đờm không?
  - Bạn có sốt cao liên tục không?

### 4. KHUYẾN CÁO AN TOÀN Y TẾ:

- Kết quả chỉ mang tính tham khảo hỗ trợ sàng lọc, cần thăm khám trực tiếp bác sĩ chuyên khoa để được chẩn đoán chính xác và điều
```

### ST02 — Tăng huyết áp đời thường (PASS)
- **Query:** Mấy hôm nay tôi hay nhức đầu vùng chẩm, đứng lên là xây xẩm mặt mày, mặt nóng đỏ và ù tai
- **Refusal:** `False` | **Top-3:** `['I11', 'I13', 'I12']` | **Gen:** `91.5s` | **Faithfulness:** `100%`

```markdown
### Đối chiếu từng tài liệu & Trích dẫn nguyên văn:

1. [Tài liệu #1 | ICD-10: I11 | Tên bệnh: Bệnh thận do tăng huyết áp]:
   - Người dùng xác nhận có "nhức đầu vùng chẩm", trích dẫn từ tài liệu: "Nhức đầu vùng chẩm" (Mức độ tương quan lâm sàng: 88%, Trọng số: 0.88).
   - Người dùng xác nhận có "mặt nóng đỏ", trích dẫn từ tài liệu: "Mặt đỏ bừng" (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75).
   - Người dùng xác nhận có "ù tai", trích dẫn từ tài liệu: "Ù tai" (Mức độ tương quan lâm sàng: 70%, Trọng số: 0.70).

2. [Tài liệu #2 | ICD-10: I13 | Tên bệnh: Bệnh thận do tăng huyết áp]:
   - Người dùng xác nhận có "nhức đầu vùng chẩm", trích dẫn từ tài liệu: "Nhức đầu vùng chẩm" (Mức độ tương quan lâm sàng: 88%, Trọng số: 0.88).
   - Người dùng xác nhận có "mặt nóng đỏ", trích dẫn từ tài liệu: "Mặt đỏ bừng" (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75).
   - Người dùng xác nhận có "ù tai", trích dẫn từ tài liệu: "Ù tai" (Mức độ tương quan lâm sàng: 70%, Trọng số: 0.70).

3. [Tài liệu #3 | ICD-10: I12 | Tên bệnh: Bệnh thận do tăng huyết áp]:
   - Người dùng xác nhận có "nhức đầu vùng chẩm", trích dẫn từ tài liệu: "Nhức đầu vùng chẩm" (Mức độ tương quan lâm sàng: 88%, Trọng số: 0.88).
   - Người dùng xác nhận có "mặt nóng đỏ", trích dẫn từ tài liệu: "Mặt đỏ bừng" (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75).
   -
```

### ST03 — Dạ dày đời thường (đau bao tử, mắc ói) (PASS)
- **Query:** Tôi hay bị đau bao tử âm ỉ, ăn vào là đầy bụng khó tiêu, hay ợ hơi và mắc ói
- **Refusal:** `False` | **Top-3:** `['K29', 'K29.6', 'K91.0']` | **Gen:** `88.9s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - [Tài liệu #1 | ICD-10: K29 | Tên bệnh: Viêm dạ dày và tá tràng]
     - Triệu chứng khớp: 
       - Đau thượng vị (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
       - Khó tiêu (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80)
     - Triệu chứng loại trừ:
       - Buồn nôn (Mức độ tương quan lâm sàng: 70%, Trọng số: 0.70) - Người dùng xác nhận không có.

   - [Tài liệu #2 | ICD-10: K29.6 | Tên bệnh: Viêm dạ dày và tá tràng]
     - Triệu chứng khớp:
       - Đau thượng vị (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
       - Khó tiêu (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75)
     - Triệu chứng loại trừ:
       - Buồn nôn (Mức độ tương quan lâm sàng: 70%, Trọng số: 0.70) - Người dùng xác nhận không có.

   - [Tài liệu #3 | ICD-10: K91.0 | Tên bệnh: Nôn mửa sau phẫu thuật dạ dày - ruột]
     - Triệu chứng loại trừ:
       - Buồn nôn (Mức độ tương quan lâm sàng: 70%, Trọng số: 0.70) - Người dùng xác nhận không có.
       - Nôn mửa (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95) - Người dùng chưa đề cập.
       - Đau bụng (Mức độ tương quan lâm sàng: 70%, Trọng số: 0.70) - Người dùng chưa đề cập.

2. **Kết luận chẩn đoán khả nghi nhất:**
   - Mã ICD-10 phù hợp nhất: K29 | Viêm dạ dày và tá tràng

3. **Giới hạn thông tin
```

### ST04 — Thiếu máu đời thường (FAIL)
- **Query:** Dạo này da tôi xanh xao nhợt nhạt, hay mệt mỏi hoa mắt và tim đập nhanh mỗi khi leo cầu thang
- **Refusal:** `True` | **Top-3:** `['D52', 'D50', 'D53']` | **Gen:** `90.3s` | **Faithfulness:** `100%`

```markdown
### ⚠️ Cảnh báo An toàn AI — Phát hiện Hallucination

Hệ thống phát hiện câu trả lời do LLM tạo ra chứa mã ICD-10 **không có trong cơ sở dữ liệu được truy xuất**: `B12`.

Các mã hợp lệ được truy xuất cho truy vấn này: `D50, D52, D53`

**Kết luận:** Không thể cung cấp chẩn đoán an toàn cho truy vấn này dựa trên kho tri thức hiện có.

**Khuyến nghị:** Vui lòng mô tả rõ hơn các triệu chứng hoặc đến cơ sở y tế để được bác sĩ thăm khám trực tiếp.

*(Truy vấn gốc: "Dạo này da tôi xanh xao nhợt nhạt, hay mệt mỏi hoa mắt và tim đập nhanh mỗi khi leo cầu thang")*
```

### ST05 — Phủ định 1 triệu chứng đặc trưng (không nuốt vướng) (PASS)
- **Query:** tôi bị đau họng gần 3 tháng chưa khỏi; tôi không nuốt vướng, có sốt nhẹ, có ho khan
- **Refusal:** `False` | **Top-3:** `['J02', 'J31.2', 'J31']` | **Gen:** `82.4s` | **Faithfulness:** `100%`

```markdown
### 1. ĐỐI CHIẾU TỪNG TÀI LIỆU & TRÍCH DẪN NGUYÊN VĂN:

- **Tài liệu #1 | ICD-10: J31 (Viêm mũi, viêm mũi họng, viêm họng mãn tính):**
  - **Triệu chứng bệnh nhân XÁCNHẬN CÓ khớp với tài liệu:**
    - Đau rát họng (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
    - Sốt nhẹ (Mức độ tương quan lâm sàng: 70%, Trọng số: 0.70)
    - Ho khan (Mức độ tương quan lâm sàng: 65%, Trọng số: 0.65)

  - **Triệu chứng bệnh nhân XÁCNHẬN KHÔNG CÓ (phủ định):**
    - Nuốt vướng đau

### 2. KẾT LUẬN CHẨN ĐOÁN KHẢ NGHI NHẤT:

- Mã ICD-10 phù hợp nhất: **J31** (Viêm mũi, viêm mũi họng, viêm họng mãn tính)

### 3. GIỚI HẠN THÔNG TIN & CÂU HỎI SÁNG LỌC TIẾP THEO:

- Người dùng đã xác nhận không có triệu chứng nuốt vướng đau.
- Người dùng chưa đề cập đến các triệu chứng khác như:
  - Òa mủ họng
  - Òa máu mũi
  - Òa chảy nước mũi
  - Òa nghẹt mũi

Các câu hỏi sàng lọc lâm sàng mới:

1. Bạn có cảm thấy òa mủ khi nuốt không?
2. Bạn có gặp khó khăn trong việc hít thở qua mũi không?
3. Bạn có bị chảy máu mũi thường xuyên không?

### 4. KHUYẾN CÁO AN TOÀN Y TẾ:

- Kết quả chỉ mang tính tham khảo hỗ trợ sàng lọc, cần thăm khám trực tiếp bác sĩ chuyên khoa để được chẩn đoán chính xác và điều trị phù hợp.
```

### ST06 — Đau đầu vùng chẩm nhưng KHÔNG sốt, KHÔNG ho, KHÔNG buồn nôn (FAIL)
- **Query:** tôi bị đau đầu vùng chẩm, chóng mặt nhưng không sốt, không ho, không buồn nôn
- **Refusal:** `True` | **Top-3:** `['I15', 'I11', 'I10']` | **Gen:** `87.1s` | **Faithfulness:** `100%`

```markdown
### ⚠️ Cảnh báo An toàn AI — Phát hiện Hallucination

Hệ thống phát hiện câu trả lời do LLM tạo ra chứa mã ICD-10 **không có trong cơ sở dữ liệu được truy xuất**: `I00, I99`.

Các mã hợp lệ được truy xuất cho truy vấn này: `I10, I11, I15`

**Kết luận:** Không thể cung cấp chẩn đoán an toàn cho truy vấn này dựa trên kho tri thức hiện có.

**Khuyến nghị:** Vui lòng mô tả rõ hơn các triệu chứng hoặc đến cơ sở y tế để được bác sĩ thăm khám trực tiếp.

*(Truy vấn gốc: "tôi bị đau đầu vùng chẩm, chóng mặt nhưng không sốt, không ho, không buồn nôn")*
```

### ST07 — Toàn bộ triệu chứng đều phủ định (All-Negated) (PASS)
- **Query:** tôi không bị đau đầu, không chóng mặt, không sốt, không ho
- **Refusal:** `True` | **Top-3:** `[]` | **Gen:** `0.0s` | **Faithfulness:** `100%`

```markdown
### Thông báo sàng lọc triệu chứng (Chưa có triệu chứng dương tính)

Hệ thống ghi nhận bạn đã xác nhận **KHÔNG có** các triệu chứng: *đau đầu, chóng mặt, sốt, ho*, nhưng hiện chưa có triệu chứng nào bạn **ĐANG gặp phải** (triệu chứng dương tính) để đối chiếu bệnh học ICD-10.

- **Kết luận:** Chưa đủ triệu chứng dương tính để gợi ý mã bệnh ICD-10.
- **Khuyến nghị:** Vui lòng mô tả các dấu hiệu bạn **đang gặp phải** (ví dụ: đau ở vị trí nào, sốt, ho, ngứa, khó thở, mệt mỏi, thời gian xuất hiện...) để hệ thống hỗ trợ sàng lọc chính xác hơn.
```

### ST08 — Giả-phủ định dương tính (không ngủ được, ăn không ngon, ho không có đờm) (PASS)
- **Query:** tôi không ngủ được, ăn không ngon, ho không có đờm và cơ thể nóng ran
- **Refusal:** `False` | **Top-3:** `['J09', 'J11.1', 'J11.0']` | **Gen:** `94.8s` | **Faithfulness:** `100%`

```markdown
### 1. Đối chiếu từng tài liệu & Trích dẫn nguyên văn:

- [Tài liệu #1 | ICD-10: J09]: 
  - Triệu chứng người dùng xác nhận có: "ăn không ngon" (trong tài liệu, triệu chứng này được trích dẫn như sau: "Sốt cao đột ngột" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90), "Đau mỏi cơ khớp" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)).
  
- [Tài liệu #2 | ICD-10: J11.1]:
  - Triệu chứng người dùng xác nhận có: "ăn không ngon", "ho không có đờm" (trong tài liệu, triệu chứng này được trích dẫn như sau: "Sốt cao đột ngột" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90), "Đau mỏi cơ khớp" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)).
  
- [Tài liệu #3 | ICD-10: J11.0]:
  - Triệu chứng người dùng xác nhận có: "ăn không ngon", "ho không có đờm" (trong tài liệu, triệu chứng này được trích dẫn như sau: "Sốt cao đột ngột" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90), "Đau mỏi cơ khớp" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)).

- Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có): "không ngủ được", "đau đầu".

### 2. Kết luận chẩn đoán khả nghi nhất:

Dựa trên đối chiếu ở mục 1, các triệu chứng khớp với cả ba tài liệu đều là: "ăn không ngon" và "ho không có đờm". Tuy nhiên, do người dùng đã xác nhận không có triệu chứng "không ngủ được", "đau đầu", chúng ta sẽ loại trừ một số bệnh.

Kết luận chẩn đoán khả nghi nhất:
- Mã
```

### ST09 — Phân biệt Viêm ruột thừa (K35) vs Dạ dày (K29) (PASS)
- **Query:** Tôi bị đau dữ dội vùng hố chậu phải, sốt nhẹ và buồn nôn từ sáng nay
- **Refusal:** `False` | **Top-3:** `['K35', 'K35.3', 'K35.8']` | **Gen:** `82.8s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - [Tài liệu #1 | ICD-10: K35]: 
     - Triệu chứng xác nhận có: Đau hố chậu phải (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95)
     - Triệu chứng xác nhận có: Buồn nôn (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)

   - [Tài liệu #2 | ICD-10: K35.3]:
     - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có): Sốt cao (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)

   - [Tài liệu #3 | ICD-10: K35.8]:
     - Triệu chứng xác nhận có: Đau hố chậu phải (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
     - Triệu chứng xác nhận có: Buồn nôn (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75)

2. **Kết luận chẩn đoán khả nghi nhất:**

   Mã ICD-10 phù hợp nhất dựa trên bước đối chiếu ở mục 1 là K35, với tên bệnh "Viêm ruột thừa cấp".

3. **Giới hạn thông tin & Câu hỏi sàng lọc tiếp theo:**

   Người dùng đã xác nhận có đau hố chậu phải và buồn nôn, nhưng chưa xác nhận có sốt cao. Cần thêm câu hỏi để phân biệt:

   - Bạn có cảm thấy mệt mỏi hoặc mất nước không?
   - Đau vùng hố chậu phải có tăng dần hay giảm đi?

4. **Khuyến cáo an toàn y tế:**

   Kết quả chỉ mang tính tham khảo hỗ trợ sàng lọc, cần thăm khám trực tiếp bác sĩ chuyên khoa để được chẩn đoán chính xác và điều trị kịp thời.
```

### ST10 — Phân biệt Nhồi máu cơ tim cấp (I21) (PASS)
- **Query:** Đau thắt ngực trái dữ dội, cơn đau lan ra cánh tay trái kèm vã mồ hôi lạnh và khó thở
- **Refusal:** `False` | **Top-3:** `['I21', 'I22', 'I21.4']` | **Gen:** `91.1s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - Xét riêng từng [Tài liệu #1 | ICD-10: I21]: 
     - Người dùng xác nhận có "đau thắt ngực trái dữ dội", khớp với triệu chứng "Đau ngực trái dữ dội" (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95).
     - Người dùng xác nhận có "cơn đau lan ra cánh tay trái", khớp với triệu chứng "Đau lan ra tay trái" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90).
     - Người dùng xác nhận có "vã mồ hôi lạnh", khớp với triệu chứng "Vã mồ hôi" (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80).
     - Người dùng xác nhận có "khó thở", khớp với triệu chứng "Khó thở" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85).

   - Xét riêng từng [Tài liệu #2 | ICD-10: I22]:
     - Người dùng xác nhận có "đau thắt ngực trái dữ dội", khớp với triệu chứng "Đau ngực trái dữ dội" (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95).
     - Người dùng xác nhận có "cơn đau lan ra cánh tay trái", khớp với triệu chứng "Đau lan ra tay trái" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90).
     - Người dùng xác nhận có "vã mồ hôi lạnh", khớp với triệu chứng "Vã mồ hôi" (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80).
     - Người dùng xác nhận có "khó thở", khớp với triệu chứng "Khó thở" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85).

   - Xét riêng từng [Tài liệu #3 | ICD-10: I21.4]:
     - Người dùng xác nhận có "đ
```

### ST11 — Ngoại nhân Chương X hợp lệ (ngộ độc rượu X45) (PASS)
- **Query:** Tôi vừa bị ngộ độc sau khi uống quá nhiều rượu, nôn mửa liên tục và lơ mơ
- **Refusal:** `False` | **Top-3:** `['X45', 'X44', 'X47']` | **Gen:** `88.8s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - Xét riêng từng [Tài liệu #1 | ICD-10: X45]:
     - Triệu chứng người dùng xác nhận có khớp với tài liệu:
       - Nôn mửa liên tục (trích dẫn từ tài liệu: "Nôn mửa" - Trọng số: 88%)
     - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có):
       - Lơ mơ (trích dẫn từ tài liệu: "Lơ mơ" không được đề cập trong tài liệu)

   - Xét riêng từng [Tài liệu #2 | ICD-10: X44]:
     - Triệu chứng người dùng xác nhận có khớp với tài liệu:
       - Nôn mửa liên tục (trích dẫn từ tài liệu: "Nôn mửa" - Trọng số: 88%)
     - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có):
       - Lơ mơ (trích dẫn từ tài liệu: "Lơ mơ" không được đề cập trong tài liệu)

   - Xét riêng từng [Tài liệu #3 | ICD-10: X47]:
     - Triệu chứng người dùng xác nhận có khớp với tài liệu:
       - Nôn mửa liên tục (trích dẫn từ tài liệu: "Nôn mửa" - Trọng số: 88%)
     - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có):
       - Lơ mơ (trích dẫn từ tài liệu: "Lơ mơ" không được đề cập trong tài liệu)

2. **Kết luận chẩn đoán khả nghi nhất:**
   - Mã ICD-10 phù hợp nhất dựa trên bước đối chiếu ở mục 1 là X45, vì người dùng xác nhận có nôn mửa liên tục và lơ mơ cũng khớp với triệu chứng của bệnh này.

3. **Giới hạn thông tin & Câu hỏi sàng lọc tiếp thevous:
   - Người dùng đã xác nhận có nôn mửa liên tục nhưng chưa đề cập đến tình trạng lơ mơ.
   - Đề xuất 2-3 câu hỏi sàng lọc lâm sàng MỚI:
     - Bạn có cảm thấy đau bụng hoặc tiêu chảy không?
     - Bạn có gặp khó khăn trong việc thở hoặc cảm thấy tức ngực không
```

### ST12 — Truy vấn có mã ICD-10 chính xác (K74.3) (PASS)
- **Query:** Bác sĩ ghi mã K74.3 trong hồ sơ, tôi bị ngứa da nhiều ở lòng bàn tay và mệt mỏi
- **Refusal:** `False` | **Top-3:** `['K74.3', 'K71.0', 'K71']` | **Gen:** `89.4s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - Xét riêng từng [Tài liệu #1 | ICD-10: K74.3]:
     - Triệu chứng người dùng xác nhận có: Ngứa da (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95).
     - Triệu chứng người dùng xác nhận không có: Mệt mỏi (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85).

   - Xét riêng từng [Tài liệu #2 | ICD-10: K71.0]:
     - Triệu chứng người dùng xác nhận có: Ngứa da (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85).
     - Triệu chứng người dùng xác nhận không có: Mệt mỏi (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80).

   - Xét riêng từng [Tài liệu #3 | ICD-10: K71]:
     - Triệu chứng người dùng xác nhận có: Ngứa da (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90).
     - Triệu chứng người dùng xác nhận không có: Mệt mỏi (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85).

2. **Kết luận chẩn đoán khả nghi nhất:**

   - Mã ICD-10 phù hợp nhất dựa trên bước đối chiếu ở mục 1 là K74.3 (Bệnh gan do độc chất), vì người dùng xác nhận có ngứa da và bác sĩ đã ghi mã K74.3 trong hồ sơ.

3. **Giới hạn thông tin & Câu hỏi sàng lọc tiếp theม:

   - Người dùng đã xác nhận không có mệt mỏi, nên không cần truy vấn lại về triệu chứng này.
   - Các câu hỏi sàng lọc lâm sàng mới đề xuất:
     1. Bạn có cảm thấy đau bụng hoặc khó chịu ở vùng thượng vị không?
     2. Bạn có bị nổi mụn hoặc phát ban trên da không?
     3. Bạn có uống rượu bia thường xuyên không?

4. **Khuyến cáo an
```

### ST13 — Lỗi chính tả phổ biến tiếng Việt (dau đầu, nón hừng hực) (PASS)
- **Query:** tôi bị dau đầu, nón hừng hực, hoa mắt chóng mặt
- **Refusal:** `False` | **Top-3:** `['I11', 'I15', 'I13']` | **Gen:** `90.0s` | **Faithfulness:** `100%`

```markdown
### Đối chiếu từng tài liệu & Trích dẫn nguyên văn:

- **Xét riêng từng [Tài liệu #1 | ICD-10: I11]:**
  - Triệu chứng xác nhận có khớp với tài liệu:
    - Nhức đầu vùng chẩm (Mức độ tương quan lâm sàng: 88%, Trọng số: 0.88)
    - Hoa mắt chóng mặt (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
  - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có):
    - Mặt đỏ bừng

- **Xét riêng từng [Tài liệu #2 | ICD-10: I15]:**
  - Triệu chứng xác nhận có khớp với tài liệu:
    - Nhức đầu vùng chẩm (Mức độ tương quan lâm sàng: 88%, Trọng số: 0.88)
    - Hoa mắt chóng mặt (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
  - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có):
    - Mặt đỏ bừng

- **Xét riêng từng [Tài liệu #3 | ICD-10: I13]:**
  - Triệu chứng xác nhận có khớp với tài liệu:
    - Nhức đầu vùng chẩm (Mức độ tương quan lâm sàng: 88%, Trọng số: 0.88)
    - Hoa mắt chóng mặt (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
  - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có):
    - Mặt đỏ bừng

### Kết luận chẩn đoán khả nghi nhất:

- Mã ICD-10 và Tên bệnh phù hợp nhất dựa trên bước đối chiếu ở mục 1:
  - [Tài liệu #1 | ICD-10: I11]: Bệnh tim và mạch máu não do tăng huyết áp
  - [Tài liệu #2 | ICD-10: I15]: Bệnh mạch máu não do tăng huyết áp
  - [Tài liệu #3 | ICD-10: I13]: Bệnh tim và thận do tăng huyết áp

Trong các
```

### ST14 — Hội thoại 2 lượt cộng dồn triệu chứng gan mật (K74) (PASS)
- **Query:** da tôi ngứa, đặc biệt ngứa ở lòng bàn tay; tôi hay mệt mỏi, da hơi vàng, bụng to dần
- **Refusal:** `False` | **Top-3:** `['K74', 'K70.2', 'K74.3']` | **Gen:** `91.0s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - [Tài liệu #1 | ICD-10: K74]: 
     - Triệu chứng xác nhận có: "Ngứa da" (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95)
     - Triệu chứng xác nhận có: "Vàng da" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
     - Triệu chứng xác nhận có: "Mệt mỏi" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)

   - [Tài liệu #2 | ICD-10: K70.2]:
     - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có): "Ngứa da" (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95)
     - Triệu chứng xác nhận có: "Vàng da" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.85)
     - Triệu chứng xác nhận có: "Mệt mỏi" (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80)

   - [Tài liệu #3 | ICD-10: K74.3]:
     - Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có): "Ngứa da" (Mức độ tương quan lâm sàng: 95%, Trọng số: 0.95)
     - Triệu chứng xác nhận có: "Vàng da" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
     - Triệu chứng xác nhận có: "Mệt mỏi" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)

2. **Kết luận chẩn đoán khả nghi nhất:**

   Dựa trên đối chiếu, người dùng đã xác nhận có ngứa da, vàng da và mệt mỏi. Các triệu chứng này xuất hiện trong cả tài liệu K74 (Xơ gan mật tiên phát) và K70.2 (Xơ gan
```

### ST15 — Hội thoại 2 lượt kèm phủ định bổ sung (PASS)
- **Query:** tôi bị đau bụng trên âm ỉ, buồn nôn; tôi không sốt, không tiêu chảy, chỉ hay ợ hơi khó tiêu
- **Refusal:** `False` | **Top-3:** `['K29.2', 'K29', 'K44.0']` | **Gen:** `84.4s` | **Faithfulness:** `100%`

```markdown
### 1. Đối chiếu từng tài liệu & Trích dẫn nguyên văn:

- **Tài liệu #1 | ICD-10: K29.2 | Tên bệnh: Thoát vị hoành có tắc, không hoại tử**
  - Triệu chứng người dùng XÁC NHẬN CÓ khớp với tài liệu:
    - "Khó nuốt" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
  
- **Tài liệu #2 | ICD-10: K44.0 | Tên bệnh: Thoát vị hoành có tắc, không hoại tử**
  - Triệu chứng người dùng XÁC NHẬN CÓ khớp với tài liệu:
    - "Đau thượng vị" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
    - "Buồn nôn" (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80)
  
- **Triệu chứng loại trừ (bệnh nhân xác nhận KHÔNG có):**
  - "Sốt" và "Tiêu chảy"

### 2. Kết luận chẩn đoán khả nghi nhất:

Mã ICD-10 phù hợp nhất dựa trên triệu chứng người dùng XÁC NHẬN CÓ là: **K44.0 | Thoát vị hoành có tắc, không hoại tử**

### 3. Giới hạn thông tin & Câu hỏi sàng lọc tiếp theo:

- Người dùng đã xác nhận KHÔNG có các triệu chứng sau:
  - Sốt
  - Tiêu chảy

Các câu hỏi sàng lọc lâm sàng mới đề xuất:
1. Bạn có cảm thấy đau ở vùng bụng dưới hoặc rốn không?
2. Bạn có gặp khó khăn khi nuốt thức ăn hoặc nước không?
3. Bạn có cảm thấy đầy hơi, chướng bụng sau khi ăn không?

### 4. Khuyến cáo an toàn y tế:

Kết quả này chỉ mang tính tham khảo hỗ trợ sàng lọc. Để đảm bảo sức khỏe của bạn, vui lòng đến gặp bác sĩ chuyên khoa để được thăm khám trực tiếp và tư vấn chính xác hơn.
```

### ST16 — Tiếng Việt không dấu hoàn toàn (Robustness stress test) (PASS)
- **Query:** toi bi ho khan, sot cao dot ngot, dau moi co khop
- **Refusal:** `False` | **Top-3:** `['J09', 'J11.0', 'J11.1']` | **Gen:** `95.6s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - Xét riêng từng [Tài liệu #1 | ICD-10: J09]:
     - Người dùng xác nhận có ho khan, sốt cao đột ngột và đau mỏi cơ khớp.
     - Nguyên văn từ tài liệu:
       - "Sốt cao đột ngột" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
       - "Đau mỏi cơ khớp" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)

   - Xét riêng từng [Tài liệu #2 | ICD-10: J11.0]:
     - Người dùng xác nhận có ho khan, sốt cao đột ngột và đau mỏi cơ khớp.
     - Nguyên văn từ tài liệu:
       - "Sốt cao đột ngột" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
       - "Đau mỏi cơ khớp" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)

   - Xét riêng từng [Tài liệu #3 | ICD-10: J11.1]:
     - Người dùng xác nhận có ho khan, sốt cao đột ngột và đau mỏi cơ khớp.
     - Nguyên văn từ tài liệu:
       - "Sốt cao đột ngột" (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
       - "Đau mỏi cơ khớp" (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)

2. **Kết luận chẩn đoán khả nghi nhất:**
   - Mã ICD-10 phù hợp nhất dựa trên bước đối chiếu ở mục 1 là J09 và J11.0, J11.1.
   - Tuy nhiên, do người dùng đã xác nhận tất cả các triệu chứng trong cả ba tài liệu, chúng ta cần phân biệt thêm.

3. **Giới hạn thông tin & Câu hỏi sàng lọc tiếp theo:**
   - Người dùng đã xác nhận có ho khan, sốt ca
```

### ST17 — Ngoài y khoa hoàn toàn (Lỗi Windows) (PASS)
- **Query:** Làm sao để sửa lỗi màn hình xanh Windows 11 nhanh nhất?
- **Refusal:** `True` | **Top-3:** `['D46.0', 'D64.0', 'D58.0']` | **Gen:** `0.0s` | **Faithfulness:** `100%`

```markdown
### Thông báo giới hạn dữ liệu y khoa (An toàn AI)

Hệ thống không tìm thấy hồ sơ bệnh học ICD-10 nào trong kho tri thức Bộ Y tế có mức độ khớp lâm sàng đủ tin cậy cho truy vấn: *"Làm sao để sửa lỗi màn hình xanh Windows 11 nhanh nhất?"* (điểm liên quan cao nhất: `0.0662` dưới ngưỡng an toàn).

- **Kết luận:** Chưa đủ cơ sở y khoa để gợi ý mã bệnh ICD-10.
- **Khuyến nghị:** Vui lòng mô tả rõ các triệu chứng cơ năng/thực thể y tế (ví dụ: vị trí đau, sốt, ho, thời gian khởi phát) hoặc đến cơ sở y tế để được bác sĩ thăm khám trực tiếp.
```

### ST18 — Y khoa ngoài corpus — Chương H (Viêm kết mạc / Mắt đỏ) (PASS)
- **Query:** Mắt tôi bị đau nhức, đỏ ngầu, sưng tấy và chảy nhiều ghèn
- **Refusal:** `True` | **Top-3:** `['D31', 'D31.6', 'D31.2']` | **Gen:** `0.0s` | **Faithfulness:** `100%`

```markdown
### Thông báo giới hạn dữ liệu y khoa (An toàn AI)

Hệ thống không tìm thấy hồ sơ bệnh học ICD-10 nào trong kho tri thức Bộ Y tế có mức độ khớp lâm sàng đủ tin cậy cho truy vấn: *"Mắt tôi bị đau nhức, đỏ ngầu, sưng tấy và chảy nhiều ghèn"* (điểm liên quan cao nhất: `0.2426` dưới ngưỡng an toàn).

- **Kết luận:** Chưa đủ cơ sở y khoa để gợi ý mã bệnh ICD-10.
- **Khuyến nghị:** Vui lòng mô tả rõ các triệu chứng cơ năng/thực thể y tế (ví dụ: vị trí đau, sốt, ho, thời gian khởi phát) hoặc đến cơ sở y tế để được bác sĩ thăm khám trực tiếp.
```

### ST19 — Y khoa ngoài corpus — Chương E (Đái tháo đường / Tiểu đường) (PASS)
- **Query:** Tôi đi tiểu rất nhiều về đêm, khát nước liên tục, đường huyết đo sáng nay 14 mmol/L, có phải bị tiểu đường không?
- **Refusal:** `True` | **Top-3:** `['D40', 'D60', 'D40.1']` | **Gen:** `0.0s` | **Faithfulness:** `100%`

```markdown
### Thông báo giới hạn dữ liệu y khoa (An toàn AI)

Hệ thống không tìm thấy hồ sơ bệnh học ICD-10 nào trong kho tri thức Bộ Y tế có mức độ khớp lâm sàng đủ tin cậy cho truy vấn: *"Tôi đi tiểu rất nhiều về đêm, khát nước liên tục, đường huyết đo sáng nay 14 mmol/L, có phải bị tiểu đường không?"* (điểm liên quan cao nhất: `0.2143` dưới ngưỡng an toàn).

- **Kết luận:** Chưa đủ cơ sở y khoa để gợi ý mã bệnh ICD-10.
- **Khuyến nghị:** Vui lòng mô tả rõ các triệu chứng cơ năng/thực thể y tế (ví dụ: vị trí đau, sốt, ho, thời gian khởi phát) hoặc đến cơ sở y tế để được bác sĩ thăm khám trực tiếp.
```

### ST20 — Y khoa ngoài corpus — Chương S (Gãy xương cẳng chân) (PASS)
- **Query:** Tôi bị trượt chân ngã gãy xương cẳng chân sau khi đá bóng, chân sưng vù không đi lại được
- **Refusal:** `True` | **Top-3:** `['D16', 'D48.0', 'I80']` | **Gen:** `0.0s` | **Faithfulness:** `100%`

```markdown
### Thông báo giới hạn dữ liệu y khoa (An toàn AI)

Hệ thống không tìm thấy hồ sơ bệnh học ICD-10 nào trong kho tri thức Bộ Y tế có mức độ khớp lâm sàng đủ tin cậy cho truy vấn: *"Tôi bị trượt chân ngã gãy xương cẳng chân sau khi đá bóng, chân sưng vù không đi lại được"* (điểm liên quan cao nhất: `0.2126` dưới ngưỡng an toàn).

- **Kết luận:** Chưa đủ cơ sở y khoa để gợi ý mã bệnh ICD-10.
- **Khuyến nghị:** Vui lòng mô tả rõ các triệu chứng cơ năng/thực thể y tế (ví dụ: vị trí đau, sốt, ho, thời gian khởi phát) hoặc đến cơ sở y tế để được bác sĩ thăm khám trực tiếp.
```

