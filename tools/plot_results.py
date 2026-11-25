"""Trực quan hóa kết quả Ablation Study — Sinh biểu đồ so sánh các cấu hình RAG.

Đầu ra:
  assets/charts/accuracy_comparison.png  — Biểu đồ cột so sánh Acc@1/Recall@3/MRR
  assets/charts/latency_analysis.png     — Biểu đồ latency và faithfulness
  assets/charts/chapter_heatmap.png      — Heatmap Acc@1 theo nhóm bệnh × cấu hình

Sử dụng:
  python tools/plot_results.py [--csv evaluation/ablation_benchmark_results.csv]
"""

import argparse
import csv
import os
import sys
from collections import defaultdict
from typing import Dict, List, Tuple

# Kiểm tra matplotlib
try:
    import matplotlib
    matplotlib.use("Agg")  # Non-interactive backend (không cần GUI)
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    HAS_MPL = True
except ImportError:
    HAS_MPL = False
    print("[plot_results] WARNING: matplotlib không có, chỉ in bảng số liệu ra console.")

CHARTS_DIR = "assets/charts"
CSV_PATH = "evaluation/ablation_benchmark_results.csv"

CONFIG_LABELS = {
    "M1_no_rag": "M1\nNo-RAG",
    "M2_naive_dense": "M2\nNaive Dense",
    "M3_hybrid_rrf": "M3\nHybrid RRF",
    "M4_full_advanced": "M4\nFull Advanced",
}
CONFIG_COLORS = {
    "M1_no_rag": "#adb5bd",
    "M2_naive_dense": "#74c0fc",
    "M3_hybrid_rrf": "#69db7c",
    "M4_full_advanced": "#f76707",
}
CHAPTER_NAMES = {
    "D": "Huyết học (D)",
    "I": "Tim mạch (I)",
    "J": "Hô hấp (J)",
    "K": "Tiêu hóa (K)",
    "X": "Ngoại nhân (X)",
}


# ------------------------------------------------------------------ #
#  LOAD & AGGREGATE CSV                                                 #
# ------------------------------------------------------------------ #

def load_csv(path: str) -> List[Dict]:
    """Đọc CSV kết quả ablation."""
    if not os.path.exists(path):
        print(f"[ERROR] Không tìm thấy file CSV: {path}")
        sys.exit(1)
    rows = []
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def aggregate_csv(rows: List[Dict]) -> Dict[str, Dict]:
    """Tính tổng hợp metrics từ CSV theo từng config."""
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["model_config"]].append(r)

    result = {}
    for config, recs in grouped.items():
        n = len(recs)
        acc1 = sum(int(r["is_top1_match"]) for r in recs) / n
        rec3 = sum(int(r["is_top3_match"]) for r in recs) / n
        mrr = sum(float(r["reciprocal_rank"]) for r in recs) / n
        faith_vals = [float(r["faithfulness_score"]) for r in recs if float(r["faithfulness_score"]) >= 0.0]
        faith = (sum(faith_vals) / len(faith_vals)) if faith_vals else -1.0
        lat = sum(float(r["response_time_sec"]) for r in recs) / n
        result[config] = {
            "acc1": acc1, "rec3": rec3, "mrr": mrr,
            "faithfulness": faith, "latency": lat, "n": n,
        }
    return result


def aggregate_by_chapter(rows: List[Dict]) -> Dict[str, Dict[str, float]]:
    """Tính Acc@1 theo chương × config."""
    # {chapter: {config: acc1}}
    data = defaultdict(lambda: defaultdict(list))
    for r in rows:
        ch = r["expected_id"][0] if r["expected_id"] else "?"
        data[ch][r["model_config"]].append(int(r["is_top1_match"]))

    result = {}
    for ch, configs in data.items():
        result[ch] = {cfg: (sum(vals) / len(vals)) for cfg, vals in configs.items()}
    return result


