# Báo Cáo Phân Tích Khám Phá Dữ Liệu (EDA — KDD Data Understanding)

## 1. Tổng quan Kho tri thức Bệnh học ICD-10 sau ETL

- **Tổng số mã bệnh ICD-10 duy nhất:** `1,948` (đã khử trùng lặp từ 5.723 dòng CSV gốc)
- **Tổng số Semantic Chunks:** `8,925` (độ dài trung bình `75.1` từ, trung vị `78.0` từ, P95 `102.0` từ)
- **Tổng số triệu chứng lâm sàng chuẩn duy nhất:** `271`
- **Số triệu chứng trung bình / bệnh:** `3.05` | **Trọng số tương quan TB:** `0.8074`

### Phân bố chi tiết theo 5 chương bệnh ICD-10

| Chương | Số mã bệnh | Số chunks | Triệu chứng duy nhất | TB triệu chứng/bệnh |
|---|---:|---:|---:|---:|
| Chương D — Bệnh máu & U lành | 537 | 2756 | 76 | 3.89 |
| Chương I — Bệnh hệ tuần hoàn | 480 | 2078 | 71 | 2.9 |
| Chương J — Bệnh hệ hô hấp | 304 | 1361 | 51 | 3.44 |
| Chương K — Bệnh hệ tiêu hóa | 524 | 2156 | 64 | 1.95 |
| Chương X — Nguyên nhân ngoại tại | 103 | 574 | 27 | 3.89 |

## 2. Phát hiện Khai phá Dữ liệu: Cụm Bệnh Trùng lặp Hồ sơ Triệu chứng (Clinical Ambiguity)

- Trong `1,948` mã bệnh, chỉ tồn tại **`338` hồ sơ triệu chứng duy nhất**.
- Chỉ có **`208` mã bệnh** có bộ triệu chứng độc nhất (đơn trị); có tới **`1,442` mã bệnh (74.0%)** chia sẻ 100% cùng bộ triệu chứng & trọng số với ít nhất 1 mã ICD-10 khác.
- Số cụm lớn có ≥ 10 mã bệnh trùng nhau: **`46` cụm** (cụm lớn nhất có **`150` mã bệnh** giống hệt nhau về triệu chứng!).
- **Ý nghĩa khoa học:** Đây là bằng chứng định lượng giải thích vì sao hệ thống Zero-Leakage đạt **80.0% Acc@1 / 82.0% Recall@3** trên 50 ca (7/9 ca trượt nằm trong các cụm 33–60 bệnh giống hệt nhau) — đồng thời khẳng định tính hợp lý của cơ chế **gợi ý Top-3 chẩn đoán phân biệt + đặt câu hỏi sàng lọc tiếp theo**.

### Top-10 cụm mã ICD-10 trùng lặp triệu chứng lớn nhất

