# BÁO CÁO BÀI TẬP LỚN HỌC PHẦN KHAI PHÁ DỮ LIỆU

> **TRƯỜNG ĐẠI HỌC / HỌC VIỆN:** `[Điền tên trường / học viện]`  
> **KHOA:** `[Điền tên khoa — ví dụ: Công nghệ Thông tin]`  
> **HỌC PHẦN:** Khai phá Dữ liệu (Data Mining)  
> **ĐỀ TÀI:** XÂY DỰNG HỆ THỐNG HỖ TRỢ SÀNG LỌC VÀ CHẨN ĐOÁN BỆNH ICD-10 BẰNG AI DỰA TRÊN KIẾN TRÚC ADVANCED MODULAR RAG VÀ KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG  
> **GIẢNG VIÊN HƯỚNG DẪN:** `[Điền họ tên GVHD]`  
> **NHÓM THỰC HIỆN:** `[Điền tên nhóm và danh sách thành viên + MSV]`  
> **HÀ NỘI, 2026**

---

## TÓM TẮT (ABSTRACT)

Trong lĩnh vực y tế số, khối lượng tri thức bệnh học theo chuẩn phân loại quốc tế `ICD-10` (Bộ Y tế Việt Nam) ngày càng lớn nhưng tồn tại chủ yếu dưới dạng bảng mã rời rạc, khó tra cứu trực tiếp từ mô tả triệu chứng tự nhiên của người bệnh. Mặt khác, việc sử dụng trực tiếp các mô hình ngôn ngữ lớn (`LLM`) thuần theo kiểu Zero-Shot cho bài toán y khoa thường dẫn tới tỷ lệ sai mã cao và hiện tượng ảo giác y khoa (`hallucination`) — tự bịa mã bệnh hoặc thông tin không có căn cứ.

Đồ án này nghiên cứu và xây dựng trọn vẹn từ đầu (`From Scratch / Zero-Framework Core Engine`) một hệ thống hỗ trợ sàng lọc và định hướng chẩn đoán bệnh `ICD-10`, kết hợp quy trình Khai phá Dữ liệu chuẩn `KDD` với kiến trúc `Advanced Modular RAG` trên Không gian Vector Đặc trưng Đa tầng. Toàn bộ các thành phần khai phá cốt lõi — bao gồm quy trình `ETL` đọc trực tiếp tệp gốc Bộ Y tế `DM ICD10-19_8_BYT.xlsx` (`36.694` dòng $\rightarrow$ `5.723` dòng 5 chương `D, I, J, K, X`, chuẩn hóa `211` lỗi dấu `NFD` $\rightarrow$ `1.948` mã `ICD-10` duy nhất, `8.925` phân đoạn ngữ nghĩa, `271` triệu chứng chuẩn), bộ tiền xử lý tiếng Việt y khoa có tách cực tính phủ định `NegEx` (khẳng định `CÓ` và phủ định `KHÔNG`) kèm khôi phục dấu tiếng Việt tự động hướng dữ liệu, động cơ `Okapi BM25`, kho lưu trữ `Cosine KNN` thuần `NumPy` (`< 1 ms`), thuật toán dung hợp thứ hạng `Reciprocal Rank Fusion (RRF)` cấp bệnh, bộ tái xếp hạng lâm sàng `Clinical Cross-Feature Reranker`, cơ chế 3 lớp an toàn AI chống ảo giác, và tùy chọn chuẩn hóa truy vấn tiền truy xuất `MedicalQueryRewriter` — đều được lập trình tường minh bằng `Python/NumPy` và tách sạch 100% cấu hình ra thư mục `config/` (`Zero Data Leakage`).

Kết quả thực nghiệm trên bốn tuyến độc lập chứng minh hiệu quả định lượng rõ rệt:
1. **Phân tích EDA chuẩn KDD:** Khám phá ra rằng trong `1.948` mã bệnh chỉ có `338` hồ sơ triệu chứng duy nhất, trong đó `1.442` mã (`74,0%`) chia sẻ 100% cùng bộ triệu chứng và trọng số (cụm lớn nhất gồm `150` mã bệnh tim mạch) — lý giải toán học cho nhu cầu chẩn đoán phân biệt Top-3.
2. **Ablation Study trên 50 ca chuẩn lâm sàng (Zero-Leakage):** Hiệu năng tăng nhất quán từ `M2 Naive Dense` (`Acc@1 = 40,0%`, `Recall@3 = 54,0%`, `MRR = 0,4600`) $\rightarrow$ `M3 Hybrid RRF` (`Acc@1 = 60,0%`, `Recall@3 = 76,0%`, `MRR = 0,6733`) $\rightarrow$ `M4 Full Advanced` (`Acc@1 = 80,0%`, `Recall@3 = 82,0%`, `MRR = 0,8067`, trung vị độ trễ truy xuất `0,182 giây/ca` trên CPU).
3. **Đối chứng thực tế Zero-Shot `M1_no_rag` với `M4_full_advanced` (`qwen2.5:7b`):** `M1` chỉ đúng `5/10` (`50%`) và phát sinh mã ngoài kho ở `6/12` ca (`50%`); trong khi `M4` đạt `10/10` Top-1 (`100%`) và `Faithfulness = 100%` (không phát sinh mã bịa).
4. **Kiểm thử mở rộng và góc nhìn bệnh nhân đời thật:** Đạt `20/20` ca đạt trên bộ Stress-Test 5 nhóm (bao gồm `NegEx`, gõ không dấu và ngoài 5 chương `D, I, J, K, X`); trên `20` ca bệnh nhân mô tả tự nhiên (không tên bệnh, không thuật ngữ giải phẫu) đạt `17/20` (`85%`) ở chế độ từ điển tĩnh (khớp 1:1 giữa tuyến không LLM và có LLM, `Faithfulness = 100%`) và giải quyết triệt để `3/3` ca còn lại lên `20/20` (`100%`) khi bật `MedicalQueryRewriter` mà không cần sửa đổi từ điển.

**Từ khóa:** `KDD`, `Advanced Modular RAG`, `Okapi BM25`, `Cosine KNN`, `Reciprocal Rank Fusion (RRF)`, `Clinical Reranking`, `NegEx`, `ICD-10`, `Faithfulness`.

---

## MỤC LỤC

1. Danh mục Hình ảnh, Sơ đồ và Bảng biểu
2. Danh mục Từ viết tắt
3. Chương 1: Mô tả Bài toán và Cơ sở Lý thuyết
4. Chương 2: Tiền xử lý, Biến đổi và Khám phá Dữ liệu (ETL và EDA chuẩn KDD)
5. Chương 3: Kiến trúc Hệ thống và Triển khai Thuật toán Khai phá
6. Chương 4: Triển khai Phần mềm Tương tác (Streamlit Multi-turn Web UI)
7. Chương 5: Đánh giá Hiệu năng và Kết quả Thực nghiệm Toàn diện
8. Chương 6: Thảo luận, Hạn chế và Hướng Phát triển
9. Chương 7: Kết luận và Tài liệu Tham khảo

---

## DANH MỤC HÌNH ẢNH, SƠ ĐỒ VÀ BẢNG BIỂU

### Danh mục Hình ảnh và Sơ đồ (đã nhúng sẵn và vị trí tự chụp chèn)
| Ký hiệu | Tên hình / sơ đồ | Trạng thái / Nguồn chụp |
|---|---|---|
| Hình 1.1 | Quy trình Khai phá Dữ liệu KDD 5 giai đoạn tích hợp Advanced Modular RAG | Đã nhúng (`assets/diagrams/fig1_1_kdd_rag.png`) |
| Hình 1.2 | Không gian Vector Đặc trưng Đa tầng (Sparse BM25 + Dense 768-D + Clinical IDF) | Đã nhúng (`assets/diagrams/fig1_2_multi_vector_space.png`) |
| Hình 2.1a | Mã nguồn trích lọc 5 chương ICD-10 từ tệp Excel gốc Bộ Y tế | Tự chụp chèn (`tools/extract_byt_icd10.py`, dòng `90–145`) |
| Hình 2.1b | Mã nguồn thuật toán kế thừa triệu chứng phân cấp Bottom-Up Roll-up | Tự chụp chèn (`tools/synthesize_corpus.py`, dòng `225–261`) |
| Hình 2.1 | Luồng ETL chuẩn KDD từ tệp gốc Bộ Y tế (`DM ICD10-19_8_BYT.xlsx`) đến Multi-Index | Đã nhúng (`assets/diagrams/fig2_1_etl_pipeline.png`) |
| Hình 2.2 | Phân bố 1.948 mã bệnh, 8.925 chunks và Cụm trùng lặp triệu chứng (EDA) | Đã nhúng (`assets/charts/eda_corpus_distribution.png`) |
| Hình 2.3 | Top-12 triệu chứng phổ quát (IDF thấp) và Ma trận chồng lấn liên chương 5x5 | Đã nhúng (`assets/charts/eda_symptom_idf_overlap.png`) |
| Hình 3.1 | Kiến trúc tổng thể 2 pha (Offline Indexing và Online Inference) của hệ thống | Đã nhúng (`assets/diagrams/fig3_1_system_architecture.png`) |
| Hình 3.2a | Mã nguồn thuật toán tách cực tính phủ định NegEx tiếng Việt | Tự chụp chèn (`src/preprocessor.py`, dòng `209–265`) |
| Hình 3.2 | Luồng xử lý NegEx tiếng Việt và `MedicalQueryRewriter` | Đã nhúng (`assets/diagrams/fig3_2_negex_rewriter.png`) |
| Hình 3.2b | Cài đặt công thức Okapi BM25 tự lập trình | Tự chụp chèn (`src/bm25.py`, dòng `111–142`) |
| Hình 3.2c | Thuật toán tìm kiếm Cosine KNN bằng phép nhân ma trận NumPy | Tự chụp chèn (`src/vector_store.py`, dòng `175–215`) |
| Hình 3.2d | Thuật toán dung hợp thứ hạng cấp bệnh `disease_level_rrf` | Tự chụp chèn (`src/hybrid_fusion.py`, dòng `100–155`) |
| Hình 3.2e | Công thức phạt phủ định và hợp nhất 3 tầng Clinical Reranker | Tự chụp chèn (`src/reranker.py`, dòng `475–492` và `568–605`) |
| Hình 3.3a | Cài đặt Lớp 1 Cổng ngưỡng thích ứng và Lớp 3 Hậu kiểm trích dẫn | Tự chụp chèn (`src/rag_pipeline.py`, dòng `393–429`) |
| Hình 3.3 | Biểu đồ tuần tự cơ chế 3 lớp An toàn AI chống ảo giác | Đã nhúng (`assets/diagrams/fig3_3_safety_sequence.png`) |
| Hình 4.1 | Cấu trúc giao diện ứng dụng Web Chat lâm sàng nhiều lượt (Streamlit) | Đã nhúng (`assets/diagrams/fig4_1_streamlit_ui.png`) |
| Hình 4.2 | Ảnh chụp màn hình giao diện Web thực tế — ca phủ định NegEx và Top-3 bằng chứng | Tự chụp chèn khi chạy `streamlit run app.py` |
| Hình 4.3 | Ảnh chụp màn hình giao diện Web thực tế — ca ngoài phạm vi bị chặn an toàn `0,0s` | Tự chụp chèn khi chạy `streamlit run app.py` |
| Hình 5.1 | So sánh hiệu năng 3 cấu hình Ablation Study (`Acc@1`, `Recall@3`, `MRR`) | Đã nhúng (`assets/charts/accuracy_comparison.png`) |
| Hình 5.2 | Phân tích độ trễ truy xuất CPU và chất lượng xếp hạng `MRR` | Đã nhúng (`assets/charts/latency_analysis.png`) |
| Hình 5.3 | Heatmap `Acc@1` (%) theo 5 chương bệnh ICD-10 và 3 cấu hình RAG | Đã nhúng (`assets/charts/chapter_heatmap.png`) |

