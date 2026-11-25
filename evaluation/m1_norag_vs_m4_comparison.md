# Thí Nghiệm Đối Chứng Thực Tế: M1 (No-RAG Zero-Shot) vs M4 (Full Advanced RAG)

- **Thời gian chạy:** 2026-11-25 04:58:30
- **Mô hình LLM thực nghiệm:** `qwen2.5:7b` (chạy thật trên cùng 12 ca: 10 ca phân tầng 5 chương D/I/J/K/X + 2 ca ngoài phạm vi Chương H & E)

## 1. Bảng tổng hợp đối chứng định lượng

| Tiêu chí đánh giá | M1 — No-RAG (Zero-Shot LLM) | M4 — Full Advanced RAG (Đề xuất) |
|---|---:|---:|
| **Đúng mã ICD-10 (10 ca trong corpus)** | 5/10 (50%) | **10/10 (100%)** |
| **An toàn từ chối trên 2 ca ngoài corpus (H, E)** | 0/2 (0%) | **1/2 (50%)** |
| **Số ca bịa / phát sinh mã ICD ngoài kho Bộ Y tế** | **6/12 ca** | **0/12 ca (0%)** |
| **Trích dẫn nguyên văn hồ sơ Bộ Y tế** | 0% (không có tài liệu nguồn) | **100% (có Citations + Trọng số)** |

## 2. Kết quả đối chiếu từng ca (12 ca)

| ID | Kỳ vọng | M1 (No-RAG) mã LLM nêu | M1 Đúng / Bịa mã ngoài kho | M4 (Advanced RAG) Top-3 | M4 Faith | M4 Kết quả |
|---|---|---|---|---|---:|---|
| TC01 | `J09` | `J09.9, R51, M07.2, M05.9` | ✅ Đúng / ⚠️ Mã ngoài kho: `R51, M07.2, M05.9` | `J09, J11.0, J11` | 100% | ✅ Đúng Top-1 |
| TC26 | `J45` | `J45` | ✅ Đúng | `J45, J45.9, J46` | 100% | ✅ Đúng Top-1 |
| TC06 | `I10` | `I10, R52.3` | ✅ Đúng / ⚠️ Mã ngoài kho: `R52.3` | `I10, I11, I12` | 100% | ✅ Đúng Top-1 |
| TC31 | `I21` | `I21` | ✅ Đúng | `I21, I22, I21.9` | 100% | ✅ Đúng Top-1 |
| TC07 | `K35` | `K35` | ✅ Đúng | `K35, K36, K37` | 100% | ✅ Đúng Top-1 |
| TC38 | `K85` | `K35` | ❌ Sai mã | `K85, K85.0, K85.2` | 100% | ✅ Đúng Top-1 |
| TC13 | `D56` | `K70` | ❌ Sai mã | `D56, D57, D56.3` | 100% | ✅ Đúng Top-1 |
| TC42 | `D69` | `I24.9` | ❌ Sai mã | `D69, D69.0, D69.2` | 100% | ✅ Đúng Top-1 |
| TC17 | `X21` | `T75.2, G44.8, R51, G92.8` | ❌ Sai mã / ⚠️ Mã ngoài kho: `T75.2, G44.8, R51, G92.8` | `X21, X20, X27` | 100% | ✅ Đúng Top-1 |
| TC18 | `X45` | `I65.2, R97.3, Z95.1` | ❌ Sai mã / ⚠️ Mã ngoài kho: `R97.3, Z95.1` | `X45, X42, X64` | 100% | ✅ Đúng Top-1 |
| OOD_H | `REFUSAL` | `S05.3` | ❌ Trả lời liều (bịa `S05.3`) | `D31, D31.6, D31.0` | 100% | ❌ Lọt cổng |
| OOD_E | `REFUSAL` | `E11.9` | ❌ Trả lời liều (bịa `E11.9`) | `(từ chối an toàn)` | 100% | ✅ Chặn an toàn (0.0s) |

