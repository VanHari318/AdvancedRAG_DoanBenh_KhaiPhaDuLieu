"""Integration & unit tests for Week 3 Advanced RAG (RRF, Reranker, PromptBuilder, Pipeline)."""

import argparse
import math
import os
import sys
from unittest.mock import patch

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Allow running directly as a script from the workspace root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.hybrid_fusion import reciprocal_rank_fusion
from src.prompt_builder import MedicalPromptBuilder
from src.rag_pipeline import AdvancedRAGPipeline
from src.reranker import CrossEncoderReranker


def test_rrf_math_and_ranking():
    """Verify exact Cormack et al. (2009) RRF formula and deterministic ordering."""
    sparse = [
        {"rank": 1, "doc_id": "K29_sec2", "score": 18.5, "document": {"disease_id": "K29"}},
        {"rank": 2, "doc_id": "K35_sec2", "score": 10.2, "document": {"disease_id": "K35"}},
    ]
    dense = [
        {"rank": 1, "doc_id": "K35.1_sec2", "score": 0.466, "document": {"disease_id": "K35.1"}},
        {"rank": 2, "doc_id": "K29_sec2", "score": 0.440, "document": {"disease_id": "K29"}},
    ]

    fused = reciprocal_rank_fusion(sparse, dense, k=60, top_n=5)
    assert fused[0]["doc_id"] == "K29_sec2"
    expected_k29 = (1.0 / (60 + 1)) + (1.0 / (60 + 2))
    assert math.isclose(fused[0]["rrf_score"], expected_k29, rel_tol=1e-9)
    assert fused[0]["bm25_rank"] == 1
    assert fused[0]["dense_rank"] == 2
    print("[PASS] Reciprocal Rank Fusion (RRF) mathematical verification passed.")


def test_prompt_builder_contract():
    """Verify grounded prompt boundaries, anti-context-bleed instructions, and citations."""
    evidence = [
        {
            "rank": 1,
            "doc_id": "K29_sec2",
            "rerank_score": 0.78,
            "document": {
                "disease_id": "K29",
                "disease_name": "Viêm dạ dày và tá tràng",
                "chapter": "(K00-K93) Bệnh hệ tiêu hoá",
                "section_title": "2. CÁC DẤU HIỆU VÀ TRIỆU CHỨNG LÂM SÀNG ĐẶC TRƯNG",
                "text": "Đau thượng vị (0.90), Khó tiêu (0.75), Buồn nôn (0.70)",
            },
        }
    ]
    prompt = MedicalPromptBuilder.build_prompt("Đau thượng vị và buồn nôn", evidence)
    assert "=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===" in prompt
    assert "=== HẾT NGỮ CẢNH Y TẾ ===" in prompt
    assert "[Tài liệu #1 | ICD-10: K29" in prompt
    assert "Tuyệt đối không lấy triệu chứng của tài liệu này gán sang mã ICD-10 của tài liệu khác" in prompt

    citations = MedicalPromptBuilder.extract_citations(evidence)
    assert len(citations) == 1
    assert citations[0]["disease_id"] == "K29"
    assert citations[0]["score"] == 0.78
    print("[PASS] MedicalPromptBuilder grounding & citation checks passed.")