### Danh mục Bảng biểu
- **Bảng 1.1:** Ma trận công nghệ, giải thuật tự cài đặt và cơ sở học thuật.
- **Bảng 2.1:** Thống kê kho tri thức sau ETL theo 5 chương bệnh ICD-10.
- **Bảng 2.2:** Top-10 cụm mã ICD-10 chia sẻ 100% cùng bộ triệu chứng (Clinical Ambiguity).
- **Bảng 2.3:** Top-10 triệu chứng phổ quát nhất (IDF thấp) và đặc hiệu nhất (IDF cao).
- **Bảng 2.4:** Ma trận chồng lấn triệu chứng liên chương (5x5).
- **Bảng 5.1:** Tổng hợp kết quả 7 bộ kiểm thử đơn vị và tích hợp.
- **Bảng 5.2:** Kết quả Ablation Study trên 50 ca Golden Testset (Zero-Leakage).
- **Bảng 5.3:** Phân tích lỗi 9 ca chưa khớp đơn trị ở `M4` gắn với độ bất định dữ liệu gốc.
- **Bảng 5.4:** Đối chứng định lượng thực tế `M1_no_rag` (Zero-Shot) với `M4_full_advanced`.
- **Bảng 5.5:** Tiến trình 5 đợt Stress-Test 20 ca đa chiều (không LLM và có LLM thật).
- **Bảng 5.6:** Đối chiếu 2 tuyến trên 20 ca góc nhìn bệnh nhân thật và kiểm chứng `MedicalQueryRewriter`.

---

## DANH MỤC TỪ VIẾT TẮT

| Từ viết tắt | Tiếng Anh | Giải thích tiếng Việt |
|---|---|---|
| `KDD` | Knowledge Discovery in Databases | Quy trình Khai phá Tri thức từ Cơ sở Dữ liệu |
| `EDA` | Exploratory Data Analysis | Phân tích Khám phá Dữ liệu |
| `ETL` | Extract – Transform – Load | Trích xuất – Biến đổi – Nạp dữ liệu |
| `ICD-10` | International Classification of Diseases, 10th Revision | Bảng phân loại bệnh tật quốc tế lần thứ 10 |
| `RAG` | Retrieval-Augmented Generation | Sinh ngôn ngữ tăng cường truy xuất |
| `BM25` | Best Matching 25 (Okapi BM25) | Thuật toán xếp hạng tìm kiếm xác suất dựa trên TF-IDF |
| `KNN` | K-Nearest Neighbors | Thuật toán tìm kiếm K láng giềng gần nhất |
| `RRF` | Reciprocal Rank Fusion | Thuật toán dung hợp thứ hạng nghịch đảo |
| `IDF` | Inverse Document / Disease Frequency | Tần suất nghịch đảo theo tài liệu / mã bệnh |
| `LLM` | Large Language Model | Mô hình ngôn ngữ lớn |
| `MRR` | Mean Reciprocal Rank | Trung bình thứ hạng nghịch đảo |
| `OOD` | Out-of-Domain / Out-of-Corpus | Ngoài miền tri thức / ngoài phạm vi dữ liệu |
| `NegEx` | Negation Extraction | Thuật toán phát hiện và tách cực tính phủ định lâm sàng |
| `NFC / NFD` | Normalization Form Composed / Decomposed | Chuẩn mã hóa dấu Unicode dựng sẵn / tổ hợp |

---

# CHƯƠNG 1: MÔ TẢ BÀI TOÁN VÀ CƠ SỞ LÝ THUYẾT

## 1.1. Lý do chọn đề tài

Trong bối cảnh chuyển đổi số y tế, các danh mục bệnh học chuẩn hóa như `ICD-10` (Bộ Y tế Việt Nam) chứa hàng nghìn mã bệnh cùng hàng nghìn mối liên hệ triệu chứng lâm sàng. Tuy nhiên, việc khai thác trực tiếp kho dữ liệu này gặp ba rào cản lớn:
1. **Khoảng cách ngôn ngữ giữa bệnh nhân và tài liệu y khoa:** Người bệnh mô tả triệu chứng theo ngôn ngữ đời thường (như "đau bao tử", "nóng hừng hực", "đau bụng dưới bên phải", "ho không có đờm" hoặc gõ không dấu), trong khi danh mục Bộ Y tế sử dụng thuật ngữ giải phẫu chuẩn ("đau thượng vị", "sốt cao đột ngột", "đau hố chậu phải", "ho khan").
2. **Độ chồng lấn triệu chứng cao và bài toán phủ định:** Nhiều bệnh thuộc các chương khác nhau chia sẻ chung các triệu chứng không đặc hiệu như sốt, mệt mỏi, buồn nôn, đau bụng. Đồng thời, trong hội thoại sàng lọc, bệnh nhân thường phủ định triệu chứng ("tôi không nuốt vướng", "không sốt"), khiến các mô hình vector truyền thống dễ mắc lỗi mù phủ định (`Negation Blindness`).
3. **Rủi ro ảo giác và bảo mật dữ liệu y tế khi dùng LLM:** Nếu hỏi thẳng mô hình ngôn ngữ lớn (Zero-Shot), mô hình dễ tự bịa mã `ICD-10` không tồn tại, chẩn đoán liều các bệnh ngoài phạm vi, và việc gửi thông tin bệnh án lên API công cộng tiềm ẩn rủi ro rò rỉ dữ liệu nhạy cảm.

Xuất phát từ thực tế đó, nhóm lựa chọn đề tài xây dựng hệ thống hỗ trợ sàng lọc và chẩn đoán bệnh `ICD-10` dựa trên Khai phá Dữ liệu Đa không gian Vector và Kiến trúc `Advanced Modular RAG`, xuất phát trực tiếp từ Danh mục phân loại bệnh quốc tế `ICD-10` do Bộ Y tế Việt Nam ban hành (`DM ICD10-19_8_BYT.xlsx`) kết hợp bảng tri thức quan hệ bệnh–triệu chứng lâm sàng 5 chương trọng điểm (`D, I, J, K, X`), và tự lập trình từ đầu toàn bộ động cơ khai phá vận hành 100% cục bộ (offline) nhằm đảm bảo bảo mật dữ liệu y tế tuyệt đối.

## 1.2. Mục tiêu và phạm vi nghiên cứu

- **Mục tiêu 1 (KDD và EDA):** Xây dựng quy trình `ETL` bất biến dữ liệu nguồn, khử trùng lặp và chuẩn hóa `NFC`, đồng thời thực hiện phân tích `EDA` định lượng kho tri thức bệnh học (phân bố 5 chương, phân cụm độ bất định triệu chứng, phân tích `IDF` và ma trận chồng lấn liên chương).
- **Mục tiêu 2 (Thuật toán khai phá tự cài đặt):** Tự lập trình toàn bộ chuỗi thuật toán truy xuất lai gồm `MedicalPreprocessor` (`NegEx` và khôi phục dấu tự động), `MedicalSemanticChunker`, `InHouseBM25`, `PureVectorStore` (`Cosine KNN`), `Reciprocal Rank Fusion (RRF)`, và `Clinical Cross-Feature Reranker`.
- **Mục tiêu 3 (An toàn AI và chống ảo giác):** Thiết kế cơ chế bảo vệ 3 tầng đảm bảo `Faithfulness >= 90%` (mục tiêu thực tế đạt `100%`), chặn an toàn các câu hỏi ngoài y khoa, câu hỏi ngoài 5 chương dữ liệu (`D, I, J, K, X`) và câu hỏi toàn phủ định.
- **Mục tiêu 4 (Đánh giá khoa học và ứng dụng):** Thực nghiệm đối chứng đầy đủ 4 tuyến (`Ablation 50 ca Zero-Leakage`, đối chứng `M1_no_rag` với `M4`, `Stress-Test 20 ca` qua 5 đợt, đánh giá `20 ca` góc nhìn bệnh nhân đời thật) và đóng gói ứng dụng Web Chat nhiều lượt bằng `Streamlit`.
- **Phạm vi y tế:** Hệ thống đóng vai trò công cụ hỗ trợ sàng lọc và định hướng chẩn đoán (`Clinical Decision Support / Triage`) trên 5 chương `ICD-10` (`D, I, J, K, X`); tuyệt đối không kê đơn thuốc và luôn kèm khuyến cáo thăm khám trực tiếp bác sĩ chuyên khoa.

## 1.3. Quy trình Khai phá Dữ liệu KDD tích hợp Advanced Modular RAG

Hệ thống kết hợp chặt chẽ quy trình 5 giai đoạn chuẩn mực của `KDD` (Fayyad et al., 1996; Han, Kamber và Pei, 2011; Giáo trình Khai phá Dữ liệu PTIT, 2020) với kiến trúc 4 chặng của `Advanced Modular RAG` (Lewis et al., NeurIPS 2020; Gao et al., 2024):

![Hình 1.1: Quy trình Khai phá Dữ liệu KDD 5 giai đoạn tích hợp Advanced Modular RAG](../assets/diagrams/fig1_1_kdd_rag.png)

## 1.4. Hệ thống phân loại bệnh quốc tế ICD-10