# ------------------------------------------------------------------ #
#  PLOT 1: ACCURACY COMPARISON BAR CHART                               #
# ------------------------------------------------------------------ #

def plot_accuracy_comparison(metrics: Dict[str, Dict], save_path: str) -> None:
    """Biểu đồ cột nhóm: Acc@1 / Recall@3 / MRR cho từng config."""
    configs = [c for c in ["M1_no_rag", "M2_naive_dense", "M3_hybrid_rrf", "M4_full_advanced"]
               if c in metrics]

    acc1_vals = [metrics[c]["acc1"] * 100 for c in configs]
    rec3_vals = [metrics[c]["rec3"] * 100 for c in configs]
    mrr_vals  = [metrics[c]["mrr"] * 100 for c in configs]  # scale to %

    x = np.arange(len(configs))
    width = 0.26

    fig, ax = plt.subplots(figsize=(11, 6))
    fig.patch.set_facecolor("#f8f9fa")
    ax.set_facecolor("#ffffff")

    bars1 = ax.bar(x - width, acc1_vals, width, label="Acc@1 (Top-1)", color="#f76707", alpha=0.9, zorder=3)
    bars2 = ax.bar(x,          rec3_vals, width, label="Recall@3",      color="#2f9e44", alpha=0.9, zorder=3)
    bars3 = ax.bar(x + width,  mrr_vals,  width, label="MRR × 100",     color="#1971c2", alpha=0.9, zorder=3)

    # Nhãn giá trị trên mỗi thanh
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.1f}",
                        xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 4), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels([CONFIG_LABELS.get(c, c) for c in configs], fontsize=10)
    ax.set_ylabel("Điểm (%)", fontsize=11)
    ax.set_title("So sánh Hiệu năng 4 Cấu hình RAG\n(50 ca kiểm thử lâm sàng ICD-10)",
                 fontsize=13, fontweight="bold", pad=15)
    ax.set_ylim(0, 115)
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.legend(loc="upper left", framealpha=0.9, fontsize=10)

    # Ngưỡng mục tiêu
    ax.axhline(82, color="#e03131", linestyle=":", linewidth=1.2, alpha=0.7)
    ax.text(len(configs) - 0.3, 83.5, "Mục tiêu Acc@1 ≥ 82%", color="#e03131",
            fontsize=8.5, ha="right")
    ax.axhline(94, color="#2f9e44", linestyle=":", linewidth=1.2, alpha=0.7)
    ax.text(len(configs) - 0.3, 95.5, "Mục tiêu Recall@3 ≥ 94%", color="#2f9e44",
            fontsize=8.5, ha="right")

    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[plot] Đã lưu: {save_path}")


# ------------------------------------------------------------------ #
#  PLOT 2: LATENCY + FAITHFULNESS                                       #
# ------------------------------------------------------------------ #

