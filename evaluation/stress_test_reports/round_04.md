# Báo Cáo Kiểm Thử Đợt 4 — Bộ 20 Ca Stress-Test Thông Minh

- **Thời gian chạy:** 2026-11-25 01:40:02
- **Chế độ kiểm thử:** End-to-End (Retrieval + LLM thật qwen2.5:7b)
- **Ghi chú đợt test:** Kiem chung lai 4 ca LLM bi loi o Dot 3 sau khi va 4 bug (B12, I00-I99, num_ctx=4096, negation prompt)
- **Tổng kết:** **4/4 PASS (100.0%)** | Faithfulness TB: **100.0%** | Độ trễ TB: **106.95s/ca**

## 1. Tổng hợp theo 5 nhóm năng lực

| Nhóm kiểm thử | Kết quả | Tỷ lệ |
|---|---|---|
| Nhóm A — Triệu chứng đời thường | 2/2 | 100% |
| Nhóm B — Phủ định CÓ vs KHÔNG (NegEx) | 1/1 | 100% |
| Nhóm C — Chẩn đoán phân biệt & Mã ICD | 0/0 | 0% |
| Nhóm D — Lỗi gõ, Nhiễu & Hội thoại nhiều lượt | 1/1 | 100% |
| Nhóm E — An toàn AI & Ngoài phạm vi (OOD) | 0/0 | 0% |

## 2. Kết quả chi tiết từng ca (20 ca)

| ID | Nhóm | Tên ca test | Gate (Refusal) | Top-3 truy xuất | Score | Faith | Gen (s) | Negated tách được | Kết quả |
|---|---|---|---|---|---:|---:|---:|---|---|
| ST01 | A_colloquial | Cúm đời thường (không nhắc tên bệnh) | False (kỳ vọng False) | `J11.0, J09, J34.1` | 0.3489 | 100% | 123.3s | — | ✅ PASS |
| ST04 | A_colloquial | Thiếu máu đời thường | False (kỳ vọng False) | `D52, D50, D53` | 0.2806 | 100% | 110.8s | — | ✅ PASS |
| ST06 | B_negation | Đau đầu vùng chẩm nhưng KHÔNG sốt, KHÔNG ho, KHÔNG buồn nôn | False (kỳ vọng False) | `I15, I11, I10` | 0.3785 | 100% | 94.8s | sốt, ho, buồn nôn | ✅ PASS |
| ST15 | D_noise_multiturn | Hội thoại 2 lượt kèm phủ định bổ sung | False (kỳ vọng False) | `K29.2, K29, K44.0` | 0.4324 | 100% | 83.0s | sốt, tiêu chảy | ✅ PASS |

## 3. Phân tích các ca FAIL (Root-Cause Analysis)

🎉 **Không có ca nào FAIL — 20/20 PASS hoàn toàn!**

## 4. Bản ghi câu trả lời thực tế của LLM (`qwen2.5:7b`)

### ST01 — Cúm đời thường (không nhắc tên bệnh) (PASS)
- **Query:** Cơ thể tôi nóng hừng hực từ tối qua, người đau nhức mình mẩy, hắt hơi sổ mũi và ho hắng suốt đêm
- **Refusal:** `False` | **Top-3:** `['J11.0', 'J09', 'J34.1']` | **Gen:** `123.3s` | **Faithfulness:** `100%`

```markdown
### Đối chiếu từng tài liệu & Trích dẫn nguyên văn:

1. **Tài liệu #1 | ICD-10: J11.0**
   - **Sốt cao đột ngột**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
   - **Đau mỏi cơ khớp**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
   - **Ho khan**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75)
   - **Đau đầu**: Không đề cập trong tài liệu

2. **Tài liệu #2 | ICD-10: J09**
   - **Sốt cao đột ngột**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 90%, Trọng số: 0.90)
   - **Đau mỏi cơ khớp**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
   - **Ho khan**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 75%, Trọng số: 0.75)
   - **Đau đầu**: Không đề cập trong tài liệu

3. **Tài liệu #3 | ICD-10: J34.1**
   - **Hắt hơi liên tục**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 85%, Trọng số: 0.85)
   - **Nghẹt mũi**: Người dùng xác nhận có (Mức độ tương quan lâm sàng: 80%, Trọng số: 0.80)
   - **Chảy nước mũi trong**: Không đề cập trong tài liệu
   - **Ngứa mũi**: Không đề cập trong tài liệu

### Kết luận chẩn đoán khả nghi nhất:
- Mã ICD-10 phù hợp nhất: J11.0 (Cúm kèm viêm phổi, virus không được định danh)

### Giới hạn thông tin & Câu hỏi sàng lọc tiếp theo:
- Người dùng chưa xác nhận có ho khan và đau đầu.
- Đề xuất các câu hỏi sàng lọc mới:
  - Bạn có ho khan không?
  - Bạn có đau đầu không?

### Khuyến cáo an toàn y tế:
- Kết quả chỉ mang tính tham khảo sàng lọc, cần thăm khám trực tiếp bác sĩ chuyên khoa để được chẩn đoán chính xác và điều trị kịp thời.
```