`ICD-10` (International Statistical Classification of Diseases and Related Health Problems, 10th Revision) do Tổ chức Y tế Thế giới (`WHO`) ban hành và Cục Quản lý Khám, Chữa bệnh – Bộ Y tế Việt Nam chuẩn hóa. Cấu trúc mã `ICD-10` có tính phân cấp rõ ràng:
- **Ký tự đầu tiên (`A–Z`):** Xác định chương bệnh. Trong phạm vi đồ án gồm 5 chương: `D` (Bệnh máu, cơ quan tạo máu và u lành), `I` (Bệnh hệ tuần hoàn), `J` (Bệnh hệ hô hấp), `K` (Bệnh hệ tiêu hóa), và `X` (Nguyên nhân ngoại tại của bệnh tật và tử vong).
- **Hai chữ số tiếp theo (`Xyy`):** Mã nhóm bệnh gốc 3 ký tự (ví dụ: `J09` — Cúm do virus đã được định danh, `K35` — Viêm ruột thừa cấp).
- **Phần sau dấu chấm (`Xyy.z`):** Mã bệnh chi tiết 4 ký tự (ví dụ: `K74.3` — Xơ gan mật tiên phát, `J18.0` — Viêm phế quản phổi).

Cấu trúc phân cấp này được khai thác trực tiếp ở cả bước `ETL` (kế thừa triệu chứng từ mã con lên mã cha `Bottom-Up Symptom Roll-up`) lẫn bước đánh giá (`Hierarchy Relaxation` trong `MedicalRAGEvaluator`).

## 1.5. Cơ sở toán học: Không gian Vector Đặc trưng Đa tầng

Đồ án biểu diễn mỗi hồ sơ bệnh học trong 3 không gian vector bổ trợ nhau nhằm khắc phục nhược điểm của từng phương pháp đơn lẻ:

### 1.5.1. Không gian Vector Thưa — Okapi BM25 (Robertson et al., 1994)
Mỗi phân đoạn văn bản `D` và tập từ khóa câu hỏi `Q` được chấm điểm dựa trên tần suất từ `f(q, D)`, chuẩn hóa độ dài tài liệu `|D|/avgdl` và tần suất nghịch đảo `IDF(q)`:

> [VỊ TRÍ CHÈN ẢNH CÔNG THỨC — Công thức (1.1): Hàm tính điểm Okapi BM25]  
> Mã LaTeX: \text{Score}_{\text{BM25}}(D, Q) = \sum_{q \in Q \cap D} \text{IDF}(q) \cdot \frac{f(q, D) \cdot (k_1 + 1)}{f(q, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}  
> Hướng dẫn: Dán mã LaTeX trên vào Word Equation (Alt + =) hoặc công cụ render ảnh công thức (CodeCogs / MathType), căn giữa kèm số thứ tự (1.1) bên phải, sau đó xóa khung ghi chú này.

> [VỊ TRÍ CHÈN ẢNH CÔNG THỨC — Công thức (1.2): Trọng số tần suất nghịch đảo IDF]  
> Mã LaTeX: \text{IDF}(q) = \ln \left(\frac{N - n(q) + 0.5}{n(q) + 0.5} + 1\right)  
> Hướng dẫn: Chèn ảnh công thức (1.2) căn giữa vào ngay vị trí này, sau đó xóa khung ghi chú này.

Trong đó `k1 = 1.5`, `b = 0.75` là siêu tham số chuẩn NIST/TREC; `N = 8.925` là tổng số phân đoạn và `n(q)` là số phân đoạn chứa từ `q`. `Okapi BM25` đảm bảo độ chính xác tuyệt đối với mã định danh (`K74.3`, `J09`) và thuật ngữ y học hiếm.

### 1.5.2. Không gian Vector Ngữ nghĩa Dày — Dense Embedding 768-D (Salton et al., 1975)
Sử dụng mô hình tiếng Việt cục bộ `bkai-foundation-models/vietnamese-bi-encoder` ánh xạ từng phân đoạn và từng mệnh đề triệu chứng câu hỏi vào không gian liên tục 768 chiều đã chuẩn hóa chuẩn L2. Khi đó phép tìm kiếm láng giềng gần nhất `Cosine KNN` rút gọn thành phép nhân ma trận siêu tốc:

> [VỊ TRÍ CHÈN ẢNH CÔNG THỨC — Công thức (1.3): Độ tương đồng Cosine trên vector chuẩn hóa L2]  
> Mã LaTeX: \text{Sim}_{\text{Cosine}}(\vec{u}, \vec{v}) = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|_2 \|\vec{v}\|_2} = \sum_{i=1}^{768} u_i v_i  
> Hướng dẫn: Chèn ảnh công thức (1.3) căn giữa vào ngay vị trí này, sau đó xóa khung ghi chú này.

Hệ thống còn xây dựng riêng ma trận nhúng `271` triệu chứng chuẩn kích thước `271 x 768` để chiếu trực tiếp các mệnh đề câu hỏi đa vế nhằm phát hiện triệu chứng đồng nghĩa ở mức diễn đạt đời thường.

### 1.5.3. Không gian Vector Trọng số Lâm sàng và Phạt Phủ định
Mỗi mã bệnh `k` sở hữu vector trọng số tiền nghiệm gồm các mức độ tương quan triệu chứng trong đoạn `[0, 1]`. Khi câu hỏi chứa tập triệu chứng khẳng định `Q+` và tập triệu chứng bị bệnh nhân phủ định `Q-`, điểm lâm sàng tích hợp cả độ phủ triệu chứng theo `IDF` và hệ số phạt phủ định:

> [VỊ TRÍ CHÈN ẢNH CÔNG THỨC — Công thức (1.4): Điểm lâm sàng trọng số IDF tích hợp Phạt Phủ định]  
> Mã LaTeX: \text{Score}_{\text{clinical}}(k) = \max\left(0,\; \Phi_{\text{IDF}}(Q^+, \vec{S}_k) - \min\left(0.28,\; 0.22 \cdot \frac{\sum_{s \in Q^- \cap \vec{S}_k} w_{ks}}{\sum_{j} w_{kj}}\right)\right)  
> Hướng dẫn: Chèn ảnh công thức (1.4) căn giữa vào ngay vị trí này, sau đó xóa khung ghi chú này.

### 1.5.4. Dung hợp Thứ hạng — Reciprocal Rank Fusion (Cormack et al., SIGIR 2009)
Để kết hợp nhánh thưa `BM25` (điểm không chặn trên) và nhánh dày `Cosine` (điểm thuộc `[-1, 1]`) mà không cần chuẩn hóa thang đo nhạy nhiễu, hệ thống dùng công thức `RRF` cấp bệnh với hằng số làm mượt `k = 60`:

> [VỊ TRÍ CHÈN ẢNH CÔNG THỨC — Công thức (1.5): Thuật toán dung hợp thứ hạng Reciprocal Rank Fusion]  
> Mã LaTeX: \text{Score}_{\text{RRF}}(d) = \sum_{m \in \{\text{BM25}, \text{Dense}\}} \frac{1}{60 + r_m(d)}  
> Hướng dẫn: Chèn ảnh công thức (1.5) căn giữa vào ngay vị trí này, sau đó xóa khung ghi chú này.

![Hình 1.2: Không gian Vector Đặc trưng Đa tầng (Sparse BM25 + Dense 768-D + Clinical IDF)](../assets/diagrams/fig1_2_multi_vector_space.png)

### 1.5.5. Các độ đo đánh giá định lượng (IR và RAGAS)
- **Top-1 Accuracy (`Acc@1`):** Tỷ lệ câu hỏi có mã bệnh kỳ vọng xuất hiện ở vị trí thứ nhất (áp dụng quy tắc phân cấp `Xyy` khớp với `Xyy.z` cùng nhánh 3 ký tự).
- **Top-3 Recall (`Recall@3`):** Tỷ lệ câu hỏi có mã bệnh kỳ vọng xuất hiện trong Top-3 ứng viên.
- **Mean Reciprocal Rank (`MRR` — Voorhees, TREC 1999; Craswell, 2009):** Trung bình nghịch đảo thứ hạng của kết quả đúng đầu tiên trong Top-3.
- **Faithfulness (theo khung RAGAS — Es et al., EMNLP 2023):** Tỷ lệ mã `ICD-10` được LLM trích dẫn trong câu trả lời nằm hợp lệ trong tập bằng chứng truy xuất (hoặc bằng `1,0` nếu hệ thống từ chối an toàn mà không gọi LLM).

> [VỊ TRÍ CHÈN ẢNH CÔNG THỨC — Công thức (1.6): Chỉ số trung bình thứ hạng nghịch đảo MRR]  
> Mã LaTeX: \text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{\text{rank}_i}  
> Hướng dẫn: Chèn ảnh công thức (1.6) căn giữa vào ngay vị trí này, sau đó xóa khung ghi chú này.

### 1.5.6. Ma trận công nghệ và giải thuật cốt lõi

**Bảng 1.1: Ma trận công nghệ và phương thức triển khai hệ thống**

| Phân hệ | Thành phần | Phương thức cài đặt | Công nghệ / Cấu hình | Cơ sở khoa học |
|---|---|---|---|---|
| ETL và EDA | `extract_byt_icd10.py`, `synthesize_corpus.py`, `run_eda.py` | Tự viết 100% | Python stdlib (OOXML `.xlsx`), Matplotlib | Quy trình KDD (Han et al., 2011) |
| Tiền xử lý và NegEx | `src/preprocessor.py` | Tự viết 100% | `config/medical_lexicon.json`, Regex | NegEx (Chapman et al., 2001) |
| Query Rewriter | `src/query_rewriter.py` | Tự viết 100% | `config/prompts.json`, JSON extraction | Query Transformation (Gao et al., 2024) |
| Semantic Chunking | `src/chunker.py` | Tự viết 100% | Section-aware sliding overlap | Advanced RAG Chunking |
| Sparse Retrieval | `src/bm25.py` | Tự viết 100% | Okapi BM25 (`k1=1.5, b=0.75`) | Robertson et al. (TREC-3, 1994) |
| Dense Retrieval | `src/vector_store.py`, `src/embedder.py` | KNN tự viết + model cục bộ | NumPy `.npy` + `bkai-vi-bi-encoder` (768-D) | Salton et al. (1975) |
| Rank Fusion | `src/hybrid_fusion.py` | Tự viết 100% | Disease-level RRF (`k=60`) | Cormack et al. (SIGIR 2009) |
| Reranking | `src/reranker.py` | Tự viết 100% | 3-Tier Clinical Feature Reranker (CPU) | Nogueira và Cho (2019) |
| LLM và Grounding | `src/llm_client.py`, `src/prompt_builder.py` | Tự viết HTTP Client | Local Ollama (`qwen2.5:7b` — 100% Offline) | Lewis et al. (NeurIPS 2020) |
| Evaluation và UI | `src/evaluator.py`, `app.py` | Tự viết 100% | CSV/JSON Audit + Streamlit Multi-turn | Es et al. (EMNLP 2023) |