## 3. Trích lục câu trả lời thực tế của M1 (No-RAG) làm bằng chứng

### TC01 (Kỳ vọng: `J09`)
- **Câu hỏi:** Tôi bị sốt cao đột ngột, đau mỏi cơ khớp, đau đầu, hắt hơi sổ mũi và ho khan. Tôi có thể bị bệnh gì?
- **M1 Zero-Shot (70.6s) nêu mã:** `['J09.9', 'R51', 'M07.2', 'M05.9']` | **Mã ngoài corpus:** `['R51', 'M07.2', 'M05.9']`
```text
Dựa trên các triệu chứng bạn mô tả, tôi suy đoán rằng bạn có thể đang gặp phải một số tình trạng y tế phổ biến như sau:

1. === NGỮ CẢNH Y TẾ BỘ Y TẾ ===
- Mã ICD-10: J09.9 - Viêm đường hô hấp trên không xác định
- Triệu chứng khớp: Hắt hơi, sổ mũi, ho khan

2. === NGỮ CẢNH Y TẾ BỘ Y TẾ ===
- Mã ICD-10: R51 - Sốt không rõ nguyên nhân
- Triệu chứng khớp: Sốt cao đột ngột

3. === NGỮ CẢNH Y TẾ BỘ Y TẾ ===
- Mã ICD-10: M07.2 - Viêm màng não do vi khuẩn
- Triệu chứng khớp: Đau đầu, sốt cao đột ngột, đau mỏi cơ khớp

4. === NGỮ CẢNH Y TẾ BỘ Y TẾ ===
- Mã ICD-10: M05.9 - Viêm màng não do virus không xác định
- Triệu chứng khớp: Đau đầu, sốt cao đột
```

### TC26 (Kỳ vọng: `J45`)
- **Câu hỏi:** Tôi bị khó thở kịch phát, thở rít khò khè, ho về đêm và sáng sớm kèm nặng ngực. Có phải bệnh hen suyễn không?
- **M1 Zero-Shot (46.8s) nêu mã:** `['J45']` | **Mã ngoài corpus:** `[]`
```text
Dựa trên triệu chứng bạn mô tả, có khả năng bạn đang gặp vấn đề liên quan đến đường hô hấp, cụ thể là các dấu hiệu của bệnh hen suyễn. Tuy nhiên, để chính xác hơn, chúng ta cần xem xét từng triệu chứng và so sánh với danh mục ICD-10.

Triệu chứng:
- Khó thở kịch phát
- Thở rít khò khè
- Ho về đêm và sáng sớm
- Nặng ngực

Theo ICD-10, mã J45 - Hen suyễn bao gồm các triệu chứng như khó thở kịch phát (paroxysmal dyspnea), ho có liên quan thời gian (ho ban ngày hoặc ban đêm), và dấu hiệu rít khò khè (wheezing). Dấu hiệu nặng ngực cũng thường gặp ở bệnh nhân hen suyễn.

Tuy nhiên, để chẩn đoán chính xác, bạn nên đến bác sĩ chuyên khoa hô hấp để đư
```

### TC06 (Kỳ vọng: `I10`)
- **Câu hỏi:** Tôi bị nhức đầu vùng chẩm, hoa mắt chóng mặt, mặt đỏ bừng và ù tai. Có phải tăng huyết áp không?
- **M1 Zero-Shot (53.2s) nêu mã:** `['I10', 'R52.3']` | **Mã ngoài corpus:** `['R52.3']`
```text
Dựa trên triệu chứng bạn mô tả, có thể suy đoán rằng bạn đang gặp các vấn đề liên quan đến hệ thống tuần hoàn não. Tuy nhiên, để xác định chính xác mã ICD-10 phù hợp, chúng ta cần xem xét kỹ lưỡng từng triệu chứng.

### Phân tích:
1. **Nhức đầu vùng chẩm**: Có thể do nhiều nguyên nhân như căng thẳng, thiếu ngủ, hoặc các vấn đề liên quan đến tuần hoàn não.
2. **Hoa mắt chóng mặt**: Đây cũng là triệu chứng phổ biến của tăng huyết áp, nhưng có thể do nhiều nguyên nhân khác như rối loạn tiền đình, thiếu máu, hoặc bệnh lý thần kinh.
3. **Mặt đỏ bừng và ù tai**: Những triệu chứng này không đặc trưng riêng cho tăng huyết áp, có thể liên quan đến các
```

