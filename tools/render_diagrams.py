"""tools/render_diagrams.py — Vẽ 6 sơ đồ kiến trúc & thuật toán chuẩn học thuật (300 DPI, tiếng Việt).

Xuất ra thư mục: assets/diagrams/
  1. fig1_1_kdd_rag.png              — Hình 1.1: Quy trình KDD 5 giai đoạn tích hợp Advanced Modular RAG
  2. fig1_2_multi_vector_space.png   — Hình 1.2: Không gian Vector Đặc trưng Đa tầng (3-Tier Vector Space)
  3. fig2_1_etl_pipeline.png         — Hình 2.1: Luồng ETL từ Excel gốc Bộ Y tế -> Multi-Index
  4. fig3_1_system_architecture.png  — Hình 3.1: Kiến trúc tổng thể 2 pha (Offline & Online)
  5. fig3_2_negex_rewriter.png       — Hình 3.2: Luồng Tiền xử lý NegEx Tiếng Việt & Query Rewriter
  6. fig3_3_safety_sequence.png      — Hình 3.3: Biểu đồ tuần tự Cơ chế 3 Lớp An toàn AI chống ảo giác
"""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _new_canvas(w: float = 16.0, h: float = 8.5, title: str = "", subtitle: str = ""):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    if title:
        ax.text(
            50, 96.2, title,
            ha="center", va="center", fontsize=15.5, fontweight="bold", color="#0D47A1",
        )
    if subtitle:
        ax.text(
            50, 91.8, subtitle,
            ha="center", va="center", fontsize=10.5, style="italic", color="#475569",
        )
    return fig, ax


def _box(
    ax, x: float, y: float, w: float, h: float,
    title: str, body: str = "",
    fc: str = "#EFF6FF", ec: str = "#1D4ED8",
    title_color: str = "#0F172A", body_color: str = "#334155",
    title_size: float = 10.5, body_size: float = 8.8,
    lw: float = 1.8, pad: float = 0.6, header_bar: str = "",
):
    # Đổ bóng nhẹ
    shadow = FancyBboxPatch(
        (x + 0.35, y - 0.55), w, h,
        boxstyle=f"round,pad={pad},rounding_size=1.4",
        facecolor="#CBD5E1", edgecolor="none", alpha=0.45, zorder=2,
    )
    ax.add_patch(shadow)

    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad={pad},rounding_size=1.4",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3,
    )
    ax.add_patch(patch)

    if header_bar:
        hbar_h = min(h * 0.34, 6.2)
        hbar = FancyBboxPatch(
            (x, y + h - hbar_h), w, hbar_h,
            boxstyle=f"round,pad={pad},rounding_size=1.2",
            facecolor=header_bar, edgecolor=ec, linewidth=lw * 0.7, zorder=4,
        )
        ax.add_patch(hbar)
        ax.text(
            x + w / 2, y + h - hbar_h / 2, title,
            ha="center", va="center", fontsize=title_size, fontweight="bold",
            color="#FFFFFF", zorder=5,
        )
        if body:
            ax.text(
                x + w / 2, y + (h - hbar_h) / 2, body,
                ha="center", va="center", fontsize=body_size, color=body_color,
                linespacing=1.35, zorder=5,
            )
    else:
        if body:
            ax.text(
                x + w / 2, y + h * 0.68, title,
                ha="center", va="center", fontsize=title_size, fontweight="bold",
                color=title_color, linespacing=1.2, zorder=5,
            )
            ax.text(
                x + w / 2, y + h * 0.30, body,
                ha="center", va="center", fontsize=body_size, color=body_color,
                linespacing=1.32, zorder=5,
            )
        else:
            ax.text(
                x + w / 2, y + h / 2, title,
                ha="center", va="center", fontsize=title_size, fontweight="bold",
                color=title_color, linespacing=1.25, zorder=5,
            )


def _arrow(ax, x1: float, y1: float, x2: float, y2: float, color: str = "#334155",
           lw: float = 1.9, ls: str = "-", rad: float = 0.0, label: str = "",
           lx: float = None, ly: float = None, label_color: str = "#1E293B"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4.5",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=lw, linestyle=ls, zorder=6,
    )
    ax.add_patch(arr)
    if label:
        mx = lx if lx is not None else (x1 + x2) / 2
        my = ly if ly is not None else (y1 + y2) / 2 + 1.8
        ax.text(
            mx, my, label, ha="center", va="center", fontsize=8.3,
            fontweight="bold", color=label_color,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor="none", alpha=0.88),
            zorder=7,
        )


def _zone(ax, x: float, y: float, w: float, h: float, title: str,
          fc: str = "#F8FAFC", ec: str = "#94A3B8", title_color: str = "#0F172A"):
    rect = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.5,rounding_size=1.8",
        facecolor=fc, edgecolor=ec, linewidth=1.5, linestyle="--", zorder=1,
    )
    ax.add_patch(rect)
    ax.text(
        x + 1.5, y + h - 2.3, title,
        ha="left", va="center", fontsize=10.0, fontweight="bold", color=title_color, zorder=2,
    )


def _save(fig, name: str):
    path = OUT_DIR / name
    fig.savefig(str(path), dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"[SAVED] {path.name}")