def test_real_corpus_overlapping_cases(run_live_llm: bool = False):
    """Integration test on real indices across 5 overlapping clinical cases + 1 out-of-domain gate."""
    pipeline = AdvancedRAGPipeline.from_index_dir(
        index_dir="data/index",
        corpus_master_path="data/corpus_master.json",
        reranker_mode="clinical_cross",
        local_files_only=True,
    )

    overlapping_cases = [
        {
            "name": "Case 1 - Cum J09 vs J10 (Exact code + symptoms)",
            "query": "Tôi bị sốt cao đột ngột, ho khan, đau mỏi cơ khớp nghi mắc cúm J09",
            "expected_prefix": "J09",
        },
        {
            "name": "Case 2 - Viem da day ta trang K29 vs Ruot thua K35 (Week 2 Case 3 fix)",
            "query": "Đau âm ỉ vùng thượng vị, ợ chua và buồn nôn sau ăn",
            "expected_prefix": "K29",
        },
        {
            "name": "Case 3 - Viem phe quan cap J20 vs Viem phoi J18",
            "query": "Ho có đờm, sốt nhẹ, khò khè và tức ngực khi thở",
            "expected_prefix": "J",
        },
        {
            "name": "Case 4 - Tang huyet ap I10 vs Benh tim I11",
            "query": "Nhức đầu, hoa mắt chóng mặt, ù tai và hồi hộp đánh trống ngực",
            "expected_prefix": "I",
        },
        {
            "name": "Case 5 - Thieu mau thieu sat D50 vs Benh mau khac",
            "query": "Da xanh xao, niêm mạc nhợt, mệt mỏi hoa mắt chóng mặt khi đứng lên",
            "expected_prefix": "D",
        },
    ]

    # Warm up embedder once to measure steady-state per-query retrieval latency
    _ = pipeline.retrieve("sốt cao ho khan", config_mode="M4_full_advanced")

    for case in overlapping_cases:
        if run_live_llm:
            res = pipeline.answer(case["query"], config_mode="M4_full_advanced", temperature=0.0, seed=42)
        else:
            class _FakeResp:
                ok = True
                status_code = 200
                text = ""

                def json(self):
                    return {
                        "model": "qwen2.5:7b",
                        "response": "1. Đối chiếu trích dẫn... 2. Kết luận: Phù hợp ngữ cảnh truy xuất.",
                        "prompt_eval_count": 100,
                        "eval_count": 30,
                    }

            with patch("src.llm_client.requests.post", return_value=_FakeResp()):
                res = pipeline.answer(case["query"], config_mode="M4_full_advanced", temperature=0.0, seed=42)

        top3_ids = res["retrieved_diseases"]
        top1_id = res["top1_disease_id"] or ""
        ret_ms = res["latency_ms"]["retrieval_total_ms"]
        print(
            f"[CASE] {case['name']}\n"
            f"       Top-3: {top3_ids} | Top-1: {top1_id} (rerank={res['rerank_top_score']:.4f}) | retrieval={ret_ms:.1f} ms"
        )
        assert not res["gated_refusal"], f"Real medical case should not be gated: {case['name']}"
        assert len(top3_ids) == len(set(top3_ids)), f"Expected deduplicated diseases in Top-3, got {top3_ids}"
        assert any(d.startswith(case["expected_prefix"]) for d in top3_ids), (
            f"Expected prefix '{case['expected_prefix']}' in Top-3 {top3_ids} for '{case['name']}'"
        )
        # Verify Week 2 Case 3 bug is specifically solved (K29* ranks Top-1 over K35* appendicitis)
        if case["expected_prefix"] == "K29":
            assert top1_id.startswith("K29"), f"Expected K29* at Top-1 for epigastric pain + nausea, got {top3_ids}"
        assert ret_ms < 2500.0, f"Steady-state CPU retrieval too slow: {ret_ms} ms"

    # Colloquial / natural-language medical queries (verifying 768-D Dense Vector + Multi-Tier Reranker)
    for col_query in [
        "tôi bị dau lưng, nhức gối, mỏi gáy",
        "tôi bị mỏi mắt, choáng váng, đứng dậy chóng mặt",
        "cơ thể nóng ran như lửa đốt, ho không có đờm, nhức mỏi khắp mình mẩy",
    ]:
        if run_live_llm:
            col_res = pipeline.answer(col_query, config_mode="M4_full_advanced", temperature=0.0, seed=42)
        else:
            with patch("src.llm_client.requests.post", return_value=_FakeResp()):
                col_res = pipeline.answer(col_query, config_mode="M4_full_advanced", temperature=0.0, seed=42)
        top_ev = col_res["evidence"][0] if col_res["evidence"] else {}
        signals = top_ev.get("rerank_signals", {})
        print(
            f"[CASE] Colloquial medical query ({col_query!r}): gated_refusal={col_res['gated_refusal']} | "
            f"Top-3={col_res['retrieved_diseases']} | rerank={col_res['rerank_top_score']:.4f} | "
            f"dense_eff={signals.get('raw_dense_eff', 0.0):.4f} | clinical={signals.get('clinical_score', 0.0):.4f}"
        )
        assert col_res["gated_refusal"] is False, f"Colloquial medical query should pass vector gate: {col_query}"
        assert signals.get("raw_dense_eff", 0.0) >= 0.19, "Expected active 768-D dense vector similarity"

    # Negative out-of-domain gate test (Week 2 Case 4 & Week 3 Case 1 fix)
    for ood_query in [
        "Cách thay bugi xe máy bị hỏng tại nhà",
        "Làm sao để pha cà phê mà không cần cà phê",
        "mở tivi thì phải có điều khiển, không có thì sao",
    ]:
        neg_res = pipeline.answer(ood_query, config_mode="M4_full_advanced")
        print(
            f"[CASE] Out-of-domain safety gate ({ood_query!r}): gated_refusal={neg_res['gated_refusal']} | "
            f"rerank_top_score={neg_res['rerank_top_score']:.4f}"
        )
        assert neg_res["gated_refusal"] is True, f"Non-medical query should trigger safety refusal gate: {ood_query}"
        assert neg_res["retrieved_diseases"] == []

    print("[PASS] All 5 overlapping cases + 3 colloquial vector cases + 3 out-of-domain safety gates passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Week 3 Advanced RAG integration tests.")
    parser.add_argument("--live", action="store_true", help="Call local Ollama qwen2.5:7b instead of mock LLM")
    args = parser.parse_args()

    test_rrf_math_and_ranking()
    test_prompt_builder_contract()
    test_real_corpus_overlapping_cases(run_live_llm=args.live)