def plot_latency_analysis(metrics: Dict[str, Dict], save_path: str) -> None:
    """Biểu đồ kép: Latency (trái) + Faithfulness hoặc MRR/Recall (phải)."""
    configs = [c for c in ["M1_no_rag", "M2_naive_dense", "M3_hybrid_rrf", "M4_full_advanced"]
               if c in metrics]
    lat_vals = [metrics[c]["latency"] for c in configs]
    has_faith = all(metrics[c]["faithfulness"] >= 0.0 for c in configs)
    labels = [CONFIG_LABELS.get(c, c) for c in configs]
    colors = [CONFIG_COLORS.get(c, "#aaa") for c in configs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    fig.patch.set_facecolor("#f8f9fa")
    for ax in [ax1, ax2]:
        ax.set_facecolor("#ffffff")

    # Latency bars (hiển thị ms nếu là retrieval-only < 2s)
    is_fast_retrieval = max(lat_vals or [0.0]) < 2.0
    if is_fast_retrieval:
        lat_plot = [v * 1000.0 for v in lat_vals]
        bars = ax1.bar(labels, lat_plot, color=colors, alpha=0.85, zorder=3)
        for bar, v in zip(bars, lat_plot):
            ax1.text(bar.get_x() + bar.get_width() / 2, v + max(lat_plot) * 0.03,
                     f"{v:.0f} ms", ha="center", fontsize=9, fontweight="bold")
        ax1.set_title("Độ trễ Truy xuất Trung bình (CPU)\n(mili-giây / truy vấn)", fontsize=11, fontweight="bold")
        ax1.set_ylabel("Mili-giây (ms)", fontsize=10)
        ax1.set_ylim(0, max(lat_plot) * 1.25 if lat_plot else 500)
    else:
        bars = ax1.bar(labels, lat_vals, color=colors, alpha=0.85, zorder=3)
        for bar, v in zip(bars, lat_vals):
            ax1.text(bar.get_x() + bar.get_width() / 2, v + 0.3,
                     f"{v:.1f}s", ha="center", fontsize=9, fontweight="bold")
        ax1.set_title("Thời gian Phản hồi Trung bình\n(giây / truy vấn)", fontsize=11, fontweight="bold")
        ax1.set_ylabel("Giây (s)", fontsize=10)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.4, zorder=0)

    # Right panel: Faithfulness (nếu có dữ liệu E2E LLM) hoặc Cải thiện MRR theo kiến trúc
    if has_faith:
        faith_vals = [metrics[c]["faithfulness"] * 100 for c in configs]
        bars2 = ax2.bar(labels, faith_vals, color=colors, alpha=0.85, zorder=3)
        for bar, v in zip(bars2, faith_vals):
            ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.5,
                     f"{v:.1f}%", ha="center", fontsize=9, fontweight="bold")
        ax2.axhline(90, color="#2f9e44", linestyle=":", linewidth=1.4)
        ax2.text(0.02, 91.5, "Mục tiêu Faithfulness ≥ 90%", color="#2f9e44", fontsize=8.5,
                 transform=ax2.get_yaxis_transform())
        ax2.set_title("Độ Trung thực Ngữ cảnh\n(Faithfulness — RAGAS)", fontsize=11, fontweight="bold")
        ax2.set_ylabel("%", fontsize=10)
        ax2.set_ylim(0, 115)
    else:
        mrr_vals = [metrics[c]["mrr"] * 100 for c in configs]
        bars2 = ax2.bar(labels, mrr_vals, color=colors, alpha=0.85, zorder=3)
        for bar, v in zip(bars2, mrr_vals):
            ax2.text(bar.get_x() + bar.get_width() / 2, v + 1.2,
                     f"{v:.1f}%", ha="center", fontsize=9, fontweight="bold")
        ax2.set_title("Chất lượng Xếp hạng (MRR × 100)\n(Zero-Leakage Retrieval)", fontsize=11, fontweight="bold")
        ax2.set_ylabel("Điểm (%)", fontsize=10)
        ax2.set_ylim(0, 110)
    ax2.yaxis.grid(True, linestyle="--", alpha=0.4, zorder=0)

    fig.suptitle("Phân tích Hiệu suất Truy xuất & Chất lượng Xếp hạng — Hệ thống RAG ICD-10",
                 fontsize=12, fontweight="bold", y=1.02)
    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[plot] Đã lưu: {save_path}")


# ------------------------------------------------------------------ #
#  PLOT 3: CHAPTER HEATMAP                                              #
# ------------------------------------------------------------------ #