# ==============================================================================
# HÌNH 1.1: QUY TRÌNH KDD 5 GIAI ĐOẠN TÍCH HỢP ADVANCED MODULAR RAG
# ==============================================================================
def render_fig1_1():
    fig, ax = _new_canvas(
        16.0, 6.8,
        title="HÌNH 1.1: QUY TRÌNH KHAI PHÁ DỮ LIỆU KDD 5 GIAI ĐOẠN TÍCH HỢP ADVANCED MODULAR RAG",
        subtitle="Chuẩn hóa toàn trình từ tệp gốc Bộ Y tế (DM ICD10-19_8_BYT.xlsx) đến Suy luận lâm sàng có trích dẫn",
    )

    stages = [
        ("1. Selection & ETL", "#1E40AF", "#EFF6FF",
         "• DM ICD10-19_8_BYT.xlsx\n  (36.694 dòng gốc BYT)\n• Lọc 5 chương D, I, J, K, X\n  (5.723 dòng -> 1.948 mã)\n• Bảng triệu chứng (6.285)"),
        ("2. Preprocessing & EDA", "#0F766E", "#F0FDFA",
         "• Chuẩn hóa NFC (vá 211 lỗi)\n• Bottom-Up Roll-up\n  (1.650 mã có triệu chứng)\n• EDA: 338 hồ sơ duy nhất,\n  74% trùng lặp, IDF & 5×5"),
        ("3. Transformation", "#4338CA", "#EEF2FF",
         "• MedicalSemanticChunker\n  (8.925 semantic chunks)\n• BM25 Inverted Index\n• Dense Matrix 8925×768\n• Symptom Matrix 271×768"),
        ("4. Data Mining & RAG", "#B45309", "#FFFBEB",
         "• NegEx CÓ/KHÔNG +\n  Khôi phục dấu tự động\n• Hybrid BM25 + Cosine KNN\n• Disease-Level RRF (k=60)\n• Clinical 3-Tier Reranker"),
        ("5. Grounded Gen & Audit", "#15803D", "#F0FDF4",
         "• 3 Lớp An toàn AI\n  (Gate -> Whitelist -> Verify)\n• Ollama 100% Offline\n• Trích dẫn Top-3 Bộ Y tế\n• Ablation & Faithfulness"),
    ]

    w, h = 16.8, 52.0
    gap = 2.8
    start_x = 2.4
    y = 26.0

    for idx, (st_title, hdr_col, bg_col, body) in enumerate(stages):
        x = start_x + idx * (w + gap)
        _box(ax, x, y, w, h, st_title, body, fc=bg_col, ec=hdr_col,
             header_bar=hdr_col, title_size=9.8, body_size=8.6)
        if idx < len(stages) - 1:
            _arrow(ax, x + w + 0.7, y + h / 2, x + w + gap - 0.7, y + h / 2,
                   color="#334155", lw=2.2)

    # Thanh phản hồi đánh giá ở đáy
    _box(ax, 12.0, 5.5, 76.0, 11.0,
         "VÒNG LẶP ĐÁNH GIÁ & KIỂM ĐỊNH KHOA HỌC (ZERO DATA LEAKAGE)",
         "7/7 Unit Tests PASS  |  Ablation 50 ca (40% -> 60% -> 80% Acc@1)  |  M1 vs M4 (50% -> 100%)  |  Stress-Test 20/20  |  Bệnh nhân thật 17/20 -> 20/20",
         fc="#F8FAFC", ec="#475569", title_color="#0F172A", body_color="#334155",
         title_size=9.5, body_size=8.6, lw=1.4)
    _arrow(ax, 89.0, 25.0, 88.0, 17.5, color="#15803D", lw=1.6, ls="--")
    _arrow(ax, 12.0, 11.0, 10.8, 25.0, color="#1E40AF", lw=1.6, ls="--")

    _save(fig, "fig1_1_kdd_rag.png")


# ==============================================================================
# HÌNH 1.2: KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG
# ==============================================================================
def render_fig1_2():
    fig, ax = _new_canvas(
        16.0, 8.2,
        title="HÌNH 1.2: KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG (MULTI-TIER FEATURE VECTOR SPACE)",
        subtitle="Kết hợp bổ trợ giữa Không gian Thưa (BM25), Không gian Dày (768-D) và Không gian Trọng số Lâm sàng (IDF + NegEx)",
    )

    # Query top
    _box(ax, 30.0, 77.5, 40.0, 9.5,
         "TRUY VẤN BỆNH NHÂN ĐÃ TIỀN XỬ LÝ (Q⁺, Q⁻)",
         "Mệnh đề khẳng định Q⁺ (CÓ)  |  Mệnh đề phủ định Q⁻ (KHÔNG)  |  Mã ICD-10 (nếu có)",
         fc="#E0F2FE", ec="#0284C7", title_color="#0C4A6E", title_size=10.5, body_size=8.7)

    # 3 Pillars
    _box(ax, 3.5, 43.0, 28.0, 25.0,
         "TẦNG 1: KHÔNG GIAN THƯA (BM25)",
         "• Mô hình xác suất Okapi BM25\n  (k₁ = 1.5, b = 0.75, N = 8.925)\n• Chỉ mục ngược Inverted Index\n• Nhạy tuyệt đối với mã ICD-10\n  (J09, K74.3) & thuật ngữ hiếm",
         fc="#EFF6FF", ec="#1D4ED8", header_bar="#1D4ED8", title_size=9.8, body_size=8.8)

    _box(ax, 36.0, 43.0, 28.0, 25.0,
         "TẦNG 2: KHÔNG GIAN DÀY (768-D)",
         "• Mô hình tiếng Việt cục bộ:\n  bkai-vietnamese-bi-encoder\n• Ma trận L2-norm: 8.925 × 768\n• Cosine KNN thuần NumPy (< 1 ms)\n• Hiểu câu đời thường & đồng nghĩa",
         fc="#F5F3FF", ec="#6D28D9", header_bar="#6D28D9", title_size=9.8, body_size=8.8)

    _box(ax, 68.5, 43.0, 28.0, 25.0,
         "TẦNG 3: LÂM SÀNG (SYMPTOM-IDF)",
         "• Ma trận 271 triệu chứng chuẩn\n  E_sym (271 × 768) + Trọng số\n• Ưu tiên triệu chứng đặc hiệu\n  (IDF cao, giảm nhiễu Sốt/Mệt)\n• Phạt Negation Penalty khi khớp Q⁻",
         fc="#ECFDF5", ec="#047857", header_bar="#047857", title_size=9.8, body_size=8.8)

    _arrow(ax, 38.0, 77.0, 17.5, 69.0, color="#1D4ED8", lw=2.0)
    _arrow(ax, 50.0, 77.0, 50.0, 69.0, color="#6D28D9", lw=2.0)
    _arrow(ax, 62.0, 77.0, 82.5, 69.0, color="#047857", lw=2.0)

    # RRF Fusion
    _box(ax, 10.5, 22.5, 46.0, 13.0,
         "DUNG HỢP THỨ HẠNG CẤP BỆNH — DISEASE-LEVEL RRF (k = 60)",
         "Top-400 Sparse + Top-400 Dense  ->  Score_RRF = Σ 1/(60 + r_m)\n->  Hợp nhất thành Top-150 mã bệnh duy nhất cho Reranker",
         fc="#FFF7ED", ec="#C2410C", header_bar="#C2410C", title_size=9.5, body_size=8.5)

    _arrow(ax, 17.5, 42.3, 27.0, 35.8, color="#1D4ED8", lw=2.0)
    _arrow(ax, 50.0, 42.3, 41.0, 35.8, color="#6D28D9", lw=2.0)

    # Reranker bottom
    _box(ax, 18.0, 4.0, 64.0, 13.0,
         "CLINICAL CROSS-FEATURE RERANKER (HỢP NHẤT 3 TẦNG -> TOP-3 BẰNG CHỨNG)",
         "Trọng số hợp nhất: ICD Match (0,22) + Clinical IDF - NegPenalty (0,36) + Dense 768-D (0,14) + Title/Lexical (0,20) + BM25/RRF (0,08)\n"
         "->  Đầu ra: Top-3 hồ sơ bệnh học ICD-10 có căn cứ vững chắc nhất kèm điểm tin cậy lâm sàng",
         fc="#EFF6FF", ec="#0F172A", header_bar="#0D47A1", title_size=9.8, body_size=8.6)

    _arrow(ax, 35.0, 22.8, 42.0, 17.8, color="#C2410C", lw=2.2)
    _arrow(ax, 82.5, 42.3, 68.0, 17.8, color="#047857", lw=2.2, label="Vector triệu chứng &\nNegation Penalty", lx=80.5, ly=28.5, label_color="#047857")

    _save(fig, "fig1_2_multi_vector_space.png")


