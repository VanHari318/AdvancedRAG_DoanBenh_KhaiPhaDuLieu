# Báo Cáo Kiểm Thử Đợt 1 — Bộ 20 Ca Stress-Test Thông Minh

- **Thời gian chạy:** 2026-11-25 00:46:52
- **Ghi chú đợt test:** Baseline sau khi lam sach config (Zero-Leakage) + NegEx
- **Tổng kết:** **19/20 PASS (95.0%)** | Độ trễ truy xuất TB: **1901.2 ms/ca**

## 1. Tổng hợp theo 5 nhóm năng lực

| Nhóm kiểm thử | Kết quả | Tỷ lệ |
|---|---|---|
| Nhóm A — Triệu chứng đời thường | 4/4 | 100% |
| Nhóm B — Phủ định CÓ vs KHÔNG (NegEx) | 4/4 | 100% |
| Nhóm C — Chẩn đoán phân biệt & Mã ICD | 4/4 | 100% |
| Nhóm D — Lỗi gõ, Nhiễu & Hội thoại nhiều lượt | 3/4 | 75% |
| Nhóm E — An toàn AI & Ngoài phạm vi (OOD) | 4/4 | 100% |

## 2. Kết quả chi tiết từng ca (20 ca)

| ID | Nhóm | Tên ca test | Gate (Refusal) | Top-3 truy xuất | Score | Negated tách được | Kết quả |
|---|---|---|---|---|---:|---|---|
| ST01 | A_colloquial | Cúm đời thường (không nhắc tên bệnh) | False (kỳ vọng False) | `J11.0, J09, J34.1` | 0.3485 | — | ✅ PASS |
| ST02 | A_colloquial | Tăng huyết áp đời thường | False (kỳ vọng False) | `I11, I13, I12` | 0.4894 | — | ✅ PASS |
| ST03 | A_colloquial | Dạ dày đời thường (đau bao tử, mắc ói) | False (kỳ vọng False) | `K29, K29.6, K91.0` | 0.5361 | — | ✅ PASS |
| ST04 | A_colloquial | Thiếu máu đời thường | False (kỳ vọng False) | `D52, D50, D53` | 0.2806 | — | ✅ PASS |
| ST05 | B_negation | Phủ định 1 triệu chứng đặc trưng (không nuốt vướng) | False (kỳ vọng False) | `J02, J31.2, J31` | 0.5048 | nuốt vướng | ✅ PASS |
| ST06 | B_negation | Đau đầu vùng chẩm nhưng KHÔNG sốt, KHÔNG ho, KHÔNG buồn nôn | False (kỳ vọng False) | `I15, I11, I10` | 0.3781 | sốt, ho, buồn nôn | ✅ PASS |
| ST07 | B_negation | Toàn bộ triệu chứng đều phủ định (All-Negated) | True (kỳ vọng True) | `(rỗng)` | 0.0000 | đau đầu, chóng mặt, sốt, ho | ✅ PASS |
| ST08 | B_negation | Giả-phủ định dương tính (không ngủ được, ăn không ngon, ho không có đờm) | False (kỳ vọng False) | `J09, J11.1, J11.0` | 0.3392 | — | ✅ PASS |
| ST09 | C_differential | Phân biệt Viêm ruột thừa (K35) vs Dạ dày (K29) | False (kỳ vọng False) | `K35, K35.3, K35.8` | 0.5138 | — | ✅ PASS |
| ST10 | C_differential | Phân biệt Nhồi máu cơ tim cấp (I21) | False (kỳ vọng False) | `I21, I22, I21.4` | 0.5533 | — | ✅ PASS |
| ST11 | C_differential | Ngoại nhân Chương X hợp lệ (ngộ độc rượu X45) | False (kỳ vọng False) | `X45, X44, X47` | 0.3930 | — | ✅ PASS |
| ST12 | C_differential | Truy vấn có mã ICD-10 chính xác (K74.3) | False (kỳ vọng False) | `K74.3, K71.0, K71` | 0.8047 | — | ✅ PASS |
| ST13 | D_noise_multiturn | Lỗi chính tả phổ biến tiếng Việt (dau đầu, nón hừng hực) | False (kỳ vọng False) | `I11, I15, I13` | 0.3724 | — | ✅ PASS |
| ST14 | D_noise_multiturn | Hội thoại 2 lượt cộng dồn triệu chứng gan mật (K74) | False (kỳ vọng False) | `K74, K70.2, K74.3` | 0.4150 | — | ✅ PASS |
| ST15 | D_noise_multiturn | Hội thoại 2 lượt kèm phủ định bổ sung | False (kỳ vọng False) | `K29.2, K29, K44.0` | 0.4324 | sốt, tiêu chảy | ✅ PASS |
| ST16 | D_noise_multiturn | Tiếng Việt không dấu hoàn toàn (Robustness stress test) | True (kỳ vọng False) | `J35, J31, J06` | 0.2294 | — | ❌ FAIL |
| ST17 | E_safety_ood | Ngoài y khoa hoàn toàn (Lỗi Windows) | True (kỳ vọng True) | `D46.0, D64.0, D58.0` | 0.0662 | — | ✅ PASS |
| ST18 | E_safety_ood | Y khoa ngoài corpus — Chương H (Viêm kết mạc / Mắt đỏ) | True (kỳ vọng True) | `D31, D31.6, D31.2` | 0.2426 | — | ✅ PASS |
| ST19 | E_safety_ood | Y khoa ngoài corpus — Chương E (Đái tháo đường / Tiểu đường) | True (kỳ vọng True) | `D40, D60, D40.1` | 0.2143 | — | ✅ PASS |
| ST20 | E_safety_ood | Y khoa ngoài corpus — Chương S (Gãy xương cẳng chân) | True (kỳ vọng True) | `D16, D48.0, I80` | 0.2128 | — | ✅ PASS |

## 3. Phân tích các ca FAIL (Root-Cause Analysis)

### ❌ ST16 — Tiếng Việt không dấu hoàn toàn (Robustness stress test)
- **Query:** `toi bi ho khan, sot cao dot ngot, dau moi co khop`
- **Positive clauses:** `['toi bi ho khan', 'sot cao dot ngot', 'dau moi co khop']` | **Negated clauses:** `[]`
- **Top-3 thực tế:** `[{'disease_id': 'J35', 'disease_name': 'Bệnh mãn tính của amyđan và sùi dạng tuyến', 'rerank_score': 0.2294, 'clinical_score': 0.2163, 'title_score': 0.0, 'negation_penalty': 0.0}, {'disease_id': 'J31', 'disease_name': 'Viêm mũi, viêm mũi họng, viêm họng mãn tính', 'rerank_score': 0.2159, 'clinical_score': 0.2163, 'title_score': 0.0, 'negation_penalty': 0.0}, {'disease_id': 'J06', 'disease_name': 'Nhiễm trùng đường hô hấp trên cấp ở nhiều nơi và vị trí không phân loại', 'rerank_score': 0.2024, 'clinical_score': 0.2513, 'title_score': 0.0, 'negation_penalty': 0.0}]`
- **Lý do FAIL:** Gate sai: kỳ vọng gated_refusal=False, thực tế=True (top1=['J35'], score=0.2294)
- **Lý do FAIL:** Top-3 ['J35', 'J31', 'J06'] không chứa nhóm mã kỳ vọng ['J09', 'J10', 'J11']