| Hạng | Số bệnh trùng nhau | Ví dụ mã ICD-10 trong cụm | Bộ triệu chứng chung |
|---:|---:|---|---|
| 1 | **150** | `I23, I23.0, I23.1, I23.2, I23.3, I23.4...` | Hồi hộp đánh trống ngực, Khó thở nhẹ khi gắng sức, Mệt mỏi |
| 2 | **70** | `D15, D15.0, D15.1, D15.2, D15.7, D15.9...` | Khối u khu trú tại chỗ, Mệt mỏi suy nhược, Sụt cân không rõ nguyên nhân, Đau tức vùng tổn thương |
| 3 | **60** | `D70, D71, D72, D72.0, D72.1, D72.8...` | Hạch ngoại vi sưng to, Loét niêm mạc miệng, Nhiễm trùng tái phát liên tục, Sốt cao dai dẳng |
| 4 | **49** | `D55, D55.0, D55.1, D55.2, D55.3, D55.8...` | Da xanh xao niêm mạc nhợt, Lách to, Nước tiểu sẫm màu, Vàng da vàng mắt |
| 5 | **44** | `D03, D03.0, D03.1, D03.2, D03.3, D03.4...` | Bề mặt tổn thương sần sùi, Ngứa rát vùng tổn thương, Nốt ruồi tăng kích thước nhanh, Tổn thương da đổi màu sắc |
| 6 | **39** | `J60, J61, J62, J62.0, J62.8, J63...` | Giảm khả năng gắng sức, Ho khan kéo dài, Khó thở tiến triển, Đau tức ngực |
| 7 | **38** | `I01, I01.0, I01.8, I01.9, I02, I02.0...` | Múa giật, Sốt, Tiếng thổi ở tim, Đau di chuyển các khớp lớn |
| 8 | **37** | `J12, J12.0, J12.1, J12.2, J12.8, J12.9...` | Ho kèm đờm đục, Khó thở, Sốt cao run rẩy, Đau ngực khi ho |
| 9 | **33** | `D50, D50.0, D50.1, D50.8, D50.9, D51...` | Da xanh xao niêm mạc nhợt, Móng tay khô dễ gãy, Mệt mỏi hoa mắt chóng mặt, Nhịp tim nhanh khi gắng sức |
| 10 | **31** | `J68.1, J70.2, J70.3, J70.4, J80, J81...` | Khó thở dữ dội, Nhịp tim nhanh, Thở nhanh nông, Tím tái môi và đầu chi |

## 3. Phân tích IDF Triệu chứng (Triệu chứng phổ quát vs Đặc hiệu)

### Top-10 triệu chứng phổ quát nhất (IDF thấp — dễ gây nhiễu nếu không có trọng số IDF)

| Triệu chứng | Số bệnh xuất hiện (DF) | IDF |
|---|---:|---:|
| Mệt mỏi | 250 | 2.0516 |
| Hồi hộp đánh trống ngực | 186 | 2.3466 |
| Khó thở nhẹ khi gắng sức | 150 | 2.5611 |
| Mệt mỏi suy nhược | 118 | 2.8002 |
| Đau bụng | 104 | 2.9259 |
| Buồn nôn | 100 | 2.9649 |
| Sụt cân không rõ nguyên nhân | 94 | 3.0265 |
| Khó tiêu | 87 | 3.1034 |
| Khối u khu trú tại chỗ | 85 | 3.1266 |
| Đau tức vùng tổn thương | 85 | 3.1266 |

### Top-10 triệu chứng đặc hiệu nhất (IDF cao — tín hiệu chẩn đoán mạnh)

| Triệu chứng | Số bệnh xuất hiện (DF) | IDF |
|---|---:|---:|
| Bụng to lên bất WILL | 1 | 7.1696 |
| Chán ăn | 1 | 7.1696 |
| Chảy mủ thành bụng | 1 | 7.1696 |
| Dị ứng | 1 | 7.1696 |
| Ho khạc đờm nhiều thể tích | 1 | 7.1696 |
| Ho ra máu | 1 | 7.1696 |
| Khó thở mãn tính | 1 | 7.1696 |
| Ngạt nước | 1 | 7.1696 |
| Sưng nề | 1 | 7.1696 |
| Sợ ăn | 1 | 7.1696 |

## 4. Ma trận Chồng lấn Triệu chứng Liên chương (5×5)

| Chương | D | I | J | K | X |
|---|---:|---:|---:|---:|---:|
| **D** | 76 | 0 | 2 | 0 | 1 |
| **I** | 0 | 71 | 4 | 6 | 2 |
| **J** | 2 | 4 | 51 | 2 | 1 |
| **K** | 0 | 6 | 2 | 64 | 5 |
| **X** | 1 | 2 | 1 | 5 | 27 |

## 5. Biểu đồ EDA đã xuất

- `assets/charts/eda_corpus_distribution.png` — Phân bố 5 chương & Cụm trùng lặp triệu chứng.
- `assets/charts/eda_symptom_idf_overlap.png` — Top-12 triệu chứng phổ quát (IDF) & Ma trận chồng lấn 5×5.
