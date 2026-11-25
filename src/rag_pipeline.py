"""End-to-end Advanced Modular RAG Pipeline Coordinator.

Flow:
    Pre-Retrieval (MedicalPreprocessor)
    -> Hybrid Retrieval (InHouseBM25 + PureVectorStore)
    -> Reciprocal Rank Fusion (RRF Top-20)
    -> Post-Retrieval Reranking (CrossEncoderReranker Top-3)
    -> Grounded Prompt Assembly with Citations (MedicalPromptBuilder)
    -> Deterministic LLM Generation (OllamaClient)
"""

import os
import re
import time
from typing import Any, Dict, List, Optional, Set

from src.bm25 import InHouseBM25
from src.embedder import DEFAULT_EMBEDDING_MODEL, LocalEmbedder
from src.hybrid_fusion import disease_level_rrf, reciprocal_rank_fusion
from src.llm_client import DEFAULT_OLLAMA_MODEL, DEFAULT_OLLAMA_URL, OllamaClient
from src.preprocessor import MedicalPreprocessor
from src.prompt_builder import MEDICAL_SYSTEM_PROMPT, MedicalPromptBuilder
from src.query_rewriter import MedicalQueryRewriter
from src.reranker import DEFAULT_RERANKER_MODEL, CrossEncoderReranker
from src.vector_store import PureVectorStore


VALID_CONFIG_MODES = {
    "M1_no_rag",
    "M2_naive_dense",
    "M3_hybrid_rrf",
    "M4_full_advanced",
}

# Regex phát hiện bất kỳ mã ICD-10 nào trong văn bản LLM (ví dụ: H10, H53.41, J11.1)
_ICD10_IN_TEXT_RE = re.compile(r"\b([A-Z][0-9]{2}(?:\.[0-9]+)?)\b")