# ==============================================================================
# HÌNH 2.1: LUỒNG ETL TỪ EXCEL GỐC BỘ Y TẾ -> MULTI-INDEX
# ==============================================================================
def render_fig2_1():
    fig, ax = _new_canvas(
        16.0, 8.2,
        title="HÌNH 2.1: LUỒNG ETL CHUẨN KDD TỪ DỮ LIỆU GỐC BỘ Y TẾ ĐẾN KHO CHỈ MỤC ĐA TẦNG",
        subtitle="Tầng dữ liệu thô bất biến (data/raw/) -> Trích lọc tự động BYT -> Làm sạch NFC -> Roll-up phân cấp -> Multi-Index",
    )

    _zone(ax, 2.0, 10.0, 26.5, 76.0, "1. DỮ LIỆU THÔ (data/raw/)", fc="#F8FAFC", ec="#64748B", title_color="#334155")
    _box(ax, 3.8, 61.0, 23.0, 17.5,
         "DM ICD10-19_8_BYT.xlsx",
         "Danh mục gốc Bộ Y tế VN\n(36.694 dòng, ban hành 08/2021)\n22 chương bệnh chuẩn WHO",
         fc="#EFF6FF", ec="#1D4ED8", header_bar="#1D4ED8", title_size=9.2, body_size=8.3)
    _box(ax, 3.8, 37.5, 23.0, 17.5,
         "quan_he_trieu_chung.csv",
         "Bảng tri thức lâm sàng 5 chương\n6.285 liên kết (Mã, Triệu chứng)\n271 triệu chứng (w từ 0,50 đến 0,95)",
         fc="#F0FDFA", ec="#0F766E", header_bar="#0F766E", title_size=9.2, body_size=8.3)
    _box(ax, 3.8, 14.0, 23.0, 17.5,
         "icd10_cac_chuong_goc.csv",
         "Ánh xạ dải mã 22 chương bệnh\n(Chương D, I, J, K, X và tên\ntiếng Việt chuẩn Bộ Y tế)",
         fc="#FEFCE8", ec="#A16207", header_bar="#A16207", title_size=9.2, body_size=8.3)

    _zone(ax, 32.0, 10.0, 36.5, 76.0, "2. TIỀN XỬ LÝ & BIẾN ĐỔI KDD (tools/)", fc="#FFFDF5", ec="#D97706", title_color="#92400E")
    _box(ax, 34.0, 62.5, 32.5, 16.0,
         "tools/extract_byt_icd10.py (Thuần Python)",
         "• Tự đọc OOXML .xlsx (không phụ thuộc openpyxl)\n• Dò header tự động, lọc 5 chương D/I/J/K/X\n• 36.694 -> 5.723 dòng (Audit 211 lỗi NFD)",
         fc="#FFFFFF", ec="#1D4ED8", title_color="#1E3A8A", title_size=9.3, body_size=8.3)
    _box(ax, 34.0, 38.5, 32.5, 18.0,
         "tools/synthesize_corpus.py (Làm sạch & Roll-up)",
         "• Chuẩn hóa Unicode NFC toàn cục\n• Khử trùng 5.723 -> 1.948 mã ICD-10 duy nhất\n• Majority Vote + Aliases | Bottom-Up Roll-up\n  (Xyy.z -> Xyy) đạt 1.650 bệnh có triệu chứng",
         fc="#FFFFFF", ec="#0F766E", title_color="#115E59", title_size=9.3, body_size=8.3)
    _box(ax, 34.0, 14.0, 32.5, 18.0,
         "MedicalSemanticChunker & Data Quality Gate",
         "• Xuất 1.948 file .md + data/corpus_master.json\n• Cắt đoạn theo mục bệnh học -> 8.925 chunks\n  (TB 75,1 từ/chunk, bảo toàn metadata)\n• Data Quality Gate: PASS 100% (NFC & 1:1)",
         fc="#FFFFFF", ec="#7C3AED", title_color="#4C1D95", title_size=9.3, body_size=8.3)

    _zone(ax, 72.0, 10.0, 26.0, 76.0, "3. CHỈ MỤC ĐA TẦNG (data/index/)", fc="#F0FDF4", ec="#16A34A", title_color="#166534")
    _box(ax, 73.8, 61.0, 22.4, 17.5,
         "bm25_index.json",
         "Chỉ mục ngược Okapi BM25\n8.925 chunks | k₁=1.5, b=0.75\nTruy vấn CPU ~6–12 ms",
         fc="#FFFFFF", ec="#1D4ED8", header_bar="#1D4ED8", title_size=9.2, body_size=8.3)
    _box(ax, 73.8, 37.5, 22.4, 17.5,
         "embeddings.npy + metadata",
         "Ma trận Dense chuẩn hóa L2\nKích thước: 8.925 × 768 (float32)\nCosine KNN CPU ~0,31 ms",
         fc="#FFFFFF", ec="#6D28D9", header_bar="#6D28D9", title_size=9.2, body_size=8.3)
    _box(ax, 73.8, 14.0, 22.4, 17.5,
         "symptom_embeddings.npy",
         "Không gian 271 triệu chứng chuẩn\nKích thước: 271 × 768 (float32)\n+ symptom_vocab.json (bù dấu)",
         fc="#FFFFFF", ec="#047857", header_bar="#047857", title_size=9.2, body_size=8.3)

    # Arrows
    _arrow(ax, 27.3, 70.0, 33.4, 70.5, color="#1D4ED8", lw=2.0)
    _arrow(ax, 27.3, 46.5, 33.4, 47.5, color="#0F766E", lw=2.0)
    _arrow(ax, 27.3, 22.5, 33.4, 42.0, color="#A16207", lw=1.7)
    _arrow(ax, 50.2, 62.0, 50.2, 57.2, color="#334155", lw=2.0)
    _arrow(ax, 50.2, 37.8, 50.2, 32.8, color="#334155", lw=2.0)
    _arrow(ax, 67.2, 26.0, 73.2, 69.0, color="#1D4ED8", lw=1.8)
    _arrow(ax, 67.2, 23.0, 73.2, 46.0, color="#6D28D9", lw=1.8)
    _arrow(ax, 67.2, 20.0, 73.2, 22.5, color="#047857", lw=1.8)

    _save(fig, "fig2_1_etl_pipeline.png")