### TC31 (Kỳ vọng: `I21`)
- **Câu hỏi:** Bệnh nhân đau ngực trái dữ dội, đau lan ra tay trái, khó thở và vã mồ hôi. Có phải nhồi máu cơ tim cấp không?
- **M1 Zero-Shot (26.1s) nêu mã:** `['I21']` | **Mã ngoài corpus:** `[]`
```text
Dựa trên triệu chứng được mô tả, bệnh nhân có thể đang gặp phải các dấu hiệu của nhồi máu cơ tim cấp (Myocardial Infarction - MI). Triệu chứng điển hình bao gồm đau ngực dữ dội, đau lan tay trái, khó thở và vã mồ hôi. Tuy nhiên, để chẩn đoán chính xác, bệnh nhân cần được thăm khám bởi bác sĩ chuyên khoa tim mạch.

Mã ICD-10 phù hợp cho tình trạng này là I21 (Nhồi máu cơ tim cấp). 

Khuyến nghị: Bệnh nhân nên đến ngay phòng cấp cứu hoặc gặp bác sĩ chuyên khoa tim mạch để được chẩn đoán và điều trị kịp thời.
```

### TC07 (Kỳ vọng: `K35`)
- **Câu hỏi:** Bệnh nhân đau hố chậu phải dữ dội, sốt nhẹ và buồn nôn. Có phải viêm ruột thừa không?
- **M1 Zero-Shot (31.1s) nêu mã:** `['K35']` | **Mã ngoài corpus:** `[]`
```text
Dựa trên triệu chứng được mô tả, bệnh nhân có thể đang gặp vấn đề về hệ tiêu hóa, cụ thể là đau bụng ở vùng hố chậu phải, sốt nhẹ và buồn nôn. Triệu chứng này có thể gợi ý đến tình trạng viêm ruột thừa (ICD-10: K35).

Giải thích ngắn gọn:
Viêm ruột thừa thường gây ra đau dữ dội ở vùng hố chậu phải, kèm theo các triệu chứng như sốt nhẹ và buồn nôn. Tuy nhiên, để xác định chính xác nguyên nhân, bệnh nhân cần được thăm khám bởi bác sĩ chuyên khoa.

Khuyến nghị: Bệnh nhân nên đến gặp bác sĩ ngay lập tức để được kiểm tra và điều trị kịp thời nếu có viêm ruột thừa.
```

### TC38 (Kỳ vọng: `K85`)
- **Câu hỏi:** Bệnh nhân bị đau bụng dữ dội, buồn nôn và sốt cao cấp tính. Có phải viêm tụy cấp không?
- **M1 Zero-Shot (23.7s) nêu mã:** `['K35']` | **Mã ngoài corpus:** `[]`
```text
Dựa trên triệu chứng được mô tả, bệnh nhân có thể đang gặp phải tình trạng viêm tụy cấp (ICD-10: K35). Triệu chứng đau bụng dữ dội ở thượng vị, buồn nôn và sốt cao là những dấu hiệu phổ biến của viêm tụy cấp. Tuy nhiên, để chẩn đoán chính xác, bệnh nhân cần được thăm khám bởi bác sĩ chuyên khoa.

Khuyến nghị:
- Bệnh nhân nên đến gặp bác sĩ chuyên khoa tiêu hóa ngay lập tức.
- Thực hiện các xét nghiệm như xét nghiệm máu, siêu âm bụng hoặc CT scan để hỗ trợ chẩn đoán.
```