class AdvancedRAGPipeline:
    """Unified orchestrator supporting M4 Full Advanced RAG and M1-M3 ablation modes."""

    def __init__(
        self,
        preprocessor: MedicalPreprocessor,
        bm25: InHouseBM25,
        embedder: LocalEmbedder,
        vector_store: PureVectorStore,
        reranker: CrossEncoderReranker,
        llm_client: Optional[OllamaClient] = None,
        retrieval_pool_k: int = 400,
        rrf_k: int = 60,
        final_top_k: int = 3,
        min_rerank_score: float = 0.12,
    ) -> None:
        self.preprocessor = preprocessor
        self.bm25 = bm25
        self.embedder = embedder
        self.vector_store = vector_store
        self.reranker = reranker
        self.llm_client = llm_client
        self.retrieval_pool_k = retrieval_pool_k
        self.rrf_k = rrf_k
        self.final_top_k = final_top_k
        self.min_rerank_score = min_rerank_score
        self.query_rewriter = MedicalQueryRewriter()

    @classmethod
    def from_index_dir(
        cls,
        index_dir: str = "data/index",
        corpus_master_path: str = "data/corpus_master.json",
        embedding_model: str = DEFAULT_EMBEDDING_MODEL,
        reranker_mode: str = "auto",
        reranker_model: str = DEFAULT_RERANKER_MODEL,
        ollama_url: str = DEFAULT_OLLAMA_URL,
        ollama_model: str = DEFAULT_OLLAMA_MODEL,
        embedder_device: str = "cpu",
        local_files_only: bool = True,
        retrieval_pool_k: int = 400,
        rrf_k: int = 60,
        final_top_k: int = 3,
        min_rerank_score: float = 0.12,
    ) -> "AdvancedRAGPipeline":
        """Load persisted BM25 + Vector indices and initialize all pipeline components."""
        bm25_path = os.path.join(index_dir, "bm25_index.json")
        if not os.path.exists(bm25_path):
            raise FileNotFoundError(
                f"BM25 index not found at '{bm25_path}'. Run tools/build_indices.py first."
            )

        bm25 = InHouseBM25.load_index(bm25_path)
        vector_store = PureVectorStore.load_index(index_dir)
        preprocessor = MedicalPreprocessor()
        embedder = LocalEmbedder(
            model_name=embedding_model,
            cache_dir="models",
            device=embedder_device,
            local_files_only=local_files_only,
        )
        reranker = CrossEncoderReranker(
            mode=reranker_mode,
            model_name=reranker_model,
            cache_dir="models",
            corpus_master_path=corpus_master_path,
            device=embedder_device,
            local_files_only=local_files_only,
        )
        llm_client = OllamaClient(base_url=ollama_url, model=ollama_model)

        return cls(
            preprocessor=preprocessor,
            bm25=bm25,
            embedder=embedder,
            vector_store=vector_store,
            reranker=reranker,
            llm_client=llm_client,
            retrieval_pool_k=retrieval_pool_k,
            rrf_k=rrf_k,
            final_top_k=final_top_k,
            min_rerank_score=min_rerank_score,
        )

    @staticmethod
    def _select_top_unique_diseases(
        candidates: List[Dict[str, Any]],
        top_k: int,
    ) -> List[Dict[str, Any]]:
        """Keep the highest-ranked chunk per disease_id to diversify differential evidence."""
        selected: List[Dict[str, Any]] = []
        seen_diseases: Set[str] = set()
        for item in candidates:
            d_id = str(item.get("document", {}).get("disease_id", "")).strip().upper()
            if d_id and d_id in seen_diseases:
                continue
            if d_id:
                seen_diseases.add(d_id)
            copied = dict(item)
            copied["rank"] = len(selected) + 1
            selected.append(copied)
            if len(selected) >= top_k:
                break
        return selected

    def retrieve(
        self,
        query: str,
        config_mode: str = "M4_full_advanced",
        top_k: Optional[int] = None,
        deduplicate_by_disease: bool = True,
    ) -> Dict[str, Any]:
        """Execute pre-retrieval and retrieval stages according to `config_mode`."""
        if config_mode not in VALID_CONFIG_MODES:
            raise ValueError(f"Invalid config_mode '{config_mode}'. Expected one of {VALID_CONFIG_MODES}")

        k_final = top_k if top_k is not None else self.final_top_k
        timings: Dict[str, float] = {
            "preprocess_ms": 0.0,
            "bm25_ms": 0.0,
            "dense_ms": 0.0,
            "rrf_ms": 0.0,
            "rerank_ms": 0.0,
            "retrieval_total_ms": 0.0,
        }

        if config_mode == "M1_no_rag":
            return {
                "preprocessed": {"raw_query": query},
                "sparse_candidates": [],
                "dense_candidates": [],
                "rrf_candidates": [],
                "evidence": [],
                "timings_ms": timings,
            }

        t_all = time.perf_counter()

        # 1. Pre-Retrieval (có tách triệu chứng CÓ vs KHÔNG)
        t0 = time.perf_counter()
        prep = self.preprocessor.preprocess_query(query)
        timings["preprocess_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)

        # Nếu người dùng CHỈ nêu triệu chứng phủ định (không có bất kỳ triệu chứng dương tính hay mã ICD nào)
        # -> KHÔNG truy xuất bệnh theo từ khóa phủ định, trả về rỗng để kích hoạt từ chối an toàn
        if prep.get("all_negated") and not prep.get("icd_codes"):
            timings["retrieval_total_ms"] = round((time.perf_counter() - t_all) * 1000.0, 3)
            return {
                "preprocessed": prep,
                "sparse_candidates": [],
                "dense_candidates": [],
                "rrf_candidates": [],
                "evidence": [],
                "timings_ms": timings,
            }

        # Boost BM25 tokens cleanly when explicit ICD-10 codes exist in raw query
        bm25_tokens = list(prep["tokens"])
        for code in prep.get("icd_codes", []):
            code_tok = code.lower()
            if code_tok not in bm25_tokens:
                bm25_tokens.insert(0, code_tok)

        sparse_candidates: List[Dict[str, Any]] = []
        dense_candidates: List[Dict[str, Any]] = []
        rrf_candidates: List[Dict[str, Any]] = []

        # 2. Sparse BM25 branch (used by M3 and M4)
        if config_mode in {"M3_hybrid_rrf", "M4_full_advanced"}:
            t0 = time.perf_counter()
            sparse_candidates = self.bm25.search(bm25_tokens, top_k=self.retrieval_pool_k)
            timings["bm25_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)

        # 3. Dense Vector branch (used by M2, M3, M4) — Multi-Clause 768-D Vector Encoding
        t0 = time.perf_counter()
        dense_query_text = prep["cleaned_query"] or query
        clauses = (
            self.preprocessor.split_clinical_clauses(query)
            if hasattr(self.preprocessor, "split_clinical_clauses")
            else [dense_query_text]
        )
        if not clauses:
            clauses = [dense_query_text]
        if hasattr(self.embedder, "encode_batch") and len(clauses) > 1:
            clause_vecs = self.embedder.encode_batch(
                clauses, batch_size=16, normalize=True, show_progress_bar=False
            )
            q_vec = clause_vecs[0]
        else:
            q_vec = self.embedder.encode_text(dense_query_text, normalize=True)
            clause_vecs = q_vec
        dense_pool = k_final * 3 if (config_mode == "M2_naive_dense" and deduplicate_by_disease) else self.retrieval_pool_k
        dense_candidates = self.vector_store.search_knn(q_vec, top_k=max(k_final, dense_pool))
        timings["dense_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)

        # 4. Mode-specific ranking assembly
        if config_mode == "M2_naive_dense":
            evidence = (
                self._select_top_unique_diseases(dense_candidates, k_final)
                if deduplicate_by_disease
                else dense_candidates[:k_final]
            )
        else:
            t0 = time.perf_counter()
            if deduplicate_by_disease:
                rrf_candidates = disease_level_rrf(
                    sparse_results=sparse_candidates,
                    dense_results=dense_candidates,
                    k=self.rrf_k,
                    top_n=150,
                )
                # Inject diseases whose clinical symptoms are strongly activated in 768-D Symptom Vector Space
                if config_mode == "M4_full_advanced" and hasattr(
                    self.reranker, "project_query_to_symptom_space"
                ):
                    _, vec_activated_ids = self.reranker.project_query_to_symptom_space(clause_vecs)
                    existing_ids = {
                        str(c.get("document", {}).get("disease_id") or c.get("doc_id") or "").strip().upper()
                        for c in rrf_candidates
                    }
                    missing_vec_ids = [d for d in vec_activated_ids if d not in existing_ids][:30]
                    if missing_vec_ids and hasattr(self.vector_store, "score_disease_profiles"):
                        extra_profiles = self.vector_store.score_disease_profiles(q_vec, missing_vec_ids)
                        for d_id, prof in extra_profiles.items():
                            best_doc = prof.get("best_symptom_doc")
                            if not best_doc:
                                continue
                            rrf_candidates.append(
                                {
                                    "doc_id": str(best_doc.get("chunk_id", d_id)),
                                    "score": 1.0 / (self.rrf_k + 120.0),
                                    "rrf_score": 1.0 / (self.rrf_k + 120.0),
                                    "bm25_score": 0.0,
                                    "dense_score": prof["dense_max_score"],
                                    "dense_max_score": prof["dense_max_score"],
                                    "dense_symptom_score": prof["dense_symptom_score"],
                                    "dense_mean_score": prof["dense_mean_score"],
                                    "document": best_doc,
                                }
                            )
                if hasattr(self.vector_store, "score_disease_profiles"):
                    cand_ids = [
                        str(c.get("document", {}).get("disease_id") or c.get("doc_id") or "")
                        for c in rrf_candidates
                    ]
                    dense_profiles = self.vector_store.score_disease_profiles(q_vec, cand_ids)
                    for cand in rrf_candidates:
                        doc = cand.get("document", {})
                        d_id = str(doc.get("disease_id") or cand.get("doc_id") or "").strip().upper()
                        prof = dense_profiles.get(d_id)
                        if not prof:
                            continue
                        cand["dense_max_score"] = prof["dense_max_score"]
                        cand["dense_symptom_score"] = prof["dense_symptom_score"]
                        cand["dense_mean_score"] = prof["dense_mean_score"]
                        if float(cand.get("dense_score", 0.0)) <= 0.0:
                            cand["dense_score"] = prof["dense_max_score"]
                        # Prefer Section 2 clinical symptom chunk when current chunk is a bare header
                        sec_title = str(doc.get("section_title", "")).upper()
                        if ("HỒ SƠ BỆNH HỌC" in sec_title or "1. MÔ TẢ" in sec_title) and prof.get("best_symptom_doc"):
                            cand["document"] = prof["best_symptom_doc"]
                            cand["doc_id"] = str(prof["best_symptom_doc"].get("chunk_id", cand["doc_id"]))
            else:
                rrf_candidates = reciprocal_rank_fusion(
                    sparse_results=sparse_candidates,
                    dense_results=dense_candidates,
                    k=self.rrf_k,
                    top_n=80,
                )
            timings["rrf_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)

            if config_mode == "M3_hybrid_rrf":
                evidence = rrf_candidates[:k_final]
            else:
                t0 = time.perf_counter()
                evidence = self.reranker.rerank(
                    query=query,
                    candidates=rrf_candidates,
                    top_k=k_final,
                    deduplicate_by_disease=deduplicate_by_disease,
                    query_clause_vectors=clause_vecs,
                )
                timings["rerank_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)

        timings["retrieval_total_ms"] = round((time.perf_counter() - t_all) * 1000.0, 3)

        return {
            "preprocessed": prep,
            "sparse_candidates": sparse_candidates,
            "dense_candidates": dense_candidates,
            "rrf_candidates": rrf_candidates,
            "evidence": evidence,
            "timings_ms": timings,
        }

    @staticmethod
    def _verify_citations(
        answer_text: str,
        retrieved_diseases: List[str],
        query: str,
        evidence: Optional[List[Dict[str, Any]]] = None,
    ) -> tuple:
        """Kiểm tra sau khi LLM sinh kết quả: quét tất cả mã ICD-10 xuất hiện trong câu trả lời.

        Nếu LLM đề cập bất kỳ mã ICD-10 nào KHÔNG nằm trong danh sách retrieved_diseases
        (tức là bịa mã ngoài corpus) → coi là hallucination, trả về cảnh báo thay thế.

        Loại trừ false-positive:
        - Các tên vitamin (vd: 'vitamin B12' -> 'B12' không phải mã ICD-10).
        - Dải mã chương xuất hiện nguyên văn trong header ngữ cảnh (vd: 'I00-I99', 'J00-J99').

        Returns:
            (verified_text, hallucination_detected: bool)
        """
        if not retrieved_diseases:
            return answer_text, False

        allowed_codes: Set[str] = set(retrieved_diseases)
        # Mở rộng: cho phép cả parent code (ví dụ J11.1 → J11 cũng ok)
        parent_codes: Set[str] = set()
        for c in allowed_codes:
            if "." in c:
                parent_codes.add(c.split(".")[0])
        allowed_codes.update(parent_codes)

        # Cho phép dải mã chương có sẵn trong header của chính tài liệu truy xuất (vd: "Bệnh hệ tuần hoàn (I00-I99)")
        if evidence:
            for item in evidence:
                ch_str = str(item.get("document", {}).get("chapter", ""))
                for ch_code in _ICD10_IN_TEXT_RE.findall(ch_str):
                    allowed_codes.add(ch_code)

        # Loại bỏ các cụm không phải mã ICD-10 (vd: "vitamin B12", "B12")
        sanitized_text = re.sub(r"\bvitamin\s+B[0-9]{1,2}\b", "vitamin", answer_text, flags=re.IGNORECASE)
        found_codes = set(_ICD10_IN_TEXT_RE.findall(sanitized_text)) - {"B12"}
        fabricated = found_codes - allowed_codes
        if not fabricated:
            return answer_text, False

        # Hallucination detected: thay toàn bộ câu trả lời bằng cảnh báo an toàn
        fab_str = ", ".join(sorted(fabricated))
        allowed_str = ", ".join(sorted(retrieved_diseases))
        warning_text = (
            "### ⚠️ Cảnh báo An toàn AI — Phát hiện Hallucination\n\n"
            f"Hệ thống phát hiện câu trả lời do LLM tạo ra chứa mã ICD-10 "
            f"**không có trong cơ sở dữ liệu được truy xuất**: `{fab_str}`.\n\n"
            f"Các mã hợp lệ được truy xuất cho truy vấn này: `{allowed_str}`\n\n"
            "**Kết luận:** Không thể cung cấp chẩn đoán an toàn cho truy vấn này dựa trên kho tri thức hiện có.\n\n"
            "**Khuyến nghị:** Vui lòng mô tả rõ hơn các triệu chứng hoặc đến cơ sở y tế "
            "để được bác sĩ thăm khám trực tiếp.\n\n"
            f"*(Truy vấn gốc: \"{query}\")*"
        )
        return warning_text, True

    def _passes_confidence_gate(
        self,
        config_mode: str,
        evidence: List[Dict[str, Any]],
    ) -> bool:
        """Check whether retrieved evidence meets clinical relevance threshold for safe generation.

        Áp dụng ngưỡng thích ứng (adaptive threshold) dựa trên chất lượng bằng chứng:
        - Khi top candidate có title_score=0 (tên bệnh không liên quan gì query) → yêu cầu rerank_score
          phải cao hơn nhiều để đảm bảo không phải false positive do token overlap ngẫu nhiên.
        - Ví dụ: "mắt đỏ sưng tấy" → D31 "u lành mắt" có clinical_score=0.26 (token overlap ngẫu nhiên
          "mắt", "đau") và title_score=0 → rerank=0.197 → không nên gọi LLM.
        """
        if config_mode != "M4_full_advanced":
            return True
        if not evidence:
            return False
        if self.reranker.active_mode != "clinical_cross":
            return True

        top = evidence[0]
        top_score = float(top.get("rerank_score", top.get("score", 0.0)))
        signals = top.get("rerank_signals", {})
        title_score = float(signals.get("title_score", 0.0))
        icd_match = float(signals.get("icd_match", 0.0))

        # Ngưỡng thích ứng (Adaptive Confidence Gate):
        # Khi ứng viên đầu bảng không khớp tên bệnh (title_score < 0.10) và không khớp mã ICD-10,
        # nâng ngưỡng tin cậy tối thiểu lên 0.25 (so với ngưỡng cơ sở 0.12) để lọc các ca ngoài phạm vi
        # dữ liệu y khoa hoặc trùng lặp từ vựng ngẫu nhiên trước khi gọi LLM.
        if title_score < 0.10 and icd_match == 0.0:
            adaptive_threshold = 0.25
        else:
            adaptive_threshold = self.min_rerank_score

        return top_score >= adaptive_threshold

    def answer(
        self,
        query: str,
        config_mode: str = "M4_full_advanced",
        top_k: Optional[int] = None,
        temperature: float = 0.0,
        seed: Optional[int] = 42,
        max_tokens: int = 1024,
        deduplicate_by_disease: bool = True,
        use_query_rewriter: bool = False,
    ) -> Dict[str, Any]:
        """Run full RAG orchestration returning answer, ranked evidence, citations, and latencies.

        When `use_query_rewriter=True` and `self.llm_client` is configured, runs a Pre-Retrieval
        LLM Query Rewriter to normalize regional/colloquial patient descriptions into standard
        clinical positive & negated symptoms before calling `self.retrieve()`.
        """
        t_start = time.perf_counter()
        rewrite_info: Optional[Dict[str, Any]] = None
        retrieval_query = query

        if use_query_rewriter and config_mode != "M1_no_rag" and self.llm_client is not None:
            rewrite_info = self.query_rewriter.rewrite(query=query, llm_client=self.llm_client, seed=seed)
            if not rewrite_info.get("fallback", True):
                if not rewrite_info.get("is_medical", True):
                    total_ms = round((time.perf_counter() - t_start) * 1000.0, 3)
                    return {
                        "query": query,
                        "config_mode": config_mode,
                        "answer": MedicalPromptBuilder.build_insufficient_evidence_response(query, []),
                        "gated_refusal": True,
                        "evidence": [],
                        "citations": [],
                        "retrieved_diseases": [],
                        "top1_disease_id": None,
                        "rrf_top_score": 0.0,
                        "rerank_top_score": 0.0,
                        "positive_clauses": [],
                        "negated_clauses": [],
                        "all_negated": False,
                        "rewrite_info": rewrite_info,
                        "model": self.llm_client.model,
                        "latency_ms": {
                            "rewrite_ms": rewrite_info["latency_ms"],
                            "retrieval_total_ms": 0.0,
                            "generation_ms": 0.0,
                            "total_ms": total_ms,
                        },
                    }
                retrieval_query = rewrite_info["rewritten_query"]

        retrieval_out = self.retrieve(
            query=retrieval_query,
            config_mode=config_mode,
            top_k=top_k,
            deduplicate_by_disease=deduplicate_by_disease,
        )
        evidence = retrieval_out["evidence"]
        citations = MedicalPromptBuilder.extract_citations(evidence)

        predicted_diseases: List[str] = []
        seen = set()
        for item in evidence:
            d_id = item.get("document", {}).get("disease_id")
            if d_id and d_id not in seen:
                seen.add(d_id)
                predicted_diseases.append(d_id)

        generation_ms = 0.0
        model_name = self.llm_client.model if self.llm_client else "none"
        gated_refusal = False

        prep = retrieval_out.get("preprocessed", {})
        if prep.get("all_negated") and not evidence:
            gated_refusal = True
            answer_text = MedicalPromptBuilder.build_all_negated_response(
                query=query,
                negated_clauses=prep.get("negated_clauses", []),
            )
            predicted_diseases = []
        elif not self._passes_confidence_gate(config_mode, evidence):
            gated_refusal = True
            answer_text = MedicalPromptBuilder.build_insufficient_evidence_response(query, evidence)
            predicted_diseases = []
        else:
            if self.llm_client is None:
                raise RuntimeError("OllamaClient is not configured on AdvancedRAGPipeline.")

            if config_mode == "M1_no_rag":
                prompt = MedicalPromptBuilder.build_no_rag_prompt(query)
            else:
                prompt = MedicalPromptBuilder.build_prompt(
                    query,
                    evidence,
                    positive_clauses=prep.get("positive_clauses"),
                    negated_clauses=prep.get("negated_clauses"),
                )

            llm_res = self.llm_client.generate(
                prompt=prompt,
                system=MEDICAL_SYSTEM_PROMPT,
                temperature=temperature,
                seed=seed,
                max_tokens=max_tokens,
                num_ctx=4096,
            )
            answer_text = llm_res["text"]
            generation_ms = float(llm_res["latency_ms"])
            model_name = llm_res["model"]

            # Layer 3: Post-generation Citation Verifier
            # Quét mã ICD-10 trong output LLM — nếu có mã bịa (ngoài retrieved list) → hallucination warning
            if config_mode == "M4_full_advanced" and predicted_diseases:
                answer_text, hall_detected = self._verify_citations(
                    answer_text=answer_text,
                    retrieved_diseases=predicted_diseases,
                    query=query,
                    evidence=evidence,
                )
                if hall_detected:
                    gated_refusal = True

        total_ms = round((time.perf_counter() - t_start) * 1000.0, 3)
        latencies = dict(retrieval_out["timings_ms"])
        if rewrite_info is not None:
            latencies["rewrite_ms"] = rewrite_info["latency_ms"]
        latencies["generation_ms"] = round(generation_ms, 3)
        latencies["total_ms"] = total_ms

        return {
            "query": query,
            "config_mode": config_mode,
            "answer": answer_text,
            "gated_refusal": gated_refusal,
            "evidence": evidence,
            "citations": citations,
            "retrieved_diseases": predicted_diseases,
            "top1_disease_id": predicted_diseases[0] if predicted_diseases else None,
            "rrf_top_score": round(float(evidence[0].get("rrf_score", 0.0)), 6) if evidence else 0.0,
            "rerank_top_score": round(float(evidence[0].get("rerank_score", 0.0)), 6) if evidence else 0.0,
            "positive_clauses": prep.get("positive_clauses", []),
            "negated_clauses": prep.get("negated_clauses", []),
            "all_negated": bool(prep.get("all_negated", False)),
            "rewrite_info": rewrite_info,
            "model": model_name,
            "latency_ms": latencies,
        }