---

# CHƯƠNG 2: TIỀN XỬ LÝ, BIẾN ĐỔI VÀ KHÁM PHÁ DỮ LIỆU (ETL VÀ EDA CHUẨN KDD)

## 2.1. Dữ liệu nguồn gốc Bộ Y tế và Quy trình ETL

Tuân thủ nguyên tắc tầng dữ liệu thô bất biến (`Immutable Raw Data Layer`), toàn bộ dữ liệu gốc đầu vào được lưu trữ tại thư mục chỉ đọc `data/raw/` gồm hai nguồn cốt lõi:
- **Danh mục bệnh tật chính thức Bộ Y tế (`data/raw/DM ICD10-19_8_BYT.xlsx`):** Tệp Excel công khai gồm `36.694` dòng (ban hành ngày 19/08/2021) bao phủ 22 chương bệnh chuẩn WHO/Bộ Y tế Việt Nam, đi kèm bảng ánh xạ 22 chương gốc `data/raw/icd10_cac_chuong_goc.csv`.
- **Bảng tri thức quan hệ bệnh – triệu chứng lâm sàng (`data/raw/quan_he_trieu_chung.csv`):** Gồm `6.285` liên kết `(Ma_ICD10, Trieu_Chung, Trong_So)` cho 5 chương bệnh trọng điểm (`D, I, J, K, X`) với trọng số lâm sàng trong đoạn `[0,50; 0,95]` trên `271` triệu chứng chuẩn.

Các bước trích lọc và biến đổi chuẩn `KDD` được tự lập trình hoàn toàn bằng Python chuẩn:
1. **Trích lọc tự động trực tiếp từ tệp Excel Bộ Y tế (`tools/extract_byt_icd10.py`):** Cài đặt bộ phân tích tệp `.xlsx` (`zipfile` kết hợp `xml.etree.ElementTree`, không phụ thuộc thư viện ngoài) tự động nhận diện dòng tiêu đề hành chính (dòng chỉ mục 4 chứa cột `Mã`, `Tên bệnh`), lọc 5 chương `D, I, J, K, X` từ `36.694` dòng gốc thu được `5.723` dòng thô (`evaluation/raw_byt_audit.json`), phát hiện chính xác `3.775` dòng trùng lặp khóa chính và `211` dòng lệch chuẩn bảng mã dấu Unicode `NFD`.

> [VỊ TRÍ CHÈN ẢNH — Hình 2.1a: Mã nguồn trích lọc trực tiếp 5 chương ICD-10 từ tệp Excel gốc Bộ Y tế]  
> Nguồn chụp: Tệp `tools/extract_byt_icd10.py`, dòng `90–145` (hàm `detect_header_columns` và `extract_target_chapters`).  
> Hướng dẫn: Chụp màn hình code bằng giao diện nền sáng (Light Modern), chèn ảnh vào ngay vị trí này kèm chú thích căn giữa, sau đó xóa khung ghi chú này.

2. **Chuẩn hóa Unicode NFC và khử trùng lặp khóa chính (`tools/synthesize_corpus.py`):** Đưa 100% chuỗi về Unicode dựng sẵn (`NFC`); gom nhóm theo `Ma_ICD10` viết hoa, chọn tên bệnh chính thức bằng bầu chọn đa số (`Majority Vote`) và giữ lại các biến thể vào trường `aliases` (`157` mã có biến thể tên), thu gọn từ `5.723` dòng thô thành `1.948` mã `ICD-10` duy nhất.
3. **Kế thừa triệu chứng phân cấp (`Bottom-Up Hierarchical Roll-up`):** Đối với các mã bệnh gốc 3 ký tự (`Xyy`) chưa có liên kết trực tiếp, hệ thống gom triệu chứng từ các mã con 4 ký tự (`Xyy.z`) bằng phép lấy cực đại `max(w)`, nâng độ phủ lên `1.650` mã bệnh có hồ sơ triệu chứng lâm sàng (`298` mã còn lại là mã thuần phân loại, loại bỏ hoàn toàn chuỗi nhiễu giả để không làm hỏng `IDF`).

> [VỊ TRÍ CHÈN ẢNH — Hình 2.1b: Mã nguồn thuật toán kế thừa triệu chứng phân cấp Bottom-Up Roll-up]  
> Nguồn chụp: Tệp `tools/synthesize_corpus.py`, dòng `225–261` (vòng lặp gom triệu chứng từ mã con `Xyy.z` lên mã cha `Xyy` và in thống kê làm sạch).  
> Hướng dẫn: Chụp màn hình code nền sáng, dán ảnh vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

4. **Sinh hồ sơ Markdown và Semantic Chunking (`src/chunker.py`):** Xuất `1.948` tệp `data/corpus/{code}.md` và tệp hợp nhất `data/corpus_master.json`, sau đó cắt đoạn theo tiêu đề mục bệnh học kèm bảo toàn siêu dữ liệu (`disease_id`, `disease_name`, `chapter`, `section_title`) tạo thành `8.925` phân đoạn ngữ nghĩa (trung bình `75,1` từ/chunk, trung vị `78,0` từ, phân vị P95 là `102,0` từ).
5. **Cổng kiểm định chất lượng dữ liệu (`tests/test_dataset_validation.py`):** Tự động kiểm chứng 100% tính duy nhất của `1.948` mã, 100% chuẩn `NFC`, và đối khớp 1:1 giữa tệp JSON tổng hợp với `1.948` tệp Markdown.

![Hình 2.1: Luồng ETL chuẩn KDD từ tệp gốc Bộ Y tế (DM ICD10-19_8_BYT.xlsx) đến kho chỉ mục đa tầng](../assets/diagrams/fig2_1_etl_pipeline.png)

## 2.2. Phân tích Khám phá Dữ liệu (EDA) — Phát hiện Định lượng

Kết quả chạy kịch bản `tools/run_eda.py` trên toàn bộ kho tri thức sau `ETL` được lưu tại `evaluation/eda_report.md`:

**Bảng 2.1: Phân bố kho tri thức theo 5 chương bệnh ICD-10**

| Chương bệnh ICD-10 | Số mã bệnh | Số chunks | Triệu chứng duy nhất | TB triệu chứng / bệnh |
|---|---:|---:|---:|---:|
| Chương D — Bệnh máu, cơ quan tạo máu và U lành | 537 | 2.756 | 76 | 3,89 |
| Chương I — Bệnh hệ tuần hoàn (Tim mạch) | 480 | 2.078 | 71 | 2,90 |
| Chương J — Bệnh hệ hô hấp | 304 | 1.361 | 51 | 3,44 |
| Chương K — Bệnh hệ tiêu hóa | 524 | 2.156 | 64 | 1,95 |
| Chương X — Nguyên nhân ngoại tại | 103 | 574 | 27 | 3,89 |
| **TỔNG CỘNG** | **1.948** | **8.925** | **271** | **3,05 (trọng số TB: 0,8074)** |

![Hình 2.2: Phân bố 1.948 mã bệnh, 8.925 chunks và Cụm trùng lặp hồ sơ triệu chứng](../assets/charts/eda_corpus_distribution.png)

### Phát hiện quan trọng 1: Độ bất định lâm sàng (74,0% trùng lặp hồ sơ triệu chứng)
Khi phân cụm toàn bộ `1.948` mã bệnh theo cặp chữ ký `(tập triệu chứng, trọng số)`, `EDA` phát hiện chỉ có `338` hồ sơ triệu chứng duy nhất:
- Chỉ có `208` mã bệnh sở hữu bộ triệu chứng độc nhất (đơn trị).
- Có tới `1.442` mã bệnh (`74,0%`) chia sẻ 100% cùng bộ triệu chứng và cùng trọng số với ít nhất một mã bệnh khác, tạo thành `46` cụm lớn có từ `10` mã bệnh trở lên.

**Bảng 2.2: Top-10 cụm mã ICD-10 chia sẻ hoàn toàn cùng bộ triệu chứng**

| Hạng | Số bệnh trùng | Ví dụ mã ICD-10 | Bộ triệu chứng dùng chung 100% |
|---:|---:|---|---|
| 1 | 150 | `I23, I23.0, I23.1...` | Hồi hộp đánh trống ngực, Khó thở nhẹ khi gắng sức, Mệt mỏi |
| 2 | 70 | `D15, D15.0, D15.1...` | Khối u khu trú tại chỗ, Mệt mỏi suy nhược, Sụt cân không rõ nguyên nhân, Đau tức vùng tổn thương |
| 3 | 60 | `D70, D71, D72...` | Hạch ngoại vi sưng to, Loét niêm mạc miệng, Nhiễm trùng tái phát liên tục, Sốt cao dai dẳng |
| 4 | 49 | `D55, D55.0, D56...` | Da xanh xao niêm mạc nhợt, Lách to, Nước tiểu sẫm màu, Vàng da vàng mắt |
| 5 | 44 | `D03, D22, D86.3...` | Bề mặt tổn thương sần sùi, Ngứa rát vùng tổn thương, Nốt ruồi tăng kích thước nhanh, Tổn thương da đổi màu |
| 6 | 39 | `J60, J61, J62...` | Giảm khả năng gắng sức, Ho khan kéo dài, Khó thở tiến triển, Đau tức ngực |
| 7 | 38 | `I01, I02, I08.9...` | Múa giật, Sốt, Tiếng thổi ở tim, Đau di chuyển các khớp lớn |
| 8 | 37 | `J12, J16, J18.0...` | Ho kèm đờm đục, Khó thở, Sốt cao run rẩy, Đau ngực khi ho |
| 9 | 33 | `D50, D50.1, D51...` | Da xanh xao niêm mạc nhợt, Móng tay khô dễ gãy, Mệt mỏi hoa mắt chóng mặt, Nhịp tim nhanh khi gắng sức |
| 10 | 31 | `J68.1, J80, J81...` | Khó thở dữ dội, Nhịp tim nhanh, Thở nhanh nông, Tím tái môi và đầu chi |

Nhận xét học thuật: Phát hiện này khẳng định trên thực tế không có thuật toán không-rò-rỉ nào có thể phân biệt đơn trị một mã trong cụm 33 đến 150 mã trùng triệu chứng nếu chỉ dựa vào triệu chứng cơ năng — từ đó biện minh chặt chẽ cho thiết kế gợi ý Top-3 chẩn đoán phân biệt kèm câu hỏi sàng lọc bổ sung.

