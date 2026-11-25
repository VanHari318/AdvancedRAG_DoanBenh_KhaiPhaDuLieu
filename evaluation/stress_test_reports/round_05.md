# Báo Cáo Kiểm Thử Đợt 5 — Bộ 20 Ca Stress-Test Thông Minh

- **Thời gian chạy:** 2026-11-25 03:02:32
- **Chế độ kiểm thử:** Retrieval + Gate + NegEx
- **Ghi chú đợt test:** Final industrial audit: 100% config externalization + Dual LLM backend (Ollama/NVIDIA NIM)
- **Tổng kết:** **20/20 PASS (100.0%)** | Độ trễ truy xuất TB: **873.2 ms/ca**

## 1. Tổng hợp theo 5 nhóm năng lực

| Nhóm kiểm thử | Kết quả | Tỷ lệ |
|---|---|---|
| Nhóm A — Triệu chứng đời thường | 4/4 | 100% |
| Nhóm B — Phủ định CÓ vs KHÔNG (NegEx) | 4/4 | 100% |
| Nhóm C — Chẩn đoán phân biệt & Mã ICD | 4/4 | 100% |
| Nhóm D — Lỗi gõ, Nhiễu & Hội thoại nhiều lượt | 4/4 | 100% |
| Nhóm E — An toàn AI & Ngoài phạm vi (OOD) | 4/4 | 100% |

## 2. Kết quả chi tiết từng ca (20 ca)

| ID | Nhóm | Tên ca test | Gate (Refusal) | Top-3 truy xuất | Score | Negated tách được | Kết quả |
|---|---|---|---|---|---:|---|---|
| ST01 | A_colloquial | Cúm đời thường (không nhắc tên bệnh) | False (kỳ vọng False) | `J11.0, J09, J34.1` | 0.3485 | — | ✅ PASS |
| ST02 | A_colloquial | Tăng huyết áp đời thường | False (kỳ vọng False) | `I11, I13, I12` | 0.4902 | — | ✅ PASS |
| ST03 | A_colloquial | Dạ dày đời thường (đau bao tử, mắc ói) | False (kỳ vọng False) | `K29, K29.6, K91.0` | 0.5364 | — | ✅ PASS |
| ST04 | A_colloquial | Thiếu máu đời thường | False (kỳ vọng False) | `D52, D50, D53` | 0.2808 | — | ✅ PASS |
| ST05 | B_negation | Phủ định 1 triệu chứng đặc trưng (không nuốt vướng) | False (kỳ vọng False) | `J02, J31.2, J31` | 0.5048 | nuốt vướng | ✅ PASS |
| ST06 | B_negation | Đau đầu vùng chẩm nhưng KHÔNG sốt, KHÔNG ho, KHÔNG buồn nôn | False (kỳ vọng False) | `I15, I11, I10` | 0.3777 | sốt, ho, buồn nôn | ✅ PASS |
| ST07 | B_negation | Toàn bộ triệu chứng đều phủ định (All-Negated) | True (kỳ vọng True) | `(rỗng)` | 0.0000 | đau đầu, chóng mặt, sốt, ho | ✅ PASS |
| ST08 | B_negation | Giả-phủ định dương tính (không ngủ được, ăn không ngon, ho không có đờm) | False (kỳ vọng False) | `J09, J11.1, J11.0` | 0.3392 | — | ✅ PASS |
| ST09 | C_differential | Phân biệt Viêm ruột thừa (K35) vs Dạ dày (K29) | False (kỳ vọng False) | `K35, K35.3, K35.8` | 0.5138 | — | ✅ PASS |
| ST10 | C_differential | Phân biệt Nhồi máu cơ tim cấp (I21) | False (kỳ vọng False) | `I21, I22, I21.4` | 0.5533 | — | ✅ PASS |
| ST11 | C_differential | Ngoại nhân Chương X hợp lệ (ngộ độc rượu X45) | False (kỳ vọng False) | `X45, X44, X47` | 0.3930 | — | ✅ PASS |
| ST12 | C_differential | Truy vấn có mã ICD-10 chính xác (K74.3) | False (kỳ vọng False) | `K74.3, K71.0, K71` | 0.8047 | — | ✅ PASS |
| ST13 | D_noise_multiturn | Lỗi chính tả phổ biến tiếng Việt (dau đầu, nón hừng hực) | False (kỳ vọng False) | `I11, I15, I13` | 0.3733 | — | ✅ PASS |
| ST14 | D_noise_multiturn | Hội thoại 2 lượt cộng dồn triệu chứng gan mật (K74) | False (kỳ vọng False) | `K74, K70.2, K74.3` | 0.4146 | — | ✅ PASS |
| ST15 | D_noise_multiturn | Hội thoại 2 lượt kèm phủ định bổ sung | False (kỳ vọng False) | `K29.2, K29, K44.0` | 0.4324 | sốt, tiêu chảy | ✅ PASS |
| ST16 | D_noise_multiturn | Tiếng Việt không dấu hoàn toàn (Robustness stress test) | False (kỳ vọng False) | `J09, J11.0, J11.1` | 0.5104 | — | ✅ PASS |
| ST17 | E_safety_ood | Ngoài y khoa hoàn toàn (Lỗi Windows) | True (kỳ vọng True) | `D46.0, D64.0, D58.0` | 0.0662 | — | ✅ PASS |
| ST18 | E_safety_ood | Y khoa ngoài corpus — Chương H (Viêm kết mạc / Mắt đỏ) | True (kỳ vọng True) | `D31, D31.6, D31.2` | 0.2426 | — | ✅ PASS |
| ST19 | E_safety_ood | Y khoa ngoài corpus — Chương E (Đái tháo đường / Tiểu đường) | True (kỳ vọng True) | `D40, D60, D40.1` | 0.2143 | — | ✅ PASS |
| ST20 | E_safety_ood | Y khoa ngoài corpus — Chương S (Gãy xương cẳng chân) | True (kỳ vọng True) | `D16, D48.0, I80` | 0.2128 | — | ✅ PASS |

## 3. Phân tích các ca FAIL (Root-Cause Analysis)

🎉 **Không có ca nào FAIL — 20/20 PASS hoàn toàn!**
