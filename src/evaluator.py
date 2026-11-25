"""Bộ Đo lường & Đánh giá Khoa học cho Hệ thống RAG ICD-10.

Triển khai các độ đo chuẩn Information Retrieval theo:
  - Top-K Accuracy (Acc@1): Craswell, Nick. "Mean Reciprocal Rank." Springer, 2009.
  - Top-3 Recall (HitRate@3): Standard IR metric.
  - Mean Reciprocal Rank (MRR): Voorhees & Harman, TREC 1999.
  - Faithfulness Score: Es et al., "RAGAS: Automated Evaluation of RAG." EMNLP 2023.

Sử dụng: python src/evaluator.py  (hoặc import từ run_ablation_study.py)
"""

import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


# Regex phát hiện mã ICD-10 trong văn bản LLM
_ICD10_RE = re.compile(r"\b([A-Z][0-9]{2}(?:\.[0-9]+)?)\b")


@dataclass
class EvalRecord:
    """Bản ghi kết quả đánh giá cho một ca kiểm thử."""
    test_id: str
    model_config: str
    query: str
    expected_id: str                      # Mã ICD-10 ground truth
    predicted_top3: List[str]             # Danh sách tối đa 3 mã dự đoán
    is_top1_match: bool = False
    is_top3_match: bool = False
    reciprocal_rank: float = 0.0          # 1/rank nếu đúng, 0 nếu miss
    rerank_top_score: float = 0.0
    rrf_top_score: float = 0.0
    gated_refusal: bool = False
    faithfulness_score: float = 0.0       # 0.0–1.0 (1.0 = không hallucinate)
    response_time_sec: float = 0.0
    answer_text: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)