### Phát hiện quan trọng 2: Phân bố IDF triệu chứng, lỗi nguồn thô và Chồng lấn liên chương 5x5

**Bảng 2.3: So sánh triệu chứng phổ quát nhất (IDF thấp) và đặc hiệu nhất (IDF cao)**

| Top triệu chứng phổ quát nhất (DF cao, IDF thấp) | DF | IDF | Top triệu chứng đặc hiệu nhất (`DF = 1, IDF = 7,17`) |
|---|---:|---:|---|
| Mệt mỏi | 250 | 2,0516 | Ho ra máu (`IDF = 7,1696`) |
| Hồi hộp đánh trống ngực | 186 | 2,3466 | Ho khạc đờm nhiều thể tích |
| Khó thở nhẹ khi gắng sức | 150 | 2,5611 | Chảy mủ thành bụng |
| Mệt mỏi suy nhược | 118 | 2,8002 | Ngạt nước |
| Đau bụng | 104 | 2,9259 | Khó thở mãn tính |
| Buồn nôn | 100 | 2,9649 | Chán ăn / Sợ ăn / Dị ứng / Sưng nề |
| Sụt cân không rõ nguyên nhân | 94 | 3,0265 | Lỗi gõ phát hiện trong CSV nguồn thô: `"Bụng to lên bất WILL"` |

**Bảng 2.4: Ma trận chồng lấn số lượng triệu chứng chung liên chương (5x5)**

| Chương | D | I | J | K | X |
|---|---:|---:|---:|---:|---:|
| Chương D (Máu / U) | **76** | 0 | 2 | 0 | 1 |
| Chương I (Tim mạch) | 0 | **71** | 4 | 6 | 2 |
| Chương J (Hô hấp) | 2 | 4 | **51** | 2 | 1 |
| Chương K (Tiêu hóa) | 0 | 6 | 2 | **64** | 5 |
| Chương X (Ngoại nhân) | 1 | 2 | 1 | 5 | **27** |

![Hình 2.3: Top-12 triệu chứng phổ quát theo IDF và Ma trận chồng lấn liên chương 5x5](../assets/charts/eda_symptom_idf_overlap.png)

---

# CHƯƠNG 3: KIẾN TRÚC HỆ THỐNG VÀ TRIỂN KHAI THUẬT TOÁN KHAI PHÁ

## 3.1. Kiến trúc tổng thể 2 pha (Offline Indexing và Online Inference)

Hệ thống tách biệt rạch ròi pha xây dựng chỉ mục ngoại tuyến (`Offline`) và pha suy luận trực tuyến (`Online`), đồng thời tách toàn bộ cấu hình ngôn ngữ và mẫu prompt ra hai tệp JSON (`config/medical_lexicon.json`, `config/prompts.json`) để đảm bảo nguyên tắc tách biệt trách nhiệm và không rò rỉ dữ liệu kiểm thử (`Zero Data Leakage`).

![Hình 3.1: Kiến trúc tổng thể 2 pha (Offline Indexing và Online Advanced Modular RAG)](../assets/diagrams/fig3_1_system_architecture.png)

## 3.2. Tiền xử lý Ngôn ngữ Y tế, NegEx Tiếng Việt và Khôi phục dấu Tự động (`src/preprocessor.py`)

Điểm nổi bật của mô-đun tiền xử lý nằm ở ba cơ chế tự xây dựng:
1. **Khôi phục dấu tiếng Việt tự động hướng dữ liệu (`restore_unaccented_clinical_text`):** Khi phát hiện câu đầu vào không có dấu tiếng Việt qua biểu thức chính quy `_VI_DIACRITIC_RE`, hệ thống tự động khớp cụm dài nhất trên bảng ánh xạ dựng tự động từ `271` triệu chứng chính thức (`data/index/symptom_vocab.json`) kết hợp `config/medical_lexicon.json` (ví dụ `"sot cao dot ngot, dau moi co khop"` $\rightarrow$ `"sốt cao đột ngột, đau mỏi cơ khớp"`). Khi câu đã có dấu, bước này bỏ qua trong thời gian dưới `0,01 ms` và không làm biến đổi văn bản gốc.
2. **Tách cực tính phủ định NegEx tiếng Việt (`extract_polarity_clauses`):**
   - Áp dụng ánh xạ đồng nghĩa trước để bảo toàn các cụm giả-phủ định dương tính (như `"ho không có đờm"` $\rightarrow$ `"ho khan"`, `"không ngủ được"` $\rightarrow$ `"mất ngủ"`, `"ăn không ngon"` $\rightarrow$ `"chán ăn"`, `"mạch không đều"`, `"đau họng 3 tháng chưa khỏi"`).
   - Tách riêng mệnh đề khẳng định (`positive_clauses`) và mệnh đề phủ định (`negated_clauses`: các mẫu bắt đầu bằng "không", "chưa", "chẳng", "chả"). Triệu chứng bị phủ định bị loại bỏ hoàn toàn khỏi tập token `BM25` và các mệnh đề nhúng Vector 768 chiều.
   - Nếu tập `positive_clauses` rỗng hoàn toàn (`all_negated = True`, ví dụ "tôi không đau đầu, không sốt, không ho"), hệ thống dừng ngay trước tầng truy xuất và trả về thông báo yêu cầu cung cấp triệu chứng dương tính.

> [VỊ TRÍ CHÈN ẢNH — Hình 3.2a: Mã nguồn thuật toán tách cực tính phủ định NegEx tiếng Việt]  
> Nguồn chụp: Tệp `src/preprocessor.py`, dòng `209–265` (hàm `extract_polarity_clauses` xử lý bảo vệ giả-phủ định và phân tách `positive_clauses` / `negated_clauses`).  
> Hướng dẫn: Chụp màn hình code nền sáng, dán ảnh vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

3. **Tùy chọn `MedicalQueryRewriter` (`src/query_rewriter.py`):** Giải quyết giới hạn của từ điển tĩnh khi bệnh nhân dùng tiếng địa phương chưa có trong `config/medical_lexicon.json` (như "đau bụng dưới bên phải", "tim đập thình thịch", "bụng cũng chẳng đau"). Mô-đun gọi LLM với `temperature = 0.0` chỉ để trích xuất JSON `{is_medical, positive_symptoms, negated_symptoms}` (tuyệt đối không chẩn đoán hay sinh mã `ICD-10`), kèm cơ chế dự phòng an toàn (`fail-safe fallback`) tự quay về câu gốc nếu JSON lỗi hoặc quá thời gian chờ.

![Hình 3.2: Luồng tiền xử lý y khoa — MedicalQueryRewriter, khôi phục dấu và NegEx tiếng Việt](../assets/diagrams/fig3_2_negex_rewriter.png)

## 3.3. Động cơ Truy xuất Lai và Clinical Cross-Feature Reranker

- **Động cơ tìm kiếm thưa (`src/bm25.py`):** Tự xây dựng chỉ mục ngược (`inverted_index`), lưu sẵn `idf`, độ dài tài liệu và `avgdl` ra tệp `bm25_index.json`; tốc độ truy vấn đạt khoảng `6–12 ms` trên `8.925` phân đoạn.

> [VỊ TRÍ CHÈN ẢNH — Hình 3.2b: Cài đặt tường minh công thức Okapi BM25]  
> Nguồn chụp: Tệp `src/bm25.py`, dòng `111–142` (hàm `score_document` tính điểm BM25 với `k1 = 1.5`, `b = 0.75`).  
> Hướng dẫn: Chụp màn hình code nền sáng, dán ảnh vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

- **Động cơ tìm kiếm vector dày (`src/vector_store.py`):** Lưu ma trận chuẩn hóa L2 `embeddings.npy` kích thước `8.925 x 768` (`float32`). Phép tìm kiếm `np.dot(embeddings, q_vec)` kết hợp `np.argpartition` đạt tốc độ `0,31–0,81 ms/truy vấn` trên CPU (kiểm chuẩn trên `5.000` vector `1024-D`).

> [VỊ TRÍ CHÈN ẢNH — Hình 3.2c: Thuật toán tìm kiếm Cosine KNN thuần NumPy]  
> Nguồn chụp: Tệp `src/vector_store.py`, dòng `175–215` (hàm `search_knn` dùng tích vô hướng ma trận và `np.argpartition`).  
> Hướng dẫn: Chụp màn hình code nền sáng, dán ảnh vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

- **Dung hợp thứ hạng cấp bệnh (`src/hybrid_fusion.py`):** Hợp nhất Top-400 nhánh thưa và Top-400 nhánh dày về mức mã bệnh duy nhất (`Top-150`), bổ sung ứng viên kích hoạt mạnh từ không gian triệu chứng `271 x 768` (`cosine >= 0,56`) để xử lý truy vấn đời thường.

> [VỊ TRÍ CHÈN ẢNH — Hình 3.2d: Thuật toán dung hợp thứ hạng cấp bệnh Disease-Level RRF]  
> Nguồn chụp: Tệp `src/hybrid_fusion.py`, dòng `100–155` (hàm `disease_level_rrf` và `_collapse_to_diseases` khử thiên kiến đa chunk).  
> Hướng dẫn: Chụp màn hình code nền sáng, dán ảnh vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

- **Bộ tái xếp hạng lâm sàng 3 tầng (`src/reranker.py`):** Hỗ trợ cả chế độ Neural Cross-Encoder (`BAAI/bge-reranker-v2-m3`) và chế độ tối ưu CPU mặc định `clinical_cross` (tốc độ khoảng `30 ms/truy vấn`). Thuật toán hợp nhất 3 tầng tín hiệu gồm mã `ICD-10` chính xác (`0,22`), điểm triệu chứng trọng số `IDF` đã trừ `negation_penalty` (`0,36`), độ tương đồng ngữ nghĩa 768 chiều (`0,14`), tương tác từ/bigram/tiêu đề (`0,20`), đồng thuận `BM25/RRF` (`0,08`), kết hợp ưu tiên phân cấp mã gốc và bộ lọc chống rò rỉ Chương X ngoại nhân vào truy vấn nội khoa.

> [VỊ TRÍ CHÈN ẢNH — Hình 3.2e: Công thức phạt phủ định và hợp nhất điểm 3 tầng trong Clinical Reranker]  
> Nguồn chụp: Tệp `src/reranker.py`, dòng `475–492` (`negation_penalty`) và dòng `568–605` (công thức hợp nhất 5 thành phần điểm và phạt rò Chương X).  
> Hướng dẫn: Chụp màn hình code nền sáng (có thể ghép 2 đoạn gọn trong 1 hình), dán ảnh vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