# ==============================================================================
# HÌNH 3.1: KIẾN TRÚC TỔNG THỂ 2 PHA (OFFLINE & ONLINE)
# ==============================================================================
def render_fig3_1():
    fig, ax = _new_canvas(
        16.0, 9.2,
        title="HÌNH 3.1: KIẾN TRÚC TỔNG THỂ 2 PHA — ADVANCED MODULAR RAG HỖ TRỢ CHẨN ĐOÁN ICD-10",
        subtitle="Tách biệt cấu hình config/ (Zero Data Leakage) | Tự cài đặt động cơ lõi | Vận hành 100% cục bộ Offline (Ollama qwen2.5:7b)",
    )

    # Phase 1: Offline
    _zone(ax, 2.0, 69.0, 96.0, 19.0, "PHA 1: OFFLINE INDEXING & CONFIGURATION (CHẠY 1 LẦN)", fc="#F8FAFC", ec="#64748B", title_color="#1E293B")
    _box(ax, 4.0, 71.5, 19.0, 11.2, "Corpus Sạch (data/)", "1.948 mã ICD-10\n8.925 Semantic Chunks", fc="#EFF6FF", ec="#1D4ED8", title_size=9.2, body_size=8.2)
    _box(ax, 27.5, 71.5, 20.0, 11.2, "Sparse & Dense Indices", "bm25_index.json\nembeddings.npy (8925×768)", fc="#F5F3FF", ec="#6D28D9", title_size=9.2, body_size=8.2)
    _box(ax, 52.0, 71.5, 20.5, 11.2, "Symptom Vector Space", "symptom_embeddings (271×768)\nsymptom_vocab.json", fc="#ECFDF5", ec="#047857", title_size=9.2, body_size=8.2)
    _box(ax, 76.5, 71.5, 19.5, 11.2, "Cấu hình tách biệt (config/)", "medical_lexicon.json\nprompts.json (Zero-Leakage)", fc="#FFFBEB", ec="#D97706", title_size=9.2, body_size=8.2)
    _arrow(ax, 23.5, 77.1, 27.0, 77.1, color="#334155", lw=1.8)
    _arrow(ax, 48.0, 77.1, 51.5, 77.1, color="#334155", lw=1.8)

    # Phase 2: Online
    _zone(ax, 2.0, 4.0, 96.0, 61.5, "PHA 2: ONLINE ADVANCED MODULAR RAG INFERENCE PIPELINE", fc="#F0F9FF", ec="#0284C7", title_color="#0369A1")

    # Row 1 Online (y=46..58)
    _box(ax, 4.0, 46.0, 17.5, 13.5, "1. Bệnh nhân", "Câu hỏi tự nhiên /\nHội thoại đa lượt\n(Streamlit Chat UI)", fc="#FFFFFF", ec="#0284C7", header_bar="#0284C7", title_size=9.0, body_size=8.2)
    _box(ax, 25.0, 46.0, 21.0, 13.5, "2. Tiền truy xuất", "Tùy chọn: Query Rewriter\n+ MedicalPreprocessor\n(Bù dấu + NegEx CÓ/KHÔNG)", fc="#FFFFFF", ec="#0F766E", header_bar="#0F766E", title_size=9.0, body_size=8.2)
    _box(ax, 50.0, 52.0, 18.5, 8.2, "3a. Sparse BM25", "Top-400 (chỉ lấy Q⁺)", fc="#EFF6FF", ec="#1D4ED8", title_size=8.8, body_size=8.0)
    _box(ax, 50.0, 42.0, 18.5, 8.2, "3b. Dense Cosine KNN", "Top-400 đa mệnh đề Q⁺", fc="#F5F3FF", ec="#6D28D9", title_size=8.8, body_size=8.0)
    _box(ax, 73.0, 45.5, 22.5, 14.0, "4. Disease-Level RRF", "Dung hợp k=60 -> Top-150\n+ Tiêm ứng viên 271×768\nSymptom Vector Space", fc="#FFF7ED", ec="#C2410C", header_bar="#C2410C", title_size=9.0, body_size=8.2)

    _arrow(ax, 22.0, 52.7, 24.4, 52.7, color="#334155", lw=1.9)
    _arrow(ax, 46.5, 55.0, 49.4, 56.0, color="#1D4ED8", lw=1.8)
    _arrow(ax, 46.5, 50.0, 49.4, 46.2, color="#6D28D9", lw=1.8)
    _arrow(ax, 69.0, 56.0, 72.4, 54.0, color="#1D4ED8", lw=1.8)
    _arrow(ax, 69.0, 46.2, 72.4, 49.5, color="#6D28D9", lw=1.8)

    # Row 2 Online (y=24..37)
    _box(ax, 73.0, 24.5, 22.5, 14.5, "5. 3-Tier Clinical Reranker", "Hợp nhất ICD + Clinical IDF\n- NegPenalty + Dense + BM25\n-> Lọc Top-3 Bằng chứng", fc="#EEF2FF", ec="#4338CA", header_bar="#4338CA", title_size=9.0, body_size=8.1)
    _box(ax, 47.0, 24.5, 21.5, 14.5, "6. Lớp 1: Adaptive Gate", "title < 0,10 -> ngưỡng 0,25\nngược lại -> ngưỡng 0,12\nChặn OOD / All-Negated", fc="#FEF2F2", ec="#DC2626", header_bar="#DC2626", title_size=9.0, body_size=8.1)
    _box(ax, 21.5, 24.5, 21.0, 14.5, "7. Lớp 2: Prompt Builder", "Ranh giới ngữ cảnh BYT\n+ Khóa ICD-10 Whitelist\n+ Cực tính CÓ / KHÔNG", fc="#FFFBEB", ec="#D97706", header_bar="#D97706", title_size=9.0, body_size=8.1)
    _box(ax, 4.0, 24.5, 14.0, 14.5, "8. Local LLM", "Ollama 100%\nOffline Local\n(qwen2.5:7b)", fc="#F0FDF4", ec="#15803D", header_bar="#15803D", title_size=8.8, body_size=8.0)

    _arrow(ax, 84.2, 44.8, 84.2, 39.7, color="#334155", lw=2.0)
    _arrow(ax, 72.4, 31.7, 69.1, 31.7, color="#334155", lw=2.0)
    _arrow(ax, 46.4, 31.7, 43.1, 31.7, color="#15803D", lw=2.0, label="Đạt", ly=34.2, label_color="#15803D")
    _arrow(ax, 20.9, 31.7, 18.6, 31.7, color="#334155", lw=2.0)

    # Row 3 Online (y=6..18)
    _box(ax, 4.0, 6.5, 31.0, 12.0, "9. Lớp 3: Citation Verifier", "Quét mã ICD-10 (bỏ qua vitamin B12 & header I00-I99)\n-> 100% Faithfulness | Cảnh báo nếu phát hiện mã bịa", fc="#ECFDF5", ec="#047857", header_bar="#047857", title_size=9.0, body_size=8.1)
    _box(ax, 40.0, 6.5, 29.0, 12.0, "KẾT QUẢ LÂM SÀNG CÓ CĂN CỨ", "4 mục chuẩn + Trích dẫn Top-3 Bộ Y tế\n+ Khuyến cáo thăm khám chuyên khoa", fc="#DBEAFE", ec="#0D47A1", title_color="#0D47A1", title_size=9.3, body_size=8.2)
    _box(ax, 73.5, 6.5, 22.0, 12.0, "TỪ CHỐI AN TOÀN TỨC THÌ", "Ngoài 5 chương / All-Negated\nKhông gọi LLM (gen = 0,0s)", fc="#FEE2E2", ec="#B91C1C", title_color="#991B1B", title_size=9.0, body_size=8.2)

    _arrow(ax, 11.0, 23.8, 11.0, 19.2, color="#15803D", lw=2.0)
    _arrow(ax, 35.6, 12.5, 39.4, 12.5, color="#047857", lw=2.0)
    _arrow(ax, 57.7, 23.8, 78.0, 19.2, color="#DC2626", lw=1.9, ls="--", label="Chặn OOD", lx=69.5, ly=21.2, label_color="#B91C1C")
    # Dashed link from Offline to Online
    _arrow(ax, 37.5, 71.0, 58.0, 61.0, color="#64748B", lw=1.3, ls=":")
    _arrow(ax, 62.0, 71.0, 82.0, 60.2, color="#64748B", lw=1.3, ls=":")

    _save(fig, "fig3_1_system_architecture.png")


