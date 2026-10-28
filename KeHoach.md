# TÀI LIỆU THIẾT KẾ HỆ THỐNG VÀ KẾ HOẠCH TRIỂN KHAI BÀI TẬP LỚN
## ĐỀ TÀI: XÂY DỰNG HỆ THỐNG HỖ TRỢ CHẨN ĐOÁN BỆNH BẰNG AI DỰA TRÊN MÔ HÌNH ADVANCED RAG VÀ KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG

* **Học phần:** Khai phá Dữ liệu (Data Mining)
* **Thời gian thực hiện:** 5 tuần (35 ngày)
* **Vai trò kiến trúc:** AI Systems Engineer & Data Mining Specialist
* **Triết lý kiến trúc:** **In-House / Zero-Framework Core Engine** (Tự cài đặt toàn bộ giải thuật toán học từ đầu bằng Python/Numpy; chỉ sử dụng external runtime cho việc nạp trọng số mô hình nền LLM và Embedding).

---

## MỤC LỤC
1. [Tổng quan Kiến trúc Hệ thống & Luồng Dữ liệu Toàn trình](#1-tổng-quan-kiến-trúc-hệ-thống--luồng-dữ-liệu-toàn-trình)
2. [Cơ sở Lý thuyết: Khai phá Dữ liệu trên Không gian Vector Đặc trưng Đa tầng](#2-cơ-sở-lý-thuyết-khai-phá-dữ-liệu-trên-không-gian-vector-đặc-trưng-đa-tầng)
3. [Ma trận Công nghệ, Công cụ & Giải thuật Cốt lõi](#3-ma-trận-công-nghệ-công-cụ--giải-thuật-cốt-lõi)
4. [Lộ trình Triển khai Chi tiết 5 Tuần (Theo từng Bước - Thao tác - Giải thuật - Đầu ra - Test)](#4-lộ-trình-triển-khai-chi-tiết-5-tuần)
   * [Tuần 1: Khai phá Ngữ liệu, Trích xuất Đặc trưng & Xây dựng Testset Chuẩn](#tuần-1-khai-phá-ngữ-liệu-trích-xuất-đặc-trưng--xây-dựng-testset-chuẩn)
   * [Tuần 2: Lập trình Động cơ Sparse BM25 & Dense Vector Store KNN từ Đầu](#tuần-2-lập-trình-động-cơ-sparse-bm25--dense-vector-store-knn-từ-đầu)
   * [Tuần 3: Lập trình Giải thuật Dung hợp RRF, Re-ranking & Pipeline RAG](#tuần-3-lập-trình-giải-thuật-dung-hợp-rrf-re-ranking--pipeline-rag)
   * [Tuần 4: Thực nghiệm Khoa học, Ablation Study & Đo lường Định lượng](#tuần-4-thực-nghiệm-khoa-học-ablation-study--đo-lường-định-lượng)
   * [Tuần 5: Xây dựng Giao diện Demo Tương tác, Soạn thảo Báo cáo & Bảo vệ](#tuần-5-xây-dựng-giao-diện-demo-tương-tác-soạn-thảo-báo-cáo--bảo-vệ)
5. [Thiết kế Quy chuẩn Dữ liệu (Data Schemas & Protocols)](#5-thiết-kế-quy-chuẩn-dữ-liệu-data-schemas--protocols)
6. [Kịch bản Kiểm thử & Tiêu chuẩn Nghiệm thu Toàn diện](#6-kịch-bản-kiểm-thử--tiêu-chuẩn-nghiệm-thu-toàn-diện)
7. [Quản trị Rủi ro Kỹ thuật & Biện pháp Dự phòng](#7-quản-trị-rủi-ro-kỹ-thuật--biện-pháp-dự-phòng)
8. [Cấu trúc Thư mục Dự án Chuẩn hóa (Standard Project Tree)](#8-cấu-trúc-thư-mục-dự-án-chuẩn-hóa-standard-project-tree)

---

## 1. TỔNG QUAN KIẾN TRÚC HỆ THỐNG & LUỒNG DỮ LIỆU TOÀN TRÌNH

Hệ thống được thiết kế theo mô hình **Advanced Modular RAG Pipeline**, tích hợp chặt chẽ quy trình KDD (Knowledge Discovery in Databases):

```mermaid
flowchart TD
    subgraph INGESTION["GIAI ĐOẠN 1: ETL & INDEXING PIPELINE (OFFLINE)"]
        RawDB["Dữ liệu gốc ICD-10 & Triệu chứng<br>(./TaiLieuThamKhao/data)"] --> Synthesizer["Medical Profile Synthesizer<br>(Cấu trúc hóa văn bản bệnh học)"]
        Synthesizer --> RawCorpus["Medical Corpus (Markdown/JSON)"]
        RawCorpus --> Preproc["Preprocessor & Tokenizer<br>(Chuẩn hóa y tế, lọc Stopwords)"]
        Preproc --> Chunker["Semantic Medical Chunker<br>(Phân đoạn ngữ nghĩa có Overlap)"]
        Chunker --> BuildSparse["Xây dựng Inverted Index BM25<br>(Từ điển thuật ngữ & tần suất TF-IDF)"]
        Chunker --> BuildDense["Batch Vectorization<br>(Mô hình nhúng Local In-Process ./models)"]
        BuildDense --> VectorStore["Lưu trữ Vector Store nhị phân<br>(Ma trận Matrix.npy + Metadata.json)"]
        BuildSparse --> SparseStore["Lưu trữ BM25 Index<br>(Inverted_index.json)"]
    end

    subgraph INFERENCE["GIAI ĐOẠN 2: ADVANCED RAG INFERENCE PIPELINE (ONLINE)"]
        PatientInput["Bệnh nhân nhập mô tả triệu chứng<br>(Ngôn ngữ tự nhiên đời thường)"] --> QueryPreproc["Tiền xử lý Truy vấn & Mở rộng<br>(Query Rewriting & Term Extraction)"]
        
        QueryPreproc --> SearchBM25["1. Sparse Search (BM25)<br>Khớp chính xác mã bệnh & từ hiếm"]
        QueryPreproc --> SearchDense["2. Dense Search (Cosine KNN)<br>Khớp ngữ nghĩa toàn diện"]
        
        SparseStore -.-> SearchBM25
        VectorStore -.-> SearchDense
        
        SearchBM25 --> TopK_Sparse["Top 20 Sparse Candidates"]
        SearchDense --> TopK_Dense["Top 20 Dense Candidates"]
        
        TopK_Sparse --> RRF["3. Reciprocal Rank Fusion (RRF)<br>Hợp nhất không gian thứ hạng"]
        TopK_Dense --> RRF
        
        RRF --> TopCandidates["Top 15 Ung Vien Hop Nhat"]
        TopCandidates --> Reranker["4. Cross-Encoder Reranker<br>Phân hạng mức độ tương đồng sâu"]
        Reranker --> TopEvidence["Top 3 Đoạn Bằng Chứng Tinh Hoa"]
        
        TopEvidence --> PromptEngine["5. Context-Constrained Prompt Assembly<br>(Ngữ cảnh + Ràng buộc lâm sàng)"]
        PromptEngine --> LLMEngine["6. LLM Generation (Local Ollama)<br>Suy luận chẩn đoán kèm trích dẫn"]
        LLMEngine --> DiagnosticResult["KẾT QUẢ CHẨN ĐOÁN:<br>- Mã ICD-10 + Tên bệnh<br>- % Độ tin cậy<br>- Bằng chứng trích dẫn (Citations)<br>- Cảnh báo y tế (Disclaimer)"]
    end

    subgraph BENCHMARK["GIAI ĐOẠN 3: EVALUATION & AUDIT"]
        DiagnosticResult --> EvalSuite["Evaluator Engine<br>(Top-1 Acc, Top-3 Recall, MRR, Faithfulness)"]
    end
```

---

## 2. CƠ SỞ LÝ THUYẾT: KHAI PHÁ DỮ LIỆU TRÊN KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG

Đồ án ứng dụng phương pháp tiếp cận **Đa không gian vector (Multi-Vector Space Representation)** để khai thác triệt để cả đặc trưng thưa (Sparse), đặc trưng dày (Dense) và đặc trưng lâm sàng:

### 2.1. Không gian Vector Đặc trưng Thưa (Sparse Feature Vector - BM25)
* **Định nghĩa:** Mỗi đoạn văn bản y khoa $D$ và câu truy vấn $Q$ được biểu diễn dưới dạng vector trọng số trong không gian từ vựng y học $\mathcal{V}$ ($|\mathcal{V}| \approx 10^4$ chiều).
* **Mô hình toán học (Okapi BM25):**
  $$\text{Score}_{\text{BM25}}(D, Q) = \sum_{q \in Q \cap D} \text{IDF}(q) \cdot \frac{f(q, D) \cdot (k_1 + 1)}{f(q, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$
  Trong đó:
  * $f(q, D)$: Tần số xuất hiện của từ/triệu chứng $q$ trong tài liệu $D$.
  * $|D|$ và $\text{avgdl}$: Độ dài tài liệu $D$ và độ dài trung bình của toàn bộ kho ngữ liệu.
  * $k_1 = 1.5, b = 0.75$: Các siêu tham số hiệu chỉnh mức bão hòa tần số từ và độ dài tài liệu.
  * $\text{IDF}(q) = \ln \left(\frac{N - n(q) + 0.5}{n(q) + 0.5} + 1\right)$ với $N$ là tổng số tài liệu và $n(q)$ là số tài liệu chứa từ $q$.
* **Vai trò:** Đảm bảo độ nhạy tuyệt đối với các thuật ngữ định danh duy nhất (Unique identifiers) như mã ICD-10 (`J09`, `I10`), tên kháng sinh, hoặc triệu chứng đặc hiệu hiếm gặp.

### 2.2. Không gian Vector Đặc trưng Dày (Dense Semantic Embedding Vector)
* **Định nghĩa:** Biến đổi văn bản thành vector liên tục trong không gian tiềm ẩn $\mathbb{R}^d$ ($d = 1024$ chiều với `BAAI/bge-m3`):
  $$\vec{v} = \mathcal{E}(D) \in \mathbb{R}^{1024}, \quad \vec{u} = \mathcal{E}(Q) \in \mathbb{R}^{1024}$$
* **Hàm đo khoảng cách ngữ nghĩa (Cosine Similarity Metric):**
  $$\text{Sim}_{\text{Cosine}}(\vec{u}, \vec{v}) = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|_2 \cdot \|\vec{v}\|_2} = \frac{\sum_{i=1}^{1024} u_i v_i}{\sqrt{\sum_{i=1}^{1024} u_i^2} \sqrt{\sum_{i=1}^{1024} v_i^2}}$$
* **Vai trò:** Xử lý triệt để bài toán đồng nghĩa (Synonyms) và diễn giải tự nhiên (Paraphrasing) khi người bệnh mô tả triệu chứng bằng văn phong đời thường.

### 2.3. Không gian Vector Đặc trưng Lâm sàng (Clinical Symptom-Weight Vectors)
* **Định nghĩa:** Dựa trên tập hợp $M$ triệu chứng đã chuẩn hóa từ Bộ Y tế, mỗi bệnh $k$ được biểu diễn bởi một vector trọng số xác suất lâm sàng:
  $$\vec{S}_k = [w_{k1}, w_{k2}, \dots, w_{kM}]^T \in [0, 1]^M$$
* **Vai trò:** Cung cấp thông tin tiền nghiệm (Prior clinical probability) giúp kiểm định tính logic của chẩn đoán.

### 2.4. Giải thuật Dung hợp Thứ hạng (Reciprocal Rank Fusion - RRF)
Để kết hợp hai không gian vector có thang điểm khác biệt hoàn toàn (BM25 là điểm thực không bị chặn, Cosine là đoạn $[-1, 1]$), hệ thống sử dụng thuật toán dung hợp không phụ thuộc thang điểm RRF:
$$\text{Score}_{\text{RRF}}(d) = \sum_{m \in \{\text{BM25}, \text{Dense}\}} \frac{1}{k + r_m(d)}$$
Với $r_m(d)$ là thứ hạng của tài liệu $d$ trong danh sách trả về của phương pháp $m$, tham số làm mượt thực nghiệm chọn $k = 60$.

---

## 3. MA TRẬN CÔNG NGHỆ, CÔNG CỤ & GIẢI THUẬT CỐT LÕI

| Phân hệ chức năng | Thành phần kỹ thuật | Phương thức cài đặt | Công nghệ / Giao diện | Lý do kiến trúc & Ưu thế |
| :--- | :--- | :--- | :--- | :--- |
| **ETL & Data Synthesis** | Tiền xử lý & Cấu trúc hóa | Tự viết 100% | Python standard library, Regex | Chuyển đổi dữ liệu bảng thành hồ sơ bệnh học dạng văn bản có cấu trúc. |
| **Text Preprocessing** | Chuẩn hóa, Tokenizer, Stopwords | Tự viết 100% | Python, Unicode normalization | Kiểm soát từ điển đồng nghĩa y tế, loại bỏ nhiễu ngữ pháp tiếng Việt. |
| **Chunking Engine** | Semantic Sliding Chunker | Tự viết 100% | Python pure logic | Cắt đoạn theo tiêu đề mục bệnh học (Triệu chứng, Biến chứng, Điều trị) kèm Overlap. |
| **Sparse Vector Engine** | Okapi BM25 Indexer & Searcher | Tự viết 100% | `InvertedIndex` dictionary, Math | Tối ưu hóa tính điểm từ khóa y khoa mà không dùng thư viện ngoài. |
| **Dense Vector Engine** | Vector Store & Cosine KNN | Tự viết 100% | `numpy` vectorized matrix ops | Lưu trữ file nhị phân `.npy`, quét ma trận vector siêu tốc qua phép nhân vô hướng. |
| **Embedding Generation** | Trích xuất Vector Đặc trưng | Local Python In-Process | `models/` + `sentence-transformers` | 100% Offline, nạp trực tiếp mô hình nhúng từ ổ cứng nội bộ của dự án, độc lập tuyệt đối. |
| **Hybrid Rank Fusion** | Thuật toán RRF | Tự viết 100% | Python math logic | Dung hợp hai không gian tìm kiếm độc lập, loại bỏ độ lệch điểm số (Score bias). |
| **Post-Retrieval Reranker**| Cross-Encoder Scoring | Tự viết logic | Local Cross-Encoder inference | Tái xếp hạng ngữ nghĩa sâu mức độ tương tác câu hỏi - đoạn trích. |
| **LLM Inference** | Sinh chẩn đoán & Trích dẫn | Local Service qua HTTP | Local Ollama: `qwen2.5:7b` (đã cài đặt) | Chạy 100% Offline trên máy tính, bảo mật y tế tuyệt đối, năng lực suy luận y khoa xuất sắc. |
| **Evaluation Suite** | Bộ đo lường định lượng | Tự viết 100% | Python mathematical formulas | Tự tính Top-K Accuracy, MRR, HitRate, Context Precision/Recall (Không phụ thuộc RAGAS).|
| **Interactive UI** | Web Dashboard | Tối giản | `streamlit` | Giao diện tương tác 2 cột: Chat lâm sàng & Bằng chứng trích dẫn y khoa. |

---

## 4. LỘ TRÌNH TRIỂN KHAI CHI TIẾT 5 TUẦN

---

### TUẦN 1: KHAI PHÁ NGỮ LIỆU, TRÍCH XUẤT ĐẶC TRƯNG & XÂY DỰNG TESTSET CHUẨN
* **Khoảng thời gian:** Ngày 1 – Ngày 7
* **Mục tiêu kỹ thuật:** Xây dựng hoàn chỉnh kho dữ liệu bệnh học có cấu trúc chuẩn văn bản (Corpus), bộ tiền xử lý ngôn ngữ tiếng Việt y học và tập dữ liệu kiểm thử vàng (Golden Testset 50 ca lâm sàng).

#### Chi tiết các bước thực hiện:
* **Bước 1.1: Khai phá & Cấu trúc hóa Dữ liệu (Data Synthesis Pipeline):**
  * *Thao tác:* Viết script `tools/synthesize_corpus.py` đọc dữ liệu thô từ `./TaiLieuThamKhao/data/cac_nut_benh.csv` (5.724 bệnh) và `./TaiLieuThamKhao/data/quan_he_trieu_chung.csv` (6.286 liên kết). 
  * *Thuật toán gom cụm:* Gom nhóm toàn bộ triệu chứng theo `Ma_ICD10`, trích xuất trọng số liên kết $w \in [0, 1]$, kết nối với tên chương trong `icd10_cac_chuong_goc.csv`.
  * *Tổng hợp văn bản:* Sinh các file hồ sơ bệnh học Markdown theo định dạng chuẩn hóa (xem Mục 5).
* **Bước 1.2: Xây dựng Module Tiền xử lý Ngôn ngữ Y tế (`src/preprocessor.py`):**
  * *Thao tác:* Cài đặt lớp `MedicalPreprocessor`. Chuẩn hóa Unicode dựng sẵn (NFC), chuyển chữ thường, loại bỏ ký tự rác, bảo toàn mã ICD-10 dạng Regex `[A-Z][0-9]{2}(\.[0-9]+)?`.
  * *Xử lý từ đồng nghĩa:* Xây dựng từ điển ánh xạ từ ngữ đời thường sang danh từ giải phẫu y khoa (ví dụ: *nhức đầu $\rightarrow$ đau đầu; khó thở khi nằm $\rightarrow$ khó thở kịch phát*).
* **Bước 1.3: Xây dựng Bộ Phân đoạn Ngữ nghĩa (`src/chunker.py`):**
  * *Thao tác:* Cài đặt lớp `MedicalSemanticChunker`. Cắt văn bản theo từng khối ngữ nghĩa: *Định nghĩa - Triệu chứng - Nguy cơ - Hướng xử trí*. 
  * *Sliding Window:* Áp dụng cửa sổ trượt $W = 512$ ký tự, độ gối đầu $Overlap = 64$ ký tự, bảo toàn ngữ cảnh liền mạch.
* **Bước 1.4: Xây dựng Golden Testset 50 Ca Lâm sàng (`data/test_dataset_50.json`):**
  * *Thao tác:* Kế thừa 25 ca từ `./TaiLieuThamKhao/evaluation/test_dataset.json`, soạn thảo bổ sung 25 ca mới phủ đều 5 nhóm bệnh trọng điểm (Hô hấp, Tiêu hóa, Tim mạch, Máu, Ngoại sinh), mỗi ca có: `id`, `category`, `question`, `symptoms`, `expected_disease_id`, `expected_disease_name`, `ground_truth`.

#### Đầu ra (Deliverables):
1. `src/preprocessor.py`
2. `src/chunker.py`
3. `tools/synthesize_corpus.py`
4. `data/corpus/` (Chứa hàng ngàn file Markdown bệnh học đã cấu trúc hóa)
5. `data/test_dataset_50.json`

#### Kiểm thử & Nghiệm thu Tuần 1:
* **Unit Test `tests/test_preprocessor.py`:** Kiểm thử 20 trường hợp biên tiếng Việt (có dấu, không dấu, ký tự lạ, từ đồng nghĩa). Đạt 100% pass.
* **Corpus Validation:** Đảm bảo 100% bệnh có trong `cac_nut_benh.csv` đều được tổng hợp thành công vào `data/corpus/`, không bị lỗi font encoding UTF-8.

---

### TUẦN 2: LẬP TRÌNH ĐỘNG CƠ SPARSE BM25 & DENSE VECTOR STORE KNN TỪ ĐẦU
* **Khoảng thời gian:** Ngày 8 – Ngày 14
* **Mục tiêu kỹ thuật:** Tự lập trình 100% hai bộ máy truy xuất thông tin độc lập: Động cơ chỉ mục ngược Okapi BM25 và Động cơ lưu trữ & tìm kiếm vector Cosine KNN.

#### Chi tiết các bước thực hiện:
* **Bước 2.1: Tự lập trình Động cơ Okapi BM25 (`src/bm25.py`):**
  * *Thao tác:* Xây dựng lớp `InHouseBM25`.
  * *Cấu trúc dữ liệu:* Xây dựng bảng chỉ mục ngược (Inverted Index) ánh xạ `term -> {doc_id: term_frequency}`. Lưu mảng độ dài tài liệu $doc\_lengths$ và tính độ dài trung bình $avgdl$.
  * *Tính toán toán học:* Lập trình trực tiếp công thức tính $IDF$ và hàm tính điểm $\text{Score}_{\text{BM25}}(D, Q)$. Hỗ trợ serialize lưu ra file `data/index/bm25_index.json`.
* **Bước 2.2: Tự lập trình Kho lưu trữ Vector & Thuật toán Cosine KNN (`src/vector_store.py`):**
  * *Thao tác:* Xây dựng lớp `PureVectorStore`.
  * *Lưu trữ:* Tách biệt 2 thành phần: Ma trận vector kích thước $N \times 1024$ lưu dưới dạng `embeddings.npy` (dùng thư viện `numpy` thuần để tối ưu tốc độ tính toán) và mảng metadata lưu trong `metadata.json`.
  * *Giải thuật Cosine KNN:* Viết hàm `search_knn(query_vector, top_k)` sử dụng phép nhân ma trận (Matrix-Vector dot product) được chuẩn hóa L2 norm:
    $$\vec{S} = \frac{M \cdot \vec{q}}{\|M\|_2 \|\vec{q}\|_2}$$
    Sắp xếp chọn $Top\_K$ vị trí có điểm tích vô hướng cực đại bằng thuật toán `np.argsort()`.
* **Bước 2.3: Viết Module Vector hóa Dữ liệu Nội bộ (`src/embedder.py`):**
  * *Thao tác:* Cài đặt lớp `LocalEmbedder` nạp trực tiếp file trọng số mô hình nhúng (ví dụ `bkai-foundation-models/vietnamese-bi-encoder` hoặc `bge-m3`) được lưu cục bộ trong thư mục `./models/`. Sử dụng `sentence-transformers` chạy 100% offline nội bộ trong Python để tính toán vector đặc trưng cho toàn bộ kho ngữ liệu và nạp vào `PureVectorStore`. Không phụ thuộc vào API mạng hay phần mềm nền nào.
* **Bước 2.4: Xây dựng Pipeline Naive RAG (Mô hình Đối chứng Baseline):**
  * *Thao tác:* Viết `src/naive_rag.py` thực hiện luồng: *Câu hỏi $\rightarrow$ Vector Search Top 5 $\rightarrow$ Nạp trực tiếp vào Local Ollama qwen2.5:7b*. Đo lường độ trễ và tỷ lệ lỗi để làm mốc so sánh.

#### Đầu ra (Deliverables):
1. `src/bm25.py`
2. `src/vector_store.py`
3. `src/embedder.py` & thư mục `models/` (Trọng số mô hình nhúng nội bộ)
4. `src/naive_rag.py`
5. `data/index/bm25_index.json`
6. `data/index/embeddings.npy` & `data/index/metadata.json`

#### Kiểm thử & Nghiệm thu Tuần 2:
* **Unit Test `tests/test_retrievers.py`:**
  * Test BM25: Nhập truy vấn `"J09"` hoặc `"Cúm"` $\rightarrow$ Đảm bảo chunk chứa bệnh cúm đứng Top 1.
  * Test Vector Store: Nhập vector ngẫu nhiên $\rightarrow$ Kiểm tra thời gian quét ma trận trên 5.000 vector phải $< 15$ mili-giây trên CPU.

---

### TUẦN 3: LẬP TRÌNH GIẢI THUẬT DUNG HỢP RRF, RE-RANKING & PIPELINE RAG
* **Khoảng thời gian:** Ngày 15 – Ngày 21
* **Mục tiêu kỹ thuật:** Tự lập trình giải thuật Reciprocal Rank Fusion (RRF), tích hợp Cross-Encoder Reranker và hoàn thiện chuỗi điều phối Advanced RAG có trích dẫn nguồn.

#### Chi tiết các bước thực hiện:
* **Bước 3.1: Lập trình Giải thuật Dung hợp Thứ hạng (`src/hybrid_fusion.py`):**
  * *Thao tác:* Xây dựng hàm `reciprocal_rank_fusion(sparse_results, dense_results, k=60, top_n=20)`.
  * *Cơ chế:* Nhận 2 danh sách xếp hạng có kèm ID văn bản. Tính điểm tổng hợp RRF:
    $$\text{RRF\_Score}(d) = \frac{1}{60 + \text{rank}_{\text{BM25}}(d)} + \frac{1}{60 + \text{rank}_{\text{Dense}}(d)}$$
    Sắp xếp lại toàn bộ danh sách hợp nhất và trả về Top 20 ứng viên tiềm năng nhất.
* **Bước 3.2: Lập trình Bộ lọc Tái phân hạng Ngữ nghĩa Sâu (`src/reranker.py`):**
  * *Thao tác:* Xây dựng lớp `CrossEncoderReranker`. Chấm điểm cặp `(Query, Candidate_Document)` thông qua mô hình phân hạng chuyên dụng (`bge-reranker-v2-m3` hoặc LLM zero-shot judge). Lọc từ Top 20 xuống đúng **Top 3 đoạn văn bản tinh hoa nhất (Top Evidence)**.
* **Bước 3.3: Lập trình Khung Prompt Chuẩn Y khoa (`src/prompt_builder.py`):**
  * *Thao tác:* Thiết kế kỹ thuật Prompt Chaining với các ràng buộc y tế nghiêm ngặt:
    * *Ràng buộc 1:* Bắt buộc chỉ sử dụng thông tin trong phần `=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===`.
    * *Ràng buộc 2:* Phải định dạng câu trả lời gồm: Mã ICD-10, Tên bệnh, Phân tích triệu chứng khớp và **Trích dẫn nguyên văn đoạn chứng minh (Citation)**.
    * *Ràng buộc 3:* Nếu triệu chứng không đủ để kết luận, phải nêu danh sách nghi ngờ kèm câu hỏi sàng lọc tiếp theo.
* **Bước 3.4: Lập trình Điều phối Viên Advanced RAG (`src/rag_pipeline.py`):**
  * *Thao tác:* Kết nối toàn bộ các mắt xích: *Tiền xử lý $\rightarrow$ Hybrid Retrieval $\rightarrow$ RRF Fusion $\rightarrow$ Reranker $\rightarrow$ Context Assembly $\rightarrow$ LLM Inference qua HTTP request*.

#### Đầu ra (Deliverables):
1. `src/hybrid_fusion.py`
2. `src/reranker.py`
3. `src/prompt_builder.py`
4. `src/llm_client.py`
5. `src/rag_pipeline.py`

#### Kiểm thử & Nghiệm thu Tuần 3:
* **Integration Test `tests/test_pipeline.py`:** Thử nghiệm với 5 ca bệnh phức tạp có triệu chứng trùng lặp (ví dụ: Viêm phế quản vs Viêm phổi). Đảm bảo pipeline hoạt động ổn định, trích xuất đúng nguồn và thời gian phản hồi toàn trình $\le 4.5$ giây.

---

### TUẦN 4: THỰC NGHIỆM KHOA HỌC, ABLATION STUDY & ĐO LƯỜNG ĐỊNH LƯỢNG
* **Khoảng thời gian:** Ngày 22 – Ngày 28
* **Mục tiêu kỹ thuật:** Chạy toàn diện bài kiểm tra trên bộ Golden Testset 50 ca bệnh, thực hiện nghiên cứu bóc tách (Ablation Study) qua 4 cấu hình và xuất bảng số liệu khoa học chứng minh hiệu quả.

#### Chi tiết các bước thực hiện:
* **Bước 4.1: Tự lập trình Bộ Đo lường Đánh giá (`src/evaluator.py`):**
  * *Thao tác:* Viết mã nguồn tính toán trực tiếp các độ đo khoa học:
    * **Top-1 Accuracy:** Tỷ lệ mã bệnh dự đoán ở vị trí số 1 trùng khớp hoàn toàn với Ground Truth ICD-10:
      $$\text{Acc@1} = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(\hat{y}_{i, 1} == y_i)$$
    * **Top-3 Recall (HitRate@3):** Tỷ lệ mã bệnh đúng nằm trong Top 3 chẩn đoán:
      $$\text{Recall@3} = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(y_i \in \{\hat{y}_{i, 1}, \hat{y}_{i, 2}, \hat{y}_{i, 3}\})$$
    * **Mean Reciprocal Rank (MRR):**
      $$\text{MRR} = \frac{1}{N} \sum_{i=1}^N \frac{1}{\text{rank}_i}$$
    * **Faithfulness Metric (Độ trung thực):** Kiểm tra tỷ lệ các tuyên bố chẩn đoán của AI có căn cứ thực tế trong Context trích xuất, phát hiện hiện tượng Hallucination.
* **Bước 4.2: Triển khai Kịch bản Ablation Study (Nghiên cứu Bóc tách):**
  * *Thao tác:* Chạy bài kiểm thử tự động trên 50 ca bệnh lâm sàng lần lượt qua 4 cấu hình:
    1. *Cấu hình M1:* LLM Không dùng RAG (No-RAG Zero-Shot Baseline).
    2. *Cấu hình M2:* Naive RAG (Chỉ dùng Dense Vector Search Top-3).
    3. *Cấu hình M3:* Hybrid RAG (Dense Vector + Sparse BM25 + RRF, không Reranker).
    4. *Cấu hình M4 (Đề xuất của Nhóm):* Full Advanced RAG (Hybrid + RRF + Cross-Encoder Reranker + Citations).
* **Bước 4.3: Phân tích Thống kê & Trực quan hóa Biểu đồ:**
  * *Thao tác:* Viết script `tools/plot_results.py` sinh các biểu đồ so sánh: Biểu đồ cột thể hiện Acc@1/Recall@3, biểu đồ nhiệt (Heatmap) thể hiện độ chính xác theo 5 nhóm bệnh lý, bảng thời gian trễ.

#### Đầu ra (Deliverables):
1. `src/evaluator.py`
2. `tools/run_ablation_study.py`
3. `tools/plot_results.py`
4. `evaluation/ablation_benchmark_results.csv`
5. `assets/charts/accuracy_comparison.png`
6. `assets/charts/latency_analysis.png`

#### Kiểm thử & Nghiệm thu Tuần 4:
* **Audit số liệu:** Đảm bảo toàn bộ 50 ca test đều có log truy vết chi tiết (Input, Retrieved Chunks, RRF Scores, Final Response, Exact Match boolean). Số liệu phải có tính lặp lại (Reproducible).

---

### TUẦN 5: XÂY DỰNG GIAO DIỆN DEMO TƯƠNG TÁC, SOẠN THẢO BÁO CÁO & BẢO VỆ
* **Khoảng thời gian:** Ngày 29 – Ngày 35
* **Mục tiêu kỹ thuật:** Triển khai ứng dụng Web Dashboard Demo trực quan hóa toàn bộ quy trình RAG, hoàn thành quyển Báo cáo BTL chuẩn học thuật và Slide thuyết trình.

#### Chi tiết các bước thực hiện:
* **Bước 5.1: Xây dựng Giao diện Web Dashboard (`app.py`):**
  * *Thao tác:* Sử dụng `streamlit` xây dựng giao diện chuyên nghiệp:
    * *Phân vùng 1 (Khám bệnh):* Khung nhập liệu triệu chứng bằng ngôn ngữ tự nhiên, nút chọn nhanh các ca bệnh mẫu trong testset.
    * *Phân vùng 2 (Chẩn đoán & Lập luận):* Hiển thị kết luận bệnh, mã ICD-10 chuẩn, thanh tiến trình % độ tin cậy và lý do phân tích của AI.
    * *Phân vùng 3 (Source Inspector - Soi nguồn tri thức):* Accordion mở rộng cho phép giảng viên xem trực tiếp các đoạn trích dẫn tài liệu gốc của Bộ Y tế kèm điểm số tương đồng Cosine/BM25/RRF.
    * *Cảnh báo an toàn y tế:* Banner Disclaimer tuân thủ nguyên tắc Responsible AI.
* **Bước 5.2: Soạn thảo Báo cáo Bài tập lớn Toàn diện:**
  * *Thao tác:* Viết báo cáo khoa học theo cấu trúc chuẩn:
    * *Chương 1:* Giới thiệu bài toán Khai phá Dữ liệu Y tế & Mục tiêu đề tài.
    * *Chương 2:* Cơ sở lý thuyết Không gian Vector Đặc trưng Đa tầng (Sparse, Dense, RRF).
    * *Chương 3:* Thu thập, tiền xử lý và cấu trúc hóa dữ liệu ICD-10 Bộ Y tế.
    * *Chương 4:* Thiết kế kiến trúc và giải thuật tự lập trình (From Scratch).
    * *Chương 5:* Kết quả thực nghiệm đối sánh (Ablation Study) & Thảo luận học thuật.
    * *Chương 6:* Kết luận, hạn chế kỹ thuật và hướng mở rộng.
* **Bước 5.3: Hoàn thiện Bộ Slide Thuyết trình & Diễn tập Bảo vệ:**
  * *Thao tác:* Thiết kế Slide trình bày súc tích (15 - 20 slides), tập trung làm nổi bật: Vấn đề $\rightarrow$ Giải pháp tự code thuật toán $\rightarrow$ Bảng đối sánh chứng minh sự vượt trội $\rightarrow$ Live Demo. Quay sẵn 1 video demo chất lượng cao để dự phòng rủi ro kỹ thuật.

#### Đầu ra (Deliverables):
1. `app.py` (Ứng dụng Web hoàn chỉnh chạy lệnh `streamlit run app.py`)
2. `docs/BaoCao_BTL_KhaiPhaDuLieu_RAG.docx` / `.pdf`
3. `docs/Slide_ThuyetTrinh_BaoVe.pptx`
4. `assets/demo_backup_video.mp4`

---

## 5. THIẾT KẾ QUY CHUẨN DỮ LIỆU (DATA SCHEMAS & PROTOCOLS)

### 5.1. Quy chuẩn Hồ sơ Bệnh học Văn bản (`data/corpus/{disease_id}.md`)
```markdown
# BỆNH HỌC: [Tên bệnh tiếng Việt chuẩn Bộ Y tế]
- Mã ICD-10: [Mã bệnh, ví dụ: J09]
- Chương bệnh: [Tên chương y khoa, ví dụ: Chương X - Bệnh hệ hô hấp]

## TRIỆU CHỨNG LÂM SÀNG ĐẶC TRƯNG
- [Tên triệu chứng 1] (Trọng số liên kết: 0.90)
- [Tên triệu chứng 2] (Trọng số liên kết: 0.85)
- [Tên triệu chứng 3] (Trọng số liên kết: 0.70)

## MÔ TẢ BỆNH CẢNH & NGUY CƠ
Bệnh nhân khởi phát với các triệu chứng lâm sàng rõ rệt... Cần chú ý phân biệt với các bệnh cùng nhóm...
```

### 5.2. Quy chuẩn Tập Kiểm thử Lâm sàng (`data/test_dataset_50.json`)
```json
[
  {
    "id": "TC01",
    "category": "J",
    "question": "Tôi bị sốt cao đột ngột, đau mỏi cơ khớp, đau đầu, hắt hơi sổ mũi và ho khan. Tôi có thể bị bệnh gì?",
    "symptoms": [
      "Sốt cao đột ngột",
      "Đau mỏi cơ khớp",
      "Đau đầu",
      "Hắt hơi sổ mũi",
      "Ho khan"
    ],
    "expected_disease_id": "J09",
    "expected_disease_name": "Cúm do virus đã được định danh",
    "ground_truth": "Dựa trên các triệu chứng sốt cao đột ngột, đau mỏi cơ khớp, đau đầu, hắt hơi sổ mũi và ho khan, bệnh nhân có khả năng cao bị Cúm (mã ICD-10: J09)..."
  }
]
```

### 5.3. Quy chuẩn Kết quả Lưu vết Thực nghiệm (`evaluation/ablation_benchmark_results.csv`)
Các trường dữ liệu bắt buộc:
`test_id, model_config, query, expected_id, predicted_id, is_top1_match, is_top3_match, rrf_score, response_time_sec, faithfulness_score`

---

## 6. KỊCH BẢN KIỂM THỬ & TIÊU CHUẨN NGHIỆM THU TOÀN DIỆN

Hệ thống chỉ được coi là hoàn thiện khi thỏa mãn toàn bộ các ngưỡng kỹ thuật sau:

| Tiêu chuẩn Kiểm định | Phương pháp Kiểm thử | Ngưỡng Nghiệm thu Bắt buộc |
| :--- | :--- | :---: |
| **Tính chính xác Top-1 (Acc@1)** | Đối chiếu kết quả dự đoán với mã ICD-10 kỳ vọng trên 50 ca test. | $\ge \mathbf{82.0\%}$ |
| **Độ bao phủ Top-3 (Recall@3)** | Mã bệnh kỳ vọng nằm trong danh sách Top 3 gợi ý. | $\ge \mathbf{94.0\%}$ |
| **Chỉ số MRR (Mean Reciprocal Rank)**| Đánh giá vị trí trung bình của kết quả đúng. | $\ge \mathbf{0.86}$ |
| **Độ trung thực ngữ cảnh (Faithfulness)**| Tỷ lệ phát biểu y khoa có bằng chứng trích dẫn trong văn bản nguồn. | $\ge \mathbf{90.0\%}$ |
| **Thời gian phản hồi toàn trình (Latency)**| Đo lường từ lúc ấn Enter đến khi sinh xong câu trả lời chẩn đoán. | $\le \mathbf{4.5\text{ giây}}$ |
| **Độ ổn định hệ thống (Reliability)**| Chạy tự động liên tục toàn bộ 50 ca kiểm thử. | **100% không crash / không văng lỗi** |

---

## 7. QUẢN TRỊ RỦI RO KỸ THUẬT & BIỆN PHÁP DỰ PHÒNG

| Rủi ro Kỹ thuật Tiềm ẩn | Mức độ | Hậu quả tiềm tàng | Biện pháp Kỹ thuật Kiểm soát & Dự phòng |
| :--- | :---: | :--- | :--- |
| **Trùng lặp triệu chứng giữa các bệnh (Sốt, Mệt mỏi, Đau đầu)** | **Cao** | Thuật toán vector đưa ra nhiều bệnh có điểm số xấp xỉ nhau, gây sai lệch Top-1. | **Giải pháp:** Tích hợp mô hình *Cross-Encoder Reranker* ở chặng hậu truy xuất để phân tích tương tác sâu giữa toàn bộ tổ hợp triệu chứng thay vì xét riêng lẻ từng từ. |
| **Hạn chế tài nguyên phần cứng (VRAM/RAM máy cá nhân yếu)** | **Trung bình** | Không chạy nổi mô hình LLM lớn, gây đơ máy hoặc tràn RAM khi tính toán. | **Giải pháp:**<br>1. Dùng mô hình lượng tử hóa 4-bit (`Qwen2.5:7b-instruct-q4_K_M`) qua Ollama tiêu tốn $< 5\text{GB RAM}$.<br>2. Dự phòng sẵn script gọi Gemini 1.5 Flash API miễn phí qua HTTP request nếu máy tính quá tải. |
| **Ảo giác thông tin y tế (Hallucination)** | **Cao** | AI tự ý bịa đặt tên thuốc, liều lượng hoặc chẩn đoán không có căn cứ. | **Giải pháp:** Sử dụng *Strict System Prompting* khóa chặt không gian sinh lời của LLM; bắt buộc trích dẫn số dòng và tên file văn bản nguồn làm bằng chứng đối chiếu. |
| **Rủi ro mạng Internet khi bảo vệ trực tiếp** | **Trung bình** | Mạng phòng thi yếu hoặc đứt kết nối làm hỏng phần live demo. | **Giải pháp:** Toàn bộ hệ thống được thiết kế chạy **100% Offline cục bộ** (Local Ollama + Local Vector Store nhị phân). Chuẩn bị sẵn 1 video demo chất lượng cao để chiếu ngay nếu có sự cố. |

---

## 8. CẤU TRÚC THƯ MỤC DỰ ÁN CHUẨN HÓA (STANDARD PROJECT TREE)

```text
KhaiPhaDuLieu/
├── .venv/                          # Môi trường ảo Python
├── data/
│   ├── corpus/                     # Kho văn bản bệnh học Markdown đã cấu trúc hóa
│   ├── index/                      # Chỉ mục tìm kiếm tự xây dựng (In-House)
│   │   ├── bm25_index.json         # Bảng chỉ mục ngược Inverted Index Okapi BM25
│   │   ├── embeddings.npy          # Ma trận vector đặc trưng nhị phân (Numpy)
│   │   └── metadata.json           # Danh mục metadata tương ứng với vector
│   └── test_dataset_50.json        # 50 ca kiểm thử lâm sàng chuẩn có ground truth
├── models/                         # Thư mục lưu cache trọng số mô hình nhúng (ignore trên git)
├── src/                            # Toàn bộ mã nguồn cốt lõi (Tự cài đặt 100%)
│   ├── preprocessor.py             # Tiền xử lý, chuẩn hóa từ đồng nghĩa y tế
│   ├── chunker.py                  # Semantic Chunking phân đoạn bệnh học
│   ├── bm25.py                     # Thuật toán Okapi BM25 tự viết từ công thức toán
│   ├── vector_store.py             # Kho lưu trữ và thuật toán Cosine KNN thuần Numpy
│   ├── embedder.py                 # Nạp mô hình nhúng local in-process
│   ├── hybrid_fusion.py            # Thuật toán Reciprocal Rank Fusion (RRF)
│   ├── reranker.py                 # Cross-Encoder Reranker tinh lọc ngữ cảnh
│   ├── prompt_builder.py           # Khung Prompt ràng buộc y khoa & trích dẫn nguồn
│   ├── llm_client.py               # Client giao tiếp Local Ollama (qwen2.5:7b)
│   ├── rag_pipeline.py             # Điều phối viên toàn bộ Advanced RAG Pipeline
│   └── evaluator.py                # Tính toán Top-K, MRR, Faithfulness
├── tools/                          # Các kịch bản tự động hóa và hỗ trợ
│   ├── synthesize_corpus.py        # ETL tổng hợp dữ liệu ban đầu thành Markdown
│   ├── run_ablation_study.py       # Chạy kiểm thử tự động 4 cấu hình RAG
│   └── plot_results.py             # Vẽ đồ thị và biểu đồ nhiệt báo cáo
├── tests/                          # Bộ kiểm thử đơn vị và tích hợp (Unit & Integration Tests)
│   ├── test_preprocessor.py        # Kiểm thử tiền xử lý ngôn ngữ
│   ├── test_retrievers.py          # Kiểm thử độc lập BM25 và Vector KNN
│   └── test_pipeline.py            # Kiểm thử toàn trình end-to-end RAG
├── evaluation/                     # Kết quả thực nghiệm và lưu vết
│   └── ablation_benchmark_results.csv # Bảng số liệu lưu vết chi tiết 50 ca
├── docs/                           # Tài liệu học thuật và báo cáo
│   ├── BaoCao_BTL_KhaiPhaDuLieu_RAG.docx
│   └── Slide_ThuyetTrinh_BaoVe.pptx
├── assets/                         # Hình ảnh biểu đồ và video demo dự phòng
│   ├── charts/
│   │   ├── accuracy_comparison.png
│   │   └── latency_analysis.png
│   └── demo_backup_video.mp4
├── TaiLieuThamKhao/                # Dữ liệu và báo cáo tham khảo ban đầu
├── app.py                          # Ứng dụng Web Dashboard tương tác (Streamlit)
├── requirements.txt                # Danh mục thư viện Python tối thiểu
├── .gitignore                      # Cấu hình bỏ qua models/, .venv/, cache
└── KeHoach.md                      # Tài liệu thiết kế hệ thống và kế hoạch triển khai
```

---

> [!TIP]
> **KẾT LUẬN & HÀNH ĐỘNG TIẾP THEO:**
> Bản kế hoạch trên đã lượng hóa đầy đủ các bước từ công thức toán học, thuật toán, mã nguồn đến kịch bản nghiệm thu khoa học.
> 
> **Bước khởi động ngay hôm nay:**
> 1. Tạo cấu trúc thư mục dự án theo thiết kế: `src/`, `data/`, `evaluation/`, `tools/`, `tests/`.
> 2. Bắt đầu ngay với **Bước 1.1 của Tuần 1: Lập trình script `tools/synthesize_corpus.py`** để chuyển đổi dữ liệu gốc thành kho ngữ liệu Markdown!