def plot_chapter_heatmap(chapter_data: Dict[str, Dict[str, float]], save_path: str) -> None:
    """Heatmap Acc@1 theo nhóm bệnh × cấu hình."""
    configs = [c for c in ["M1_no_rag", "M2_naive_dense", "M3_hybrid_rrf", "M4_full_advanced"]
               if any(c in v for v in chapter_data.values())]
    chapters = sorted(chapter_data.keys())

    matrix = []
    for ch in chapters:
        row = [chapter_data[ch].get(cfg, float("nan")) * 100 for cfg in configs]
        matrix.append(row)
    matrix_np = np.array(matrix, dtype=float)

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#f8f9fa")

    im = ax.imshow(matrix_np, cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")
    plt.colorbar(im, ax=ax, label="Acc@1 (%)")

    ax.set_xticks(range(len(configs)))
    ax.set_xticklabels([CONFIG_LABELS.get(c, c) for c in configs], fontsize=10)
    ax.set_yticks(range(len(chapters)))
    ax.set_yticklabels([CHAPTER_NAMES.get(ch, ch) for ch in chapters], fontsize=10)

    # Nhãn giá trị trong ô
    for i in range(len(chapters)):
        for j in range(len(configs)):
            val = matrix_np[i, j]
            text_color = "black" if 30 <= val <= 75 else "white"
            if not np.isnan(val):
                ax.text(j, i, f"{val:.0f}%", ha="center", va="center",
                        fontsize=10, fontweight="bold", color=text_color)

    ax.set_title("Acc@1 (%) theo Nhóm Bệnh ICD-10 × Cấu hình RAG\n(Heatmap)",
                 fontsize=12, fontweight="bold", pad=12)
    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[plot] Đã lưu: {save_path}")


# ------------------------------------------------------------------ #
#  CONSOLE TABLE (fallback khi không có matplotlib)                     #
# ------------------------------------------------------------------ #

def print_table(metrics: Dict[str, Dict]) -> None:
    """In bảng số liệu ra console."""
    print(f"\n{'='*72}")
    print(f"  {'Config':<22} {'Acc@1':>8} {'Recall@3':>10} {'MRR':>8} {'Faith':>8} {'Latency':>10}")
    print(f"  {'-'*22} {'-'*8} {'-'*10} {'-'*8} {'-'*8} {'-'*10}")
    for c in ["M1_no_rag", "M2_naive_dense", "M3_hybrid_rrf", "M4_full_advanced"]:
        if c not in metrics:
            continue
        m = metrics[c]
        faith_str = f"{m['faithfulness']*100:>7.1f}%" if m["faithfulness"] >= 0.0 else f"{'N/A':>8}"
        print(
            f"  {c:<22} "
            f"{m['acc1']*100:>7.1f}% "
            f"{m['rec3']*100:>9.1f}% "
            f"{m['mrr']:>8.4f} "
            f"{faith_str} "
            f"{m['latency']:>9.3f}s"
        )
    print(f"{'='*72}")


# ------------------------------------------------------------------ #
#  MAIN                                                                 #
# ------------------------------------------------------------------ #

def main():
    parser = argparse.ArgumentParser(description="Vẽ biểu đồ kết quả Ablation Study")
    parser.add_argument("--csv", default=CSV_PATH, help="Đường dẫn file CSV đầu vào")
    parser.add_argument("--out-dir", default=CHARTS_DIR, help="Thư mục lưu biểu đồ")
    args = parser.parse_args()

    rows = load_csv(args.csv)
    print(f"[plot] Đã nạp {len(rows)} bản ghi từ {args.csv}")

    metrics = aggregate_csv(rows)
    chapter_data = aggregate_by_chapter(rows)

    # In bảng ra console
    print_table(metrics)

    if HAS_MPL:
        os.makedirs(args.out_dir, exist_ok=True)
        plot_accuracy_comparison(metrics, os.path.join(args.out_dir, "accuracy_comparison.png"))
        plot_latency_analysis(metrics, os.path.join(args.out_dir, "latency_analysis.png"))
        plot_chapter_heatmap(chapter_data, os.path.join(args.out_dir, "chapter_heatmap.png"))
        print(f"\n[plot] Tất cả biểu đồ đã được lưu vào: {args.out_dir}/")
    else:
        print("[plot] Cài đặt matplotlib để xuất biểu đồ PNG: pip install matplotlib")


if __name__ == "__main__":
    main()