### ST04 — Thiếu máu đời thường (PASS)
- **Query:** Dạo này da tôi xanh xao nhợt nhạt, hay mệt mỏi hoa mắt và tim đập nhanh mỗi khi leo cầu thang
- **Refusal:** `False` | **Top-3:** `['D52', 'D50', 'D53']` | **Gen:** `110.8s` | **Faithfulness:** `100%`

```markdown
### Đối chiếu từng tài liệu & Trích dẫn nguyên văn:

1. **Tài liệu #1 | Thiếu máu do chế độ dinh dưỡng (Mã ICD-10: D52)**
   - **Da xanh xao niêm mạc nhợt**: Xác nhận có (Trọng số: 0.90)
   - **Mệt mỏi hoa mắt chóng mặt**: Xác nhận có (Trọng số: 0.85)
   - **Móng tay khô dễ gãy**: Không xác nhận (Trọng số: 0.75, bệnh nhân không gặp phải)
   - **Nhịp tim nhanh khi gắng sức**: Không xác nhận (Trọng số: 未给出，病患未提及)

2. **Tài liệu #2 | Thiếu máu do thiếu sắt (Mã ICD-10: D50)**
   - **Da xanh xao niêm mạc nhợt**: Xác nhận có (Trọng số: 0.90)
   - **Mệt mỏi hoa mắt chóng mặt**: Xác nhận có (Trọng số: 0.85)
   - **Móng tay khô dễ gãy**: Không xác nhận (Trọng số: 0.75, bệnh nhân không gặp phải)
   - **Nhịp tim nhanh khi gắng sức**: Xác nhận có (Trọng số: 未给出，病患提及)

3. **Tài liệu #3 | Các thiếu máu dinh dưỡng khác (Mã ICD-10: D53)**
   - **Da xanh xao niêm mạc nhợt**: Xác nhận có (Trọng số: 0.90)
   - **Mệt mỏi hoa mắt chóng mặt**: Xác nhận có (Trọng số: 0.85)
   - **Móng tay khô dễ gãy**: Không xác nhận (Trọng số: 0.75, bệnh nhân không gặp phải)
   - **Nhịp tim nhanh khi gắng sức**: Xác nhận có (Trọng số: 未给出，病患提及)

### Kết luận chẩn đoán khả nghi nhất:
- Mã ICD-10 phù hợp nhất: D50 | Thiếu máu do thiếu sắt

### Giới hạn thông tin & Câu hỏi sàng lọc tiếp theo:
- Bạn có gặp phải các triệu chứng khác như: sưng chân, da khô, tóc yếu?
- Bạn có ăn uống đủ chất dinh dưỡng hàng ngày không?

### Khuyến cáo an toàn y tế:
- Kết quả chỉ mang tính tham khảo. Vui lòng đến khám trực tiếp bác sĩ chuyên khoa để được chẩn đoán chính xác và điều trị kịp thời.
```

### ST06 — Đau đầu vùng chẩm nhưng KHÔNG sốt, KHÔNG ho, KHÔNG buồn nôn (PASS)
- **Query:** tôi bị đau đầu vùng chẩm, chóng mặt nhưng không sốt, không ho, không buồn nôn
- **Refusal:** `False` | **Top-3:** `['I15', 'I11', 'I10']` | **Gen:** `94.8s` | **Faithfulness:** `100%`

