# Hệ Thống Hỗ Trợ Chẩn Đoán Bệnh ICD-10 Bằng AI (Advanced Modular RAG)

Dự án Bài tập lớn môn **Khai Phá Dữ Liệu (Data Mining)**.  
Xây dựng hệ thống trợ lý sàng lọc và định hướng chẩn đoán bệnh theo danh mục **ICD-10 Bộ Y tế Việt Nam** dựa trên kiến trúc **Advanced Modular RAG** và **Không gian Vector Đặc trưng Đa tầng** (Sparse BM25 + 768-D Dense Semantic Vector + Clinical Symptom-Weight Vector).

Toàn bộ các thuật toán khai phá dữ liệu cốt lõi (`MedicalPreprocessor + NegEx`, `MedicalSemanticChunker`, `InHouseBM25`, `PureVectorStore Cosine KNN`, `Reciprocal Rank Fusion`, `Clinical Cross-Feature Reranker`, `MedicalRAGEvaluator`) đều được **tự cài đặt từ đầu (From Scratch)** bằng Python/NumPy — không dùng thư viện NLP/Search hộp đen (NLTK, SpaCy, FAISS, LangChain).

---

## 📌 Tính Năng & Kiến Trúc Nổi Bật

- **Kho Tri Thức Y Khoa Chuẩn Hóa (KDD ETL):**
  - Khử trùng lặp 5.723 dòng CSV gốc → **1.948 mã bệnh ICD-10 duy nhất** thuộc 5 chương trọng điểm (`D` Huyết học, `I` Tim mạch, `J` Hô hấp, `K` Tiêu hóa, `X` Ngoại nhân).
  - Phân đoạn ngữ nghĩa thành **8.925 chunks** + **271 vector triệu chứng 768 chiều** (`bkai-foundation-models/vietnamese-bi-encoder`).
- **Tiền Xử Lý Ngôn Ngữ Y Tế Thông Minh (`src/preprocessor.py` + `config/medical_lexicon.json`):**
  - **Tách cực tính phủ định NegEx (CÓ vs KHÔNG):** Phân biệt tường minh triệu chứng bệnh nhân xác nhận **CÓ** với triệu chứng xác nhận **KHÔNG CÓ** (kèm bảo toàn cụm giả-phủ định dương tính như *"ho không có đờm" → "ho khan"*, *"không ngủ được" → "mất ngủ"*).
  - **Khôi phục dấu tiếng Việt tự động (Data-Driven):** Xây dựng tự động từ 271 triệu chứng chuẩn trong `data/index/symptom_vocab.json` khi người dùng gõ không dấu.
  - **Tách cấu hình sạch (Zero Data Leakage):** Toàn bộ từ điển đồng nghĩa y khoa tổng quát và mẫu prompt được quản lý tách biệt trong thư mục `config/`.
- **Advanced Modular RAG 4 Tầng:**
  1. **Sparse Retrieval:** Tự lập trình Okapi BM25 ($k_1=1.5, b=0.75$).
  2. **Dense Semantic Retrieval:** Multi-clause 768-D vector search bằng tích vô hướng ma trận NumPy (`< 1 ms` trên CPU).
  3. **Hybrid Fusion:** Disease-level Reciprocal Rank Fusion (RRF, $k=60$).
  4. **Clinical Reranker & 3 Lớp An Toàn AI Chống Ảo Giác:**
     - *Lớp 1 — Adaptive Confidence Gate:* Chặn câu hỏi ngoài y khoa, câu hỏi ngoài 5 chương dữ liệu (vd: Nhãn khoa Chương H, Nội tiết Chương E, Chấn thương Chương S) và câu hỏi chỉ gồm triệu chứng phủ định (`all_negated`) ngay trước khi gọi LLM (`generation_ms = 0.0`).
     - *Lớp 2 — Prompt ICD-10 Whitelist:* Khóa cứng danh sách mã ICD-10 hợp lệ duy nhất được phép nhắc tới.
     - *Lớp 3 — Post-Generation Citation Verifier:* Hậu kiểm regex tự động quét mọi mã ICD-10 trong đầu ra LLM (có loại trừ false-positive như `vitamin B12` và dải mã chương `I00-I99`).
- **Suy Luận LLM Cục Bộ 100% Offline (`src/llm_client.py`):**
  - **Ollama Local (`qwen2.5:7b` — 100% Offline):** Bảo mật dữ liệu y tế tuyệt đối (không gửi triệu chứng bệnh nhân lên Internet), tích hợp cơ chế tự động fallback GPU → CPU (`num_gpu=0`) khi thiếu VRAM.
  - *(Hướng mở rộng tương lai: hỗ trợ máy chủ GPU vLLM / NVIDIA NIM OpenAI-compatible API cho triển khai đám mây tốc độ cao).*