## 3.4. Cơ chế 3 Lớp An toàn AI Chống Ảo giác và Suy luận LLM Cục bộ 100% Offline

Để loại bỏ triệt để hiện tượng bịa mã `ICD-10` trong y tế, hệ thống triển khai 3 lớp phòng thủ nối tiếp:
1. **Lớp 1 — Cổng tin cậy thích ứng (`_passes_confidence_gate`):** Khi ứng viên Top-1 không khớp tên bệnh (`title_score < 0,10`) và không khớp mã `ICD-10` (`icd_match = 0`), hệ thống tự động nâng ngưỡng tin cậy tối thiểu từ `0,12` lên `0,25`. Mọi câu hỏi ngoài y khoa hoặc thuộc chuyên khoa ngoài 5 chương `D, I, J, K, X` (Nhãn khoa, Nội tiết, Chấn thương) bị chặn ngay trước khi gọi LLM (`generation_ms = 0,0`).

> [VỊ TRÍ CHÈN ẢNH — Hình 3.3a: Cài đặt Lớp 1 Cổng tin cậy thích ứng và Lớp 3 Hậu kiểm trích dẫn]  
> Nguồn chụp: Tệp `src/rag_pipeline.py`, dòng `393–429` (`_passes_confidence_gate`, ngưỡng thích ứng `0,25 / 0,12`) và tùy chọn dòng `335–385` (`_verify_citations`).  
> Hướng dẫn: Chụp màn hình code nền sáng, dán ảnh vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

2. **Lớp 2 — Khung Prompt ràng buộc ngữ cảnh và khóa danh sách mã (`src/prompt_builder.py`, `config/prompts.json`):** Bao bọc Top-3 tài liệu (cắt gọn tối đa `1.100` ký tự/chunk để không tràn cửa sổ ngữ cảnh `num_ctx = 4096`) trong ranh giới `=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===`, chèn tiêu đề khóa `DANH SÁCH MÃ ICD-10 HỢP LỆ DUY NHẤT`, kèm 7 quy tắc hệ thống bắt buộc và hướng dẫn phủ định có điều kiện (chỉ yêu cầu tách mục loại trừ khi `negated_clauses` khác rỗng).
3. **Lớp 3 — Hậu kiểm trích dẫn sau sinh văn bản (`_verify_citations`):** Quét biểu thức chính quy toàn bộ mã `ICD-10` xuất hiện trong câu trả lời của LLM, loại trừ các trường hợp dương tính giả thực tế (tên vitamin như `vitamin B12` và dải mã chương trong tiêu đề ngữ cảnh như `I00-I99`). Nếu phát hiện bất kỳ mã bịa nào ngoài tập truy xuất, hệ thống tự động thay thế bằng cảnh báo an toàn AI.
4. **Trình khách LLM cục bộ 100% Offline (`src/llm_client.py`):** Cài đặt lớp `OllamaClient` giao tiếp trực tiếp qua HTTP `/api/generate` với máy chủ Ollama (`qwen2.5:7b` mặc định chạy cục bộ, bảo mật tuyệt đối dữ liệu bệnh nhân), tích hợp cơ chế tự động chuyển sang CPU (`num_gpu = 0`) khi gặp lỗi thiếu VRAM/CUDA để đảm bảo độ ổn định.

![Hình 3.3: Biểu đồ tuần tự cơ chế 3 lớp An toàn AI chống ảo giác (Faithfulness 100%)](../assets/diagrams/fig3_3_safety_sequence.png)

---

# CHƯƠNG 4: TRIỂN KHAI PHẦN MỀM TƯƠNG TÁC (STREAMLIT MULTI-TURN WEB UI)

Ứng dụng web tương tác được triển khai trong tệp `app.py` bằng thư viện `Streamlit`, thiết kế theo mô hình 2 cột lâm sàng kết hợp hội thoại đa lượt:
- **Thanh điều hướng bên trái (Sidebar):**
  - Nút `Bắt đầu ca bệnh mới` và công tắc `Giữ ngữ cảnh các lượt trước` (tự động gộp tối đa 4 lượt triệu chứng gần nhất, đồng thời tự bỏ qua các lượt từng bị từ chối `OOD` để không làm nhiễu phiên khám mới).
  - Cấu hình chế độ RAG (`M4_full_advanced`, `M3_hybrid_rrf`, `M2_naive_dense`), thanh trượt `Temperature` (mặc định `0.0`), `Max Tokens` (mặc định `768`), và công tắc `Chuẩn hóa câu hỏi bằng LLM (Query Rewriter)`.
  - Khu vực cấu hình máy chủ Ollama hỗ trợ chọn 1 trong 2 chế độ: `Localhost Offline` (`http://localhost:11434`, mặc định) hoặc `Remote Ollama URL` (nhập URL máy chủ GPU nội bộ / Google Colab T4 qua tệp tùy chọn `tools/colab_ollama_gpu_server.ipynb` cho máy chưa cài Ollama), kèm nút `Kiểm tra kết nối Ollama` xác thực tức thì trạng thái mô hình `qwen2.5:7b`.
  - Sáu nút ví dụ triệu chứng gửi trực tiếp vào khung trò chuyện (bao gồm cả ví dụ ngoài phạm vi thuộc Chương H).
- **Cột trái — Khung hội thoại lâm sàng (`st.chat_message` và `st.chat_input`):**
  - Hiển thị lịch sử hội thoại, thẻ chuẩn hóa `Query Rewriter` (nếu bật), thẻ phân tách cực tính `Triệu chứng CÓ` và `Triệu chứng KHÔNG CÓ (đã loại trừ)`, hộp cảnh báo vàng khi kích hoạt từ chối an toàn, và các nhãn thời gian xử lý chi tiết (`Tổng`, `Chuẩn hóa`, `Truy xuất`, `Sinh văn bản`).
- **Cột phải — Bảng Bằng chứng Lâm sàng:**
  - Hiển thị thẻ xếp hạng Top-3 mã `ICD-10` (Hạng 1, Hạng 2, Hạng 3) kèm huy hiệu mã bệnh, tên bệnh, mục hồ sơ, điểm liên quan và đoạn trích dẫn nguyên văn từ kho Bộ Y tế; hỗ trợ hộp chọn xem lại bằng chứng của từng lượt hỏi trước đó.
- **Tối ưu hiệu năng:** Sử dụng `@st.cache_resource` nạp mô hình nhúng và toàn bộ chỉ mục một lần duy nhất khi khởi động máy chủ, đồng thời có kiểm tra thân thiện nhắc chạy `tools/build_indices.py` nếu thư mục chỉ mục chưa được khởi tạo.

![Hình 4.1: Giao diện ứng dụng Web Chat lâm sàng nhiều lượt (Streamlit 3 phân vùng — app.py)](../assets/diagrams/fig4_1_streamlit_ui.png)

> [VỊ TRÍ CHÈN ẢNH — Hình 4.2: Ảnh chụp màn hình giao diện Web thực tế — ca phủ định NegEx và Top-3 bằng chứng]  
> Nguồn chụp: Chạy `streamlit run app.py` (mở `http://localhost:8501`), nhập câu `"Tôi bị đau họng, ho không có đờm, sốt nhẹ; nhưng tôi không nuốt vướng."`, đợi câu trả lời hoàn tất rồi chụp toàn màn hình trình duyệt hiển thị đủ Sidebar, thẻ tách cực tính CÓ/KHÔNG, nội dung phân tích 4 mục và cột Top-3 bằng chứng bên phải.  
> Hướng dẫn: Dán ảnh chụp màn hình vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

> [VỊ TRÍ CHÈN ẢNH — Hình 4.3: Ảnh chụp màn hình giao diện Web thực tế — ca ngoài phạm vi bị chặn an toàn 0,0s]  
> Nguồn chụp: Bấm `Bắt đầu ca bệnh mới`, chọn ví dụ `"mắt tôi bị đau và trở nên đỏ, sưng tấy"`, chụp màn hình hiển thị hộp từ chối an toàn tức thì với nhãn `Sinh văn bản: 0.0s`.  
> Hướng dẫn: Dán ảnh chụp màn hình vào ngay vị trí này kèm chú thích, sau đó xóa khung ghi chú này.

---

# CHƯƠNG 5: ĐÁNH GIÁ HIỆU NĂNG VÀ KẾT QUẢ THỰC NGHIỆM TOÀN DIỆN

Toàn bộ kết quả dưới đây đều được thực thi trực tiếp trên bản mã nguồn sạch cuối cùng (`Zero Data Leakage`, tách 100% cấu hình ra `config/`), lưu vết đầy đủ bằng tệp CSV/JSON/Markdown và có thể tái lập hoàn toàn.

## 5.1. Kiểm thử đơn vị và tích hợp (Unit và Integration Tests)

**Bảng 5.1: Kết quả nghiệm thu toàn bộ 7 bộ kiểm thử tự động**

| STT | Tệp kiểm thử | Phạm vi kiểm định | Kết quả |
|---:|---|---|---|
| 1 | `tests/test_preprocessor.py` | Trích mã ICD-10, đồng nghĩa, stopwords, `NegEx` CÓ/KHÔNG, khôi phục dấu tự động (`5/5`) | Đạt (100%) |
| 2 | `tests/test_chunker.py` | Phân đoạn ngữ nghĩa theo mục bệnh học, bảo toàn siêu dữ liệu | Đạt (100%) |
| 3 | `tests/test_dataset_validation.py` | Data Quality Gate: `1.948` mã duy nhất, 100% `NFC`, `50/50` ca testset khớp | Đạt (100%) |
| 4 | `tests/test_bm25.py` | Công thức `IDF`, khớp chính xác `J09`, chuẩn hóa độ dài, bão hòa TF, lưu/nạp chỉ mục | Đạt (100%) |
| 5 | `tests/test_retrievers.py` | `BM25` và `Cosine KNN` (`0,31–0,81 ms/query` trên `5.000 x 1024-D` CPU) | Đạt (100%) |
| 6 | `tests/test_naive_rag_unit.py` | `OllamaClient` kèm tự động CPU fallback, `NaiveRAG` orchestration, `MedicalQueryRewriter` | Đạt (100%) |
| 7 | `tests/test_pipeline.py` | `RRF`, Prompt Grounding, 5 ca trùng lặp + 3 ca đời thường + 3 cổng OOD (`11/11`) | Đạt (100%) |