# ==============================================================================
# HÌNH 3.2: NEGEX TIẾNG VIỆT & QUERY REWRITER
# ==============================================================================
def render_fig3_2():
    fig, ax = _new_canvas(
        16.0, 7.6,
        title="HÌNH 3.2: LUỒNG TIỀN XỬ LÝ Y KHOA — MEDICAL QUERY REWRITER & NEGEX TIẾNG VIỆT",
        subtitle="Chống lỗi 'mù phủ định' (Negation Blindness), khôi phục dấu tự động và chuẩn hóa ngôn ngữ đời thường",
    )

    _box(ax, 2.5, 33.0, 21.5, 30.0,
         "LỜI BỆNH NHÂN ĐẦU VÀO",
         "Ví dụ thực tế:\n\"Đau họng 3 tháng chưa khỏi;\ntôi không nuốt vướng,\ncó sốt nhẹ, ho không có đờm\"\n\nhoặc gõ không dấu:\n\"sot cao dot ngot, dau dau\"",
         fc="#EFF6FF", ec="#1D4ED8", header_bar="#1D4ED8", title_size=9.2, body_size=8.4)

    # Top optional path
    _box(ax, 28.5, 56.0, 26.0, 24.5,
         "NHÁNH TÙY CHỌN: QUERY REWRITER",
         "• Bật khi cần hiểu tiếng bản địa sâu\n• LLM cục bộ temp=0.0 trích JSON:\n  {is_medical, positive, negated}\n• Dịch tiếng bản địa ('đau bụng\n  dưới bên phải' -> 'đau hố chậu phải')\n• Fail-safe fallback nếu JSON lỗi",
         fc="#FFFBEB", ec="#D97706", header_bar="#D97706", title_size=9.0, body_size=7.9)

    # Bottom fast CPU path
    _box(ax, 28.5, 14.5, 26.0, 33.5,
         "NHÁNH MẶC ĐỊNH (CPU < 1 ms)",
         "1. Khôi phục dấu tự động (data-driven):\n   Khớp cụm dài nhất từ 271 triệu chứng\n   (symptom_vocab.json) nếu câu mất dấu.\n\n2. Ánh xạ đồng nghĩa Single-Pass:\n   • Bảo toàn giả-phủ định dương tính:\n     'ho không có đờm' -> 'ho khan'\n     'không ngủ được' -> 'mất ngủ'\n     '3 tháng chưa khỏi' -> triệu chứng CÓ",
         fc="#F0FDFA", ec="#0F766E", header_bar="#0F766E", title_size=9.0, body_size=7.9)

    # NegEx splitter
    _box(ax, 58.5, 34.5, 16.5, 26.5,
         "NEGEX POLARITY\nSPLITTER",
         "Tách mệnh đề theo\ndấu câu & từ nối\n(không / chưa /\nchẳng / chả...)\n\nKiểm tra:\nall_negated?",
         fc="#EEF2FF", ec="#4338CA", header_bar="#4338CA", title_size=8.8, body_size=8.1)

    # Outputs
    _box(ax, 79.0, 57.5, 19.0, 21.5,
         "[+] MỆNH ĐỀ CÓ (Q⁺)",
         "['đau họng 3 tháng\n chưa khỏi', 'sốt nhẹ',\n 'ho khan']\n-> Đưa vào BM25 &\n   Dense 768-D KNN",
         fc="#ECFDF5", ec="#15803D", header_bar="#15803D", title_size=9.0, body_size=8.1)

    _box(ax, 79.0, 31.0, 19.0, 21.5,
         "[-] MỆNH ĐỀ KHÔNG (Q⁻)",
         "['nuốt vướng']\n• Loại khỏi BM25 & KNN\n• Phạt Negation Penalty\n  tại Clinical Reranker\n• Khóa mục loại trừ Prompt",
         fc="#FEF2F2", ec="#DC2626", header_bar="#DC2626", title_size=9.0, body_size=8.1)

    _box(ax, 79.0, 8.0, 19.0, 18.0,
         "[!] ALL-NEGATED = TRUE",
         "Khi Q⁺ rỗng hoàn toàn\n(\"không đau, không sốt\")\n-> Chặn an toàn tức thì\n   (gen = 0,0s)",
         fc="#FFF1F2", ec="#9F1239", header_bar="#9F1239", title_size=8.8, body_size=8.0)

    _arrow(ax, 24.5, 53.0, 28.4, 66.0, color="#D97706", lw=1.9, label="Bật", lx=26.2, ly=62.5, label_color="#B45309")
    _arrow(ax, 24.5, 42.0, 28.4, 34.0, color="#0F766E", lw=1.9, label="Tắt", lx=26.2, ly=35.5, label_color="#0F766E")
    _arrow(ax, 54.6, 65.0, 58.0, 53.0, color="#D97706", lw=1.9)
    _arrow(ax, 54.6, 35.0, 58.0, 44.0, color="#0F766E", lw=1.9)
    _arrow(ax, 75.6, 54.0, 78.4, 67.0, color="#15803D", lw=2.0)
    _arrow(ax, 75.6, 46.5, 78.4, 42.5, color="#DC2626", lw=2.0)
    _arrow(ax, 75.6, 39.0, 78.4, 18.0, color="#9F1239", lw=1.9, ls="--")

    _save(fig, "fig3_2_negex_rewriter.png")