- **Giao Diện Web Chat Nhiều Lượt (`app.py`):**
  - Hội thoại liên tục (`st.chat_input` + `st.chat_message`), tự động gộp triệu chứng xuyên suốt các lượt khám, hiển thị trực quan **✅ Triệu chứng CÓ** / **❌ Triệu chứng KHÔNG CÓ**, kèm cột **📚 Bằng chứng lâm sàng** Top-3 có trích dẫn theo từng lượt.

---

## 📊 Kết Quả Thực Nghiệm Chuẩn (Zero-Leakage & Reproducible)

### 1. Ablation Study trên 50 ca Golden Testset (`data/test_dataset_50.json`)
Đo trực tiếp trên mã nguồn sạch hiện tại (không chứa bất kỳ dòng đồng nghĩa rò rỉ tên bệnh nào):

| Cấu hình | Acc@1 | Recall@3 | MRR | Độ trễ truy xuất TB / Trung vị (CPU) |
|---|---:|---:|---:|---:|
| **M2 — Naive Dense (Vector 768-D thuần)** | 40.0% (20/50) | 54.0% (27/50) | 0.4600 | 0.360s *(median 0.104s)* |
| **M3 — Hybrid (BM25 + Dense + RRF)** | 60.0% (30/50) | 76.0% (38/50) | 0.6733 | 0.134s *(median 0.134s)* |
| **M4 — Full Advanced (Đề xuất)** | **80.0% (40/50)** | **82.0% (41/50)** | **0.8067** | **0.203s *(median 0.182s)*** |

> **Phân tích lỗi khoa học (Clinical Ambiguity):** Trong 9 ca chưa khớp mã ICD-10 chính xác ở M4, 7 ca (`TC02, TC03, TC12, TC15, TC19, TC21, TC24`) rơi vào các nhóm bệnh mà **33 đến 60 mã ICD-10 con chia sẻ 100% cùng bộ triệu chứng & trọng số** trong dữ liệu gốc (không thể phân biệt đơn trị chỉ từ triệu chứng cơ năng mà cần chẩn đoán phân biệt & xét nghiệm cận lâm sàng).

### 2. Đối chứng Zero-Shot `M1_no_rag` vs `M4_full_advanced` (`evaluation/m1_norag_vs_m4_comparison.md`)
Trên 12 ca thực nghiệm chạy LLM thật `qwen2.5:7b` (10 ca phân tầng 5 chương + 2 ca ngoài phạm vi):
- **`M1_no_rag` (Hỏi thẳng LLM không dùng RAG):** Chỉ đúng **5/10 (50%)** mã ICD-10 (nhầm Viêm tụy `K85 → K35`, Thalassaemia `D56 → K70`, Ban xuất huyết `D69 → I24.9`, Nhện cắn `X21 → T75.2/G44.8`, Ngộ độc rượu `X45 → I65.2/Z95.1`), phát sinh mã ngoài kho ở **6/12 ca (50%)**, 0% trích dẫn nguồn.
- **`M4_full_advanced` (Advanced RAG):** Đúng **10/10 Top-1 (100%)**, **Faithfulness = 100% (0 mã bịa)**, 100% có trích dẫn bằng chứng.

### 3. EDA Khai Phá Dữ Liệu (`evaluation/eda_report.md`) & Kiểm Thử Bệnh Nhân Thật (`patient_eval_20/`)
- **EDA chuẩn KDD (`tools/run_eda.py`):** 1.948 mã ICD-10 / 8.925 chunks / 271 triệu chứng chỉ tạo ra **338 hồ sơ triệu chứng duy nhất** (1.442 bệnh = 74.0% chia sẻ cùng bộ triệu chứng, cụm lớn nhất 150 bệnh) → giải thích định lượng vì sao cần Top-3 chẩn đoán phân biệt & IDF-weighted Reranking.
- **Bộ Stress-Test 20 ca (`evaluation/stress_test_reports/SUMMARY.md`):** 20/20 PASS (tầng Retrieval/NegEx/Gate), Faithfulness = 100% trên LLM thật.
- **Bộ 20 ca Góc nhìn Bệnh nhân thật (`patient_eval_20/COMPARISON_REPORT.md`):** 17/20 PASS (85%) ở chế độ từ điển tĩnh (khớp 1:1 giữa Tuyến 1 No-LLM và Tuyến 2 With-LLM `qwen2.5:7b`, Faithfulness 100%); bật **`MedicalQueryRewriter`** xử lý gọn 3/3 ca còn lại (`P04, P05, P11`) → tương đương **20/20 (100%)** mà không sửa từ điển.