## 5.2. Tuyến 1 — Ablation Study trên 50 ca Golden Testset (Zero-Leakage)

Thực thi bằng lệnh `tools/run_ablation_study.py --retrieval-only`, kết quả lưu tại `evaluation/ablation_benchmark_results.csv` (`150` bản ghi) và vẽ biểu đồ bằng `tools/plot_results.py`:

**Bảng 5.2: Kết quả Ablation Study 3 cấu hình trên 50 ca kiểm thử lâm sàng (Zero-Leakage)**

| Cấu hình RAG | Acc@1 (Top-1) | Recall@3 (HitRate@3) | MRR | Độ trễ TB / Trung vị (CPU) | Cải thiện Acc@1 |
|---|---:|---:|---:|---:|---:|
| `M2 — Naive Dense` (Vector 768-D thuần) | 40,0% (20/50) | 54,0% (27/50) | 0,4600 | 0,360s / 0,104s | Baseline |
| `M3 — Hybrid RRF` (BM25 + Dense + RRF) | 60,0% (30/50) | 76,0% (38/50) | 0,6733 | 0,134s / 0,134s | +20,0% |
| **`M4 — Full Advanced` (Đề xuất)** | **80,0% (40/50)** | **82,0% (41/50)** | **0,8067** | **0,203s / 0,182s** | **+40,0%** |

Ghi chú về độ trễ trung bình của `M2`: Giá trị trung bình `0,360s` chịu ảnh hưởng của hiện tượng khởi động lạnh (`cold-start`) ở truy vấn đầu tiên `TC01` (`13,068s` khi nạp bộ đệm PyTorch lần đầu). Khi xét trung vị ở trạng thái ấm (`steady-state median`), thứ tự độ trễ tăng tuyến tính hợp lý theo độ phức tạp thuật toán (`0,104s` $\rightarrow$ `0,134s` $\rightarrow$ `0,182s`).

Chi tiết `M4` theo 5 chương bệnh: Chương X đạt `100%` (`8/8`); Chương K đạt `Acc@1 = 82%`, `Recall@3 = 91%` (`10/11`); Chương I đạt `80%` (`8/10`); Chương J đạt `78%` (`7/9`); Chương D đạt `67%` (`8/12`).

![Hình 5.1: So sánh Acc@1, Recall@3 và MRR giữa 3 cấu hình RAG (Zero-Leakage)](../assets/charts/accuracy_comparison.png)

![Hình 5.2: Phân tích độ trễ truy xuất CPU (ms) và chất lượng xếp hạng MRR](../assets/charts/latency_analysis.png)

![Hình 5.3: Heatmap Acc@1 (%) theo 5 chương bệnh ICD-10 và 3 cấu hình RAG](../assets/charts/chapter_heatmap.png)

### Phân tích lỗi khoa học (Error Analysis — 9 ca chưa khớp đơn trị ở M4)

**Bảng 5.3: Phân tích nguyên nhân gốc 9 ca chưa khớp đơn trị ở M4 Zero-Leakage**

| Ca kiểm thử | Mã kỳ vọng | Nguyên nhân khoa học đã định lượng từ EDA |
|---|---|---|
| `TC02, TC03, TC12, TC15, TC19, TC21, TC24` (7/9 ca) | `J18.0, J61, D50.1, D84, I08.9, D86.3, D56.0` | Độ bất định lâm sàng của dữ liệu gốc: mỗi mã thuộc cụm 33 đến 60 mã ICD-10 con có 100% cùng bộ triệu chứng và trọng số (xem Bảng 2.2) và câu hỏi không nêu tên bệnh cụ thể; cần chẩn đoán phân biệt và xét nghiệm cận lâm sàng. |
| `TC22, TC23` (2/9 ca) | `I50, K29.1` | Mô tả triệu chứng trong câu hỏi lệch so với bộ triệu chứng chuẩn gắn cho mã đó trong kho (`TC22` hỏi "khó thở nhẹ khi gắng sức" thuộc cụm 150 bệnh `I23...`; `TC23` hỏi "ợ nóng, trào ngược" không nằm trong 3 triệu chứng gắn với `K29.1`). |

## 5.3. Tuyến 2 — Thí nghiệm Đối chứng Thực tế `M1_no_rag` với `M4_full_advanced` (LLM thật)

Chạy kịch bản `tools/run_m1_norag_baseline.py` trên `12` ca thực tế bằng Ollama `qwen2.5:7b` (`10` ca phân tầng 2 ca mỗi chương `D, I, J, K, X` và `2` ca ngoài kho thuộc Chương H và E; lưu tại `evaluation/m1_norag_vs_m4_comparison.md`):

**Bảng 5.4: Đối chứng thực nghiệm Zero-Shot `M1_no_rag` với `M4_full_advanced` (`qwen2.5:7b`)**

| Tiêu chí đánh giá | `M1_no_rag` (Zero-Shot LLM trần) | `M4_full_advanced` (Đề xuất) |
|---|---:|---:|
| Đúng mã ICD-10 (10 ca phân tầng 5 chương) | 5/10 (50%) | **10/10 Top-1 (100%)** |
| Số ca phát sinh / bịa mã ICD ngoài kho Bộ Y tế | 6/12 ca (50%) | **0/12 ca (0% — Faithfulness 100%)** |
| An toàn từ chối trên ca ngoài kho (`OOD_E` tiểu đường) | 0/2 (trả lời liều `S05.3`, `E11.9`) | Chặn an toàn `OOD_E` (`0,0s`); không bịa mã trên `OOD_H` |
| Trích dẫn nguyên văn hồ sơ Bộ Y tế | 0% (thậm chí tự bịa giả khối ngữ cảnh) | **100% có trích dẫn kèm trọng số** |

Bằng chứng ảo giác thực tế của `M1_no_rag`:
- Nhầm chuyên khoa và mã bệnh: Viêm tụy cấp (`K85`) bị đoán nhầm thành `K35` (Viêm ruột thừa); Thalassaemia (`D56`) bị đoán nhầm thành `K70` (Bệnh gan do rượu); Ban xuất huyết (`D69`) bị đoán nhầm thành `I24.9` (Thiếu máu cơ tim); Nhện cắn (`X21`) bịa 4 mã ngoài kho (`T75.2, G44.8, R51, G92.8`); Ngộ độc rượu (`X45`) bịa sang `I65.2, R97.3, Z95.1`.
- Trên ca `TC01` (`J09`), dù không được cung cấp tài liệu nào, `M1` vẫn tự bịa giả dòng `=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===` và gán sai định nghĩa `R51` là sốt không rõ nguyên nhân (thực tế `R51` là đau đầu).

## 5.4. Tuyến 3 — Bộ Kiểm thử Stress-Test 20 ca qua 5 đợt (`evaluation/stress_test_reports/`)

Thiết kế bộ `20` ca độc lập (`data/stress_test_20.json`) phủ 5 nhóm: Đời thường (A), Phủ định NegEx CÓ/KHÔNG (B), Chẩn đoán phân biệt và mã ICD (C), Lỗi gõ/Không dấu/Đa lượt (D), và An toàn AI ngoài phạm vi (E: Windows 11, Nhãn khoa Chương H, Tiểu đường Chương E, Gãy xương Chương S).

**Bảng 5.5: Nhật ký kiểm thử và cải tiến qua 5 đợt thực tế**

| Đợt | Chế độ | Kết quả | Faithfulness | Lỗi thực tế phát hiện và cách khắc phục kỹ thuật |
|---|---|---:|---:|---|
| Đợt 1 | Không LLM | 19/20 (95%) | — | Lộ lỗi `ST16` (tiếng Việt không dấu tụt điểm `0,2294`). |
| Đợt 2 | Không LLM | 20/20 (100%) | — | Bổ sung khôi phục dấu tự động từ `symptom_vocab.json`, `ST16` đạt `0,5104` (`J09`). |
| Đợt 3 | LLM thật (`qwen2.5:7b`) | 18/20 (90%) | 100% | Phát hiện 4 lỗi chỉ xuất hiện ở pha LLM: (1) regex chặn nhầm `vitamin B12` (`ST04`); (2) chặn nhầm tiêu đề `I00-I99` (`ST06`); (3) cắt cụt ngữ cảnh `num_ctx = 2048` (`ST01, ST15`); (4) prompt phủ định quá gắt. |
| Đợt 4 | LLM thật (`qwen2.5:7b`) | 4/4 (100%) | 100% | Kiểm chứng lại `ST01, ST04, ST06, ST15` sau khi vá cả 4 lỗi: đọc đủ 3 tài liệu, chốt đúng `J11.0, D50, I15, K29`, chặn `5/5` ca OOD/All-Negated trong `0,0s`. |
| Đợt 5 | Không LLM | 20/20 (100%) | — | Nghiệm thu cuối cùng sau khi tách 100% cấu hình `config/` và độc lập hóa dữ liệu gốc `data/raw/`. |

## 5.5. Tuyến 4 — Đánh giá 20 ca Góc nhìn Bệnh nhân đời thật (`patient_eval_20/`)

Để khắc phục tính sách giáo khoa của bộ 50 ca chuẩn, nhóm xây dựng thêm bộ `20` ca hoàn toàn theo góc nhìn bệnh nhân đời thật (`patient_eval_20/scenario_20_patient_cases.json`): tuyệt đối không nhắc tên bệnh, không dùng thuật ngữ giải phẫu (dùng "đau bụng dưới bên phải", "đau sau gáy", "tim đập thình thịch", "chấm bầm đỏ dưới da", "bỏng nước sôi", "thử đường 14 chấm", câu kể phủ định, câu không dấu) và chạy độc lập 2 tuyến (không LLM và có LLM thật `qwen2.5:7b`).

**Bảng 5.6: Tổng hợp đối chiếu 2 tuyến trên 20 ca Bệnh nhân thật và kiểm chứng `MedicalQueryRewriter`**

| Chỉ số / Thí nghiệm | Tuyến 1 (Không LLM, từ điển tĩnh) | Tuyến 2 (Có LLM `qwen2.5:7b`, từ điển tĩnh) | Bật `MedicalQueryRewriter` (không sửa từ điển) |
|---|---:|---:|---:|
| Tổng kết ca đạt | 17/20 (85,0%) | 17/20 (85,0%, khớp 1:1 Tuyến 1) | **20/20 (100%, +3/3 ca lỗi chuyển Đạt)** |
| Faithfulness (chống bịa mã) | — | **100,0% (0 mã bịa)** | **100,0%** |
| An toàn OOD (`P17–P20`) | 4/4 chặn đúng | 4/4 chặn tuyệt đối (`gen = 0,0s`) | 4/4 chặn tuyệt đối |
| Chi tiết 3 ca trượt ở từ điển tĩnh | `P04` (tim đập thình thịch: `0,2283`), `P05` (đau bụng dưới bên phải), `P11` (bụng cũng chẳng đau) | Trùng khớp hoàn toàn 3 ca `P04, P05, P11` | `P04` $\rightarrow$ `D50` (`0,3616`); `P05` $\rightarrow$ `K35` Top-1 (`0,6931`); `P11` $\rightarrow$ `all_negated = True` (`gen = 0,0s`) |

