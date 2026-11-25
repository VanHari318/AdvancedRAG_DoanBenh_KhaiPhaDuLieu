"""Ablation Study: Chạy 50 ca kiểm thử tự động qua 4 cấu hình RAG (M1–M4).

Phương pháp Nghiên cứu Bóc tách (Ablation Study):
  M1_no_rag        — Zero-Shot LLM không dùng RAG (Baseline)
  M2_naive_dense   — Naive RAG: chỉ Dense Vector Search Top-3
  M3_hybrid_rrf    — Hybrid RAG: Dense + BM25 + RRF, không Reranker
  M4_full_advanced — Full Advanced RAG (Đề xuất): Hybrid + RRF + Reranker + Citations

Kết quả lưu:
  evaluation/ablation_benchmark_results.csv

Sử dụng:
  python tools/run_ablation_study.py [--configs M2 M3 M4] [--limit 10]
"""

import argparse
import json
import os
import sys
import time
from typing import Dict, List

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.evaluator import EvalRecord, MedicalRAGEvaluator
from src.llm_client import DEFAULT_OLLAMA_MODEL, OllamaClient
from src.rag_pipeline import AdvancedRAGPipeline

# ------------------------------------------------------------------ #
#  CONSTANTS                                                            #
# ------------------------------------------------------------------ #

TESTSET_PATH = "data/test_dataset_50.json"
OUTPUT_CSV = "evaluation/ablation_benchmark_results.csv"
INDEX_DIR = "data/index"
CORPUS_PATH = "data/corpus_master.json"

# M1 bỏ qua retrieval, chỉ dùng LLM thuần
ALL_CONFIGS = ["M2_naive_dense", "M3_hybrid_rrf", "M4_full_advanced"]


# ------------------------------------------------------------------ #
#  HELPER: load testset                                                 #
# ------------------------------------------------------------------ #

def load_testset(path: str, limit: int = 0) -> List[Dict]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    cases = data if isinstance(data, list) else data.get("cases", [])
    if limit and limit > 0:
        cases = cases[:limit]
    return cases


# ------------------------------------------------------------------ #
#  RUN ONE CONFIG                                                       #
# ------------------------------------------------------------------ #

def run_config(
    pipeline: AdvancedRAGPipeline,
    testset: List[Dict],
    config_mode: str,
    verbose: bool = True,
    retrieval_only: bool = False,
) -> List[EvalRecord]:
    """Chạy toàn bộ testset qua một cấu hình, trả về danh sách EvalRecord."""
    records: List[EvalRecord] = []
    n = len(testset)

    mode_tag = "retrieval-only" if retrieval_only else "end-to-end"
    print(f"\n[Ablation] Đang chạy: {config_mode} ({n} ca | {mode_tag})...")
    for i, case in enumerate(testset, start=1):
        test_id = str(case.get("id", f"TC{i:02d}"))
        query = str(case.get("question", case.get("query", "")))
        expected_id = str(case.get("expected_disease_id", "")).strip().upper()

        t0 = time.perf_counter()
        try:
            if retrieval_only:
                ret = pipeline.retrieve(query=query, config_mode=config_mode)
                ev = ret.get("evidence", [])
                preds = [
                    e.get("document", {}).get("disease_id", "")
                    for e in ev
                    if e.get("document", {}).get("disease_id")
                ]
                gated = not pipeline._passes_confidence_gate(config_mode, ev)
                result = {
                    "retrieved_diseases": preds,
                    "answer": "",
                    "gated_refusal": gated,
                    "rerank_top_score": float(ev[0].get("rerank_score", 0.0)) if ev else 0.0,
                    "rrf_top_score": float(ev[0].get("rrf_score", 0.0)) if ev else 0.0,
                }
            else:
                result = pipeline.answer(
                    query=query,
                    config_mode=config_mode,
                    temperature=0.0,
                    seed=42,
                    max_tokens=512,
                )
        except Exception as e:
            print(f"  [ERROR] {test_id}: {e}")
            result = {
                "retrieved_diseases": [],
                "answer": f"[ERROR] {e}",
                "gated_refusal": True,
                "rerank_top_score": 0.0,
                "rrf_top_score": 0.0,
            }
        elapsed = time.perf_counter() - t0

        rec = MedicalRAGEvaluator.build_record(
            test_id=test_id,
            model_config=config_mode,
            query=query,
            expected_id=expected_id,
            pipeline_result=result,
            elapsed_sec=elapsed,
        )
        if retrieval_only:
            # Không giả mạo điểm Faithfulness khi không gọi LLM
            rec.faithfulness_score = -1.0
        records.append(rec)

        status = "✓" if rec.is_top1_match else ("△" if rec.is_top3_match else "✗")
        if verbose:
            faith_disp = "N/A " if rec.faithfulness_score < 0 else f"{rec.faithfulness_score:.2f}"
            print(
                f"  [{i:02d}/{n}] {status} {test_id:6s} | "
                f"expected={expected_id:8s} | "
                f"pred={','.join(rec.predicted_top3) or '(none)':20s} | "
                f"rr={rec.reciprocal_rank:.2f} | "
                f"faith={faith_disp} | "
                f"{elapsed:.2f}s"
            )

    return records


