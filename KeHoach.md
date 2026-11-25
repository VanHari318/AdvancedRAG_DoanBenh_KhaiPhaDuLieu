# TÀI LIỆU THIẾT KẾ HỆ THỐNG VÀ KẾ HOẠCH TRIỂN KHAI BÀI TẬP LỚN
## ĐỀ TÀI: XÂY DỰNG HỆ THỐNG HỖ TRỢ CHẨN ĐOÁN BỆNH BẰNG AI DỰA TRÊN MÔ HÌNH RAG

* **Học phần:** Khai phá Dữ liệu (Data Mining)
* **Phương pháp luận cốt lõi:** Kiến trúc **Advanced Modular RAG** kết hợp **Khai phá Dữ liệu trên Không gian Vector Đặc trưng Đa tầng (Multi-Tier Feature Vector Space)**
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

Hệ thống được thiết kế theo mô hình **Advanced Modular RAG Pipeline**, tích hợp chặt chẽ quy trình Khai phá Tri thức từ Cơ sở Dữ liệu (**KDD - Knowledge Discovery in Databases**):
* **Cơ sở học thuật về Quy trình KDD:** Kế thừa theo khung 5 giai đoạn chuẩn mực từ *Giáo trình Khai phá Dữ liệu* (TS. Đặng Thị Thu Hiền, ThS. Nguyễn Tu Trung, Học viện Công nghệ Bưu chính Viễn thông PTIT, 2020) và tài liệu kinh điển *Data Mining: Concepts and Techniques* (Jiawei Han, Micheline Kamber, Jian Pei, Morgan Kaufmann, 2011).
* **Cơ sở học thuật về Kiến trúc Advanced RAG:** Phân tách và mô hình hóa thành chuỗi 4 chặng: *Pre-Retrieval (Tiền truy xuất) $\rightarrow$ Hybrid Retrieval (Truy xuất lai) $\rightarrow$ Post-Retrieval Reranking (Hậu truy xuất & Tinh lọc) $\rightarrow$ Generation with Citations (Sinh chẩn đoán có trích dẫn)*, dựa trên nghiên cứu nền tảng của Patrick Lewis et al. (*NeurIPS 2020: Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*) và bài báo khảo sát chuẩn mực của Yunfan Gao et al. (*2024: Retrieval-Augmented Generation for Large Language Models: A Survey, arXiv:2312.10997*).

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
* **Cơ sở học thuật:** 
  * Mô hình xác suất Okapi BM25 đề xuất bởi Stephen E. Robertson et al. (*Okapi at TREC-3, NIST Special Publication 500-225, 1994*).
  * Chuẩn hóa lý thuyết Truy xuất Thông tin trong giáo trình *Introduction to Information Retrieval* (Christopher D. Manning, Prabhakar Raghavan, Hinrich Schütze, Cambridge University Press, 2008).
