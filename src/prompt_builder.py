"""Context-constrained Medical Prompt Builder with strict anti-hallucination and citation rules.

All prompt templates and system instructions are externalized in `config/prompts.json`
for maintainability, auditability, and clean separation between code and prompt text.

Reference:
    Patrick Lewis et al. (NeurIPS 2020): "Retrieval-Augmented Generation for
    Knowledge-Intensive NLP Tasks" (Grounded Generation).
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_PROMPTS_PATH = Path(__file__).resolve().parent.parent / "config" / "prompts.json"


def _load_prompts(path: Path = DEFAULT_PROMPTS_PATH) -> Dict[str, str]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


_PROMPTS = _load_prompts()
MEDICAL_SYSTEM_PROMPT: str = _PROMPTS["medical_system_prompt"]


class MedicalPromptBuilder:
    """Assembles Top-K reranked evidence into a grounded clinical prompt with citations."""

    @staticmethod
    def build_context_block(evidence_chunks: List[Dict[str, Any]]) -> str:
        """Format reranked chunks inside the required Ministry of Health medical boundary."""
        if not evidence_chunks:
            return (
                "=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===\n"
                "Không có tài liệu bệnh học phù hợp được truy xuất.\n"
                "=== HẾT NGỮ CẢNH Y TẾ ==="
            )

        blocks: List[str] = []
        for idx, item in enumerate(evidence_chunks, start=1):
            doc = item.get("document", {})
            disease_id = doc.get("disease_id", "N/A")
            disease_name = doc.get("disease_name", "Không rõ")
            chapter = doc.get("chapter", "")
            section = doc.get("section_title", "")
            score = float(item.get("rerank_score", item.get("score", 0.0)))
            text = str(doc.get("text", "")).strip()
            if len(text) > 1100:
                text = text[:1100].rstrip() + "..."
            blocks.append(
                f"[Tài liệu #{idx} | ICD-10: {disease_id} | Tên bệnh: {disease_name} | "
                f"Nhóm: {chapter} | Mục: {section} | Điểm liên quan: {score:.4f}]\n{text}"
            )

        joined = "\n\n---\n\n".join(blocks)
        return (
            "=== NGỮ CẢNH Y TẾ BỘ Y TẾ ===\n"
            f"{joined}\n"
            "=== HẾT NGỮ CẢNH Y TẾ ==="
        )

    @classmethod
    def build_prompt(
        cls,
        query: str,
        evidence_chunks: List[Dict[str, Any]],
        positive_clauses: Optional[List[str]] = None,
        negated_clauses: Optional[List[str]] = None,
    ) -> str:
        """Build a Reason-Then-Conclude clinical prompt requiring verbatim evidence citations.

        Includes a locked ICD-10 whitelist header to prevent LLM from fabricating codes
        not present in retrieved evidence, plus explicit polarity separation (CÓ vs KHÔNG).
        """
        context_section = cls.build_context_block(evidence_chunks)

        # Khoá danh sách mã ICD-10 hợp lệ DUY NHẤT được phép đề cập trong câu trả lời
        seen_codes: set = set()
        unique_codes: List[str] = []
        for item in evidence_chunks:
            c = str(item.get("document", {}).get("disease_id", "")).strip()
            if c and c not in seen_codes:
                seen_codes.add(c)
                unique_codes.append(c)

        icd_whitelist_line = ""
        if unique_codes:
            codes_str = ", ".join(unique_codes)
            icd_whitelist_line = (
                f"\n⚠️ DANH SÁCH MÃ ICD-10 HỢP LỆ DUY NHẤT (chỉ được nhắc tới các mã sau): [{codes_str}]\n"
                "TUYỆT ĐỐI KHÔNG được đề cập bất kỳ mã ICD-10 nào KHÁC ngoài danh sách trên dù có vẻ hợp lý về y khoa.\n"
            )

        polarity_block = ""
        if negated_clauses:
            pos_str = "; ".join(positive_clauses) if positive_clauses else "(chưa rõ)"
            neg_str = "; ".join(negated_clauses)
            polarity_block = (
                "\n### PHÂN TÁCH TRIỆU CHỨNG ĐÃ XÁC NHẬN (PHÂN BIỆT RÕ CÓ vs KHÔNG):\n"
                f"- ✅ Triệu chứng bệnh nhân XÁC NHẬN CÓ: {pos_str}\n"
                f"- ❌ Triệu chứng bệnh nhân XÁC NHẬN KHÔNG CÓ (PHỦ ĐỊNH — TUYỆT ĐỐI KHÔNG tính là triệu chứng khớp): {neg_str}\n"
            )
            negation_instruction = (
                "   - Tách riêng các triệu chứng bệnh nhân đã XÁC NHẬN KHÔNG CÓ (phủ định) thành mục 'Triệu chứng loại trừ', "
                "TUYỆT ĐỐI không gộp vào triệu chứng khớp và không hỏi lại.\n"
            )
        else:
            negation_instruction = (
                "   - Người dùng KHÔNG phủ định triệu chứng nào: TUYỆT ĐỐI KHÔNG tự ghi 'bệnh nhân xác nhận không có' "
                "cho các triệu chứng chưa được đề cập.\n"
            )

        return _PROMPTS["grounded_prompt_template"].format(
            context_section=context_section,
            icd_whitelist_line=icd_whitelist_line,
            query=query,
            polarity_block=polarity_block,
            negation_instruction=negation_instruction,
        )

    @classmethod
    def build_no_rag_prompt(cls, query: str) -> str:
        """Build Zero-Shot prompt (M1 ablation baseline without retrieved context)."""
        return _PROMPTS["no_rag_prompt_template"].format(query=query)

    @staticmethod
    def build_insufficient_evidence_response(
        query: str,
        candidates: List[Dict[str, Any]],
    ) -> str:
        """Return a safe, deterministic refusal when query falls outside medical scope or lacks evidence."""
        top_score = float(candidates[0].get("rerank_score", candidates[0].get("score", 0.0))) if candidates else 0.0
        return _PROMPTS["insufficient_evidence_template"].format(query=query, top_score=top_score)

    @staticmethod
    def build_all_negated_response(
        query: str,
        negated_clauses: List[str],
    ) -> str:
        """Return a safe clinical response when user ONLY provided negated (absent) symptoms."""
        neg_list = ", ".join(negated_clauses) if negated_clauses else "(các triệu chứng phủ định)"
        return _PROMPTS["all_negated_template"].format(query=query, neg_list=neg_list)

    @staticmethod
    def extract_citations(evidence_chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract structured citation payloads for Streamlit UI and evaluation logs."""
        citations: List[Dict[str, Any]] = []
        for idx, item in enumerate(evidence_chunks, start=1):
            doc = item.get("document", {})
            citations.append(
                {
                    "citation_id": f"Tài liệu #{idx}",
                    "doc_id": item.get("doc_id", doc.get("id", "")),
                    "disease_id": doc.get("disease_id", ""),
                    "disease_name": doc.get("disease_name", ""),
                    "chapter": doc.get("chapter", ""),
                    "section_title": doc.get("section_title", ""),
                    "score": round(float(item.get("rerank_score", item.get("score", 0.0))), 4),
                    "excerpt": str(doc.get("text", "")).strip(),
                }
            )
        return citations