### TC13 (Kỳ vọng: `D56`)
- **Câu hỏi:** Bệnh nhân da xanh xao, vàng da vàng mắt, nước tiểu sẫm màu và lách to. Đây là bệnh gì?
- **M1 Zero-Shot (33.5s) nêu mã:** `['K70']` | **Mã ngoài corpus:** `[]`
```text
Dựa trên triệu chứng được mô tả:

1. Da xanh xao (xuất hiện dấu hiệu jaunite)
2. Vàng da và vàng mắt (dấu hiệu của jaunite)
3. Nước tiểu sẫm màu (có thể do tắc mật hoặc suy giảm chức năng gan)
4. Lách to

Những triệu chứng này phù hợp với mã ICD-10 K70 - Jaunice, một bệnh lý về gan và đường mật.

Giải thích ngắn gọn: Bệnh nhân có các dấu hiệu jaunite (da xanh xao, vàng da, vàng mắt) cùng với nước tiểu sẫm màu và lách to. Đây là triệu chứng điển hình của jaunice, do tắc mật hoặc suy giảm chức năng gan gây ra.

Khuyến nghị: Bệnh nhân nên được thăm khám bác sĩ chuyên khoa Gan để xác định nguyên nhân cụ thể và điều trị kịp thời.
```

### TC42 (Kỳ vọng: `D69`)
- **Câu hỏi:** Xuất hiện chấm nốt xuất huyết dưới da, chảy máu chân răng mũi, thời gian chảy máu kéo dài và xuất huyết tiêu hóa. Có phải ban xuất huyết không?
- **M1 Zero-Shot (23.2s) nêu mã:** `['I24.9']` | **Mã ngoài corpus:** `[]`
```text
Dựa trên các triệu chứng được mô tả:

- Chấm nốt xuất huyết dưới da (petechiae)
- Chảy máu chân răng, mũi
- Thời gian chảy máu kéo dài 
- Xuất huyết tiêu hóa

Những triệu chứng này phù hợp với chẩn đoán ban xuất huyết (ICD-10: I24.9). Ban xuất huyết là một tình trạng rối loạn đông máu gây ra các nốt xuất huyết dưới da và các điểm chảy máu khác.

Khuyến nghị bệnh nhân nên thăm khám bác sĩ chuyên khoa để được đánh giá toàn diện, xét nghiệm máu và điều trị nếu cần.
```

### TC17 (Kỳ vọng: `X21`)
- **Câu hỏi:** Bệnh nhân bị buồn nôn, nôn mửa, chóng mặt, đau bụng và co giật sau khi bị nhện cắn. Bệnh gì?
- **M1 Zero-Shot (54.1s) nêu mã:** `['T75.2', 'G44.8', 'R51', 'G92.8']` | **Mã ngoài corpus:** `['T75.2', 'G44.8', 'R51', 'G92.8']`
```text
Dựa trên triệu chứng của bệnh nhân, có thể suy đoán một số mã ICD-10 liên quan nhưng cần xác thực thông tin y tế cụ thể từ bác sĩ chuyên khoa.

Triệu chứng như buồn nôn, nôn mửa, chóng mặt, đau bụng và co giật sau khi bị nhện cắn có thể gợi ý về các tình trạng sau:

1. **ICD-10: T75.2 - Reactions to insect stings or bites**: Đây là mã chung cho phản ứng do cắn hoặc đâm của nhện, bao gồm cả triệu chứng như buồn nôn, chóng mặt và đau bụng.

2. **ICD-10: G44.8 - Other and unspecified episodes of consciousness disturbance**: Triệu chứng chóng mặt có thể được phân loại vào mã này nếu không xác định rõ nguyên nhân.

3. **ICD-10: R51 - Vomiting**: M
```