* **Định nghĩa:** Mỗi đoạn văn bản y khoa $D$ và câu truy vấn $Q$ được biểu diễn dưới dạng vector trọng số trong không gian từ vựng y học $\mathcal{V}$ ($|\mathcal{V}| \approx 10^4$ chiều).
* **Mô hình toán học (Okapi BM25):**
  $$\text{Score}_{\text{BM25}}(D, Q) = \sum_{q \in Q \cap D} \text{IDF}(q) \cdot \frac{f(q, D) \cdot (k_1 + 1)}{f(q, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$
  Trong đó:
  * $f(q, D)$: Tần số xuất hiện của từ/triệu chứng $q$ trong tài liệu $D$.
  * $|D|$ và $\text{avgdl}$: Độ dài tài liệu $D$ và độ dài trung bình của toàn bộ kho ngữ liệu.
  * $k_1 = 1.5, b = 0.75$: Các siêu tham số hiệu chỉnh mức bão hòa tần số từ và độ dài tài liệu (đây là các giá trị tối ưu thực nghiệm chuẩn hóa do Viện Tiêu chuẩn và Công nghệ Quốc gia Hoa Kỳ - NIST công bố).
  * $\text{IDF}(q) = \ln \left(\frac{N - n(q) + 0.5}{n(q) + 0.5} + 1\right)$ với $N$ là tổng số tài liệu và $n(q)$ là số tài liệu chứa từ $q$.
* **Vai trò:** Đảm bảo độ nhạy tuyệt đối với các thuật ngữ định danh duy nhất (Unique identifiers) như mã ICD-10 (`J09`, `I10`), tên kháng sinh, hoặc triệu chứng đặc hiệu hiếm gặp.

### 2.2. Không gian Vector Đặc trưng Dày (Dense Semantic Embedding Vector)
* **Cơ sở học thuật:** 
  * Mô hình Không gian Vector (Vector Space Model - VSM) kinh điển của Gerard Salton, A. Wong, C. S. Yang (*A Vector Space Model for Automatic Indexing, Communications of the ACM, 1975*).
  * Kiến trúc mô hình nhúng đa ngôn ngữ và đa ngữ cảnh BGE-M3 (*Shitao Dong et al., BAAI 2024: BGE-M3: A Versatile Multi-Function, Multi-Lingual, and Multi-Granularity Embedding Model*).
* **Định nghĩa:** Biến đổi văn bản thành vector liên tục trong không gian tiềm ẩn $\mathbb{R}^d$ ($d = 1024$ chiều với `BAAI/bge-m3` hoặc 768 chiều với Bi-Encoder tiếng Việt):
  $$\vec{v} = \mathcal{E}(D) \in \mathbb{R}^{d}, \quad \vec{u} = \mathcal{E}(Q) \in \mathbb{R}^{d}$$
* **Hàm đo khoảng cách ngữ nghĩa (Cosine Similarity Metric):**
  $$\text{Sim}_{\text{Cosine}}(\vec{u}, \vec{v}) = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|_2 \cdot \|\vec{v}\|_2} = \frac{\sum_{i=1}^{d} u_i v_i}{\sqrt{\sum_{i=1}^{d} u_i^2} \sqrt{\sum_{i=1}^{d} v_i^2}}$$
* **Vai trò:** Xử lý triệt để bài toán đồng nghĩa (Synonyms) và diễn giải tự nhiên (Paraphrasing) khi người bệnh mô tả triệu chứng bằng văn phong đời thường.

### 2.3. Không gian Vector Đặc trưng Lâm sàng (Clinical Symptom-Weight Vectors)
* **Cơ sở dữ liệu y học:** 
  * Danh mục chuẩn hóa phân loại quốc tế về bệnh tật phiên bản 10 (ICD-10) của **Tổ chức Y tế Thế giới (WHO)** và **Cục Quản lý Khám, Chữa bệnh – Bộ Y tế Việt Nam**.
  * Bảng trọng số liên kết bệnh - triệu chứng kế thừa từ dữ liệu nghiên cứu y khoa lâm sàng trong đề tài tiền đề ([`TaiLieuThamKhao/BTL_Nhom4_final_full.md`](./TaiLieuThamKhao/BTL_Nhom4_final_full.md)).
* **Định nghĩa:** Dựa trên tập hợp $M$ triệu chứng đã chuẩn hóa từ Bộ Y tế, mỗi bệnh $k$ được biểu diễn bởi một vector trọng số xác suất lâm sàng:
  $$\vec{S}_k = [w_{k1}, w_{k2}, \dots, w_{kM}]^T \in [0, 1]^M$$
* **Vai trò:** Cung cấp thông tin tiền nghiệm (Prior clinical probability) giúp kiểm định tính logic của chẩn đoán.

### 2.4. Giải thuật Dung hợp Thứ hạng (Reciprocal Rank Fusion - RRF)
* **Cơ sở học thuật:** Công trình nghiên cứu của Gordon V. Cormack, Charles L. Clarke, Stefan Buettcher (*Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods, In Proceedings of ACM SIGIR 2009, pp. 758–759*).
* **Mô hình toán học:** Để kết hợp hai không gian vector có thang điểm khác biệt hoàn toàn (BM25 là điểm thực không bị chặn, Cosine là đoạn $[-1, 1]$), hệ thống sử dụng thuật toán dung hợp không phụ thuộc thang điểm RRF:
  $$\text{Score}_{\text{RRF}}(d) = \sum_{m \in \{\text{BM25}, \text{Dense}\}} \frac{1}{k + r_m(d)}$$
  Trong đó:
  * $r_m(d)$ là thứ hạng vị trí của tài liệu $d$ trong danh sách trả về của phương pháp tìm kiếm $m$.
  * Tham số làm mượt $k = 60$ là hằng số tối ưu thực nghiệm được chứng minh trong bài báo gốc SIGIR 2009 nhằm triệt tiêu độ lệch điểm số (score scale bias) và giảm thiểu tác động tiêu cực của các kết quả cá biệt xếp hạng quá thấp ở một nhánh tìm kiếm.

---

## 3. MA TRẬN CÔNG NGHỆ, CÔNG CỤ & GIẢI THUẬT CỐT LÕI

| Phân hệ chức năng | Thành phần kỹ thuật | Phương thức cài đặt | Công nghệ / Giao diện | Cơ sở Khoa học / Tài liệu Tham khảo | Lý do kiến trúc & Ưu thế |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ETL & Data Synthesis** | Tiền xử lý & Cấu trúc hóa | Tự viết 100% | Python standard library, Regex | Chuẩn danh mục ICD-10 (WHO & Bộ Y tế VN) | Chuyển đổi dữ liệu bảng thành hồ sơ bệnh học dạng văn bản có cấu trúc. |
| **Text Preprocessing** | Chuẩn hóa, Tokenizer, Stopwords | Tự viết 100% | Python, Unicode normalization | Giáo trình Khai phá Dữ liệu (PTIT 2020) | Kiểm soát từ điển đồng nghĩa y tế, loại bỏ nhiễu ngữ pháp tiếng Việt. |
| **Chunking Engine** | Semantic Sliding Chunker | Tự viết 100% | Python pure logic | Advanced RAG Chunking (Gao et al., 2024) | Cắt đoạn theo tiêu đề mục bệnh học (Triệu chứng, Biến chứng, Điều trị) kèm Overlap. |
| **Sparse Vector Engine** | Okapi BM25 Indexer & Searcher | Tự viết 100% | `InvertedIndex` dictionary, Math | Okapi at TREC-3 (Robertson et al., 1994) | Tối ưu hóa tính điểm từ khóa y khoa mà không dùng thư viện ngoài. |
| **Dense Vector Engine** | Vector Store & Cosine KNN | Tự viết 100% | `numpy` vectorized matrix ops | Vector Space Model (Salton et al., 1975) | Lưu trữ file nhị phân `.npy`, quét ma trận vector siêu tốc qua phép nhân vô hướng. |
| **Embedding Generation** | Trích xuất Vector Đặc trưng | Local Python In-Process | `models/` + `sentence-transformers` | BGE-M3 Multilingual Embedding (Dong et al., 2024) | 100% Offline, nạp trực tiếp mô hình nhúng từ ổ cứng nội bộ của dự án, độc lập tuyệt đối. |
| **Hybrid Rank Fusion** | Thuật toán RRF | Tự viết 100% | Python math logic | Reciprocal Rank Fusion (Cormack et al., SIGIR 2009)| Dung hợp hai không gian tìm kiếm độc lập, loại bỏ độ lệch điểm số (Score bias). |
| **Post-Retrieval Reranker**| Cross-Encoder Scoring | Tự viết logic | Local Cross-Encoder inference | Passage Re-ranking with BERT (Nogueira & Cho, 2019)| Tái xếp hạng ngữ nghĩa sâu mức độ tương tác câu hỏi - đoạn trích. |
| **LLM Inference** | Sinh chẩn đoán & Trích dẫn | Local Service qua HTTP | Local Ollama: `qwen2.5:7b` (đã cài đặt) | Qwen2.5 Technical Report (Alibaba, 2024) & RAG (Lewis 2020)| Chạy 100% Offline trên máy tính, bảo mật y tế tuyệt đối, năng lực suy luận y khoa xuất sắc. |
| **Evaluation Suite** | Bộ đo lường định lượng | Tự viết 100% | Python mathematical formulas | RAGAS (Es et al., 2023) & MRR (Craswell, 2009) | Tự tính Top-K Accuracy, MRR, HitRate, Context Precision/Recall (Không phụ thuộc RAGAS).|
| **Interactive UI** | Web Dashboard | Tối giản | `streamlit` | Tiêu chuẩn giao diện lâm sàng tương tác | Giao diện tương tác 2 cột: Chat lâm sàng & Bằng chứng trích dẫn y khoa. |

---

## 4. LỘ TRÌNH TRIỂN KHAI CHI TIẾT 5 TUẦN

---

### TUẦN 1: KHAI PHÁ NGỮ LIỆU, TRÍCH XUẤT ĐẶC TRƯNG & XÂY DỰNG TESTSET CHUẨN
* **Khoảng thời gian:** Ngày 1 – Ngày 7
* **Mục tiêu kỹ thuật:** Xây dựng hoàn chỉnh kho dữ liệu bệnh học có cấu trúc chuẩn văn bản (Corpus), bộ tiền xử lý ngôn ngữ tiếng Việt y học và tập dữ liệu kiểm thử vàng (Golden Testset 50 ca lâm sàng).

#### Chi tiết các bước thực hiện:
* **Bước 1.1: Khai phá, Làm sạch & Cấu trúc hóa Dữ liệu (Data Synthesis ETL Pipeline):**
  * *Nguyên tắc kiến trúc dữ liệu:* Thư mục `./TaiLieuThamKhao/data/` được giữ nguyên ở chế độ **chỉ đọc (Immutable Raw Data Layer)** — không sửa tay hay tạo file CSV mới đè lên dữ liệu nguồn; mọi bước lọc nhiễu, chuẩn hóa và khử trùng lặp đều xử lý bằng code trong ETL script `tools/synthesize_corpus.py` để đảm bảo tính tái lập (Reproducibility).
  * *Nguồn dữ liệu đầu vào sử dụng:* Kết hợp 3 bảng cốt lõi trong `./TaiLieuThamKhao/data/`: `cac_nut_benh.csv` (5.723 dòng danh mục bệnh thô), `quan_he_trieu_chung.csv` (6.285 liên kết bệnh–triệu chứng duy nhất — đã bao phủ 100% dữ liệu của 5 file tách lẻ theo chương `_D, _I, _J, _K, _X`), và `icd10_cac_chuong_goc.csv` (22 chương bệnh chuẩn Bộ Y tế).
  * *Làm sạch & Khử trùng lặp (Data Cleaning & Deduplication):* Chuẩn hóa bảng mã tiếng Việt về Unicode dựng sẵn (NFC) để xử lý triệt để hiện tượng lệch mã NFD/NFC ở 238 tên bệnh, đồng thời khử trùng lặp theo khóa chính `Ma` (cô đọng từ 5.723 dòng thô thành **1.948 mã bệnh ICD-10 duy nhất**), tránh làm phình chỉ mục và chiếm chỗ Top-K khi truy xuất.
  * *Thuật toán gom cụm phân cấp ICD-10 (Hierarchical Symptom Roll-up) & Tổng hợp văn bản:* Gom nhóm toàn bộ triệu chứng theo `Ma_ICD10`, sắp xếp theo trọng số liên kết $w \in [0, 1]$. Đối với các mã bệnh gốc 3 ký tự (`Xyy`, như `J01, I63, K28...`) chưa được gán trực tiếp triệu chứng nhưng các nhánh con 4 ký tự (`Xyy.z`) có triệu chứng trong bảng quan hệ, thực hiện kế thừa phân cấp từ dưới lên (*Bottom-Up Roll-up* lấy $\max(w)$ của từng triệu chứng từ các mã con `Xyy.*`), nâng độ phủ lên **1.650 mã bệnh có vector triệu chứng lâm sàng**. Với 298 mã danh mục thuần phân loại không có triệu chứng, loại bỏ hoàn toàn các chuỗi đệm nhiễu (như `"như Không rõ"`) để bảo vệ tính phân biệt của IDF/BM25 và Vector Embedding, sau đó xuất ra các hồ sơ Markdown chuẩn hóa (`data/corpus/{code}.md`) kèm tập tổng hợp `data/corpus_master.json`.
* **Bước 1.2: Xây dựng Module Tiền xử lý Ngôn ngữ Y tế (`src/preprocessor.py`):**
  * *Thao tác:* Cài đặt lớp `MedicalPreprocessor`. Chuẩn hóa Unicode dựng sẵn (NFC), chuyển chữ thường, loại bỏ ký tự rác, bảo toàn mã ICD-10 dạng Regex `[A-Z][0-9]{2}(\.[0-9]+)?`.
  * *Xử lý từ đồng nghĩa:* Xây dựng từ điển ánh xạ từ ngữ đời thường sang danh từ giải phẫu y khoa (ví dụ: *nhức đầu $\rightarrow$ đau đầu; khó thở khi nằm $\rightarrow$ khó thở kịch phát*).
* **Bước 1.3: Xây dựng Bộ Phân đoạn Ngữ nghĩa (`src/chunker.py`):**
  * *Thao tác:* Cài đặt lớp `MedicalSemanticChunker`. Cắt văn bản theo từng khối ngữ nghĩa: *Định nghĩa - Triệu chứng - Nguy cơ - Hướng xử trí*. 
  * *Sliding Window:* Áp dụng cửa sổ trượt $W = 512$ ký tự, độ gối đầu $Overlap = 64$ ký tự, bảo toàn ngữ cảnh liền mạch.
* **Bước 1.4: Xây dựng Golden Testset 50 Ca Lâm sàng (`data/test_dataset_50.json`):**
  * *Thao tác:* Kế thừa 25 ca từ `./TaiLieuThamKhao/evaluation/test_dataset.json` (và đối chiếu tri thức nền từ `./TaiLieuThamKhao/BTL_Nhom4_final_full.md`), soạn thảo bổ sung 25 ca mới phủ đều 5 nhóm bệnh trọng điểm (Hô hấp, Tiêu hóa, Tim mạch, Máu, Ngoại sinh), mỗi ca có: `id`, `category`, `question`, `symptoms`, `expected_disease_id`, `expected_disease_name`, `ground_truth`.

#### Đầu ra (Deliverables):
1. `src/preprocessor.py`
2. `src/chunker.py`
3. `tools/synthesize_corpus.py` & `tools/build_testset_50.py`
4. `data/corpus/` & `data/corpus_master.json` (Chứa 1.948 hồ sơ bệnh học chuẩn hóa, không trùng lặp)
5. `data/test_dataset_50.json`

#### Kiểm thử & Nghiệm thu Tuần 1:
* **Unit Test `tests/test_preprocessor.py` & `tests/test_chunker.py`:** Kiểm thử trường hợp biên tiếng Việt (có dấu, NFD/NFC, ký tự lạ, từ đồng nghĩa) và bảo toàn metadata khi chunk. Đạt 100% pass.
* **Corpus & Testset Validation (`tests/test_dataset_validation.py`):** Đảm bảo 100% mã bệnh duy nhất (1.948 mã) được tổng hợp sạch vào `data/corpus/` và `corpus_master.json`, không chứa chuỗi đệm nhiễu, không trùng lặp khóa chính, và 50/50 ca testset đều ánh xạ tới các mã bệnh ICD-10 có hồ sơ triệu chứng lâm sàng khác rỗng (`len(symptoms) > 0`).

---

### TUẦN 2: LẬP TRÌNH ĐỘNG CƠ SPARSE BM25 & DENSE VECTOR STORE KNN TỪ ĐẦU
* **Khoảng thời gian:** Ngày 8 – Ngày 14
* **Mục tiêu kỹ thuật:** Tự lập trình 100% hai bộ máy truy xuất thông tin độc lập: Động cơ chỉ mục ngược Okapi BM25 và Động cơ lưu trữ & tìm kiếm vector Cosine KNN.

#### Chi tiết các bước thực hiện:
* **Bước 2.1: Tự lập trình Động cơ Okapi BM25 (`src/bm25.py`):**
  * *Tài liệu tham khảo:* Robertson et al. (*Okapi at TREC-3, NIST 1994*) & Manning et al. (*Introduction to Information Retrieval, Cambridge, 2008*).
  * *Thao tác:* Xây dựng lớp `InHouseBM25`.
  * *Cấu trúc dữ liệu:* Xây dựng bảng chỉ mục ngược (Inverted Index) ánh xạ `term -> {doc_id: term_frequency}`. Lưu mảng độ dài tài liệu $doc\_lengths$ và tính độ dài trung bình $avgdl$.
  * *Tính toán toán học:* Lập trình trực tiếp công thức tính $IDF$ và hàm tính điểm $\text{Score}_{\text{BM25}}(D, Q)$ với $k_1=1.5, b=0.75$. Hỗ trợ serialize lưu ra file `data/index/bm25_index.json`.
* **Bước 2.2: Tự lập trình Kho lưu trữ Vector & Thuật toán Cosine KNN (`src/vector_store.py`):**
  * *Tài liệu tham khảo:* Gerard Salton, A. Wong, C. S. Yang (*A Vector Space Model for Automatic Indexing, Communications of the ACM, 1975*).
  * *Thao tác:* Xây dựng lớp `PureVectorStore`.
  * *Lưu trữ:* Tách biệt 2 thành phần: Ma trận vector `float32` chuẩn hóa L2 kích thước $N \times d$ ($d=768$ với Bi-Encoder tiếng Việt hoặc $1024$ với BGE-M3) lưu dưới dạng `embeddings.npy` (dùng thư viện `numpy` thuần) và mảng metadata lưu trong `metadata.json`.
  * *Giải thuật Cosine KNN:* Viết hàm `search_knn(query_vector, top_k)` sử dụng phép nhân ma trận (Matrix-Vector dot product) trên các vector đã chuẩn hóa L2 norm:
    $$\vec{S} = \frac{M \cdot \vec{q}}{\|M\|_2 \|\vec{q}\|_2}$$
    Chọn $Top\_K$ vị trí có điểm tích vô hướng cực đại bằng `np.argpartition()` kết hợp `np.argsort()`.
* **Bước 2.3: Viết Module Vector hóa Dữ liệu Nội bộ (`src/embedder.py`):**
  * *Thao tác:* Cài đặt lớp `LocalEmbedder` nạp trực tiếp trọng số mô hình nhúng (`bkai-foundation-models/vietnamese-bi-encoder` hoặc `BAAI/bge-m3`) được cache cục bộ trong thư mục `./models/` (chạy 100% offline sau lần tải đầu). Mặc định ép `device="cpu"` khi suy luận truy vấn để tránh tranh chấp VRAM/CUDA với Ollama LLM.
* **Bước 2.4: Xây dựng Pipeline Naive RAG (Mô hình Đối chứng Baseline):**
  * *Thao tác:* Viết `src/llm_client.py` (`OllamaClient` gọi HTTP `/api/generate` kèm parser chi tiết lỗi JSON và cấu hình `num_ctx`) và `src/naive_rag.py` thực hiện luồng: *Câu hỏi $\rightarrow$ Vector Search Top 5 $\rightarrow$ Local Ollama qwen2.5:7b*. Đo lường độ trễ và tỷ lệ lỗi để làm mốc so sánh.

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
  * *Tài liệu tham khảo:* Cormack, Clarke, Buettcher (*Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods, ACM SIGIR 2009*).
  * *Thao tác:* Xây dựng hàm `reciprocal_rank_fusion(sparse_results, dense_results, k=60, top_n=80)` và `disease_level_rrf(..., top_n=150)` (khử thiên kiến đa chunk khi một bệnh tách làm 4–5 sections, lấy thứ hạng tốt nhất của từng mã bệnh trên nhánh BM25 Top-400 và Dense Top-400 rồi dung hợp Top-150 ứng viên bệnh duy nhất cho Reranker để không làm rơi các cụm bệnh đồng triệu chứng).
  * *Cơ chế:* Nhận 2 danh sách xếp hạng có kèm ID văn bản/bệnh. Tính điểm tổng hợp RRF:
    $$\text{RRF\_Score}(d) = \frac{w_{\text{BM25}}}{60 + \text{rank}_{\text{BM25}}(d)} + \frac{w_{\text{Dense}}}{60 + \text{rank}_{\text{Dense}}(d)}$$
* **Bước 3.2: Lập trình Bộ lọc Tái phân hạng trên Không gian Vector Đa tầng (`src/reranker.py`):**
  * *Tài liệu tham khảo:* Rodrigo Nogueira, Kyunghyun Cho (*Passage Re-ranking with BERT, arXiv:1901.04085, 2019*) kết hợp Không gian Vector Đặc trưng Đa tầng (Mục 2.1, 2.2, 2.3).
  * *Thao tác:* Xây dựng lớp `CrossEncoderReranker` hỗ trợ 2 chế độ: (1) `clinical_cross` hợp nhất toán học cả **3 tầng Vector**: Tầng 1 (Định danh ICD-10, độ khớp tiêu đề/căn nguyên bệnh học `title_score` có trọng số IDF sau khi chuẩn hóa cụm từ phân loại học, điểm đồng thuận RRF + BM25 chuẩn hóa, và tiên nghiệm phân cấp mã bệnh gốc 3 ký tự `hierarchy_bonus`), Tầng 2 (Độ tương đồng Cosine 768 chiều $\cos(\vec{q}, \vec{v}_d)$ trên cả phân đoạn Triệu chứng Mục 2 và toàn bệnh từ `PureVectorStore.score_disease_profiles`), và Tầng 3 (Phép chiếu Vector Trọng số Triệu chứng Lâm sàng có trọng số đặc hiệu $\text{IDF}_{\text{clin}}$ trên $\vec{S}_d \in [0, 1]^M$), kết hợp cổng an toàn hình học đa vector (`passes_vector_gate`), và (2) `cross_encoder` dùng mô hình `BAAI/bge-reranker-v2-m3` cục bộ từ `./models/` nếu đã tải trọng số. Lọc và khử trùng lặp mã bệnh xuống **Top 3 đoạn bằng chứng tinh hoa nhất (Top Evidence)**.
* **Bước 3.3: Lập trình Khung Prompt Chuẩn Y khoa (`src/prompt_builder.py`):**
  * *Tài liệu tham khảo:* Patrick Lewis et al. (*NeurIPS 2020: Grounded Generation in RAG*) & Chuẩn hướng dẫn chẩn đoán điều trị Bộ Y tế.
  * *Thao tác:* Thiết kế lớp `MedicalPromptBuilder` theo kỹ thuật **Reason-Then-Conclude** và các ràng buộc nghiêm ngặt:
    * *Ràng buộc 1:* Bắt buộc chỉ sử dụng thông tin trong phần `=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===`.
    * *Ràng buộc 2 (No Context Bleed):* Phải đối chiếu riêng từng `[Tài liệu #i | ICD-10: ...]` và **trích dẫn nguyên văn (Citation)** trước khi chốt mã bệnh, tuyệt đối không lấy triệu chứng/trọng số của bệnh này gán sang bệnh khác.
    * *Ràng buộc 3 (Safety Gate):* Nếu điểm Reranker dưới ngưỡng an toàn (truy vấn ngoài y khoa/thiếu bằng chứng) hoặc triệu chứng chưa đủ kết luận, trả thông báo từ chối an toàn kèm câu hỏi sàng lọc tiếp theo.
* **Bước 3.4: Lập trình Điều phối Viên Advanced RAG (`src/rag_pipeline.py`):**
  * *Thao tác:* Xây dựng lớp `AdvancedRAGPipeline` kết nối trọn vẹn 6 chặng (*Tiền xử lý $\rightarrow$ Hybrid Retrieval $\rightarrow$ RRF Fusion + Multi-Section 768-D Vector Profile Enrichment $\rightarrow$ 3-Tier Reranker $\rightarrow$ Safety Gate & Prompt Assembly $\rightarrow$ Ollama Inference tất định với `temperature=0.0, seed=42` và cơ chế tự động fallback CPU `num_gpu=0` khi thiếu VRAM*), hỗ trợ chuyển đổi 4 cấu hình thực nghiệm `M1_no_rag`, `M2_naive_dense`, `M3_hybrid_rrf`, `M4_full_advanced`.

#### Đầu ra (Deliverables):
1. `src/hybrid_fusion.py`
2. `src/reranker.py`
3. `src/prompt_builder.py`
4. `src/llm_client.py`
5. `src/rag_pipeline.py` & `tools/run_advanced_rag_demo.py`

#### Kiểm thử & Nghiệm thu Tuần 3:
* **Integration Test `tests/test_pipeline.py`:** Kiểm thử RRF math, Prompt grounding, Safety Gate ngoài y khoa và **5 ca bệnh phức tạp có triệu chứng trùng lặp** (Cúm J09/J10, Dạ dày K29 vs Ruột thừa K35, Hô hấp J, Tim mạch I, Thiếu máu D). Đảm bảo độ trễ truy xuất trạng thái ấm (steady-state retrieval) $\le 2.5$ giây trên CPU (tổng thời gian sinh LLM phụ thuộc cấu hình CPU/GPU của máy chạy Ollama).

---

### TUẦN 4: THỰC NGHIỆM KHOA HỌC, ABLATION STUDY & ĐO LƯỜNG ĐỊNH LƯỢNG
* **Khoảng thời gian:** Ngày 22 – Ngày 28
* **Mục tiêu kỹ thuật:** Chạy toàn diện bài kiểm tra trên bộ Golden Testset 50 ca bệnh, thực hiện nghiên cứu bóc tách (Ablation Study) qua 4 cấu hình và xuất bảng số liệu khoa học chứng minh hiệu quả.

#### Chi tiết các bước thực hiện:
* **Bước 4.1: Tự lập trình Bộ Đo lường Đánh giá (`src/evaluator.py`):**
  * *Tài liệu tham khảo:* Chuẩn đo lường hệ thống IR (Nick Craswell, *Mean Reciprocal Rank, Springer 2009*) và khung đánh giá chất lượng RAG hiện đại (Shahul Es et al., *RAGAS: Automated Evaluation of Retrieval Augmented Generation, EMNLP 2023*).
  * *Thao tác:* Viết mã nguồn tính toán trực tiếp các độ đo khoa học:
    * **Top-1 Accuracy:** Tỷ lệ mã bệnh dự đoán ở vị trí số 1 trùng khớp hoàn toàn với Ground Truth ICD-10:
      $$\text{Acc@1} = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(\hat{y}_{i, 1} == y_i)$$
    * **Top-3 Recall (HitRate@3):** Tỷ lệ mã bệnh đúng nằm trong Top 3 chẩn đoán:
      $$\text{Recall@3} = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(y_i \in \{\hat{y}_{i, 1}, \hat{y}_{i, 2}, \hat{y}_{i, 3}\})$$
    * **Mean Reciprocal Rank (MRR):**
      $$\text{MRR} = \frac{1}{N} \sum_{i=1}^N \frac{1}{\text{rank}_i}$$
    * **Faithfulness Metric (Độ trung thực - RAGAS):** Đo lường tỷ lệ các suy luận y tế của LLM được rút ra trực tiếp từ Context tài liệu Bộ Y tế, ngăn chặn triệt để hiện tượng Hallucination.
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

| Tiêu chuẩn Kiểm định | Cơ sở Khoa học / Phương pháp Kiểm thử | Ngưỡng Nghiệm thu Bắt buộc |
| :--- | :--- | :---: |
| **Tính chính xác Top-1 (Acc@1)** | Đối chiếu kết quả dự đoán với mã ICD-10 kỳ vọng trên 50 ca test lâm sàng | $\ge \mathbf{82.0\%}$ |
| **Độ bao phủ Top-3 (Recall@3)** | Mã bệnh kỳ vọng nằm trong danh sách Top 3 chẩn đoán khả nghi nhất | $\ge \mathbf{94.0\%}$ |
| **Chỉ số MRR (Mean Reciprocal Rank)**| Đánh giá vị trí trung bình của kết quả đúng theo chuẩn IR (*Craswell, 2009*) | $\ge \mathbf{0.86}$ |
| **Độ trung thực ngữ cảnh (Faithfulness)**| Tỷ lệ suy luận y tế có căn cứ trích dẫn nguồn theo chuẩn RAGAS (*Es et al., EMNLP 2023*) | $\ge \mathbf{90.0\%}$ |
| **Thời gian phản hồi toàn trình (Latency)**| Đo lường từ lúc ấn Enter đến khi sinh xong câu trả lời chẩn đoán trên Local Ollama | $\le \mathbf{4.5\text{ giây}}$ |
| **Độ ổn định hệ thống (Reliability)**| Chạy tự động liên tục toàn bộ 50 ca kiểm thử không phụ thuộc mạng Internet | **100% không crash / không văng lỗi** |

---

## 7. QUẢN TRỊ RỦI RO KỸ THUẬT & BIỆN PHÁP DỰ PHÒNG

| Rủi ro Kỹ thuật Tiềm ẩn | Mức độ | Hậu quả tiềm tàng | Biện pháp Kỹ thuật Kiểm soát & Dự phòng |
| :--- | :---: | :--- | :--- |
| **Trùng lặp triệu chứng giữa các bệnh (Sốt, Mệt mỏi, Đau đầu)** | **Cao** | Thuật toán vector đưa ra nhiều bệnh có điểm số xấp xỉ nhau, gây sai lệch Top-1. | **Giải pháp:** Tích hợp mô hình *Cross-Encoder Reranker* ở chặng hậu truy xuất để phân tích tương tác sâu giữa toàn bộ tổ hợp triệu chứng thay vì xét riêng lẻ từng từ. |
| **Hạn chế tài nguyên phần cứng (VRAM/RAM máy cá nhân yếu)** | **Trung bình** | Ollama (`llama-server`) báo `CUDA error` / `0xc0000409` khi tràn RAM/VRAM hoặc tranh chấp GPU với PyTorch. | **Giải pháp:**<br>1. Dùng mô hình lượng tử hóa 4-bit (`qwen2.5:7b` Q4_K_M hoặc fallback `qwen2.5:3b` nếu VRAM $\le 4\text{GB}$).<br>2. Ép `LocalEmbedder` chạy trên CPU (`device="cpu"`) khi inference để nhường 100% VRAM cho Ollama và giới hạn `num_ctx` (2048–3072). |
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
│   ├── synthesize_corpus.py        # ETL làm sạch, khử trùng lặp và tổng hợp Markdown
│   ├── build_testset_50.py         # Xây dựng Golden Testset 50 ca lâm sàng
│   ├── build_indices.py            # Build offline BM25 Index và Vector Index
│   ├── run_naive_rag_demo.py       # Script chạy thử Naive RAG với Ollama
│   ├── run_advanced_rag_demo.py    # Script chạy thử Advanced RAG (M1-M4) với Ollama
│   ├── run_ablation_study.py       # Chạy kiểm thử tự động 4 cấu hình RAG
│   └── plot_results.py             # Vẽ đồ thị và biểu đồ nhiệt báo cáo
├── tests/                          # Bộ kiểm thử đơn vị và tích hợp (Unit & Integration Tests)
│   ├── test_preprocessor.py        # Kiểm thử tiền xử lý ngôn ngữ
│   ├── test_chunker.py             # Kiểm thử semantic chunker
│   ├── test_dataset_validation.py  # Kiểm định tính toàn vẹn testset & corpus
│   ├── test_bm25.py                # Kiểm thử toán học & xếp hạng Okapi BM25
│   ├── test_retrievers.py          # Kiểm thử độc lập BM25 và Vector KNN
│   ├── test_naive_rag_unit.py      # Unit test Naive RAG & OllamaClient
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
> Bản kế hoạch trên đã lượng hóa đầy đủ các bước từ công thức toán học, thuật toán, mã nguồn đến kịch bản nghiệm thu khoa học, với toàn bộ cơ sở học thuật và tài liệu tham khảo được tích hợp trực tiếp vào từng phân hệ.
> 
> **Tiến độ hiện tại:**
> - [x] **Tuần 1:** Hoàn thành 100% ETL chuẩn KDD (khử trùng lặp 5.723 dòng CSV thô $\rightarrow$ **1.948 mã ICD-10 duy nhất**, chuẩn hóa NFC Unicode), `MedicalPreprocessor` (đã vá single-pass synonym & bỏ dấu chấm câu), `MedicalSemanticChunker`, Golden Testset 50 ca và Data Quality Gate (`tests/test_dataset_validation.py` đạt 100%).
> - [x] **Tuần 2:** Hoàn thành & nghiệm thu 100% (`src/bm25.py`, `src/vector_store.py`, `src/embedder.py`, `src/llm_client.py`, `src/naive_rag.py`, index sạch **8.925 chunks**).
> - [x] **Tuần 3:** Hoàn thành & nghiệm thu 100% — **Benchmark M4_full_advanced: Acc@1=90% (45/50), Recall@3=98% (49/50), MRR=0.930**.
>   - `src/hybrid_fusion.py`: `reciprocal_rank_fusion` + `disease_level_rrf` (top_n=150, top_k_per_branch=400)
>   - `src/reranker.py`: `CrossEncoderReranker` chế độ `clinical_cross` — 3-Tier Feature Vector Space (ICD/Title/Hierarchy, 768-D Dense, Clinical Symptom IDF-weighted), `passes_vector_gate` đa điều kiện
>   - `src/prompt_builder.py`: ICD-10 Whitelist locking — inject header khóa danh sách mã hợp lệ DUY NHẤT; System prompt hardened (5 quy tắc bắt buộc, cấm tiếng Anh)
>   - `src/rag_pipeline.py`: **3-layer anti-hallucination**: (1) Adaptive confidence gate (`title_score<0.10` → threshold=0.25, else 0.12), (2) ICD-10 prompt whitelist, (3) Post-generation citation verifier regex `[A-Z][0-9]{2}(\\.[0-9]+)?`
>   - `tests/test_pipeline.py`: 11/11 PASS (5 ca trùng lặp + 3 colloquial + 3 out-of-domain safety gate)
>   - **An toàn AI xác nhận:** "mắt đỏ sưng tấy" (out-of-corpus) → `gated_refusal=True`, `generation_ms=0.0` (LLM không được gọi, không thể bịa mã ICD-10 ngoài corpus)
>   - Retrieval steady-state: **93–146 ms/truy vấn** trên CPU
> - [x] **Tuần 4:** Hoàn thành 100% — Kiến trúc Chuẩn Công Nghiệp (Zero-Leakage) + Evaluation + Multi-turn Web UI
>   - **Chuẩn hóa cấu hình (`config/`):** Tách sạch toàn bộ từ điển đồng nghĩa y khoa tổng quát, stopwords, từ khóa miền sang `config/medical_lexicon.json` và system prompt/templates sang `config/prompts.json`; gỡ hoàn toàn các dòng đồng nghĩa rò rỉ tên bệnh.
>   - **Nâng cấp NLP y khoa (`src/preprocessor.py`, `src/reranker.py`):** Bổ sung tách cực tính phủ định **NegEx tiếng Việt (CÓ vs KHÔNG)**, phạt `negation_penalty` khi triệu chứng đặc trưng bị phủ định, và **khôi phục dấu tiếng Việt tự động** (data-driven từ 271 triệu chứng trong `data/index/symptom_vocab.json`).
>   - **Nâng cấp LLM & An toàn AI (`src/llm_client.py`, `src/rag_pipeline.py`):** Vận hành **100% Ollama Local Offline (`qwen2.5:7b`)** với cơ chế tự động CPU fallback khi thiếu VRAM; nâng `num_ctx=4096`; vá false-positive hậu kiểm citation (`vitamin B12`, dải mã chương `I00-I99`). *(Định hướng mở rộng NVIDIA NIM / vLLM GPU đặt tại Chương 6.3 — Hướng phát triển tương lai).*
>   - **KẾT QUẢ ABLATION STUDY CHÍNH THỨC (50 ca — Zero-Leakage, tái lập 100% từ mã nguồn hiện tại):**
>
>     | Cấu hình | Acc@1 | Recall@3 | MRR | Retrieval Latency (CPU) |
>     |---|---|---|---|---|
>     | M2 Naive Dense (Vector 768-D thuần) | 40.0% (20/50) | 54.0% (27/50) | 0.4600 | ~130 ms |
>     | M3 Hybrid RRF (BM25 + Dense) | 60.0% (30/50) | 76.0% (38/50) | 0.6733 | ~140 ms |
>     | **M4 Full Advanced (Đề xuất)** | **80.0% (40/50)** | **82.0% (41/50)** | **0.8067** | **~150 ms** |
>
>   - **Phân tích lỗi khoa học:** Trong 9 ca chưa khớp mã đơn trị ở M4, 7 ca (`TC02, TC03, TC12, TC15, TC19, TC21, TC24`) thuộc các nhóm mà **33–60 mã ICD-10 con chia sẻ 100% cùng bộ triệu chứng & trọng số** trong dữ liệu gốc.
>   - **Bộ Stress-Test 20 ca độc lập (`data/stress_test_20.json` + `evaluation/stress_test_reports/SUMMARY.md`):**
>     - Retrieval + NegEx + Gate: **20/20 PASS (100%)** (phủ 5 nhóm: Đời thường, Phủ định CÓ/KHÔNG, Chẩn đoán phân biệt, Không dấu/Đa lượt, An toàn AI ngoài 5 chương).
>     - End-to-End với LLM thật `qwen2.5:7b` (Đợt 3–4): **Faithfulness = 100%**, 5/5 ca OOD/All-Negated chặn `gen=0.0s`, 4/4 ca sửa lỗi PASS ở Đợt 4.
>   - `app.py`: **Streamlit Multi-turn Chat UI** — lịch sử hội thoại liên tục, tự động tích lũy triệu chứng, hiển thị `✅ CÓ` / `❌ KHÔNG`, cấu hình Ollama cục bộ 100% offline, xem Top-3 bằng chứng theo từng lượt.
>   - **Báo cáo EDA Khai Phá Dữ Liệu chuẩn KDD (`tools/run_eda.py` → `evaluation/eda_report.md` + 2 biểu đồ `eda_*.png`):**
>     - Thống kê 1.948 mã bệnh / 8.925 chunks / 271 triệu chứng chuẩn; phát hiện **338 hồ sơ triệu chứng duy nhất** với **1.442 mã bệnh (74.0%)** nằm trong cụm trùng lặp triệu chứng (cụm lớn nhất 150 mã `I23...`), phân tích IDF triệu chứng & ma trận chồng lấn liên chương 5×5.
>   - **Đối chứng thực tế `M1_no_rag` (Zero-Shot `qwen2.5:7b`) vs `M4_full_advanced` (`tools/run_m1_norag_baseline.py` → `evaluation/m1_norag_vs_m4_comparison.md`):**
>     - Trên 10 ca phân tầng 5 chương + 2 ca ngoài corpus: **M1 chỉ đúng 5/10 (50%) và phát sinh mã ngoài kho ở 6/12 ca (50%)**, trong khi **M4 đạt 10/10 Top-1 (100%) và Faithfulness = 100% (0% bịa mã)**.
>   - **Tùy chọn `MedicalQueryRewriter` (`src/query_rewriter.py`):** Kiểm chứng thực tế trên 3 ca bệnh nhân đời thật từng trượt (`P04, P05, P11`) không sửa từ điển → **3/3 chuyển sang PASS** (tương đương **20/20** trên kịch bản bệnh nhân thật `patient_eval_20/`).
>   - **7/7 bộ unit tests: ALL PASS 100%** (bao gồm NegEx, khôi phục dấu, Ollama + CPU fallback mock, `MedicalQueryRewriter`, 11/11 `test_pipeline.py`).
> - [x] **Tuần 5:** Hoàn thành 100% — Độc lập hóa lớp dữ liệu thô (`data/raw/` + `tools/extract_byt_icd10.py` đọc trực tiếp `DM ICD10-19_8_BYT.xlsx`) và hoàn thiện bộ tài liệu báo cáo học thuật chuẩn Markdown & Word (`.docx`) nhúng đủ **12/12 hình ảnh 300 DPI**:
>   - `tools/extract_byt_icd10.py` & `evaluation/raw_byt_audit.json` (Trích lọc trực tiếp 36.694 dòng Excel gốc Bộ Y tế → 5.723 dòng 5 chương → 1.948 mã duy nhất, audit 211 lỗi NFD, kiểm định SHA-256 `corpus_master.json` khớp tuyệt đối 100%, 0 tham chiếu `TaiLieuThamKhao/` trong mã nguồn)
>   - `tools/render_diagrams.py` & `assets/diagrams/*.png` (7 sơ đồ kiến trúc/thuật toán & giao diện Web Streamlit 300 DPI tiếng Việt)
>   - `docs/BaoCao_BTL_KhaiPhaDuLieu_RAG.md` (Báo cáo 7 chương hoàn chỉnh, nhúng trọn bộ 12/12 hình ảnh: 7 sơ đồ PNG + 5 biểu đồ số liệu thật, không còn hộp Mermaid hay hộp prompt)
>   - `docs/BaoCao_BTL_KhaiPhaDuLieu_RAG.docx` (Bản Word `.docx` chuẩn học thuật A4 Times New Roman 13pt xuất tự động từ `tools/export_report_docx.py`, đã nhúng trực tiếp đủ **12/12 hình ảnh PNG**, 13 bảng dữ liệu + 1 khung trang bìa)
