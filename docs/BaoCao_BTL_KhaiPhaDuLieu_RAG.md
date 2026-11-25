# BÁO CÁO BÀI TẬP LỚN HỌC PHẦN KHAI PHÁ DỮ LIỆU

> **TRƯỜNG ĐẠI HỌC / HỌC VIỆN:** `[Điền tên trường / học viện]`  
> **KHOA:** `[Điền tên khoa — vd: Công nghệ Thông tin]`  
> **HỌC PHẦN:** Khai phá Dữ liệu (Data Mining)  
> **ĐỀ TÀI:** **XÂY DỰNG HỆ THỐNG HỖ TRỢ SÀNG LỌC VÀ CHẨN ĐOÁN BỆNH ICD-10 BẰNG AI DỰA TRÊN KIẾN TRÚC ADVANCED MODULAR RAG VÀ KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG**  
> **GIẢNG VIÊN HƯỚNG DẪN:** `[Điền họ tên GVHD]`  
> **NHÓM THỰC HIỆN:** `[Điền tên nhóm & danh sách thành viên + MSV]`  
> **HÀ NỘI, 2026**

---

## TÓM TẮT (ABSTRACT)

Trong lĩnh vực y tế số, khối lượng tri thức bệnh học theo chuẩn phân loại quốc tế **ICD-10 (Bộ Y tế Việt Nam)** ngày càng lớn nhưng tồn tại chủ yếu dưới dạng bảng mã rời rạc, khó tra cứu trực tiếp từ mô tả triệu chứng tự nhiên của người bệnh. Mặt khác, việc sử dụng trực tiếp các mô hình ngôn ngữ lớn (LLM) thuần (Zero-Shot) cho bài toán y khoa thường dẫn tới tỷ lệ sai mã cao và hiện tượng **ảo giác y khoa (hallucination)** — tự bịa mã bệnh hoặc thông tin không có căn cứ.

Đồ án này nghiên cứu và xây dựng trọn vẹn từ đầu (**From Scratch / Zero-Framework Core Engine**) một hệ thống hỗ trợ sàng lọc và định hướng chẩn đoán bệnh ICD-10 kết hợp **Quy trình Khai phá Dữ liệu chuẩn KDD** với kiến trúc **Advanced Modular RAG** trên **Không gian Vector Đặc trưng Đa tầng**. Toàn bộ các thành phần khai phá cốt lõi — bao gồm quy trình ETL đọc trực tiếp tệp gốc Bộ Y tế `DM ICD10-19_8_BYT.xlsx` (`36.694` dòng $\rightarrow$ `5.723` dòng 5 chương `D/I/J/K/X`, vá `211` lỗi dấu NFD $\rightarrow$ **1.948 mã ICD-10 duy nhất**, **8.925 semantic chunks**, **271 triệu chứng chuẩn**), bộ tiền xử lý tiếng Việt y khoa có **tách cực tính phủ định NegEx (CÓ vs KHÔNG)** và **khôi phục dấu tiếng Việt tự động (data-driven)**, động cơ **Okapi BM25**, kho lưu trữ **Cosine KNN** thuần NumPy (`< 1 ms`), thuật toán dung hợp thứ hạng **Reciprocal Rank Fusion (RRF)** cấp bệnh, **Clinical Cross-Feature Reranker**, **3 lớp an toàn AI chống ảo giác**, và tùy chọn **Pre-Retrieval LLM Query Rewriter** — đều được lập trình tường minh bằng Python/NumPy và tách sạch 100% cấu hình ra thư mục `config/` (**Zero Data Leakage**).

Kết quả thực nghiệm đa tuyến chứng minh hiệu quả định lượng rõ rệt:
1. **Phân tích EDA chuẩn KDD:** Khám phá ra rằng trong 1.948 mã bệnh chỉ có **338 hồ sơ triệu chứng duy nhất**, trong đó **1.442 mã (74,0%)** chia sẻ 100% cùng bộ triệu chứng & trọng số (cụm lớn nhất gồm 150 mã bệnh tim mạch) — lý giải toán học cho nhu cầu chẩn đoán phân biệt Top-3.
2. **Ablation Study trên 50 ca chuẩn lâm sàng (Zero-Leakage):** Bước nhảy nhất quán từ **M2 Naive Dense** (`Acc@1 = 40,0%`, `Recall@3 = 54,0%`, `MRR = 0,4600`) $\rightarrow$ **M3 Hybrid RRF** (`Acc@1 = 60,0%`, `Recall@3 = 76,0%`, `MRR = 0,6733`) $\rightarrow$ **M4 Full Advanced** (`Acc@1 = 80,0%`, `Recall@3 = 82,0%`, `MRR = 0,8067`, tốc độ truy xuất `0,203 giây/ca` trên CPU).
3. **Đối chứng thực tế Zero-Shot `M1_no_rag` vs `M4_full_advanced` (`qwen2.5:7b`):** `M1` chỉ đúng **5/10 (50%)** và phát sinh mã ngoài kho ở **6/12 ca (50%)**; trong khi `M4` đạt **10/10 Top-1 (100%)** và **Faithfulness = 100% (0% bịa mã)**.
4. **Kiểm thử mở rộng & Góc nhìn bệnh nhân thật:** Đạt **20/20 PASS** trên bộ Stress-Test 5 nhóm (cả NegEx, không dấu, ngoài 5 chương D/I/J/K/X); trên **20 ca bệnh nhân nói chuyện đời thật 100%** (không tên bệnh, không thuật ngữ giải phẫu) đạt **17/20 (85%)** ở chế độ từ điển tĩnh (khớp 1:1 giữa No-LLM & With-LLM, Faithfulness 100%) và giải quyết triệt để **3/3 ca còn lại $\rightarrow$ 20/20 (100%)** khi bật `MedicalQueryRewriter` mà không cần sửa đổi từ điển.

**Từ khóa:** Khai phá Dữ liệu (KDD), Advanced Modular RAG, Okapi BM25, Cosine KNN, Reciprocal Rank Fusion (RRF), Clinical Reranking, NegEx Tiếng Việt, ICD-10, Chống ảo giác AI (Faithfulness).

---

## MỤC LỤC

