"""Pre-Retrieval Clinical Query Rewriter using an LLM for colloquial-to-clinical normalization.

Solves the fundamental limitation of static synonym dictionaries: instead of manually adding
every regional Vietnamese phrasing or complex negation structure to `config/medical_lexicon.json`,
this optional stage asks the LLM to extract structured JSON (`is_medical`, `positive_symptoms`,
`negated_symptoms`) BEFORE retrieval — strictly without diagnosing or inventing ICD-10 codes.

Fail-safe guarantee: if the LLM fails, times out, or emits invalid JSON, the rewriter
transparently falls back to the raw query with zero crash risk.
"""

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_PROMPTS_PATH = Path(__file__).resolve().parent.parent / "config" / "prompts.json"
_JSON_OBJ_RE = re.compile(r"\{.*\}", re.DOTALL)
_ICD_EXTRACT_RE = re.compile(r"\b[A-Z][0-9]{2}(?:\.[0-9]+)?\b", re.IGNORECASE)


def _load_rewriter_prompts(path: Path = DEFAULT_PROMPTS_PATH) -> Dict[str, str]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class MedicalQueryRewriter:
    """Translates natural patient Vietnamese into structured clinical symptoms for RAG retrieval."""

    def __init__(self, prompts_path: Optional[Path] = None) -> None:
        prompts = _load_rewriter_prompts(prompts_path or DEFAULT_PROMPTS_PATH)
        self.system_prompt: str = prompts["query_rewriter_system_prompt"]
        self.user_template: str = prompts["query_rewriter_user_template"]

    @staticmethod
    def _parse_json_object(raw_text: str) -> Optional[Dict[str, Any]]:
        if not raw_text:
            return None
        cleaned = raw_text.strip()
        # Strip optional markdown code fences
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        match = _JSON_OBJ_RE.search(cleaned)
        if not match:
            return None
        try:
            obj = json.loads(match.group(0))
            return obj if isinstance(obj, dict) else None
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _clean_symptom_list(items: Any) -> List[str]:
        if not isinstance(items, list):
            return []
        cleaned: List[str] = []
        seen = set()
        for x in items:
            s = str(x or "").strip(" .,;-")
            if not s or len(s) < 2:
                continue
            key = s.lower()
            if key not in seen:
                seen.add(key)
                cleaned.append(s)
        return cleaned

    def rewrite(
        self,
        query: str,
        llm_client: Any,
        seed: Optional[int] = 42,
    ) -> Dict[str, Any]:
        """Rewrite a patient query into structured positive/negated clinical symptoms.

        Returns:
            {
                "used_rewriter": bool,
                "fallback": bool,
                "is_medical": bool,
                "positive_symptoms": List[str],
                "negated_symptoms": List[str],
                "all_negated": bool,
                "rewritten_query": str,   # Ready to feed into AdvancedRAGPipeline.retrieve()
                "latency_ms": float,
            }
        """
        t0 = time.perf_counter()
        raw_query = str(query or "").strip()
        if not raw_query or llm_client is None:
            return {
                "used_rewriter": False,
                "fallback": True,
                "is_medical": True,
                "positive_symptoms": [],
                "negated_symptoms": [],
                "all_negated": False,
                "rewritten_query": raw_query,
                "latency_ms": 0.0,
            }

        prompt = self.user_template.replace("{query}", raw_query)
        try:
            llm_res = llm_client.generate(
                prompt=prompt,
                system=self.system_prompt,
                temperature=0.0,
                max_tokens=220,
                num_ctx=2048,
                seed=seed,
            )
            parsed = self._parse_json_object(str(llm_res.get("text", "")))
        except Exception:
            parsed = None

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        if not parsed:
            return {
                "used_rewriter": True,
                "fallback": True,
                "is_medical": True,
                "positive_symptoms": [],
                "negated_symptoms": [],
                "all_negated": False,
                "rewritten_query": raw_query,
                "latency_ms": latency_ms,
            }

        is_medical = bool(parsed.get("is_medical", True))
        pos = self._clean_symptom_list(parsed.get("positive_symptoms"))
        neg = self._clean_symptom_list(parsed.get("negated_symptoms"))

        # Preserve any explicit ICD-10 codes present in the original query
        explicit_icds = [m.upper() for m in _ICD_EXTRACT_RE.findall(raw_query)]
        all_negated = bool(is_medical and not pos and not explicit_icds and len(neg) > 0)

        # Build clean rewritten query compatible with MedicalPreprocessor (NegEx) + BM25 + Vector
        parts: List[str] = []
        if explicit_icds:
            parts.append(" ".join(explicit_icds))
        if pos:
            parts.append(", ".join(pos))
        if neg:
            parts.append(", ".join(f"không {n}" for n in neg))

        rewritten = "; ".join(parts) if parts else raw_query

        return {
            "used_rewriter": True,
            "fallback": False,
            "is_medical": is_medical,
            "positive_symptoms": pos,
            "negated_symptoms": neg,
            "all_negated": all_negated,
            "rewritten_query": rewritten,
            "latency_ms": latency_ms,
        }