---

## 🏗️ Cấu Trúc Thư Mục

```text
KhaiPhaDuLieu/
├── config/                         # Cấu hình ngôn ngữ & prompt (tách khỏi code Python)
│   ├── medical_lexicon.json        # Từ điển đồng nghĩa y khoa tổng quát, stopwords, miền
│   └── prompts.json                # System prompt & 4 mẫu prompt có khóa ICD-10
├── data/
│   ├── raw/                        # Tầng dữ liệu gốc Bộ Y tế (DM ICD10-19_8_BYT.xlsx, CSV nguồn)
│   ├── corpus/                     # 1.948 hồ sơ bệnh học Markdown chuẩn hóa NFC
│   ├── corpus_master.json          # Kho tri thức bệnh học hợp nhất (1.948 mã ICD-10)
│   ├── index/                      # Chỉ mục BM25, embeddings 768-D, symptom_vocab (271)
│   ├── test_dataset_50.json        # 50 ca Golden Testset chuẩn
│   └── stress_test_20.json         # 20 ca Stress-Test độc lập 5 nhóm
├── src/                            # Mã nguồn thuật toán tự cài đặt 100%
│   ├── preprocessor.py             # Chuẩn hóa, đồng nghĩa, NegEx CÓ/KHÔNG, khôi phục dấu
│   ├── chunker.py                  # Semantic Chunking bảo toàn metadata
│   ├── bm25.py                     # Okapi BM25 tự cài đặt
│   ├── vector_store.py             # Kho vector NumPy & Cosine KNN
│   ├── embedder.py                 # Wrapper Local Vietnamese Bi-Encoder (768-D)
│   ├── hybrid_fusion.py            # Reciprocal Rank Fusion (chunk & disease-level)
│   ├── reranker.py                 # 3-Tier Clinical Cross-Feature Reranker + phạt phủ định
│   ├── prompt_builder.py           # Prompt Grounding, ICD-10 Whitelist & Citations
│   ├── llm_client.py               # OllamaClient (100% Offline + tự động CPU fallback)
│   ├── rag_pipeline.py             # Điều phối Advanced RAG + 3 tầng chống ảo giác
│   ├── naive_rag.py                # Baseline Naive RAG (M2)
│   └── evaluator.py                # Acc@1, Recall@3, MRR, Faithfulness
├── tests/                          # 7 bộ kiểm thử đơn vị & tích hợp (100% PASS)
│   ├── test_preprocessor.py
│   ├── test_chunker.py
│   ├── test_dataset_validation.py
│   ├── test_bm25.py
│   ├── test_retrievers.py
│   ├── test_naive_rag_unit.py
│   └── test_pipeline.py
├── tools/                          # Scripts ETL, đánh giá, vẽ sơ đồ & xuất báo cáo
│   ├── extract_byt_icd10.py        # Trích lọc trực tiếp từ DM ICD10-19_8_BYT.xlsx (thuần Python)
│   ├── synthesize_corpus.py        # ETL chuẩn hóa NFC, khử trùng lặp, Bottom-Up Roll-up
│   ├── build_indices.py            # Xây dựng BM25 Index + Vector 768-D + Symptom Space
│   ├── build_testset_50.py         # Xây dựng 50 ca Golden Testset
│   ├── run_eda.py                  # Phân tích EDA chuẩn KDD & 2 biểu đồ EDA
│   ├── run_ablation_study.py       # Chạy Ablation 50 ca (--retrieval-only hoặc E2E LLM)
│   ├── run_m1_norag_baseline.py    # Đối chứng Zero-Shot M1_no_rag vs M4_full_advanced
│   ├── run_stress_test_20.py       # Chạy Stress-Test 20 ca (--with-llm tùy chọn)
│   ├── plot_results.py             # Sinh 3 biểu đồ PNG Ablation vào assets/charts/
│   ├── render_diagrams.py          # Vẽ 7 sơ đồ kiến trúc & giao diện 300 DPI vào assets/diagrams/
│   ├── export_report_docx.py       # Xuất báo cáo Markdown sang Word (.docx) chuẩn A4
│   └── colab_ollama_gpu_server.ipynb # (Tùy chọn) Chạy Ollama GPU T4 trên Colab cho máy không cài Ollama
├── docs/                           # Báo cáo BTL chuẩn học thuật (.md & .docx nhúng đủ 12 ảnh)
├── evaluation/                     # Báo cáo CSV/JSON/MD & nhật ký các đợt kiểm thử
├── assets/                         # 5 biểu đồ số liệu (charts/) + 7 sơ đồ 300 DPI (diagrams/)
├── app.py                          # Giao diện Web Chat RAG nhiều lượt (Streamlit)
├── requirements.txt
└── KeHoach.md                      # Tài liệu thiết kế hệ thống chi tiết
```