# ------------------------------------------------------------------ #
#  MAIN                                                                 #
# ------------------------------------------------------------------ #

def main():
    parser = argparse.ArgumentParser(description="Ablation Study — 50 ca ICD-10 RAG")
    parser.add_argument(
        "--configs", nargs="+", default=ALL_CONFIGS,
        choices=["M1_no_rag", "M2_naive_dense", "M3_hybrid_rrf", "M4_full_advanced"],
        help="Danh sách cấu hình cần chạy (mặc định: M2 M3 M4)",
    )
    parser.add_argument("--limit", type=int, default=0, help="Giới hạn số ca (0=tất cả)")
    parser.add_argument("--quiet", action="store_true", help="Tắt log từng ca")
    parser.add_argument("--output", default=OUTPUT_CSV, help="Đường dẫn file CSV đầu ra")
    parser.add_argument("--retrieval-only", action="store_true", help="Chỉ đánh giá tầng Retrieval (nhanh ~25s, không gọi LLM)")
    parser.add_argument("--model", default=DEFAULT_OLLAMA_MODEL, help="Tên model Ollama cục bộ")
    args = parser.parse_args()

    # Nạp testset
    if not os.path.exists(TESTSET_PATH):
        print(f"[ERROR] Không tìm thấy testset tại: {TESTSET_PATH}")
        sys.exit(1)
    testset = load_testset(TESTSET_PATH, args.limit)
    print(f"[Ablation] Đã nạp {len(testset)} ca kiểm thử từ {TESTSET_PATH}")

    # Khởi tạo pipeline (tải model một lần duy nhất)
    print("[Ablation] Khởi tạo pipeline (tải trọng số embedding...)...")
    pipeline = AdvancedRAGPipeline.from_index_dir(
        index_dir=INDEX_DIR,
        corpus_master_path=CORPUS_PATH,
        reranker_mode="clinical_cross",
        embedder_device="cpu",
        local_files_only=True,
        retrieval_pool_k=400,
        rrf_k=60,
        final_top_k=3,
        min_rerank_score=0.12,
    )
    if not args.retrieval_only:
        pipeline.llm_client = OllamaClient(model=args.model)
    print("[Ablation] Pipeline sẵn sàng.\n")

    # Chạy từng cấu hình & thu thập kết quả
    all_records: List[EvalRecord] = []
    summary_rows: List[str] = []

    for config in args.configs:
        records = run_config(
            pipeline,
            testset,
            config,
            verbose=not args.quiet,
            retrieval_only=args.retrieval_only,
        )
        metrics = MedicalRAGEvaluator.aggregate(records)
        MedicalRAGEvaluator.print_report(config, metrics)
        all_records.extend(records)

        faith_str = "N/A (retrieval-only)" if args.retrieval_only else f"{metrics['faithfulness']*100:.1f}%"
        summary_rows.append(
            f"{config}: Acc@1={metrics['acc_at_1']*100:.1f}% | "
            f"Recall@3={metrics['recall_at_3']*100:.1f}% | "
            f"MRR={metrics['mrr']:.4f} | "
            f"Faith={faith_str} | "
            f"Latency={metrics['avg_latency_sec']:.3f}s"
        )

        # Phân tích theo chương ICD-10
        chapter_metrics = MedicalRAGEvaluator.aggregate_by_chapter(records)
        print(f"\n  [Chi tiết theo nhóm bệnh — {config}]")
        chapter_names = {
            "D": "Chương D (Bệnh máu & cơ quan tạo máu)",
            "I": "Chương I (Bệnh tim mạch)",
            "J": "Chương J (Bệnh hô hấp)",
            "K": "Chương K (Bệnh tiêu hóa)",
            "X": "Chương X (Nguyên nhân ngoại tại)",
        }
        for ch in sorted(chapter_metrics):
            cm = chapter_metrics[ch]
            print(
                f"  {chapter_names.get(ch, f'Chương {ch}'):45s} | "
                f"Acc@1={cm['acc_at_1']*100:.0f}% ({cm['top1_count']}/{cm['n']}) | "
                f"Recall@3={cm['recall_at_3']*100:.0f}% ({cm['top3_count']}/{cm['n']})"
            )

    # Lưu CSV
    MedicalRAGEvaluator.save_csv(all_records, args.output)

    # In tổng kết cuối
    print(f"\n{'='*60}")
    print("  TÓM TẮT ABLATION STUDY")
    print(f"{'='*60}")
    for row in summary_rows:
        print(f"  {row}")
    print(f"{'='*60}")
    print(f"  Kết quả chi tiết: {args.output}")


if __name__ == "__main__":
    main()