# ==============================================================================
# HÌNH 3.3: BIỂU ĐỒ TUẦN TỰ CƠ CHẾ 3 LỚP AN TOÀN AI CHỐNG ẢO GIÁC
# ==============================================================================
def render_fig3_3():
    fig, ax = _new_canvas(
        16.0, 8.8,
        title="HÌNH 3.3: BIỂU ĐỒ TUẦN TỰ — CƠ CHẾ 3 LỚP AN TOÀN AI CHỐNG ẢO GIÁC (FAITHFULNESS 100%)",
        subtitle="Phòng thủ nối tiếp: Adaptive Confidence Gate (Lớp 1) -> ICD-10 Whitelist Prompt (Lớp 2) -> Citation Verifier (Lớp 3)",
    )

    actors = [
        (8.5,  "Bệnh nhân", "#0284C7"),
        (25.5, "Reranker\n(Top-3)", "#4338CA"),
        (43.5, "Lớp 1:\nAdaptive Gate", "#DC2626"),
        (61.5, "Lớp 2:\nPrompt Whitelist", "#D97706"),
        (78.0, "Local LLM\n(Ollama Offline)", "#15803D"),
        (93.0, "Lớp 3:\nCitation Verifier", "#0F766E"),
    ]

    for x, label, col in actors:
        _box(ax, x - 6.2, 80.5, 12.4, 8.0, label, fc=col, ec=col, title_color="#FFFFFF", title_size=8.8)
        ax.plot([x, x], [9.0, 80.0], color="#94A3B8", linestyle="--", linewidth=1.3, zorder=1)

    # Nhánh 1: Input -> Reranker -> Gate
    _arrow(ax, 8.5, 75.0, 25.5, 75.0, color="#0284C7", lw=2.0, label="1. Gửi mô tả triệu chứng (Q⁺, Q⁻)", ly=77.2, label_color="#0369A1")
    _arrow(ax, 25.5, 69.5, 43.5, 69.5, color="#4338CA", lw=2.0, label="2. Top-3 ứng viên + điểm tin cậy", ly=71.7, label_color="#3730A3")

    # Khung ALT 1: Chặn sớm tại Lớp 1
    _zone(ax, 4.0, 52.5, 44.0, 13.5, "[ALT A] all_negated=True HOẶC score < ngưỡng (0,25 / 0,12)", fc="#FEF2F2", ec="#DC2626", title_color="#B91C1C")
    _arrow(ax, 43.5, 57.5, 8.5, 57.5, color="#DC2626", lw=2.2, ls="--",
           label="Từ chối an toàn tức thì (KHÔNG gọi LLM -> generation_ms = 0,0s | 0% bịa mã)", lx=26.0, ly=60.0, label_color="#991B1B")

    # Khung ALT 2: Đạt ngưỡng -> Lớp 2 -> LLM -> Lớp 3
    _zone(ax, 4.0, 8.5, 93.5, 41.5, "[ALT B] Đạt ngưỡng tin cậy lâm sàng -> Đi qua Lớp 2 & Lớp 3", fc="#F0FDF4", ec="#16A34A", title_color="#166534")

    _arrow(ax, 43.5, 43.5, 61.5, 43.5, color="#D97706", lw=2.0, label="3. Top-3 bằng chứng", ly=45.5, label_color="#B45309")
    _arrow(ax, 61.5, 37.5, 78.0, 37.5, color="#15803D", lw=2.0, label="4. Prompt khóa Whitelist\n(num_ctx=4096, T=0.0)", ly=40.2, label_color="#166534")
    _arrow(ax, 78.0, 30.0, 93.0, 30.0, color="#0F766E", lw=2.0, label="5. Văn bản\nchẩn đoán thô", ly=32.8, label_color="#0F766E")

    # Box tự kiểm tại Lớp 3
    _box(ax, 84.5, 21.0, 12.2, 6.8, "Quét Regex ICD-10", "Bỏ qua vitamin B12\n& header I00-I99", fc="#FFFFFF", ec="#0F766E", title_size=7.8, body_size=7.2)

    _arrow(ax, 93.0, 17.5, 8.5, 17.5, color="#15803D", lw=2.2,
           label="6a. [Hợp lệ 100%] Trả lời chuẩn 4 mục + Trích dẫn nguyên văn + Khuyến cáo y tế (Faithfulness = 100%)", lx=50.5, ly=19.6, label_color="#166534")
    _arrow(ax, 93.0, 11.2, 8.5, 11.2, color="#DC2626", lw=2.0, ls="--",
           label="6b. [Phát hiện mã bịa ngoài Whitelist] Chặn & thay thế bằng Cảnh báo Hallucination an toàn", lx=50.5, ly=13.3, label_color="#991B1B")

    _save(fig, "fig3_3_safety_sequence.png")