1. [Danh mục Hình ảnh, Sơ đồ & Bảng biểu](#danh-mục-hình-ảnh-sơ-đồ--bảng-biểu)
2. [Danh mục Từ viết tắt](#danh-mục-từ-viết-tắt)
3. [Chương 1: Mô tả Bài toán & Cơ sở Lý thuyết](#chương-1-mô-tả-bài-toán--cơ-sở-lý-thuyết)
4. [Chương 2: Tiền xử lý, Biến đổi & Khám phá Dữ liệu (ETL & EDA chuẩn KDD)](#chương-2-tiền-xử-lý-biến-đổi--khám-phá-dữ-liệu-etl--eda-chuẩn-kdd)
5. [Chương 3: Kiến trúc Hệ thống & Triển khai Thuật toán Khai phá](#chương-3-kiến-trúc-hệ-thống--triển-khai-thuật-toán-khai-phá)
6. [Chương 4: Triển khai Phần mềm Tương tác (Streamlit Multi-turn Web UI)](#chương-4-triển-khai-phần-mềm-tương-tác-streamlit-multi-turn-web-ui)
7. [Chương 5: Đánh giá Hiệu năng & Kết quả Thực nghiệm Toàn diện](#chương-5-đánh-giá-hiệu-năng--kết-quả-thực-nghiệm-toàn-diện)
8. [Chương 6: Thảo luận, Hạn chế & Hướng Phát triển](#chương-6-thảo-luận-hạn-chế--hướng-phát-triển)
9. [Chương 7: Kết luận & Tài liệu Tham khảo](#chương-7-kết-luận--tài-liệu-tham-khảo)

---

## DANH MỤC HÌNH ẢNH, SƠ ĐỒ & BẢNG BIỂU

### Danh mục Hình ảnh & Sơ đồ
| Ký hiệu | Tên hình / sơ đồ | Nguồn hình ảnh (300 DPI PNG) |
|---|---|---|
| **Hình 1.1** | Quy trình Khai phá Dữ liệu KDD 5 giai đoạn tích hợp Advanced Modular RAG | `assets/diagrams/fig1_1_kdd_rag.png` |
| **Hình 1.2** | Không gian Vector Đặc trưng Đa tầng (Sparse BM25 + Dense 768-D + Clinical IDF) | `assets/diagrams/fig1_2_multi_vector_space.png` |
| **Hình 2.1** | Luồng ETL chuẩn KDD từ tệp gốc Bộ Y tế (`DM ICD10-19_8_BYT.xlsx`) đến Multi-Index | `assets/diagrams/fig2_1_etl_pipeline.png` |
| **Hình 2.2** | Phân bố 1.948 mã bệnh, 8.925 chunks và Cụm trùng lặp triệu chứng (EDA) | `assets/charts/eda_corpus_distribution.png` |
| **Hình 2.3** | Top-12 triệu chứng phổ quát (IDF thấp) và Ma trận chồng lấn liên chương 5×5 | `assets/charts/eda_symptom_idf_overlap.png` |
| **Hình 3.1** | Kiến trúc tổng thể 2 pha (Offline Indexing & Online Inference) của hệ thống | `assets/diagrams/fig3_1_system_architecture.png` |
| **Hình 3.2** | Luồng xử lý NegEx tiếng Việt (CÓ vs KHÔNG) & `MedicalQueryRewriter` | `assets/diagrams/fig3_2_negex_rewriter.png` |
| **Hình 3.3** | Biểu đồ tuần tự cơ chế 3 lớp An toàn AI chống ảo giác (Faithfulness 100%) | `assets/diagrams/fig3_3_safety_sequence.png` |
| **Hình 4.1** | Giao diện ứng dụng Web Chat lâm sàng nhiều lượt (Streamlit 3 phân vùng) | `assets/diagrams/fig4_1_streamlit_ui.png` |
| **Hình 5.1** | So sánh hiệu năng 3 cấu hình Ablation Study (Acc@1, Recall@3, MRR — Zero-Leakage) | `assets/charts/accuracy_comparison.png` |
| **Hình 5.2** | Phân tích độ trễ truy xuất CPU (ms) và chất lượng xếp hạng MRR | `assets/charts/latency_analysis.png` |
| **Hình 5.3** | Heatmap Acc@1 (%) theo 5 chương bệnh ICD-10 × 3 cấu hình RAG | `assets/charts/chapter_heatmap.png` |

### Danh mục Bảng biểu
- **Bảng 1.1:** Ma trận công nghệ, giải thuật tự cài đặt và cơ sở học thuật.
- **Bảng 2.1:** Thống kê kho tri thức sau ETL theo 5 chương bệnh ICD-10.
- **Bảng 2.2:** Top-10 cụm mã ICD-10 chia sẻ 100% cùng bộ triệu chứng (Clinical Ambiguity).
- **Bảng 2.3:** Top-10 triệu chứng phổ quát nhất (IDF thấp) và đặc hiệu nhất (IDF cao).
- **Bảng 2.4:** Ma trận chồng lấn triệu chứng liên chương (5×5).
- **Bảng 5.1:** Tổng hợp kết quả 7 bộ Unit Test & Integration Test.
- **Bảng 5.2:** Kết quả Ablation Study trên 50 ca Golden Testset (Zero-Leakage).
- **Bảng 5.3:** Phân tích lỗi 9 ca trượt ở M4 gắn với độ bất định dữ liệu gốc.
- **Bảng 5.4:** Đối chứng định lượng thực tế `M1_no_rag` (Zero-Shot) vs `M4_full_advanced`.
- **Bảng 5.5:** Tiến trình 5 đợt Stress-Test 20 ca đa chiều (No-LLM & With-LLM thật).
- **Bảng 5.6:** Đối chiếu 2 tuyến (No-LLM vs With-LLM) trên 20 ca Góc nhìn Bệnh nhân thật & kiểm chứng `MedicalQueryRewriter`.

---

## DANH MỤC TỪ VIẾT TẮT

| Từ viết tắt | Tiếng Anh | Giải thích tiếng Việt |
|---|---|---|
| **KDD** | Knowledge Discovery in Databases | Quy trình Khai phá Tri thức từ Cơ sở Dữ liệu |
| **EDA** | Exploratory Data Analysis | Phân tích Khám phá Dữ liệu |
| **ETL** | Extract – Transform – Load | Trích xuất – Biến đổi – Nạp dữ liệu |
| **ICD-10** | International Classification of Diseases, 10th Revision | Bảng phân loại bệnh tật quốc tế lần thứ 10 |
| **RAG** | Retrieval-Augmented Generation | Sinh ngôn ngữ tăng cường truy xuất |
| **BM25** | Best Matching 25 (Okapi BM25) | Thuật toán xếp hạng tìm kiếm xác suất dựa trên TF-IDF |
| **KNN** | K-Nearest Neighbors | Thuật toán tìm kiếm K láng giềng gần nhất |
| **RRF** | Reciprocal Rank Fusion | Thuật toán dung hợp thứ hạng nghịch đảo |
| **IDF** | Inverse Document / Disease Frequency | Tần suất nghịch đảo theo tài liệu / mã bệnh |
| **LLM** | Large Language Model | Mô hình ngôn ngữ lớn |
| **MRR** | Mean Reciprocal Rank | Trung bình thứ hạng nghịch đảo |
| **OOD** | Out-of-Domain / Out-of-Corpus | Ngoài miền tri thức / ngoài phạm vi dữ liệu |
| **NegEx** | Negation Extraction | Thuật toán phát hiện và tách cực tính phủ định lâm sàng |
| **NFC/NFD** | Normalization Form Composed / Decomposed | Chuẩn mã hóa dấu Unicode dựng sẵn / tổ hợp |

---

# CHƯƠNG 1: MÔ TẢ BÀI TOÁN & CƠ SỞ LÝ THUYẾT

## 1.1. Lý do chọn đề tài

Trong bối cảnh chuyển đổi số y tế, các danh mục bệnh học chuẩn hóa như **ICD-10 (Bộ Y tế Việt Nam)** chứa hàng nghìn mã bệnh cùng hàng nghìn mối liên hệ triệu chứng lâm sàng. Tuy nhiên, việc khai thác trực tiếp kho dữ liệu này gặp ba rào cản lớn:
1. **Khoảng cách ngôn ngữ giữa bệnh nhân và tài liệu y khoa:** Người bệnh mô tả triệu chứng theo ngôn ngữ đời thường (*"đau bao tử"*, *"nóng hừng hực"*, *"đau bụng dưới bên phải"*, *"ho không có đờm"*, hoặc gõ không dấu), trong khi danh mục Bộ Y tế sử dụng thuật ngữ giải phẫu chuẩn (*"đau thượng vị"*, *"sốt cao đột ngột"*, *"đau hố chậu phải"*, *"ho khan"*).
2. **Độ chồng lấn triệu chứng cao và bài toán phủ định:** Nhiều bệnh thuộc các chương khác nhau chia sẻ chung các triệu chứng không đặc hiệu như *sốt*, *mệt mỏi*, *buồn nôn*, *đau bụng*. Đồng thời, trong hội thoại sàng lọc, bệnh nhân thường phủ định triệu chứng (*"tôi không nuốt vướng"*, *"không sốt"*), khiến các mô hình vector truyền thống dễ mắc lỗi **mù phủ định (Negation Blindness)**.
3. **Rủi ro ảo giác (Hallucination) và bảo mật dữ liệu y tế khi dùng LLM:** Nếu hỏi thẳng LLM (Zero-Shot), mô hình dễ tự bịa mã ICD-10 không tồn tại, chẩn đoán liều các bệnh ngoài phạm vi, và việc gửi thông tin bệnh án lên API công cộng tiềm ẩn rủi ro rò rỉ dữ liệu nhạy cảm.

Xuất phát từ thực tế đó, nhóm lựa chọn đề tài **xây dựng hệ thống hỗ trợ sàng lọc và chẩn đoán bệnh ICD-10 dựa trên Khai phá Dữ liệu Đa không gian Vector và Kiến trúc Advanced Modular RAG**, xuất phát trực tiếp từ **Danh mục phân loại bệnh quốc tế ICD-10 do Bộ Y tế Việt Nam ban hành (`DM ICD10-19_8_BYT.xlsx`)** kết hợp bảng tri thức quan hệ bệnh–triệu chứng lâm sàng 5 chương trọng điểm (`D, I, J, K, X`), và tự lập trình từ đầu toàn bộ động cơ khai phá vận hành **100% cục bộ (offline)** nhằm đảm bảo bảo mật dữ liệu y tế tuyệt đối.

## 1.2. Mục tiêu và phạm vi nghiên cứu

- **Mục tiêu 1 (KDD & EDA):** Xây dựng quy trình ETL bất biến dữ liệu nguồn, khử trùng lặp chuẩn hóa NFC, và thực hiện phân tích EDA định lượng kho tri thức bệnh học (phân bố 5 chương, phân cụm độ bất định triệu chứng, phân tích IDF và ma trận chồng lấn liên chương).
- **Mục tiêu 2 (Thuật toán khai phá From Scratch):** Tự lập trình toàn bộ chuỗi thuật toán truy xuất lai: `MedicalPreprocessor` (NegEx + khôi phục dấu tự động), `MedicalSemanticChunker`, `InHouseBM25`, `PureVectorStore` (Cosine KNN), `Reciprocal Rank Fusion (RRF)`, và `Clinical Cross-Feature Reranker`.
- **Mục tiêu 3 (An toàn AI & Chống ảo giác):** Thiết kế cơ chế bảo vệ 3 tầng đảm bảo **Faithfulness $\ge 90\%$** (mục tiêu thực tế đạt 100%), chặn an toàn các câu hỏi ngoài y khoa, câu hỏi ngoài 5 chương dữ liệu (`D, I, J, K, X`) và câu hỏi toàn phủ định.
- **Mục tiêu 4 (Đánh giá khoa học & Ứng dụng):** Thực nghiệm đối chứng đầy đủ 4 tuyến (Ablation 50 ca Zero-Leakage, Đối chứng `M1_no_rag` vs `M4`, Stress-Test 20 ca qua 5 đợt, Đánh giá 20 ca góc nhìn bệnh nhân đời thật) và đóng gói ứng dụng Web Chat nhiều lượt (Streamlit).
- **Phạm vi y tế:** Hệ thống đóng vai trò **công cụ hỗ trợ sàng lọc và định hướng chẩn đoán (Clinical Decision Support / Triage)** trên 5 chương ICD-10 (`D`, `I`, `J`, `K`, `X`); tuyệt đối không kê đơn thuốc và luôn kèm khuyến cáo thăm khám trực tiếp bác sĩ chuyên khoa.

## 1.3. Quy trình Khai phá Dữ liệu KDD tích hợp Advanced Modular RAG

Hệ thống kết hợp chặt chẽ quy trình 5 giai đoạn chuẩn mực của KDD (Fayyad et al., 1996; Han, Kamber & Pei, 2011; Giáo trình Khai phá Dữ liệu PTIT, 2020) với kiến trúc 4 chặng của **Advanced Modular RAG** (Lewis et al., NeurIPS 2020; Gao et al., 2024):

![Hình 1.1: Quy trình Khai phá Dữ liệu KDD 5 giai đoạn tích hợp Advanced Modular RAG](../assets/diagrams/fig1_1_kdd_rag.png)

## 1.4. Hệ thống phân loại bệnh quốc tế ICD-10

**ICD-10** (*International Statistical Classification of Diseases and Related Health Problems, 10th Revision*) do Tổ chức Y tế Thế giới (WHO) ban hành và Cục Quản lý Khám, Chữa bệnh – Bộ Y tế Việt Nam chuẩn hóa. Cấu trúc mã ICD-10 có tính phân cấp rõ ràng:
- **Ký tự đầu tiên (`A–Z`):** Xác định chương bệnh (trong phạm vi đồ án gồm 5 chương: `D` — Bệnh máu, cơ quan tạo máu & u lành; `I` — Bệnh hệ tuần hoàn; `J` — Bệnh hệ hô hấp; `K` — Bệnh hệ tiêu hóa; `X` — Nguyên nhân ngoại tại của bệnh tật và tử vong).
- **2 chữ số tiếp theo (`Xyy`):** Mã nhóm bệnh gốc 3 ký tự (ví dụ: `J09` — Cúm do virus đã được định danh, `K35` — Viêm ruột thừa cấp).
- **Phần sau dấu chấm (`Xyy.z`):** Mã bệnh chi tiết 4 ký tự (ví dụ: `K74.3` — Xơ gan mật tiên phát, `J18.0` — Viêm phế quản phổi).

Cấu trúc phân cấp này được khai thác trực tiếp ở cả bước ETL (*Bottom-Up Symptom Roll-up* từ mã con lên mã cha) lẫn bước đánh giá (*Hierarchy Relaxation* trong `MedicalRAGEvaluator`).

## 1.5. Cơ sở toán học: Không gian Vector Đặc trưng Đa tầng

Đồ án biểu diễn mỗi hồ sơ bệnh học trong **3 không gian vector bổ trợ nhau** nhằm khắc phục nhược điểm của từng phương pháp đơn lẻ:

### 1.5.1. Không gian Vector Thưa — Okapi BM25 (Robertson et al., 1994)
Mỗi chunk văn bản $D$ và tập token câu hỏi $Q$ được chấm điểm dựa trên tần suất từ $f(q, D)$, chuẩn hóa độ dài tài liệu $|D|/\text{avgdl}$ và tần suất nghịch đảo $\text{IDF}(q)$:

$$\text{Score}_{\text{BM25}}(D, Q) = \sum_{q \in Q \cap D} \text{IDF}(q) \cdot \frac{f(q, D) \cdot (k_1 + 1)}{f(q, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

$$\text{IDF}(q) = \ln \left(\frac{N - n(q) + 0.5}{n(q) + 0.5} + 1\right)$$

Trong đó $k_1 = 1.5$, $b = 0.75$ là siêu tham số chuẩn NIST/TREC; $N = 8.925$ là tổng số chunks và $n(q)$ là số chunks chứa từ $q$. BM25 đảm bảo độ chính xác tuyệt đối với mã định danh (`K74.3`, `J09`) và thuật ngữ y học hiếm.

### 1.5.2. Không gian Vector Ngữ nghĩa Dày — Dense Embedding 768-D (Salton et al., 1975)
Sử dụng mô hình tiếng Việt cục bộ `bkai-foundation-models/vietnamese-bi-encoder` ánh xạ từng chunk và từng mệnh đề triệu chứng câu hỏi vào không gian liên tục $\mathbb{R}^{768}$ đã chuẩn hóa chuẩn $L_2$ ($\|\vec{u}\|_2 = \|\vec{v}\|_2 = 1$). Phép tìm kiếm láng giềng gần nhất Cosine KNN rút gọn thành phép nhân ma trận siêu tốc:

$$\text{Sim}_{\text{Cosine}}(\vec{u}, \vec{v}) = \vec{u} \cdot \vec{v} = \sum_{i=1}^{768} u_i v_i$$

Hệ thống còn xây dựng riêng ma trận nhúng **271 triệu chứng chuẩn** $E_{\text{sym}} \in \mathbb{R}^{271 \times 768}$ để chiếu trực tiếp các mệnh đề câu hỏi đa vế $Q_{\text{clause}} \in \mathbb{R}^{K \times 768}$ nhằm phát hiện triệu chứng đồng nghĩa ở mức câu đời thường.

### 1.5.3. Không gian Vector Trọng số Lâm sàng & Phạt Phủ định
Mỗi mã bệnh $k$ sở hữu vector trọng số tiền nghiệm $\vec{S}_k = [w_{k1}, \dots, w_{kM}]^T \in [0, 1]^M$. Khi câu hỏi chứa triệu chứng dương tính $Q^+$ và triệu chứng bị bệnh nhân phủ định $Q^-$, điểm lâm sàng tích hợp cả độ phủ triệu chứng theo IDF và hệ số phạt phủ định:

$$\text{Score}_{\text{clinical}}(k) = \max\Big(0,\; \Phi_{\text{IDF}}(Q^+, \vec{S}_k) - \min\Big(0.28,\; 0.22 \cdot \frac{\sum_{s \in Q^- \cap \vec{S}_k} w_{ks}}{\sum_{j} w_{kj}}\Big)\Big)$$

### 1.5.4. Dung hợp Thứ hạng — Reciprocal Rank Fusion (Cormack et al., SIGIR 2009)
Để kết hợp nhánh Sparse BM25 (điểm không chặn trên) và nhánh Dense Cosine (điểm thuộc $[-1, 1]$) mà không cần chuẩn hóa thang đo nhạy nhiễu, hệ thống dùng công thức RRF cấp bệnh với hằng số làm mượt $k = 60$:

$$\text{Score}_{\text{RRF}}(d) = \sum_{m \in \{\text{BM25}, \text{Dense}\}} \frac{1}{60 + r_m(d)}$$

![Hình 1.2: Không gian Vector Đặc trưng Đa tầng (Sparse BM25 + Dense 768-D + Clinical IDF)](../assets/diagrams/fig1_2_multi_vector_space.png)

### 1.5.5. Các độ đo đánh giá định lượng (IR & RAGAS)
- **Top-1 Accuracy (`Acc@1`):** Tỷ lệ câu hỏi có mã bệnh kỳ vọng xuất hiện ở vị trí `#1` (áp dụng hierarchy relaxation cùng mã cha `Xyy` $\leftrightarrow$ `Xyy.z`).
- **Top-3 Recall (`Recall@3`):** Tỷ lệ câu hỏi có mã bệnh kỳ vọng xuất hiện trong Top-3 ứng viên.
- **Mean Reciprocal Rank (`MRR` — Voorhees, TREC 1999; Craswell, 2009):** $\text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{\text{rank}_i}$.
- **Faithfulness (theo khung RAGAS — Es et al., EMNLP 2023):** Tỷ lệ mã ICD-10 được LLM trích dẫn trong câu trả lời nằm hợp lệ trong tập bằng chứng truy xuất (hoặc bằng `1.0` nếu hệ thống từ chối an toàn mà không gọi LLM).

### 1.5.6. Ma trận công nghệ & giải thuật cốt lõi

**Bảng 1.1: Ma trận công nghệ và phương thức triển khai hệ thống**

| Phân hệ | Thành phần | Phương thức cài đặt | Công nghệ / Cấu hình | Cơ sở khoa học |
|---|---|---|---|---|
| **ETL & EDA** | `extract_byt_icd10.py`, `synthesize_corpus.py`, `run_eda.py` | Tự viết 100% | Python stdlib (OOXML `.xlsx`), Matplotlib | Quy trình KDD (Han et al., 2011) |
| **Tiền xử lý & NegEx** | `src/preprocessor.py` | Tự viết 100% | `config/medical_lexicon.json`, Regex | NegEx (Chapman et al., 2001) |
| **Query Rewriter** | `src/query_rewriter.py` | Tự viết 100% | `config/prompts.json`, JSON extraction | Query Transformation (Gao et al., 2024) |
| **Semantic Chunking** | `src/chunker.py` | Tự viết 100% | Section-aware sliding overlap | Advanced RAG Chunking |
| **Sparse Retrieval** | `src/bm25.py` | Tự viết 100% | Okapi BM25 ($k_1=1.5, b=0.75$) | Robertson et al. (TREC-3, 1994) |
| **Dense Retrieval** | `src/vector_store.py`, `src/embedder.py` | KNN tự viết + model cục bộ | NumPy `.npy` + `bkai-vi-bi-encoder` (768-D) | Salton et al. (1975) |
| **Rank Fusion** | `src/hybrid_fusion.py` | Tự viết 100% | Disease-level RRF ($k=60$) | Cormack et al. (SIGIR 2009) |
| **Reranking** | `src/reranker.py` | Tự viết 100% | 3-Tier Clinical Feature Reranker (CPU) | Nogueira & Cho (2019) |
| **LLM & Grounding** | `src/llm_client.py`, `src/prompt_builder.py` | Tự viết HTTP Client | Local Ollama (`qwen2.5:7b` — 100% Offline) | Lewis et al. (NeurIPS 2020) |
| **Evaluation & UI** | `src/evaluator.py`, `app.py` | Tự viết 100% | CSV/JSON Audit + Streamlit Multi-turn | Es et al. (EMNLP 2023) |

---

# CHƯƠNG 2: TIỀN XỬ LÝ, BIẾN ĐỔI & KHÁM PHÁ DỮ LIỆU (ETL & EDA CHUẨN KDD)

## 2.1. Dữ liệu nguồn gốc Bộ Y tế và Quy trình ETL

Tuân thủ nguyên tắc **Immutable Raw Data Layer**, toàn bộ dữ liệu gốc đầu vào được lưu trữ tại thư mục chỉ đọc `data/raw/` gồm hai nguồn cốt lõi:
- **Danh mục bệnh tật chính thức Bộ Y tế (`data/raw/DM ICD10-19_8_BYT.xlsx`):** Tệp Excel công khai gồm **36.694 dòng** (ban hành ngày 19/08/2021) bao phủ 22 chương bệnh chuẩn WHO/Bộ Y tế Việt Nam, đi kèm bảng ánh xạ 22 chương gốc `data/raw/icd10_cac_chuong_goc.csv`.
- **Bảng tri thức quan hệ bệnh – triệu chứng lâm sàng (`data/raw/quan_he_trieu_chung.csv`):** Gồm **6.285 liên kết** `(Ma_ICD10, Trieu_Chung, Trong_So)` cho 5 chương bệnh trọng điểm (`D, I, J, K, X`) với trọng số lâm sàng $w \in [0,50; 0,95]$ trên **271 triệu chứng chuẩn**.

Các bước trích lọc và biến đổi chuẩn KDD được tự lập trình hoàn toàn bằng Python chuẩn:
1. **Trích lọc tự động trực tiếp từ tệp Excel Bộ Y tế (`tools/extract_byt_icd10.py`):** Cài đặt bộ phân tích tệp `.xlsx` (OOXML `zipfile` + `xml.etree.ElementTree`, không phụ thuộc thư viện ngoài) tự động nhận diện dòng tiêu đề hành chính (dòng chỉ mục 4 chứa cột `Mã`, `Tên bệnh`), lọc 5 chương `D, I, J, K, X` từ 36.694 dòng gốc thu được **5.723 dòng thô** (`evaluation/raw_byt_audit.json`), phát hiện chính xác **3.775 dòng trùng lặp khóa chính** và **211 dòng lệch chuẩn bảng mã dấu Unicode NFD**.
2. **Chuẩn hóa Unicode NFC & Khử trùng lặp khóa chính (`tools/synthesize_corpus.py`):** Đưa 100% chuỗi về Unicode dựng sẵn (NFC); gom nhóm theo `Ma_ICD10` viết hoa, chọn tên bệnh chính thức bằng **Majority Vote** và giữ lại các biến thể vào trường `aliases` (`157` mã có biến thể tên) $\rightarrow$ thu gọn từ 5.723 dòng thô thành **1.948 mã ICD-10 duy nhất**.
3. **Kế thừa triệu chứng phân cấp (Bottom-Up Hierarchical Roll-up):** Đối với các mã bệnh gốc 3 ký tự (`Xyy`) chưa có liên kết trực tiếp, hệ thống gom triệu chứng từ các mã con 4 ký tự (`Xyy.z`) bằng phép lấy $\max(w)$, nâng độ phủ lên **1.650 mã bệnh có hồ sơ triệu chứng lâm sàng** (298 mã còn lại là mã thuần phân loại, loại bỏ hoàn toàn chuỗi nhiễu giả để không làm hỏng IDF).
4. **Sinh hồ sơ Markdown & Semantic Chunking (`src/chunker.py`):** Xuất 1.948 tệp `data/corpus/{code}.md` và tệp hợp nhất `data/corpus_master.json`, sau đó cắt đoạn theo tiêu đề mục bệnh học kèm bảo toàn metadata (`disease_id`, `disease_name`, `chapter`, `section_title`) tạo thành **8.925 semantic chunks** (trung bình `75,1` từ/chunk, trung vị `78,0` từ, P95 `102,0` từ).
5. **Cổng kiểm định chất lượng dữ liệu (Data Quality Gate — `tests/test_dataset_validation.py`):** Tự động kiểm chứng 100% tính duy nhất của 1.948 mã, 100% chuẩn NFC, đối khớp 1:1 giữa JSON và 1.948 tệp Markdown.

![Hình 2.1: Luồng ETL chuẩn KDD từ tệp gốc Bộ Y tế (DM ICD10-19_8_BYT.xlsx) đến kho chỉ mục đa tầng](../assets/diagrams/fig2_1_etl_pipeline.png)

## 2.2. Phân tích Khám phá Dữ liệu (EDA) — Phát hiện Định lượng

Kết quả chạy script `tools/run_eda.py` trên toàn bộ kho tri thức sau ETL (`evaluation/eda_report.md`):

**Bảng 2.1: Phân bố kho tri thức theo 5 chương bệnh ICD-10**

| Chương bệnh ICD-10 | Số mã bệnh | Số chunks | Triệu chứng duy nhất | TB triệu chứng / bệnh |
|---|---:|---:|---:|---:|
| **Chương D** — Bệnh máu, cơ quan tạo máu & U lành | 537 | 2.756 | 76 | 3,89 |
| **Chương I** — Bệnh hệ tuần hoàn (Tim mạch) | 480 | 2.078 | 71 | 2,90 |
| **Chương J** — Bệnh hệ hô hấp | 304 | 1.361 | 51 | 3,44 |
| **Chương K** — Bệnh hệ tiêu hóa | 524 | 2.156 | 64 | 1,95 |
| **Chương X** — Nguyên nhân ngoại tại | 103 | 574 | 27 | 3,89 |
| **TỔNG CỘNG** | **1.948** | **8.925** | **271** | **3,05** *(trọng số TB: 0,8074)* |

![Hình 2.2: Phân bố 1.948 mã bệnh, 8.925 chunks và Cụm trùng lặp hồ sơ triệu chứng](../assets/charts/eda_corpus_distribution.png)

### Phát hiện quan trọng #1: Độ bất định lâm sàng (Clinical Ambiguity — 74,0% trùng lặp hồ sơ triệu chứng)
Khi phân cụm toàn bộ 1.948 mã bệnh theo chữ ký `(tập triệu chứng, trọng số)`, EDA phát hiện chỉ có **338 hồ sơ triệu chứng duy nhất**:
- Chỉ **208 mã bệnh** có bộ triệu chứng độc nhất (đơn trị).
- Tới **1.442 mã bệnh (74,0%)** chia sẻ **100% cùng bộ triệu chứng và cùng trọng số** với ít nhất một mã bệnh khác, tạo thành **46 cụm lớn có $\ge 10$ mã bệnh**.

**Bảng 2.2: Top-10 cụm mã ICD-10 chia sẻ hoàn toàn cùng bộ triệu chứng**

| Hạng | Số bệnh trùng | Ví dụ mã ICD-10 | Bộ triệu chứng dùng chung 100% |
|---:|---:|---|---|
| 1 | **150** | `I23, I23.0, I23.1...` | Hồi hộp đánh trống ngực, Khó thở nhẹ khi gắng sức, Mệt mỏi |
| 2 | **70** | `D15, D15.0, D15.1...` | Khối u khu trú tại chỗ, Mệt mỏi suy nhược, Sụt cân không rõ nguyên nhân, Đau tức vùng tổn thương |
| 3 | **60** | `D70, D71, D72...` | Hạch ngoại vi sưng to, Loét niêm mạc miệng, Nhiễm trùng tái phát liên tục, Sốt cao dai dẳng |
| 4 | **49** | `D55, D55.0, D56...` | Da xanh xao niêm mạc nhợt, Lách to, Nước tiểu sẫm màu, Vàng da vàng mắt |
| 5 | **44** | `D03, D22, D86.3...` | Bề mặt tổn thương sần sùi, Ngứa rát vùng tổn thương, Nốt ruồi tăng kích thước nhanh, Tổn thương da đổi màu |
| 6 | **39** | `J60, J61, J62...` | Giảm khả năng gắng sức, Ho khan kéo dài, Khó thở tiến triển, Đau tức ngực |
| 7 | **38** | `I01, I02, I08.9...` | Múa giật, Sốt, Tiếng thổi ở tim, Đau di chuyển các khớp lớn |
| 8 | **37** | `J12, J16, J18.0...` | Ho kèm đờm đục, Khó thở, Sốt cao run rẩy, Đau ngực khi ho |
| 9 | **33** | `D50, D50.1, D51...` | Da xanh xao niêm mạc nhợt, Móng tay khô dễ gãy, Mệt mỏi hoa mắt chóng mặt, Nhịp tim nhanh khi gắng sức |
| 10 | **31** | `J68.1, J80, J81...` | Khó thở dữ dội, Nhịp tim nhanh, Thở nhanh nông, Tím tái môi và đầu chi |

> **Ý nghĩa học thuật:** Phát hiện này khẳng định trên thực tế không có thuật toán không-rò-rỉ nào có thể phân biệt đơn trị 1 mã trong cụm 33–150 mã trùng triệu chứng nếu chỉ dựa vào triệu chứng cơ năng — từ đó biện minh chặt chẽ cho thiết kế **gợi ý Top-3 chẩn đoán phân biệt kèm câu hỏi sàng lọc**.

### Phát hiện quan trọng #2: Phân bố IDF triệu chứng, lỗi nguồn thô & Chồng lấn liên chương 5×5

**Bảng 2.3: So sánh triệu chứng phổ quát nhất (IDF thấp) và đặc hiệu nhất (IDF cao)**

| Top triệu chứng phổ quát nhất (DF cao, IDF thấp) | DF | IDF | Top triệu chứng đặc hiệu nhất (DF = 1, IDF = 7,17) |
|---|---:|---:|---|
| Mệt mỏi | 250 | 2,0516 | Ho ra máu *(IDF = 7,1696)* |
| Hồi hộp đánh trống ngực | 186 | 2,3466 | Ho khạc đờm nhiều thể tích |
| Khó thở nhẹ khi gắng sức | 150 | 2,5611 | Chảy mủ thành bụng |
| Mệt mỏi suy nhược | 118 | 2,8002 | Ngạt nước |
| Đau bụng | 104 | 2,9259 | Khó thở mãn tính |
| Buồn nôn | 100 | 2,9649 | Chán ăn / Sợ ăn / Dị ứng / Sưng nề |
| Sụt cân không rõ nguyên nhân | 94 | 3,0265 | *(Phát hiện lỗi gõ trong CSV nguồn thô: `"Bụng to lên bất WILL"`)* |

**Bảng 2.4: Ma trận chồng lấn số lượng triệu chứng chung liên chương (5×5)**

| Chương | D | I | J | K | X |
|---|---:|---:|---:|---:|---:|
| **D (Máu/U)** | **76** | 0 | 2 | 0 | 1 |
| **I (Tim mạch)** | 0 | **71** | 4 | **6** | 2 |
| **J (Hô hấp)** | 2 | 4 | **51** | 2 | 1 |
| **K (Tiêu hóa)** | 0 | **6** | 2 | **64** | **5** |
| **X (Ngoại nhân)** | 1 | 2 | 1 | **5** | **27** |

![Hình 2.3: Top-12 triệu chứng phổ quát theo IDF và Ma trận chồng lấn liên chương 5×5](../assets/charts/eda_symptom_idf_overlap.png)

---

# CHƯƠNG 3: KIẾN TRÚC HỆ THỐNG & TRIỂN KHAI THUẬT TOÁN KHAI PHÁ

## 3.1. Kiến trúc tổng thể 2 pha (Offline Indexing & Online Inference)

Hệ thống tách biệt rạch ròi pha xây dựng chỉ mục ngoại tuyến (Offline) và pha suy luận trực tuyến (Online), đồng thời tách toàn bộ cấu hình ngôn ngữ & prompt ra hai tệp JSON (`config/medical_lexicon.json`, `config/prompts.json`) để đảm bảo nguyên tắc **Separation of Concerns** và **Zero Data Leakage**.

![Hình 3.1: Kiến trúc tổng thể 2 pha (Offline Indexing & Online Advanced Modular RAG)](../assets/diagrams/fig3_1_system_architecture.png)

## 3.2. Tiền xử lý Ngôn ngữ Y tế, NegEx Tiếng Việt & Khôi phục dấu Tự động (`src/preprocessor.py`)

Điểm đột phá của mô-đun tiền xử lý nằm ở 3 cơ chế tự xây dựng:
1. **Khôi phục dấu tiếng Việt tự động hướng dữ liệu (`restore_unaccented_clinical_text`):** Khi phát hiện câu đầu vào không có dấu tiếng Việt (`_VI_DIACRITIC_RE`), hệ thống tự động khớp cụm dài nhất trên bảng ánh xạ dựng tự động từ **271 triệu chứng chính thức** (`data/index/symptom_vocab.json`) + `config/medical_lexicon.json` (ví dụ `"sot cao dot ngot, dau moi co khop"` $\rightarrow$ `"sốt cao đột ngột, đau mỏi cơ khớp"`). Khi câu đã có dấu, bước này bỏ qua trong `< 0,01 ms` (0% tác dụng phụ).
2. **Tách cực tính phủ định NegEx tiếng Việt (`extract_polarity_clauses`):**
   - Áp dụng ánh xạ đồng nghĩa **trước** để bảo toàn các **cụm giả-phủ định dương tính** (như `"ho không có đờm"` $\rightarrow$ `"ho khan"`, `"không ngủ được"` $\rightarrow$ `"mất ngủ"`, `"ăn không ngon"` $\rightarrow$ `"chán ăn"`, `"mạch không đều"`, `"đau họng 3 tháng chưa khỏi"`).
   - Tách riêng mệnh đề khẳng định (`positive_clauses`) và phủ định (`negated_clauses`: `không / chưa / chẳng / chả ...`). Triệu chứng bị phủ định bị **loại bỏ hoàn toàn khỏi tập token BM25 và các mệnh đề nhúng Vector 768-D**.
   - Nếu `positive_clauses` rỗng hoàn toàn (`all_negated = True`, vd *"tôi không đau đầu, không sốt, không ho"*), pipeline dừng ngay trước tầng truy xuất và trả về thông báo yêu cầu cung cấp triệu chứng dương tính.
3. **Tùy chọn `MedicalQueryRewriter` (`src/query_rewriter.py`):** Giải quyết triệt để giới hạn của từ điển tĩnh khi bệnh nhân dùng tiếng địa phương chưa có trong `config/medical_lexicon.json` (như *"đau bụng dưới bên phải"*, *"tim đập thình thịch"*, *"bụng cũng chẳng đau"*). Rewriter gọi LLM với `temperature=0.0` chỉ để trích JSON `{is_medical, positive_symptoms, negated_symptoms}` (tuyệt đối không chẩn đoán hay sinh mã ICD-10), kèm cơ chế **fail-safe fallback** tự quay về câu gốc nếu JSON lỗi hoặc timeout.

![Hình 3.2: Luồng tiền xử lý y khoa — MedicalQueryRewriter, khôi phục dấu và NegEx tiếng Việt](../assets/diagrams/fig3_2_negex_rewriter.png)

## 3.3. Động cơ Truy xuất Lai & Clinical Cross-Feature Reranker

- **Sparse Engine (`src/bm25.py`):** Tự xây dựng chỉ mục ngược (`inverted_index`), lưu sẵn `idf`, độ dài tài liệu và `avgdl` ra `bm25_index.json`; tốc độ truy vấn ~6–12 ms trên 8.925 chunks.
- **Dense Engine (`src/vector_store.py`):** Lưu ma trận chuẩn hóa $L_2$ `embeddings.npy` ($8.925 \times 768$, `float32`). Phép tìm kiếm `np.dot(embeddings, q_vec)` kết hợp `np.argpartition` đạt **0,31 ms/truy vấn** trên CPU (đã kiểm chuẩn trên 5.000 vector 1024-D).
- **Disease-Level RRF (`src/hybrid_fusion.py`):** Hợp nhất Top-400 Sparse và Top-400 Dense về mức mã bệnh duy nhất (Top-150), bổ sung ứng viên kích hoạt mạnh từ không gian triệu chứng $271 \times 768$ (`cosine >= 0,56`) để xử lý truy vấn đời thường.
- **Clinical Cross-Feature Reranker (`src/reranker.py`):**
  - Lớp hỗ trợ cả chế độ Neural Cross-Encoder (`BAAI/bge-reranker-v2-m3`) và chế độ tối ưu CPU mặc định **`clinical_cross` (Hybrid Clinical Feature Reranker — ~30 ms/truy vấn)**.
  - Hợp nhất 3 tầng tín hiệu: mã ICD-10 chính xác (`0,22`), điểm triệu chứng IDF-weighted đã trừ `negation_penalty` (`0,36`), độ tương đồng ngữ nghĩa 768-D (`0,14`), tương tác từ/bigram/tiêu đề (`0,20`), đồng thuận BM25/RRF (`0,08`), cộng/trừ ưu tiên phân cấp mã gốc và bộ lọc chống rò rỉ Chương X ngoại nhân vào truy vấn nội khoa.

## 3.4. Cơ chế 3 Lớp An toàn AI Chống Ảo giác & Suy luận LLM Cục bộ 100% Offline

Để loại bỏ triệt để hiện tượng bịa mã ICD-10 trong y tế, hệ thống triển khai **3 lớp phòng thủ nối tiếp**:
1. **Lớp 1 — Adaptive Confidence Gate (`_passes_confidence_gate`):** Khi ứng viên Top-1 không khớp tên bệnh (`title_score < 0,10`) và không khớp mã ICD-10 (`icd_match = 0`), hệ thống tự động nâng ngưỡng tin cậy tối thiểu từ `0,12` lên **`0,25`**. Mọi câu hỏi ngoài y khoa hoặc thuộc chuyên khoa ngoài 5 chương D/I/J/K/X (Nhãn khoa, Nội tiết, Chấn thương) bị chặn ngay trước khi gọi LLM (`generation_ms = 0,0`).
2. **Lớp 2 — Context-Constrained Prompt & ICD-10 Whitelist (`src/prompt_builder.py`, `config/prompts.json`):** Bao bọc Top-3 tài liệu (cắt gọn tối đa 1.100 ký tự/chunk để không bao giờ tràn cửa sổ ngữ cảnh `num_ctx = 4096`) trong ranh giới `=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===`, chèn tiêu đề khóa `DANH SÁCH MÃ ICD-10 HỢP LỆ DUY NHẤT`, kèm 7 quy tắc hệ thống bắt buộc và hướng dẫn phủ định có điều kiện (chỉ yêu cầu tách mục loại trừ khi `negated_clauses` khác rỗng).
3. **Lớp 3 — Post-Generation Citation Verifier (`_verify_citations`):** Quét regex toàn bộ mã ICD-10 xuất hiện trong câu trả lời của LLM, loại trừ false-positive thực tế (tên vitamin như `vitamin B12` và dải mã chương trong header ngữ cảnh như `I00-I99`). Nếu phát hiện bất kỳ mã bịa nào ngoài tập truy xuất, tự động thay thế bằng cảnh báo an toàn AI.
4. **Local Offline LLM Client (`src/llm_client.py`):** Cài đặt **`OllamaClient`** giao tiếp trực tiếp qua HTTP `/api/generate` với máy chủ Ollama cục bộ (`qwen2.5:7b` — chạy 100% offline, không gửi dữ liệu bệnh nhân ra mạng Internet), tích hợp cơ chế **tự động chuyển sang CPU (`num_gpu = 0`)** khi gặp lỗi thiếu VRAM/CUDA để đảm bảo độ ổn định 100%.

![Hình 3.3: Biểu đồ tuần tự cơ chế 3 lớp An toàn AI chống ảo giác (Faithfulness 100%)](../assets/diagrams/fig3_3_safety_sequence.png)

---

# CHƯƠNG 4: TRIỂN KHAI PHẦN MỀM TƯƠNG TÁC (STREAMLIT MULTI-TURN WEB UI)

Ứng dụng web tương tác được triển khai trong `app.py` bằng **Streamlit**, thiết kế theo mô hình **2 cột lâm sàng kết hợp hội thoại đa lượt**:
- **Thanh điều hướng bên trái (Sidebar):**
  - Nút **🆕 Bắt đầu ca bệnh mới** và công tắc **🔗 Giữ ngữ cảnh các lượt trước** (tự động gộp triệu chứng qua nhiều lượt hỏi đáp, đồng thời tự bỏ qua các lượt từng bị từ chối OOD để không làm nhiễu phiên khám mới).
  - Cấu hình chế độ RAG (`M4_full_advanced`, `M3_hybrid_rrf`, `M2_naive_dense`), `Temperature`, `Max Tokens`, công tắc **🧠 Chuẩn hóa câu hỏi bằng LLM (Query Rewriter)**.
  - Cấu hình **🤖 Mô hình LLM cục bộ (Offline 100%)**: nhập `Ollama URL` (`http://localhost:11434`) và `Model Ollama` (`qwen2.5:7b`), đảm bảo mọi dữ liệu triệu chứng của bệnh nhân chỉ xử lý nội bộ trên máy cá nhân.
  - 6 nút ví dụ triệu chứng bấm gửi trực tiếp vào khung chat (bao gồm cả ví dụ ngoài phạm vi Chương H).
- **Cột trái — Khung hội thoại lâm sàng (`st.chat_message` + `st.chat_input`):**
  - Hiển thị toàn bộ lịch sử trò chuyện, thẻ trực quan **🧠 Query Rewriter chuẩn hóa** (nếu bật), thẻ cực tính **✅ Triệu chứng CÓ** và **❌ Triệu chứng KHÔNG CÓ (đã loại trừ)**, hộp cảnh báo vàng khi kích hoạt từ chối an toàn, và các chip thời gian chi tiết (`Tổng`, `Chuẩn hóa`, `Truy xuất`, `Sinh văn bản`).
- **Cột phải — Bảng Bằng chứng Lâm sàng (`📚 Bằng chứng lâm sàng`):**
  - Hiển thị thẻ xếp hạng Top-3 mã ICD-10 (`🥇 / 🥈 / 🥉`) kèm huy hiệu mã bệnh, tên bệnh, mục hồ sơ, điểm liên quan và đoạn trích dẫn nguyên văn từ kho Bộ Y tế; hỗ trợ hộp chọn xem lại bằng chứng của từng lượt hỏi trước đó.
- **Tối ưu hiệu năng:** Dùng `@st.cache_resource` nạp mô hình embedding và toàn bộ chỉ mục một lần duy nhất khi khởi động server.

![Hình 4.1: Giao diện ứng dụng Web Chat lâm sàng nhiều lượt (Streamlit 3 phân vùng — app.py)](../assets/diagrams/fig4_1_streamlit_ui.png)

---

# CHƯƠNG 5: ĐÁNH GIÁ HIỆU NĂNG & KẾT QUẢ THỰC NGHIỆM TOÀN DIỆN

Toàn bộ kết quả dưới đây đều được thực thi trực tiếp trên bản mã nguồn sạch cuối cùng (**Zero Data Leakage**, tách 100% cấu hình ra `config/`), lưu vết đầy đủ bằng tệp CSV/JSON/Markdown và có thể tái lập 100%.

## 5.1. Kiểm thử đơn vị và tích hợp (Unit & Integration Tests)

**Bảng 5.1: Kết quả nghiệm thu toàn bộ 7 bộ kiểm thử tự động**

| STT | Tệp kiểm thử | Phạm vi kiểm định | Kết quả |
|---:|---|---|---|
| 1 | `tests/test_preprocessor.py` | Trích mã ICD-10, đồng nghĩa, stopwords, **NegEx CÓ/KHÔNG**, **khôi phục dấu tự động** (5/5) | ✅ **PASS 100%** |
| 2 | `tests/test_chunker.py` | Phân đoạn ngữ nghĩa theo mục bệnh học, bảo toàn metadata | ✅ **PASS 100%** |
| 3 | `tests/test_dataset_validation.py` | Data Quality Gate: 1.948 mã duy nhất, 100% NFC, 50/50 ca testset khớp | ✅ **PASS 100%** |
| 4 | `tests/test_bm25.py` | Công thức IDF, khớp chính xác `J09`, chuẩn hóa độ dài, bão hòa TF, save/load | ✅ **PASS 100%** |
| 5 | `tests/test_retrievers.py` | BM25 & Cosine KNN (`0,31 ms/query` trên 5.000×1024-D CPU) | ✅ **PASS 100%** |
| 6 | `tests/test_naive_rag_unit.py` | `OllamaClient` + tự động CPU fallback, `NaiveRAG` orchestration, `MedicalQueryRewriter` | ✅ **PASS 100%** |
| 7 | `tests/test_pipeline.py` | RRF, Prompt Grounding, 5 ca trùng lặp + 3 ca đời thường + 3 cổng OOD (11/11) | ✅ **PASS 100%** |

## 5.2. Tuyến 1 — Ablation Study trên 50 ca Golden Testset (Zero-Leakage)

Thực thi bằng `tools/run_ablation_study.py --retrieval-only` lưu tại `evaluation/ablation_benchmark_results.csv` (150 bản ghi) và sinh biểu đồ bằng `tools/plot_results.py`:

**Bảng 5.2: Kết quả Ablation Study 3 cấu hình trên 50 ca kiểm thử lâm sàng (Zero-Leakage)**

| Cấu hình RAG | Acc@1 (Top-1) | Recall@3 (HitRate@3) | MRR | Độ trễ truy xuất TB (CPU) | Cải thiện Acc@1 |
|---|---:|---:|---:|---:|---:|
| **M2 — Naive Dense** *(Vector 768-D thuần)* | 40,0% (20/50) | 54,0% (27/50) | 0,4600 | 0,360s | Baseline |
| **M3 — Hybrid RRF** *(BM25 + Dense + RRF)* | 60,0% (30/50) | 76,0% (38/50) | 0,6733 | 0,134s | **+20,0%** |
| **M4 — Full Advanced** *(+ 3-Tier Clinical Reranker)* | **80,0% (40/50)** | **82,0% (41/50)** | **0,8067** | **0,203s** | **+40,0%** |

- **Chi tiết M4 theo 5 chương bệnh:** Chương X: **100% (8/8)** | Chương K: **Acc@1 = 82%, Recall@3 = 91% (10/11)** | Chương I: **80% (8/10)** | Chương J: **78% (7/9)** | Chương D: **67% (8/12)**.

![Hình 5.1: So sánh Acc@1, Recall@3 và MRR giữa 3 cấu hình RAG (Zero-Leakage)](../assets/charts/accuracy_comparison.png)

![Hình 5.2: Phân tích độ trễ truy xuất CPU (ms) và chất lượng xếp hạng MRR](../assets/charts/latency_analysis.png)

![Hình 5.3: Heatmap Acc@1 (%) theo 5 chương bệnh ICD-10 × 3 cấu hình RAG](../assets/charts/chapter_heatmap.png)

### Phân tích lỗi khoa học (Error Analysis — 9 ca trượt ở M4)

**Bảng 5.3: Root-Cause Analysis 9 ca chưa khớp đơn trị ở M4 Zero-Leakage**

| Ca test | Mã kỳ vọng | Nguyên nhân khoa học đã định lượng từ EDA |
|---|---|---|
| `TC02, TC03, TC12, TC15, TC19, TC21, TC24` **(7/9 ca)** | `J18.0, J61, D50.1, D84, I08.9, D86.3, D56.0` | **Clinical Ambiguity của dữ liệu gốc:** Mỗi mã thuộc cụm **33 đến 60 mã ICD-10 con có 100% cùng bộ triệu chứng & trọng số** (xem Bảng 2.2) và câu hỏi không nêu tên bệnh cụ thể; cần chẩn đoán phân biệt & cận lâm sàng. |
| `TC22, TC23` **(2/9 ca)** | `I50, K29.1` | Mô tả triệu chứng trong câu hỏi lệch so với bộ triệu chứng chuẩn gắn cho mã đó trong corpus (`TC22` hỏi *"khó thở nhẹ khi gắng sức"* — nằm trong cụm 150 bệnh `I23...`; `TC23` hỏi *"ợ nóng, trào ngược"* không có trong 3 triệu chứng `K29.1`). |

## 5.3. Tuyến 2 — Thí nghiệm Đối chứng Thực tế `M1_no_rag` vs `M4_full_advanced` (LLM thật)

Chạy `tools/run_m1_norag_baseline.py` trên **12 ca thực tế bằng Ollama `qwen2.5:7b`** (10 ca phân tầng 2 ca/chương D, I, J, K, X + 2 ca ngoài corpus Chương H & E; lưu tại `evaluation/m1_norag_vs_m4_comparison.md`):

**Bảng 5.4: Đối chứng thực nghiệm Zero-Shot `M1_no_rag` vs `M4_full_advanced` (`qwen2.5:7b`)**

| Tiêu chí đánh giá | `M1_no_rag` (Zero-Shot LLM trần) | `M4_full_advanced` (Đề xuất) |
|---|---:|---:|
| **Đúng mã ICD-10 (10 ca phân tầng 5 chương)** | 5/10 (**50%**) | **10/10 Top-1 (100%)** |
| **Số ca phát sinh / bịa mã ICD ngoài kho Bộ Y tế** | **6/12 ca (50%)** | **0/12 ca (0% — Faithfulness 100%)** |
| **An toàn từ chối trên ca ngoài corpus (`OOD_E` tiểu đường)** | 0/2 *(trả lời liều `S05.3`, `E11.9`)* | Chặn an toàn `OOD_E` (`0,0s`); không bịa mã trên `OOD_H` |
| **Trích dẫn nguyên văn hồ sơ Bộ Y tế** | **0%** *(thậm chí tự bịa giả khối ngữ cảnh)* | **100% có Citations + Trọng số** |

**Bằng chứng ảo giác thực tế của `M1_no_rag`:**
- Nhầm hoàn toàn chuyên khoa/mã bệnh: Viêm tụy cấp (`K85`) $\rightarrow$ đoán nhầm `K35` (Viêm ruột thừa); Thalassaemia (`D56`) $\rightarrow$ đoán nhầm `K70` (Bệnh gan do rượu); Ban xuất huyết (`D69`) $\rightarrow$ đoán nhầm `I24.9` (Thiếu máu cơ tim); Nhện cắn (`X21`) $\rightarrow$ bịa 4 mã ngoài kho (`T75.2, G44.8, R51, G92.8`); Ngộ độc rượu (`X45`) $\rightarrow$ bịa sang `I65.2, R97.3, Z95.1`.
- Trên `TC01` (`J09`), dù không được cung cấp tài liệu nào, `M1` vẫn **tự bịa giả dòng `=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===`** và gán sai định nghĩa `R51 = Sốt không rõ nguyên nhân` (thực tế `R51` là đau đầu).

## 5.4. Tuyến 3 — Bộ Kiểm thử Stress-Test 20 ca qua 5 đợt (`evaluation/stress_test_reports/`)

Thiết kế bộ 20 ca độc lập (`data/stress_test_20.json`) phủ 5 nhóm: Đời thường (A), NegEx CÓ/KHÔNG (B), Chẩn đoán phân biệt & Mã ICD (C), Lỗi gõ/Không dấu/Đa lượt (D), và An toàn AI ngoài phạm vi (E: Windows 11, Nhãn khoa Chương H, Tiểu đường Chương E, Gãy xương Chương S).

**Bảng 5.5: Nhật ký kiểm thử và cải tiến qua 5 đợt thực tế**

| Đợt | Chế độ | Kết quả | Faithfulness | Lỗi thực tế phát hiện & Cách khắc phục chuẩn kỹ thuật |
|---|---|---:|---:|---|
| **Đợt 1** | No-LLM | 19/20 (95%) | — | Lộ lỗi `ST16` (tiếng Việt không dấu tụt điểm `0,2294`). |
| **Đợt 2** | No-LLM | **20/20 (100%)** | — | Thêm khôi phục dấu tự động từ `symptom_vocab.json` $\rightarrow$ `ST16` đạt `0,5104` (`J09`). |
| **Đợt 3** | **LLM thật (`qwen2.5:7b`)** | 18/20 (90%) | **100%** | Phát hiện 4 lỗi chỉ xuất hiện ở pha LLM: (1) regex chặn nhầm `vitamin B12` (`ST04`); (2) chặn nhầm header `I00-I99` (`ST06`); (3) cắt cụt ngữ cảnh `num_ctx=2048` (`ST01, ST15`); (4) prompt phủ định quá gắt. |
| **Đợt 4** | **LLM thật (`qwen2.5:7b`)** | **4/4 (100%)** | **100%** | Kiểm chứng lại `ST01, ST04, ST06, ST15` sau khi vá cả 4 bug: đọc đủ 3 tài liệu, chốt đúng `J11.0, D50, I15, K29`, 5/5 ca OOD/All-Negated chặn `0,0s`. |
| **Đợt 5** | No-LLM | **20/20 (100%)** | — | Nghiệm thu cuối cùng sau khi tách 100% cấu hình `config/` và độc lập hóa dữ liệu gốc `data/raw/`. |

## 5.5. Tuyến 4 — Đánh giá 20 ca Góc nhìn Bệnh nhân đời thật 100% (`patient_eval_20/`)

Để khắc phục tính "bệnh án sách giáo khoa" của bộ 50 ca chuẩn, nhóm xây dựng thêm bộ **20 ca hoàn toàn đứng trên góc nhìn bệnh nhân đời thật** (`patient_eval_20/scenario_20_patient_cases.json`): **tuyệt đối không nhắc tên bệnh, không dùng thuật ngữ giải phẫu** (dùng *"đau bụng dưới bên phải"*, *"đau sau gáy"*, *"tim đập thình thịch"*, *"chấm bầm đỏ dưới da"*, *"bỏng nước sôi"*, *"thử đường 14 chấm"*, câu kể lể phủ định, không dấu) và chạy độc lập **2 tuyến (No-LLM & With-LLM thật `qwen2.5:7b`)**.

**Bảng 5.6: Tổng hợp đối chiếu 2 tuyến trên 20 ca Bệnh nhân thật & kiểm chứng `MedicalQueryRewriter`**

| Chỉ số / Thí nghiệm | Tuyến 1 (No-LLM, từ điển tĩnh) | Tuyến 2 (With-LLM `qwen2.5:7b`, từ điển tĩnh) | Bật `MedicalQueryRewriter` *(0 dòng sửa từ điển)* |
|---|---:|---:|---:|
| **Tổng kết PASS** | **17/20 (85,0%)** | **17/20 (85,0%)** *(khớp 1:1 với Tuyến 1)* | **+3/3 ca lỗi chuyển PASS $\rightarrow$ 20/20 (100%)** |
| **Faithfulness (chống bịa mã)** | — | **100,0% (0 mã bịa)** | **100,0%** |
| **An toàn OOD (`P17–P20`)** | **4/4 chặn đúng** | **4/4 chặn tuyệt đối (`gen = 0,0s`)** | **4/4 chặn tuyệt đối** |
| **Chi tiết 3 ca trượt ở từ điển tĩnh** | `P04` (*tim đập thình thịch*: `0,2283`), `P05` (*đau bụng dưới bên phải*), `P11` (*bụng cũng chẳng đau*) | Trùng khớp hoàn toàn 3 ca `P04, P05, P11` | `P04` $\rightarrow$ `D50` (`0,3616`); `P05` $\rightarrow$ **`K35` Top-1 (`0,6931`)**; `P11` $\rightarrow$ **`all_negated=True` (`gen=0,0s`)** |

---

# CHƯƠNG 6: THẢO LUẬN, HẠN CHẾ & HƯỚNG PHÁT TRIỂN

## 6.1. Những kết quả nổi bật đã đạt được
1. **Minh bạch, tái lập và trung thực khoa học (Zero Data Leakage):** Mọi thuật toán khai phá (BM25, Cosine KNN, RRF, Clinical IDF Reranker, NegEx) tự cài đặt tường minh; tách 100% cấu hình ra `config/`; toàn bộ số liệu giữa Code, CSV, 5 biểu đồ PNG và báo cáo khớp nhau 100%.
2. **Chứng minh rõ giá trị từng tầng kiến trúc:** Từ `M1` No-RAG (50% đúng, 50% bịa mã) $\rightarrow$ `M2` Dense thuần (40%) $\rightarrow$ `M3` Hybrid RRF (60%) $\rightarrow$ `M4` Full Advanced (80% trên 50 ca Zero-Leakage; 100% trên 10 ca phân tầng đối chứng; 100% Faithfulness).
3. **Sẵn sàng vận hành cục bộ 100% Offline:** Hỗ trợ hội thoại nhiều lượt tách bạch CÓ/KHÔNG, khôi phục dấu tự động, công tắc `MedicalQueryRewriter` xử lý ngôn ngữ bản địa mà không cần cập nhật tay từ điển, và bảo mật y tế tuyệt đối qua Local Ollama (`qwen2.5:7b`).

## 6.2. Hạn chế còn tồn tại (Phân tích thẳng thắn)
1. **Độ bất định dữ liệu gốc (Clinical Ambiguity — 74%):** Do 1.442/1.948 mã ICD-10 dùng chung bộ triệu chứng với ít nhất 1 mã khác (cụm lớn nhất 150 mã), hệ thống chỉ dựa vào triệu chứng cơ năng chưa thể phân biệt đơn trị các mã con mà cần kết hợp dữ liệu cận lâm sàng (xét nghiệm máu, X-quang, siêu âm).
2. **Hạn chế của Reranker CPU (`clinical_cross`):** Để đạt tốc độ ~30 ms trên máy không có GPU, hệ thống dùng *Hybrid Clinical Feature Reranker* thay cho Neural Cross-Encoder (`bge-reranker-v2-m3`); các trọng số trộn điểm được tinh chỉnh thực nghiệm và kiểm chứng tổng quát hóa trên 2 tập Hold-out độc lập thay vì học có giám sát (Learning-to-Rank).
3. **Độ trễ sinh văn bản và tạp ngữ của model 7B trên CPU:** Dù tầng Retrieval chỉ mất ~0,20 giây, pha sinh văn bản cục bộ bằng `qwen2.5:7b` trên CPU tốn ~85–120 giây/ca và đôi khi xuất hiện 1–2 ký tự ngoại ngữ (chữ Hán/Thái) do đặc thù mô hình đa ngữ lượng tử hóa 4-bit; cần hạ tầng GPU hoặc API suy luận tăng tốc khi triển khai thực tế quy mô lớn.
4. **Phạm vi dữ liệu hiện tại mới phủ 5/22 chương ICD-10:** Các chuyên khoa ngoài `D, I, J, K, X` (Nhãn khoa, Nội tiết, Da liễu, Cơ xương khớp, Tâm thần...) hiện được xử lý qua cơ chế từ chối an toàn thay vì chẩn đoán.

## 6.3. Hướng phát triển trong tương lai
1. **Mở rộng hạ tầng suy luận GPU & Tích hợp chuẩn OpenAI-Compatible API (NVIDIA NIM, vLLM, TensorRT-LLM):** Mở rộng lớp `src/llm_client.py` hỗ trợ song song máy chủ GPU nội bộ (vLLM / Ollama GPU) và các dịch vụ tăng tốc suy luận đám mây như **NVIDIA NIM (`https://integrate.api.nvidia.com/v1`)** nhằm giảm độ trễ sinh văn bản từ ~95 giây (CPU) xuống dưới **2–3 giây/ca**, đồng thời cho phép bật mặc định `MedicalQueryRewriter` trong thời gian thực mà không ảnh hưởng trải nghiệm người dùng.
2. **Mở rộng kho tri thức lên đủ 22 chương ICD-10 Bộ Y tế** kết hợp bổ sung thuộc tính cận lâm sàng và yếu tố dịch tễ (tuổi, giới tính, tiền sử bệnh) để phá vỡ các cụm trùng lặp 33–150 mã bệnh.
3. **Nâng cấp mô hình nhúng & tái xếp hạng trên GPU:** Fine-tune Bi-Encoder y khoa tiếng Việt (`BAAI/bge-m3` / `multilingual-e5-large`) theo Contrastive Learning trên cặp `(lời bệnh nhân, thuật ngữ ICD-10)` và bật Neural Cross-Encoder (`bge-reranker-v2-m3`).
4. **Tích hợp Đồ thị Tri thức (Hybrid Vector + GraphRAG) & CI/CD Evaluation:** Khai thác quan hệ phân cấp cha–con ICD-10, bệnh đồng mắc (comorbidity), và tự động hóa kiểm thử định kỳ trên bộ 50 ca + 20 ca bệnh nhân thật mỗi khi cập nhật kho tri thức y tế.

---

# CHƯƠNG 7: KẾT LUẬN & TÀI LIỆU THAM KHẢO

## 7.1. Kết luận

Đồ án đã hoàn thành toàn bộ các mục tiêu đặt ra cả về phương diện **học thuật Khai phá Dữ liệu (KDD)** lẫn **kỹ thuật hệ thống AI thực chiến (Advanced Modular RAG)**. Từ tệp danh mục gốc ICD-10 của Bộ Y tế (`DM ICD10-19_8_BYT.xlsx` — 36.694 dòng), hệ thống đã tự trích lọc, làm sạch và chuẩn hóa thành kho tri thức 1.948 mã bệnh / 8.925 semantic chunks, tự cài đặt thành công toàn bộ các giải thuật tìm kiếm đa không gian vector (Okapi BM25, Cosine KNN, RRF, Clinical IDF Reranker, NegEx), bảo vệ an toàn AI qua 3 lớp chống ảo giác đạt **100% Faithfulness**, và chứng minh hiệu quả vượt trội so với Zero-Shot LLM (`M1_no_rag`) lẫn Naive RAG (`M2`) qua 4 tuyến thực nghiệm độc lập. Ứng dụng Web Chat nhiều lượt (Streamlit) vận hành độc lập **100% cục bộ (Offline)** với Ollama `qwen2.5:7b`, đảm bảo an toàn bảo mật dữ liệu y tế và tạo nền tảng vững chắc để mở rộng sang hạ tầng GPU tăng tốc (NVIDIA NIM / vLLM) trong tương lai.

## 7.2. Tài liệu tham khảo

1. **Bộ Y tế Việt Nam – Cục Quản lý Khám, Chữa bệnh**, *Bảng phân loại thống kê quốc tế về bệnh tật và các vấn đề sức khỏe có liên quan phiên bản 10 (ICD-10 Tiếng Việt)*, Quyết định ban hành danh mục chuẩn hóa y tế Việt Nam.
2. **World Health Organization (WHO)**, *International Statistical Classification of Diseases and Related Health Problems, 10th Revision (ICD-10)*, Geneva, Switzerland.
3. **Đặng Thị Thu Hiền, Nguyễn Tu Trung (2020)**, *Giáo trình Khai phá Dữ liệu*, Học viện Công nghệ Bưu chính Viễn thông (PTIT), Hà Nội.
4. **Han, J., Kamber, M., & Pei, J. (2011)**, *Data Mining: Concepts and Techniques* (3rd Edition), Morgan Kaufmann Publishers.
5. **Fayyad, U., Piatetsky-Shapiro, G., & Smyth, P. (1996)**, "From Data Mining to Knowledge Discovery in Databases", *AI Magazine*, 17(3), pp. 37–54.
6. **Salton, G., Wong, A., & Yang, C. S. (1975)**, "A Vector Space Model for Automatic Indexing", *Communications of the ACM*, 18(11), pp. 613–620.
7. **Robertson, S. E., Walker, S., Jones, S., Hancock-Beaulieu, M. M., & Gatford, M. (1994)**, "Okapi at TREC-3", *NIST Special Publication 500-225*, pp. 109–126.
8. **Manning, C. D., Raghavan, P., & Schütze, H. (2008)**, *Introduction to Information Retrieval*, Cambridge University Press.
9. **Cormack, G. V., Clarke, C. L., & Buettcher, S. (2009)**, "Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods", *Proceedings of the 32nd International ACM SIGIR Conference*, pp. 758–759.
10. **Chapman, W. W., Bridewell, W., Hanbury, P., Cooper, G. F., & Buchanan, B. G. (2001)**, "A Simple Algorithm for Identifying Negated Findings and Diseases in Discharge Summaries (NegEx)", *Journal of Biomedical Informatics*, 34(5), pp. 301–310.
11. **Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., et al. (2020)**, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", *Advances in Neural Information Processing Systems (NeurIPS 2020)*, Vol. 33.
12. **Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., et al. (2024)**, "Retrieval-Augmented Generation for Large Language Models: A Survey", *arXiv preprint arXiv:2312.10997*.
13. **Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023)**, "RAGAS: Automated Evaluation of Retrieval Augmented Generation", *Proceedings of EMNLP / EACL Demo*.
14. **Nogueira, R., & Cho, K. (2019)**, "Passage Re-ranking with BERT", *arXiv preprint arXiv:1901.04085*.
15. **Craswell, N. (2009)**, "Mean Reciprocal Rank", *Encyclopedia of Database Systems*, Springer, p. 1703.
16. **Alibaba Qwen Team (2024)**, "Qwen2.5 Technical Report", *arXiv preprint arXiv:2412.15115*.