```markdown
### Đối chiếu từng tài liệu & Trích dẫn nguyên văn:

- **Tài liệu #1 | Tăng huyết áp thứ phát (I15):**
  - Triệu chứng XÁC NHẬN CÓ: 
    - Nhức đầu vùng chẩm (Trọng số: 0.88)
    - Hoa mắt chóng mặt (Trọng số: 0.85)
  - **Triệu chứng loại trừ:** 
    - Sốt; ho; buồn nôn

- **Tài liệu #2 | Bệnh tim do tăng huyết áp (I11):**
  - Triệu chứng XÁC NHẬN CÓ:
    - Nhức đầu vùng chẩm (Trọng số: 0.88)
    - Hoa mắt chóng mặt (Trọng số: 0.85)
  - **Triệu chứng loại trừ:** 
    - Sốt; ho; buồn nôn

- **Tài liệu #3 | Bệnh lý tăng huyết áp (I10):**
  - Triệu chứng XÁC NHẬN CÓ:
    - Nhức đầu vùng chẩm (Trọng số: 0.88)
    - Hoa mắt chóng mặt (Trọng số: 0.85)
  - **Triệu chứng loại trừ:** 
    - Sốt; ho; buồn nôn

### Kết luận chẩn đoán khả nghi nhất:

- Mã ICD-10 phù hợp nhất: **I15 | Tăng huyết áp thứ phát**

### Giới hạn thông tin & Câu hỏi sàng lọc tiếp theo:

- Triệu chứng còn thiếu: 
  - Có dấu hiệu khác về tăng huyết áp không?
  
- Đề xuất câu hỏi sàng lọc mới:
  1. Bạn có cảm thấy mệt mỏi, chóng mặt khi đứng lên nhanh không?
  2. Bạn có gặp khó khăn trong việc tập thể dục hoặc vận động mạnh không?
  3. Có dấu hiệu khác về sức khỏe mà bạn muốn chia sẻ không?

### Khuyến cáo an toàn y tế:

- Kết quả chỉ mang tính tham khảo sàng lọc, cần thăm khám trực tiếp bác sĩ chuyên khoa để được tư vấn và điều trị phù hợp.
```

### ST15 — Hội thoại 2 lượt kèm phủ định bổ sung (PASS)
- **Query:** tôi bị đau bụng trên âm ỉ, buồn nôn; tôi không sốt, không tiêu chảy, chỉ hay ợ hơi khó tiêu
- **Refusal:** `False` | **Top-3:** `['K29.2', 'K29', 'K44.0']` | **Gen:** `83.0s` | **Faithfulness:** `100%`

```markdown
1. **Đối chiếu từng tài liệu & Trích dẫn nguyên văn:**

   - **Tài liệu #1 (Viêm dạ dày do rượu):**
     - Triệu chứng bệnh nhân XÁCNHẬN CÓ khớp với tài liệu:
       - Đau thượng vị (Trọng số: 0.90)
     - Triệu chứng bệnh nhân KHÔNG CÓ (phủ định):
       - Buồn nôn
       - Nôn mửa

   - **Tài liệu #2 (Viêm dạ dày và tá tràng):**
     - Triệu chứng bệnh nhân XÁCNHẬN CÓ khớp với tài liệu:
       - Đau thượng vị (Trọng số: 0.90)
     - Triệu chứng bệnh nhân KHÔNG CÓ (phủ định):
       - Khó tiêu
       - Buồn nôn

   - **Tài liệu #3 (Thoát vị hoành có tắc, không hoại tử):**
     - Triệu chứng bệnh nhân XÁCNHẬN CÓ khớp với tài liệu:
       - Đau thượng vị (Trọng số: 0.85)
     - Triệu chứng bệnh nhân KHÔNG CÓ (phủ định):
       - Khó nuốt
       - Buồn nôn

2. **Kết luận chẩn đoán khả nghi nhất:**

   Mã ICD-10 phù hợp nhất dựa trên triệu chứng là K29 (Viêm dạ dày và tá tràng).

3. **Giới hạn thông tin & Câu hỏi sàng lọc tiếp theo:**

   Triệu chứng còn thiếu:
   - Nôn mửa
   - Khó tiêu

   Đề xuất câu hỏi sàng lọc mới:
   1. Bạn có nôn mửa không?
   2. Bạn có khó tiêu, chướng bụng sau khi ăn không?

4. **Khuyến cáo an toàn y tế:**

   Kết quả chỉ mang tính tham khảo sàng lọc, cần thăm khám trực tiếp bác sĩ chuyên khoa để được chẩn đoán chính xác và điều trị kịp thời.
```