---

## 🚀 Hướng Dẫn Cài Đặt Cho Thành Viên Mới (Pull Về Là Chạy Ngon)

> **Lưu ý quan trọng:** Theo chuẩn Git, thư mục trọng số mô hình (`models/`, ~540 MB) và thư mục chỉ mục nhị phân (`data/index/`) không đẩy lên GitHub. Sau khi `git clone` / `git pull` lần đầu, thành viên chỉ cần chạy đúng **Bước 3 (`build_indices.py`)** một lần duy nhất để tự động tải model và dựng chỉ mục trên máy.

### Bước 1: Yêu cầu môi trường & máy chủ Ollama (chọn 1 trong 2 cách)
- Python **3.10 – 3.12** (khuyến nghị Python 3.11 hoặc 3.12)
- **Cách 1 — Chạy cục bộ 100% Offline (Mặc định):** Cài đặt [Ollama](https://ollama.com) và tải mô hình `qwen2.5:7b` (1 lần):
  ```powershell
  ollama pull qwen2.5:7b
  ```
- **Cách 2 — Không cần cài Ollama trên máy (dùng GPU T4 miễn phí trên Google Colab, ~2–4s/câu):**
  Mở tệp [`tools/colab_ollama_gpu_server.ipynb`](tools/colab_ollama_gpu_server.ipynb) trên Google Colab (chọn **Runtime → T4 GPU → Run all**), copy URL `https://xxxx.trycloudflare.com`, rồi trên giao diện `app.py` chọn **Remote Ollama URL** và dán vào (bấm **🔌 Kiểm tra kết nối Ollama**).

### Bước 2: Tạo môi trường ảo và cài thư viện Python
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Bước 3: Dựng chỉ mục tìm kiếm & tải mô hình Embedding cục bộ *(chạy 1 lần sau khi pull)*
```powershell
.\.venv\Scripts\python.exe tools\build_indices.py
```
*(Lệnh này tự động tải `bkai-foundation-models/vietnamese-bi-encoder` vào `models/` và sinh trọn bộ `data/index/`: `bm25_index.json`, `embeddings.npy`, `metadata.json`, `symptom_embeddings.npy`, `symptom_vocab.json`. Nếu muốn chạy lại cả khâu trích lọc từ Excel gốc Bộ Y tế `data/raw/DM ICD10-19_8_BYT.xlsx`, chạy trước `tools\extract_byt_icd10.py` và `tools\synthesize_corpus.py`.)*

### Bước 4: Khởi chạy Giao diện Web Chat (Streamlit)
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Mở trình duyệt tại `http://localhost:8501`.

### Bước 5: Chạy kiểm thử tự động & tái lập thực nghiệm *(tùy chọn)*
```powershell
# Kiểm thử 7/7 bộ Unit Test & Integration Test
.\.venv\Scripts\python.exe tests\test_preprocessor.py
.\.venv\Scripts\python.exe tests\test_chunker.py
.\.venv\Scripts\python.exe tests\test_dataset_validation.py
.\.venv\Scripts\python.exe tests\test_bm25.py
.\.venv\Scripts\python.exe tests\test_retrievers.py
.\.venv\Scripts\python.exe tests\test_naive_rag_unit.py
.\.venv\Scripts\python.exe tests\test_pipeline.py

# Tái lập nhanh bảng Ablation 50 ca (Zero-Leakage Retrieval, ~25 giây)
.\.venv\Scripts\python.exe tools\run_ablation_study.py --retrieval-only

# Vẽ lại 5 biểu đồ số liệu & 7 sơ đồ kiến trúc 300 DPI
.\.venv\Scripts\python.exe tools\run_eda.py
.\.venv\Scripts\python.exe tools\plot_results.py --csv evaluation\ablation_benchmark_results.csv
.\.venv\Scripts\python.exe tools\render_diagrams.py

# Chạy bộ Stress-Test 20 ca (thêm --with-llm để chạy End-to-End có Ollama thật)
.\.venv\Scripts\python.exe tools\run_stress_test_20.py --round 5 --note "Kiem chung"
```