class MedicalRAGEvaluator:
    """Bộ đánh giá toàn diện hệ thống RAG ICD-10 theo 4 độ đo chuẩn."""

    # ------------------------------------------------------------------ #
    #  MATCHING LOGIC                                                       #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _normalize_icd(code: str) -> str:
        """Chuẩn hóa mã ICD-10: uppercase, strip spaces."""
        return str(code).strip().upper()

    @staticmethod
    def _icd_matches(predicted: str, expected: str) -> bool:
        """Kiểm tra khớp ICD-10 với hierarchy relaxation.

        Quy tắc khớp (ưu tiên theo thứ tự):
          1. Exact match: J11.1 == J11.1
          2. Parent match: predicted=J11 khớp expected=J11.1 (và ngược lại)
          3. Sibling match: predicted=J11.0 khớp expected=J11.1 (cùng parent J11)
        """
        p = MedicalRAGEvaluator._normalize_icd(predicted)
        e = MedicalRAGEvaluator._normalize_icd(expected)
        if not p or not e:
            return False
        if p == e:
            return True
        # Parent relaxation: J11 ↔ J11.1
        p_root = p.split(".")[0]
        e_root = e.split(".")[0]
        if p_root == e_root:
            return True
        return False

    @staticmethod
    def _rank_of(predicted_top3: List[str], expected: str) -> int:
        """Trả về thứ hạng (1-indexed) của mã đúng trong danh sách, 0 nếu miss."""
        for i, pred in enumerate(predicted_top3, start=1):
            if MedicalRAGEvaluator._icd_matches(pred, expected):
                return i
        return 0

    # ------------------------------------------------------------------ #
    #  FAITHFULNESS METRIC (RAGAS-inspired, deterministic offline)         #
    # ------------------------------------------------------------------ #

    @staticmethod
    def compute_faithfulness(
        answer_text: str,
        retrieved_diseases: List[str],
        gated_refusal: bool,
    ) -> float:
        """Tính điểm Faithfulness theo tiêu chí RAGAS (offline, không dùng LLM phụ).

        Điểm 1.0 = không hallucinate, 0.0 = hoàn toàn hallucinate.

        Logic:
          - Nếu gated_refusal=True (hệ thống từ chối an toàn) → Faithfulness = 1.0
            vì LLM không được gọi, không thể hallucinate.
          - Nếu không có mã ICD-10 nào trong câu trả lời → 1.0 (an toàn).
          - Nếu có mã ICD-10 → đếm % mã hợp lệ (nằm trong retrieved_diseases + parent codes).
        """
        if gated_refusal:
            return 1.0
        if not answer_text:
            return 1.0

        # Xây dựng tập mã ICD-10 hợp lệ (retrieved + parent)
        allowed: set = set()
        for c in retrieved_diseases:
            c_norm = c.strip().upper()
            allowed.add(c_norm)
            if "." in c_norm:
                allowed.add(c_norm.split(".")[0])  # thêm parent

        found_codes = set(_ICD10_RE.findall(answer_text.upper()))
        if not found_codes:
            return 1.0  # Không nhắc mã nào → an toàn

        valid = found_codes & allowed
        # Faithfulness = tỷ lệ mã được trích dẫn hợp lệ
        return round(len(valid) / len(found_codes), 4)

    # ------------------------------------------------------------------ #
    #  RECORD BUILDER                                                       #
    # ------------------------------------------------------------------ #

    @classmethod
    def build_record(
        cls,
        test_id: str,
        model_config: str,
        query: str,
        expected_id: str,
        pipeline_result: Dict[str, Any],
        elapsed_sec: float,
    ) -> EvalRecord:
        """Tạo EvalRecord từ kết quả trả về của AdvancedRAGPipeline.answer()."""
        predicted = list(pipeline_result.get("retrieved_diseases", []))[:3]
        gated = bool(pipeline_result.get("gated_refusal", False))
        answer = str(pipeline_result.get("answer", ""))

        rank = cls._rank_of(predicted, expected_id)
        is_top1 = (rank == 1)
        is_top3 = (rank >= 1)
        rr = (1.0 / rank) if rank > 0 else 0.0

        faith = cls.compute_faithfulness(answer, predicted, gated)

        return EvalRecord(
            test_id=test_id,
            model_config=model_config,
            query=query,
            expected_id=expected_id,
            predicted_top3=predicted,
            is_top1_match=is_top1,
            is_top3_match=is_top3,
            reciprocal_rank=rr,
            rerank_top_score=float(pipeline_result.get("rerank_top_score", 0.0)),
            rrf_top_score=float(pipeline_result.get("rrf_top_score", 0.0)),
            gated_refusal=gated,
            faithfulness_score=faith,
            response_time_sec=round(elapsed_sec, 3),
            answer_text=answer,
        )

    # ------------------------------------------------------------------ #
    #  AGGREGATE METRICS                                                    #
    # ------------------------------------------------------------------ #

    @staticmethod
    def aggregate(records: List[EvalRecord]) -> Dict[str, Any]:
        """Tính tổng hợp Acc@1, Recall@3, MRR, Faithfulness từ danh sách EvalRecord."""
        n = len(records)
        if n == 0:
            return {}

        acc1 = sum(1 for r in records if r.is_top1_match) / n
        rec3 = sum(1 for r in records if r.is_top3_match) / n
        mrr = sum(r.reciprocal_rank for r in records) / n
        valid_faith = [r.faithfulness_score for r in records if r.faithfulness_score >= 0.0]
        faith = (sum(valid_faith) / len(valid_faith)) if valid_faith else -1.0
        avg_latency = sum(r.response_time_sec for r in records) / n

        misses = [r for r in records if not r.is_top3_match]
        non_top1 = [r for r in records if not r.is_top1_match and r.is_top3_match]

        return {
            "n": n,
            "acc_at_1": round(acc1, 4),
            "recall_at_3": round(rec3, 4),
            "mrr": round(mrr, 4),
            "faithfulness": round(faith, 4),
            "avg_latency_sec": round(avg_latency, 3),
            "top1_count": int(acc1 * n),
            "top3_count": int(rec3 * n),
            "miss_count": len(misses),
            "non_top1_ids": [r.test_id for r in non_top1],
            "miss_ids": [r.test_id for r in misses],
        }

    @staticmethod
    def aggregate_by_chapter(records: List[EvalRecord]) -> Dict[str, Dict[str, Any]]:
        """Tính Acc@1 và Recall@3 theo từng nhóm chương ICD-10."""
        chapters: Dict[str, List[EvalRecord]] = {}
        for r in records:
            ch = r.expected_id[0] if r.expected_id else "?"
            chapters.setdefault(ch, []).append(r)
        return {ch: MedicalRAGEvaluator.aggregate(recs) for ch, recs in chapters.items()}

    # ------------------------------------------------------------------ #
    #  CSV EXPORT                                                           #
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_csv_rows(records: List[EvalRecord]) -> List[str]:
        """Xuất danh sách EvalRecord dạng CSV rows (bao gồm header)."""
        header = (
            "test_id,model_config,query,expected_id,"
            "predicted_top1,predicted_top2,predicted_top3,"
            "is_top1_match,is_top3_match,reciprocal_rank,"
            "rerank_top_score,rrf_top_score,gated_refusal,"
            "faithfulness_score,response_time_sec"
        )
        rows = [header]
        for r in records:
            p = r.predicted_top3 + ["", "", ""]
            # Escape query (có thể chứa dấu phẩy, dấu nháy)
            q_safe = '"' + r.query.replace('"', '""') + '"'
            rows.append(
                f"{r.test_id},{r.model_config},{q_safe},{r.expected_id},"
                f"{p[0]},{p[1]},{p[2]},"
                f"{int(r.is_top1_match)},{int(r.is_top3_match)},{r.reciprocal_rank:.4f},"
                f"{r.rerank_top_score:.4f},{r.rrf_top_score:.4f},{int(r.gated_refusal)},"
                f"{r.faithfulness_score:.4f},{r.response_time_sec:.3f}"
            )
        return rows

    @staticmethod
    def save_csv(records: List[EvalRecord], path: str) -> None:
        """Lưu kết quả ra file CSV."""
        import os
        os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
        rows = MedicalRAGEvaluator.to_csv_rows(records)
        with open(path, "w", encoding="utf-8-sig") as f:
            f.write("\n".join(rows) + "\n")
        print(f"[Evaluator] Đã lưu {len(records)} records → {path}")

    # ------------------------------------------------------------------ #
    #  PRINT REPORT                                                         #
    # ------------------------------------------------------------------ #

    @staticmethod
    def print_report(config: str, metrics: Dict[str, Any]) -> None:
        """In báo cáo tổng hợp ra console."""
        n = metrics.get("n", 0)
        print(f"\n{'='*60}")
        print(f"  CẤU HÌNH: {config}  (N={n})")
        print(f"{'='*60}")
        print(f"  Acc@1    (Top-1 Accuracy):  {metrics['acc_at_1']*100:.1f}%  "
              f"({metrics['top1_count']}/{n})")
        print(f"  Recall@3 (HitRate@3):       {metrics['recall_at_3']*100:.1f}%  "
              f"({metrics['top3_count']}/{n})")
        faith_val = metrics.get("faithfulness", -1.0)
        faith_str = f"{faith_val*100:.1f}%" if faith_val >= 0.0 else "N/A (retrieval-only)"
        print(f"  MRR      (Mean Reciprocal): {metrics['mrr']:.4f}")
        print(f"  Faithfulness (RAGAS):       {faith_str}")
        print(f"  Avg Latency:                {metrics['avg_latency_sec']:.2f}s/query")
        if metrics.get("miss_ids"):
            print(f"  Missed cases (Recall@3=0):  {metrics['miss_ids']}")
        if metrics.get("non_top1_ids"):
            print(f"  Non-Top1 cases:             {metrics['non_top1_ids']}")
        print(f"{'='*60}")