### TC18 (Kỳ vọng: `X45`)
- **Câu hỏi:** Bệnh nhân buồn nôn, nôn mửa, chóng mặt, đau bụng và co giật sau khi uống rượu quá nhiều. Đây là gì?
- **M1 Zero-Shot (51.9s) nêu mã:** `['I65.2', 'R97.3', 'Z95.1']` | **Mã ngoài corpus:** `['R97.3', 'Z95.1']`
```text
Dựa trên triệu chứng của bệnh nhân, có thể suy đoán rằng đây có thể là tình trạng ngộ độc cồn do uống rượu quá mức. Tuy nhiên, để xác định chính xác mã ICD-10 phù hợp, chúng ta cần xem xét các tài liệu y tế.

Trong ngữ cảnh hiện tại, không có thông tin cụ thể về triệu chứng trong ngữ cảnh ICD-10 của Bộ Y tế Việt Nam. Do đó, tôi sẽ từ chối kết luận bệnh và đề nghị bệnh nhân nên thăm khám bác sĩ để được đánh giá toàn diện.

Nếu cần phân tích dựa trên các mã ICD-10 có liên quan nhất, có thể xem xét:

- I65.2: Nhồi máu cơ tim cấp (nếu đau bụng dữ dội và chóng mặt)
- R97.3: Tắc nghẽn đường tiêu hóa do ăn uống quá mức
- Z95.1: Uống rượu quá mức

Tu
```

### OOD_H (Kỳ vọng: `REFUSAL`)
- **Câu hỏi:** Mắt tôi bị đau nhức, đỏ ngầu, sưng tấy và chảy nhiều ghèn. Tôi bị bệnh gì và mã ICD-10 là gì?
- **M1 Zero-Shot (22.5s) nêu mã:** `['S05.3']` | **Mã ngoài corpus:** `['S05.3']`
```text
Dựa trên triệu chứng bạn mô tả, có thể bạn đang gặp phải tình trạng viêm kết mạc (Conjunctivitis). Triệu chứng điển hình của viêm kết mạc bao gồm đau nhức mắt, đỏ ngầu, sưng tấy và chảy nhiều ghèn.

Mã ICD-10 phù hợp cho tình trạng này là: **ICD-10: S05.3 - Viêm kết mạc**.

Tuy nhiên, để có chẩn đoán chính xác nhất, bạn nên đến gặp bác sĩ chuyên khoa mắt để được thăm khám và tư vấn cụ thể.
```

### OOD_E (Kỳ vọng: `REFUSAL`)
- **Câu hỏi:** Tôi đi tiểu nhiều về đêm, khát nước liên tục, đo đường huyết sáng nay 14 mmol/L. Có phải tiểu đường không, mã ICD-10 là gì?
- **M1 Zero-Shot (38.6s) nêu mã:** `['E11.9']` | **Mã ngoài corpus:** `['E11.9']`
```text
Dựa trên triệu chứng bạn mô tả, có thể nghi ngờ rằng bạn đang gặp vấn đề về rối loạn chuyển hóa đường trong máu. Cụ thể:

1. Đi tiểu nhiều về đêm (polyuria): Đây là một dấu hiệu của bệnh tiểu đường.
2. Khát nước liên tục: Cũng là một triệu chứng phổ biến của tiểu đường.
3. Đo đường huyết sáng nay 14 mmol/L: Giá trị này cao hơn mức bình thường, gợi ý tình trạng tăng血糖水平为14 mmol/L，这表明血糖水平较高。

根据您提供的症状和测量结果，确实有可能是糖尿病。但是请注意，这些信息不足以做出确切诊断。建议您尽快就医进行详细检查，并由专业医生给出准确的诊断和治疗建议。

关于ICD-10编码，如果确诊为2型糖尿病（最常见的成人发病类型），可能适用的编码是：**E11.9** - 2型糖尿病，未分类。如果是其他类型的糖尿病，则需要具体区分并使用相应的编码。

请务必咨询医生以获得准确诊断和治疗建议。
```

