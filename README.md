# Hệ Thống Hỗ Trợ Chẩn Đoán Bệnh Bằng AI (Advanced RAG & Multi-Vector Space)

Dự án Bài tập lớn môn **Khai Phá Dữ Liệu (Data Mining)**.
Xây dựng hệ thống trợ lý chẩn đoán bệnh lâm sàng bằng AI thông qua mô hình **Advanced RAG (Retrieval-Augmented Generation)** và **Không gian Vector Đặc trưng Đa tầng (Sparse BM25 + Dense Semantic Vector + Clinical Symptom Weights)**.

Toàn bộ các thuật toán cốt lõi (BM25, Cosine KNN Vector Store, Reciprocal Rank Fusion - RRF, Evaluator) đều được **tự cài đặt từ đầu (From Scratch / In-House)** bằng Python/Numpy.

---

## 📌 Tính Năng Nổi Bật

* **Kiến trúc Advanced RAG Đa Tầng:**
  * **Sparse Lexical Search:** Tự lập trình thuật toán Okapi BM25 từ công thức toán học ($IDF, TF, k_1, b, avgdl$).
  * **Dense Semantic Search:** Tự lập trình kho lưu trữ ma trận nhị phân Numpy và thuật toán tìm kiếm láng giềng gần nhất Cosine KNN.
  * **Dung hợp Thứ hạng RRF:** Thuật toán Reciprocal Rank Fusion kết hợp hai không gian tìm kiếm, loại bỏ độ lệch điểm số.
  * **Cross-Encoder Reranker:** Tái phân hạng ngữ nghĩa sâu, chọn lọc Top 3 đoạn trích dẫn đắt giá nhất.
* **Cơ Sở Tri Thức Chuẩn Hóa:**
  * Hơn **5.700 bệnh** và **6.280 liên kết triệu chứng lâm sàng** chuẩn hóa theo danh mục ICD-10 của Bộ Y tế Việt Nam.
* **Độc Lập & Bảo Mật 100% Cục Bộ (Fully Offline):**
  * Mô hình sinh chẩn đoán: Local Ollama `qwen2.5:7b`.
  * Mô hình trích xuất vector: Local in-process model (tự động cache vào thư mục `./models/`).
  * Không tốn chi phí gọi API đám mây, bảo mật dữ liệu y tế tuyệt đối.
* **Đánh Giá Định Lượng Khoa Học:**
  * Bộ Golden Testset gồm **50 ca bệnh lâm sàng chuẩn** bao quát 5 chương bệnh trọng điểm (Hô hấp, Tiêu hóa, Tim mạch, Máu, Ngoại sinh).
  * Nghiên cứu đối sánh bóc tách (Ablation Study): No-RAG vs Naive RAG vs Hybrid RAG vs Advanced RAG.

---

## 🏗️ Cấu Trúc Thư Mục

```text
KhaiPhaDuLieu/
├── data/
│   ├── corpus/                     # 5.723 hồ sơ bệnh học Markdown đã cấu trúc hóa
│   ├── corpus_master.json          # File tổng hợp toàn bộ tri thức y tế
│   └── test_dataset_50.json        # 50 ca kiểm thử lâm sàng chuẩn
├── src/                            # Mã nguồn giải thuật tự xây dựng 100%
│   ├── preprocessor.py             # Tiền xử lý, chuẩn hóa từ đồng nghĩa y khoa
│   ├── chunker.py                  # Semantic Chunking phân đoạn bệnh học
│   ├── bm25.py                     # Thuật toán Okapi BM25
│   ├── vector_store.py             # Kho lưu trữ và thuật toán Cosine KNN
│   ├── embedder.py                 # Module trích xuất vector nhúng cục bộ
│   ├── hybrid_fusion.py            # Thuật toán Reciprocal Rank Fusion (RRF)
│   ├── reranker.py                 # Cross-Encoder Reranker
│   ├── prompt_builder.py           # Khung Prompt ràng buộc y tế & trích dẫn nguồn
│   ├── llm_client.py               # Client giao tiếp Local Ollama (qwen2.5:7b)
│   ├── rag_pipeline.py             # Điều phối viên toàn bộ Advanced RAG Pipeline
│   └── evaluator.py                # Đo lường Top-K, MRR, Faithfulness
├── tools/                          # Các kịch bản tự động hóa
│   ├── synthesize_corpus.py        # ETL tổng hợp dữ liệu ban đầu
│   └── build_testset_50.py         # Mở rộng bộ Golden Testset
├── tests/                          # Bộ kiểm thử đơn vị và tích hợp (Unit Tests)
│   ├── test_preprocessor.py
│   ├── test_chunker.py
│   └── test_dataset_validation.py
├── app.py                          # Giao diện Web Dashboard tương tác (Streamlit)
├── requirements.txt                # Danh mục thư viện cần thiết
├── .gitignore                      # Bỏ qua models/, .venv/
└── KeHoach.md                      # Tài liệu thiết kế hệ thống chi tiết
```

---

## 🚀 Hướng Dẫn Cài Đặt & Chạy

### 1. Yêu cầu Tiên quyết
* Python 3.10+
* Đã cài đặt [Ollama](https://ollama.com) và tải mô hình:
  ```bash
  ollama run qwen2.5:7b
  ```

### 2. Cài đặt Môi trường
```bash
# Clone repository
git clone <URL_REPO_CUA_BAN>
cd KhaiPhaDuLieu

# Kích hoạt môi trường ảo (ví dụ trên Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Cài đặt các thư viện cần thiết
pip install -r requirements.txt
```

### 3. Chạy Kiểm Thử Hệ Thống (Unit Tests)
```bash
python tests/test_preprocessor.py
python tests/test_chunker.py
python tests/test_dataset_validation.py
```

### 4. Khởi Chạy Ứng Dụng Demo (Streamlit)
```bash
streamlit run app.py
```