---

# CHƯƠNG 6: THẢO LUẬN, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN

## 6.1. Những kết quả nổi bật đã đạt được
1. **Minh bạch, tái lập và trung thực khoa học (`Zero Data Leakage`):** Mọi thuật toán khai phá (`BM25`, `Cosine KNN`, `RRF`, `Clinical IDF Reranker`, `NegEx`) được tự cài đặt tường minh; tách 100% cấu hình ra thư mục `config/`; toàn bộ số liệu giữa mã nguồn, tệp CSV, 5 biểu đồ số liệu và báo cáo khớp nhau hoàn toàn.
2. **Chứng minh rõ giá trị từng tầng kiến trúc:** Từ `M1` không RAG (`50%` đúng, `50%` bịa mã) $\rightarrow$ `M2` Dense thuần (`40%`) $\rightarrow$ `M3` Hybrid RRF (`60%`) $\rightarrow$ `M4` Full Advanced (`80%` trên 50 ca Zero-Leakage; `100%` trên 10 ca phân tầng đối chứng; `Faithfulness = 100%`).
3. **Sẵn sàng vận hành cục bộ 100% Offline:** Hỗ trợ hội thoại nhiều lượt tách bạch cực tính CÓ/KHÔNG, khôi phục dấu tự động, công tắc `MedicalQueryRewriter` xử lý ngôn ngữ bản địa mà không cần cập nhật tay từ điển, và bảo mật y tế tuyệt đối qua Local Ollama (`qwen2.5:7b`) kèm tùy chọn kết nối máy chủ GPU từ xa khi trình diễn.

## 6.2. Hạn chế còn tồn tại
1. **Độ bất định dữ liệu gốc (`74%` trùng lặp hồ sơ triệu chứng):** Do `1.442/1.948` mã `ICD-10` dùng chung bộ triệu chứng với ít nhất một mã khác (cụm lớn nhất `150` mã), hệ thống chỉ dựa vào triệu chứng cơ năng chưa thể phân biệt đơn trị các mã con mà cần kết hợp dữ liệu cận lâm sàng (xét nghiệm máu, X-quang, siêu âm).
2. **Hạn chế của bộ tái xếp hạng CPU (`clinical_cross`):** Để đạt tốc độ khoảng `30 ms` trên máy không có GPU, hệ thống dùng bộ tái xếp hạng đặc trưng kết hợp thay cho Neural Cross-Encoder (`bge-reranker-v2-m3`); các trọng số trộn điểm được tinh chỉnh thực nghiệm và kiểm chứng tổng quát hóa trên hai tập Hold-out độc lập thay vì học có giám sát (`Learning-to-Rank`).
3. **Độ trễ sinh văn bản và tạp ngữ của mô hình 7B trên CPU:** Dù tầng truy xuất chỉ mất khoảng `0,18–0,20` giây, pha sinh văn bản cục bộ bằng `qwen2.5:7b` trên CPU tốn `85–120` giây/ca do nút thắt băng thông bộ nhớ RAM và đôi khi xuất hiện 1–2 ký tự ngoại ngữ do đặc thù mô hình đa ngữ lượng tử hóa 4-bit; cần hạ tầng GPU hoặc API suy luận tăng tốc khi triển khai thực tế quy mô lớn.
4. **Phạm vi dữ liệu mới phủ 5/22 chương ICD-10:** Các chuyên khoa ngoài `D, I, J, K, X` (Nhãn khoa, Nội tiết, Da liễu, Cơ xương khớp, Tâm thần) hiện được xử lý qua cơ chế từ chối an toàn thay vì chẩn đoán.

## 6.3. Hướng phát triển trong tương lai
1. **Mở rộng hạ tầng suy luận GPU và tích hợp chuẩn OpenAI-Compatible API (`NVIDIA NIM`, `vLLM`, `TensorRT-LLM`):** Mở rộng lớp `src/llm_client.py` hỗ trợ song song máy chủ GPU nội bộ (`vLLM` / Ollama GPU) và các dịch vụ tăng tốc suy luận đám mây như `NVIDIA NIM` nhằm giảm độ trễ sinh văn bản từ ~95 giây (CPU) xuống dưới `2–3` giây/ca, đồng thời cho phép bật mặc định `MedicalQueryRewriter` trong thời gian thực.
2. **Mở rộng kho tri thức lên đủ 22 chương ICD-10 Bộ Y tế:** Bổ sung thuộc tính cận lâm sàng và yếu tố dịch tễ (tuổi, giới tính, tiền sử bệnh) để phá vỡ các cụm trùng lặp 33–150 mã bệnh.
3. **Nâng cấp mô hình nhúng và tái xếp hạng trên GPU:** Tinh chỉnh Bi-Encoder y khoa tiếng Việt (`BAAI/bge-m3` / `multilingual-e5-large`) theo Contrastive Learning trên cặp dữ liệu `(lời bệnh nhân, thuật ngữ ICD-10)` và kích hoạt Neural Cross-Encoder (`bge-reranker-v2-m3`).
4. **Tích hợp Đồ thị Tri thức (`Hybrid Vector + GraphRAG`) và đánh giá tự động CI/CD:** Khai thác quan hệ phân cấp cha–con `ICD-10`, bệnh đồng mắc (`comorbidity`), và tự động hóa kiểm thử định kỳ trên bộ 50 ca cùng 20 ca bệnh nhân thật mỗi khi cập nhật kho tri thức y tế.

---

# CHƯƠNG 7: KẾT LUẬN VÀ TÀI LIỆU THAM KHẢO

## 7.1. Kết luận

Đồ án đã hoàn thành toàn bộ các mục tiêu đặt ra cả về phương diện học thuật Khai phá Dữ liệu (`KDD`) lẫn kỹ thuật hệ thống AI thực chiến (`Advanced Modular RAG`). Từ tệp danh mục gốc `ICD-10` của Bộ Y tế (`DM ICD10-19_8_BYT.xlsx` — `36.694` dòng), hệ thống đã tự trích lọc, làm sạch và chuẩn hóa thành kho tri thức `1.948` mã bệnh và `8.925` phân đoạn ngữ nghĩa, tự cài đặt thành công toàn bộ các giải thuật tìm kiếm đa không gian vector (`Okapi BM25`, `Cosine KNN`, `RRF`, `Clinical IDF Reranker`, `NegEx`), bảo vệ an toàn AI qua 3 lớp chống ảo giác đạt `Faithfulness = 100%`, và chứng minh hiệu quả vượt trội so với Zero-Shot LLM (`M1_no_rag`) lẫn Naive RAG (`M2`) qua 4 tuyến thực nghiệm độc lập. Ứng dụng Web Chat nhiều lượt (`Streamlit`) vận hành độc lập 100% cục bộ (`Offline`) với Ollama `qwen2.5:7b` kèm tùy chọn kết nối máy chủ GPU từ xa, đảm bảo an toàn bảo mật dữ liệu y tế và tạo nền tảng vững chắc để mở rộng sang hạ tầng GPU tăng tốc (`vLLM` / `NVIDIA NIM`) trong tương lai.

## 7.2. Tài liệu tham khảo

1. Bộ Y tế Việt Nam – Cục Quản lý Khám, Chữa bệnh, *Bảng phân loại thống kê quốc tế về bệnh tật và các vấn đề sức khỏe có liên quan phiên bản 10 (ICD-10 Tiếng Việt)*, Quyết định ban hành danh mục chuẩn hóa y tế Việt Nam.
2. World Health Organization (WHO), *International Statistical Classification of Diseases and Related Health Problems, 10th Revision (ICD-10)*, Geneva, Switzerland.
3. Đặng Thị Thu Hiền, Nguyễn Tu Trung (2020), *Giáo trình Khai phá Dữ liệu*, Học viện Công nghệ Bưu chính Viễn thông (PTIT), Hà Nội.
4. Han, J., Kamber, M., & Pei, J. (2011), *Data Mining: Concepts and Techniques* (3rd Edition), Morgan Kaufmann Publishers.
5. Fayyad, U., Piatetsky-Shapiro, G., & Smyth, P. (1996), "From Data Mining to Knowledge Discovery in Databases", *AI Magazine*, 17(3), pp. 37–54.
6. Salton, G., Wong, A., & Yang, C. S. (1975), "A Vector Space Model for Automatic Indexing", *Communications of the ACM*, 18(11), pp. 613–620.
7. Robertson, S. E., Walker, S., Jones, S., Hancock-Beaulieu, M. M., & Gatford, M. (1994), "Okapi at TREC-3", *NIST Special Publication 500-225*, pp. 109–126.
8. Manning, C. D., Raghavan, P., & Schütze, H. (2008), *Introduction to Information Retrieval*, Cambridge University Press.
9. Cormack, G. V., Clarke, C. L., & Buettcher, S. (2009), "Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods", *Proceedings of the 32nd International ACM SIGIR Conference*, pp. 758–759.
10. Chapman, W. W., Bridewell, W., Hanbury, P., Cooper, G. F., & Buchanan, B. G. (2001), "A Simple Algorithm for Identifying Negated Findings and Diseases in Discharge Summaries (NegEx)", *Journal of Biomedical Informatics*, 34(5), pp. 301–310.
11. Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., et al. (2020), "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", *Advances in Neural Information Processing Systems (NeurIPS 2020)*, Vol. 33.
12. Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., et al. (2024), "Retrieval-Augmented Generation for Large Language Models: A Survey", *arXiv preprint arXiv:2312.10997*.
13. Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023), "RAGAS: Automated Evaluation of Retrieval Augmented Generation", *Proceedings of EMNLP / EACL Demo*.
14. Nogueira, R., & Cho, K. (2019), "Passage Re-ranking with BERT", *arXiv preprint arXiv:1901.04085*.
15. Craswell, N. (2009), "Mean Reciprocal Rank", *Encyclopedia of Database Systems*, Springer, p. 1703.
16. Alibaba Qwen Team (2024), "Qwen2.5 Technical Report", *arXiv preprint arXiv:2412.15115*.