# ==============================================================================
# HÌNH 4.1: MÔ PHỎNG CẤU TRÚC GIAO DIỆN WEB STREAMLIT MULTI-TURN (app.py)
# ==============================================================================
def render_fig4_1():
    fig, ax = _new_canvas(
        16.0, 9.0,
        title="HÌNH 4.1: GIAO DIỆN ỨNG DỤNG WEB CHAT LÂM SÀNG NHIỀU LƯỢT (STREAMLIT — app.py)",
        subtitle="Thiết kế 3 phân vùng: Sidebar Cấu hình & Ollama Local  |  Cột trái Hội thoại NegEx CÓ/KHÔNG  |  Cột phải Top-3 Bằng chứng Bộ Y tế",
    )

    # Khung trình duyệt desktop
    browser = FancyBboxPatch(
        (2.0, 3.0), 96.0, 84.5,
        boxstyle="round,pad=0.3,rounding_size=1.5",
        facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.8, zorder=1,
    )
    ax.add_patch(browser)

    # Thanh header ứng dụng (gradient-like navy)
    hdr = FancyBboxPatch(
        (2.4, 79.5), 95.2, 7.6,
        boxstyle="round,pad=0.2,rounding_size=1.2",
        facecolor="#0D47A1", edgecolor="#0D47A1", linewidth=1.0, zorder=2,
    )
    ax.add_patch(hdr)
    ax.text(5.0, 83.3, "TRỢ LÝ HỖ TRỢ SÀNG LỌC & CHẨN ĐOÁN BỆNH ICD-10 (ADVANCED MODULAR RAG)",
            ha="left", va="center", fontsize=11.0, fontweight="bold", color="#FFFFFF", zorder=3)
    ax.text(95.5, 83.3, "localhost:8501  |  M4_full_advanced",
            ha="right", va="center", fontsize=8.8, color="#BFDBFE", zorder=3)

    # === 1. SIDEBAR (x: 3..24.5) ===
    _zone(ax, 3.2, 4.5, 21.3, 73.5, "SIDEBAR CẤU HÌNH", fc="#F1F5F9", ec="#94A3B8", title_color="#0F172A")
    _box(ax, 4.4, 67.0, 18.9, 6.2, "[+] Bắt đầu ca bệnh mới", fc="#1D4ED8", ec="#1E40AF", title_color="#FFFFFF", title_size=8.6)
    _box(ax, 4.4, 57.5, 18.9, 7.8, "Hội thoại đa lượt", "[ON] Giữ ngữ cảnh lượt trước\nTự bỏ qua lượt OOD bị chặn", fc="#FFFFFF", ec="#CBD5E1", title_size=8.3, body_size=7.4)
    _box(ax, 4.4, 44.0, 18.9, 11.8, "Cấu hình RAG Pipeline", "Chế độ: M4_full_advanced\nTemperature: 0.0 (tất định)\n[Toggle] Query Rewriter LLM", fc="#FFFFFF", ec="#CBD5E1", title_size=8.3, body_size=7.4)
    _box(ax, 4.4, 30.5, 18.9, 11.8, "LLM cục bộ (Offline 100%)", "URL: http://localhost:11434\nModel: qwen2.5:7b (Ollama)\nTự động CPU Fallback nếu OOM", fc="#ECFDF5", ec="#059669", title_size=8.3, body_size=7.4)
    _box(ax, 4.4, 6.2, 18.9, 22.5, "6 Ví dụ triệu chứng nhanh", "• Cúm sốt cao, đau mỏi (J09)\n• Đau thượng vị, ợ chua (K29)\n• Đau ngực trái lan tay (I21)\n• Da xanh, móng dễ gãy (D50)\n• Đau họng, không nuốt vướng\n• Mắt đỏ cộm (Ngoài phạm vi)", fc="#FFFFFF", ec="#CBD5E1", title_size=8.2, body_size=7.2)

    # === 2. CỘT TRÁI: HỘI THOẠI LÂM SÀNG (x: 26..66.5) ===
    _zone(ax, 25.8, 4.5, 41.2, 73.5, "CỘT TRÁI: HỘI THOẠI LÂM SÀNG (st.chat_message)", fc="#FFFFFF", ec="#93C5FD", title_color="#1E40AF")

    # Bong bóng User
    _box(ax, 30.0, 65.5, 35.6, 8.2,
         "Bệnh nhân (Lượt 1)",
         "\"Tôi bị đau họng, ho không có đờm, sốt nhẹ; nhưng tôi không nuốt vướng.\"",
         fc="#EFF6FF", ec="#2563EB", title_color="#1E40AF", title_size=8.4, body_size=7.8)

    # Pill NegEx CÓ / KHÔNG
    _box(ax, 27.2, 56.5, 38.4, 7.2,
         "Phân tách cực tính NegEx (src/preprocessor.py)",
         "[+] CÓ: đau họng, ho khan, sốt nhẹ   |   [-] KHÔNG (đã loại trừ): nuốt vướng",
         fc="#EEF2FF", ec="#4F46E5", title_color="#3730A3", body_color="#1E1B4B", title_size=8.1, body_size=7.6)

    # Bong bóng AI trả lời 4 mục
    _box(ax, 27.2, 23.0, 38.4, 31.8,
         "Trợ lý AI Y khoa (Faithfulness = 100% | Đã xác thực Whitelist)",
         "1. Tổng hợp triệu chứng: Đau họng, ho khan, sốt nhẹ (đã loại trừ: nuốt vướng).\n"
         "2. Khả năng bệnh lý hàng đầu (theo hồ sơ Bộ Y tế):\n"
         "   • Viêm họng cấp [ICD-10: J02] — khớp đau rát họng, sốt nhẹ, ho khan.\n"
         "   • Phân biệt: Viêm họng mãn tính [J31.2] nếu kéo dài nhiều tuần.\n"
         "3. Câu hỏi sàng lọc thêm: Triệu chứng khởi phát bao lâu? Có sưng hạch cổ không?\n"
         "4. Khuyến cáo y tế: Thông tin chỉ mang tính hỗ trợ sàng lọc, cần khám bác sĩ.\n\n"
         "[Truy xuất: 0,19s]   [Reranker: 0,03s]   [Citation Verify: 100% hợp lệ]",
         fc="#F0FDF4", ec="#16A34A", title_color="#166534", body_color="#1E293B", title_size=8.4, body_size=7.5)

    # Hộp cảnh báo OOD mẫu thu gọn
    _box(ax, 27.2, 13.0, 38.4, 8.2,
         "Cơ chế Cổng An toàn OOD (khi hỏi ngoài 5 chương D/I/J/K/X)",
         "Cảnh báo vàng: \"Triệu chứng ngoài phạm vi 5 chương dữ liệu (gen = 0,0s — không gọi LLM).\"",
         fc="#FFFBEB", ec="#D97706", title_color="#92400E", body_color="#78350F", title_size=8.0, body_size=7.3)

    # Khung chat input đáy
    _box(ax, 27.2, 5.8, 38.4, 5.4,
         "Nhập triệu chứng tiếp theo để bổ sung ngữ cảnh hội thoại...  [Gửi ->]",
         fc="#F8FAFC", ec="#64748B", title_color="#475569", title_size=8.0)

    # === 3. CỘT PHẢI: BẰNG CHỨNG LÂM SÀNG (x: 68..96.8) ===
    _zone(ax, 68.2, 4.5, 28.6, 73.5, "CỘT PHẢI: BẰNG CHỨNG TOP-3", fc="#FFFFFF", ec="#86EFAC", title_color="#166534")

    _box(ax, 69.5, 67.5, 26.0, 5.6, "Xem bằng chứng của:  [Lượt 1 (mới nhất) v]",
         fc="#F8FAFC", ec="#CBD5E1", title_color="#334155", title_size=8.0)

    _box(ax, 69.5, 46.8, 26.0, 18.8,
         "#1  [ICD-10: J02]  Điểm: 0,482",
         "Viêm họng cấp (Chương J - Hô hấp)\nTrích dẫn Bộ Y tế:\n• Đau rát họng (w = 0,90)\n• Ho khan (w = 0,75) | Sốt nhẹ (0,75)\n• Đã phạt thành phần 'nuốt vướng'",
         fc="#F0FDF4", ec="#16A34A", header_bar="#15803D", title_size=8.3, body_size=7.4)

    _box(ax, 69.5, 26.5, 26.0, 18.3,
         "#2  [ICD-10: J31.2]  Điểm: 0,421",
         "Viêm họng mãn tính (Chương J)\nTrích dẫn Bộ Y tế:\n• Đau rát họng kéo dài (w = 0,85)\n• Ho khan (w = 0,75)\n• Gợi ý chẩn đoán phân biệt",
         fc="#FFFBEB", ec="#D97706", header_bar="#D97706", title_size=8.3, body_size=7.4)

    _box(ax, 69.5, 6.2, 26.0, 18.3,
         "#3  [ICD-10: J31]  Điểm: 0,389",
         "Viêm mũi, viêm mũi họng mãn\nTrích dẫn Bộ Y tế:\n• Đau họng, kích ứng họng (0,80)\n• Ho khan (w = 0,70)\n• Mã cha kế thừa phân cấp",
         fc="#FEF2F2", ec="#DC2626", header_bar="#DC2626", title_size=8.3, body_size=7.4)

    _save(fig, "fig4_1_streamlit_ui.png")


if __name__ == "__main__":
    render_fig1_1()
    render_fig1_2()
    render_fig2_1()
    render_fig3_1()
    render_fig3_2()
    render_fig3_3()
    render_fig4_1()
    print("[SUCCESS] Đã render trọn bộ 7 sơ đồ & giao diện 300 DPI tại assets/diagrams/")
