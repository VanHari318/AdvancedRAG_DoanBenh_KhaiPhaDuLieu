"""Semantic & Clinical Cross-Feature Reranker for Post-Retrieval Filtering.

Combines:
1. Optional neural Cross-Encoder scoring via sentence-transformers (local ./models/ cache).
2. In-house fine-grained Query-Passage interaction & Clinical Symptom-Weight Vector
   alignment (Section 2.3 of KeHoach.md) for fast, deterministic CPU execution.

Reference:
    Nogueira & Cho (2019): "Passage Re-ranking with BERT" (arXiv:1901.04085).
"""

import json
import math
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np

from src.preprocessor import DEFAULT_LEXICON_PATH, MedicalPreprocessor


def _load_reranker_lexicon(path: Path = DEFAULT_LEXICON_PATH) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


_LEXICON = _load_reranker_lexicon()

DEFAULT_RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"
_SYMPTOM_LINE_RE = re.compile(
    r"-\s*\*\*(.+?)\*\*.*?Trọng số:\s*([0-9]+(?:\.[0-9]+)?)",
    flags=re.IGNORECASE,
)


_PAREN_RE = re.compile(r"\([^)]*\)")
_NOSOLOGY_PHRASES: List[str] = sorted(
    list(_LEXICON.get("nosology_phrases", [])),
    key=len,
    reverse=True,
)
_NOSOLOGY_PHRASE_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(p) for p in _NOSOLOGY_PHRASES) + r")\b",
    re.IGNORECASE,
) if _NOSOLOGY_PHRASES else re.compile(r"(?!)")
_TITLE_STOPWORDS: Set[str] = set(_LEXICON.get("title_stopwords", []))
_GENERIC_SINGLE_ORGAN_TOKENS: Set[str] = set(_LEXICON.get("generic_single_organ_tokens", []))
_EXTERNAL_CAUSE_KEYWORDS: List[str] = list(_LEXICON.get("external_cause_keywords", []))
_EXTERNAL_CAUSE_QUERY_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(k) for k in _EXTERNAL_CAUSE_KEYWORDS) + r")\b",
    re.IGNORECASE,
)


class CrossEncoderReranker:
    """Post-retrieval reranker refining Top-N RRF candidates down to Top-K evidence."""

    def __init__(
        self,
        mode: str = "auto",
        model_name: str = DEFAULT_RERANKER_MODEL,
        cache_dir: str = "models",
        corpus_master_path: Optional[str] = "data/corpus_master.json",
        device: Optional[str] = "cpu",
        local_files_only: bool = True,
    ) -> None:
        if mode not in {"auto", "clinical_cross", "cross_encoder"}:
            raise ValueError(f"Unsupported reranker mode: '{mode}'")

        self.requested_mode = mode
        self.model_name = model_name
        self.cache_dir = cache_dir
        self.device = device
        self.local_files_only = local_files_only
        self.preprocessor = MedicalPreprocessor()

        self._cross_encoder = None
        self.active_mode = self._resolve_mode(mode)
        self.disease_profiles: Dict[str, Dict[str, Any]] = {}
        self.symptom_token_idf: Dict[str, float] = {}
        self.default_token_idf: float = 2.5
        self.symptom_vocab: List[str] = []
        self.symptom_embeddings: Optional[np.ndarray] = None
        self.symptom_to_diseases: Dict[str, List[str]] = {}
        if corpus_master_path and os.path.exists(corpus_master_path):
            self._load_disease_profiles(corpus_master_path)
            index_dir = os.path.join(os.path.dirname(corpus_master_path), "index")
            self._load_symptom_vector_space(index_dir)

    def _local_model_dir(self) -> str:
        sanitized = self.model_name.replace("/", "__").replace("\\", "__")
        return os.path.join(self.cache_dir, sanitized)

    def _resolve_mode(self, requested: str) -> str:
        if requested == "clinical_cross":
            return "clinical_cross"

        local_dir = self._local_model_dir()
        has_local_weights = os.path.isdir(self.model_name) or os.path.isdir(local_dir)
        if requested == "cross_encoder":
            return "cross_encoder"
        return "cross_encoder" if has_local_weights else "clinical_cross"

    def _load_neural_model(self):
        if self._cross_encoder is not None:
            return self._cross_encoder

        from sentence_transformers import CrossEncoder

        local_dir = self._local_model_dir()
        if os.path.isdir(self.model_name):
            model_path = self.model_name
            local_only = True
        elif os.path.isdir(local_dir):
            model_path = local_dir
            local_only = True
        else:
            if self.local_files_only:
                raise FileNotFoundError(
                    f"CrossEncoder weights not found in '{local_dir}'. "
                    "Use mode='clinical_cross' or download weights first."
                )
            model_path = self.model_name
            local_only = False

        self._cross_encoder = CrossEncoder(
            model_path,
            device=self.device,
            local_files_only=local_only,
        )
        if not local_only:
            os.makedirs(local_dir, exist_ok=True)
            self._cross_encoder.save(local_dir)
        return self._cross_encoder

    def _token_idf(self, token: str) -> float:
        return self.symptom_token_idf.get(token, self.default_token_idf)

    def _load_disease_profiles(self, corpus_master_path: str) -> None:
        """Load structured symptom-weight vectors per ICD-10 code and compute clinical token IDF."""
        with open(corpus_master_path, "r", encoding="utf-8") as f:
            records = json.load(f)

        # First pass: compute Inverse Disease Frequency (IDF) across clinical symptom vocabulary
        n_diseases = max(1, len(records))
        doc_freq: Dict[str, int] = {}
        for rec in records:
            weights_map = rec.get("symptom_weights", {}) or {}
            disease_sym_tokens: Set[str] = set()
            for sym_name in weights_map.keys():
                disease_sym_tokens.update(self.preprocessor.tokenize(sym_name, remove_stopwords=True))
            for tok in disease_sym_tokens:
                doc_freq[tok] = doc_freq.get(tok, 0) + 1

        self.symptom_token_idf = {
            tok: math.log((n_diseases - df + 0.5) / (df + 0.5) + 1.0)
            for tok, df in doc_freq.items()
        }
        self.default_token_idf = math.log(n_diseases + 1.0)

        # Second pass: build IDF-weighted symptom feature vectors per disease
        for rec in records:
            d_id = str(rec.get("id", "")).strip().upper()
            if not d_id:
                continue
            weights_map = rec.get("symptom_weights", {}) or {}
            precomputed_syms: List[Tuple[str, str, float, Set[str], Set[Tuple[str, str]], float]] = []
            for sym_name, w in weights_map.items():
                raw_sym = str(sym_name).strip()
                norm_sym = self.preprocessor.clean_text(self.preprocessor.apply_synonyms(raw_sym))
                tok_list = self.preprocessor.tokenize(raw_sym, remove_stopwords=True)
                sym_tokens = set(tok_list)
                sym_bigrams = {(tok_list[i], tok_list[i + 1]) for i in range(len(tok_list) - 1)}
                idf_norm_sq = sum(self._token_idf(t) ** 2 for t in sym_tokens) or 1.0
                precomputed_syms.append((raw_sym, norm_sym, float(w), sym_tokens, sym_bigrams, idf_norm_sq))
                if raw_sym:
                    self.symptom_to_diseases.setdefault(raw_sym, []).append(d_id)

            raw_aliases = [rec.get("name", "")] + list(rec.get("aliases", []) or [])
            expanded_aliases: List[str] = []
            for a in raw_aliases:
                if not a:
                    continue
                expanded_aliases.append(a)
                stripped_paren = _PAREN_RE.sub("", a).strip(" ,;-")
                if stripped_paren and stripped_paren != a:
                    expanded_aliases.append(stripped_paren)
                stripped_nosology = _NOSOLOGY_PHRASE_RE.sub(" ", stripped_paren or a)
                stripped_nosology = re.sub(r"\s+", " ", stripped_nosology).strip(" ,;-")
                if stripped_nosology and stripped_nosology not in expanded_aliases:
                    expanded_aliases.append(stripped_nosology)

            clean_aliases: List[str] = []
            alias_entries: List[Tuple[str, Set[str], Set[Tuple[str, str]], float]] = []
            seen_clean: Set[str] = set()
            for a in expanded_aliases:
                ca = self.preprocessor.clean_text(self.preprocessor.apply_synonyms(a))
                if not ca or ca in seen_clean:
                    continue
                seen_clean.add(ca)
                clean_aliases.append(ca)
                toks = [
                    t
                    for t in self.preprocessor.tokenize(a, remove_stopwords=True)
                    if t not in _TITLE_STOPWORDS
                ]
                if toks:
                    t_set = set(toks)
                    b_set = {(toks[i], toks[i + 1]) for i in range(len(toks) - 1)}
                    t_idf = sum(self._token_idf(t) for t in t_set) or 1.0
                    alias_entries.append((ca, t_set, b_set, t_idf))

            raw_name = str(rec.get("name", "")).lower()
            is_unspecified_subcode = bool(d_id.endswith(".8") or d_id.endswith(".9") or "*" in d_id)
            is_residual_title = bool(
                is_unspecified_subcode
                or "chưa được phân loại" in raw_name
                or "được định danh khác" in raw_name
                or raw_name.startswith("bệnh khác của")
                or raw_name.startswith("các bệnh khác của")
                or raw_name.startswith("các thiếu máu khác")
                or raw_name.startswith("các bệnh tim do phổi khác")
            )
            is_root_icd = bool(len(d_id) == 3 and "." not in d_id and "*" not in d_id)
            self.disease_profiles[d_id] = {
                "symptoms": precomputed_syms,
                "aliases": clean_aliases,
                "alias_entries": alias_entries,
                "is_root_icd": is_root_icd,
                "is_residual_title": is_residual_title,
            }

    def _load_symptom_vector_space(self, index_dir: str) -> None:
        """Load precomputed 768-D Symptom Embedding Matrix E_sym (M x 768)."""
        emb_path = os.path.join(index_dir, "symptom_embeddings.npy")
        vocab_path = os.path.join(index_dir, "symptom_vocab.json")
        if os.path.exists(emb_path) and os.path.exists(vocab_path):
            try:
                self.symptom_embeddings = np.load(emb_path).astype(np.float32)
                with open(vocab_path, "r", encoding="utf-8") as f:
                    self.symptom_vocab = json.load(f)
            except Exception:
                self.symptom_embeddings = None
                self.symptom_vocab = []

    def project_query_to_symptom_space(
        self, query_clause_vectors: Optional[np.ndarray]
    ) -> Tuple[Dict[str, float], List[str]]:
        """Project Kx768 query clause vectors onto the Mx768 Symptom Embedding Matrix.

        Returns:
            sym_cos_map: {symptom_name: max_cosine_similarity_in_768D}
            activated_diseases: disease_ids having a symptom with 768-D cosine >= 0.56
        """
        if (
            query_clause_vectors is None
            or self.symptom_embeddings is None
            or not self.symptom_vocab
        ):
            return {}, []

        q_mat = np.asarray(query_clause_vectors, dtype=np.float32)
        if q_mat.ndim == 1:
            q_mat = q_mat.reshape(1, -1)
        if q_mat.shape[1] != self.symptom_embeddings.shape[1]:
            return {}, []

        # Matrix multiplication: (K, 768) @ (768, M) -> (K, M) -> max over K clauses -> (M,)
        cos_matrix = np.dot(q_mat, self.symptom_embeddings.T)
        max_cos = np.max(cos_matrix, axis=0)

        sym_cos_map: Dict[str, float] = {}
        activated_diseases_set: Set[str] = set()
        top_sym_indices = np.argsort(-max_cos)[:12]
        for idx in top_sym_indices:
            c_val = float(max_cos[idx])
            if c_val < 0.45:
                break
            s_name = self.symptom_vocab[int(idx)]
            sym_cos_map[s_name] = c_val
            if c_val >= 0.56:
                for d_id in self.symptom_to_diseases.get(s_name, []):
                    activated_diseases_set.add(d_id)

        # Also fill all remaining symptoms >= 0.48 for accurate disease scoring
        for idx, s_name in enumerate(self.symptom_vocab):
            c_val = float(max_cos[idx])
            if c_val >= 0.48:
                sym_cos_map[s_name] = c_val

        return sym_cos_map, sorted(activated_diseases_set)

    def _extract_symptoms_from_text(
        self, text: str
    ) -> List[Tuple[str, str, float, Set[str], Set[Tuple[str, str]], float]]:
        """Fallback parser extracting symptoms and clinical weights directly from chunk markdown."""
        parsed: List[Tuple[str, str, float, Set[str], Set[Tuple[str, str]], float]] = []
        for sym_name, w_str in _SYMPTOM_LINE_RE.findall(text):
            raw_sym = str(sym_name).strip()
            norm_sym = self.preprocessor.clean_text(self.preprocessor.apply_synonyms(raw_sym))
            tok_list = self.preprocessor.tokenize(raw_sym, remove_stopwords=True)
            sym_tokens = set(tok_list)
            sym_bigrams = {(tok_list[i], tok_list[i + 1]) for i in range(len(tok_list) - 1)}
            idf_norm_sq = sum(self._token_idf(t) ** 2 for t in sym_tokens) or 1.0
            try:
                weight = float(w_str)
            except ValueError:
                weight = 0.7
            parsed.append((raw_sym, norm_sym, weight, sym_tokens, sym_bigrams, idf_norm_sq))
        return parsed

    def _compute_clinical_score(
        self,
        q_clean: str,
        q_tokens: List[str],
        q_token_set: Set[str],
        q_bigrams: Set[Tuple[str, str]],
        q_icds: Set[str],
        candidate: Dict[str, Any],
        max_bm25: float = 0.0,
        sym_cos_map: Optional[Dict[str, float]] = None,
        negated_clean: str = "",
        negated_token_set: Optional[Set[str]] = None,
        negated_head_terms: Optional[Set[str]] = None,
    ) -> Dict[str, float]:
        """Score a (query, candidate) pair across the 3-Tier Feature Vector Space:

        Tier 1: Sparse Lexical & Identifier Vector (ICD-10, Title/Etiology, BM25/RRF consensus)
        Tier 2: 768-D Dense Semantic Embedding Vector (Cosine similarity on symptom & full chunks)
        Tier 3: Clinical Symptom-Weight Vector Space (Section 2.3 IDF-weighted vector projection)
        """
        doc = candidate.get("document", {})
        disease_id = str(doc.get("disease_id", "")).strip().upper()
        text = str(doc.get("text", ""))

        # ------------------------------------------------------------------
        # TIER 1A: Exact ICD-10 identifier & Hierarchy Prior
        # ------------------------------------------------------------------
        icd_match = 1.0 if disease_id and disease_id in q_icds else 0.0

        # ------------------------------------------------------------------
        # TIER 2: 768-D Dense Semantic Vector Space alignment (Section 2.2)
        # ------------------------------------------------------------------
        raw_dense_max = float(candidate.get("dense_max_score", candidate.get("dense_score", 0.0)))
        raw_dense_sym = float(candidate.get("dense_symptom_score", raw_dense_max))
        raw_dense_eff = 0.60 * raw_dense_sym + 0.40 * raw_dense_max if raw_dense_max > 0.0 else 0.0
        # Calibrate cosine similarity onto [0, 1] above random-noise floor (0.18)
        dense_semantic_score = (
            min(1.0, max(0.0, (raw_dense_eff - 0.18) / 0.42)) if raw_dense_eff > 0.0 else 0.0
        )

        # ------------------------------------------------------------------
        # TIER 3: Clinical Symptom-Weight Vector Space projection (Section 2.3)
        # ------------------------------------------------------------------
        profile = self.disease_profiles.get(disease_id)
        if profile:
            sym_entries = profile["symptoms"]
            aliases = profile["aliases"]
            alias_entries = profile.get("alias_entries", [])
            is_root_icd = bool(profile.get("is_root_icd", False))
            is_residual_title = bool(profile.get("is_residual_title", False))
        else:
            sym_entries = self._extract_symptoms_from_text(text)
            d_name = str(doc.get("disease_name", ""))
            clean_name = self.preprocessor.clean_text(self.preprocessor.apply_synonyms(d_name)) if d_name else ""
            aliases = [clean_name] if clean_name else []
            alias_entries = []
            if d_name:
                toks = [
                    t
                    for t in self.preprocessor.tokenize(d_name, remove_stopwords=True)
                    if t not in _TITLE_STOPWORDS
                ]
                if toks:
                    t_set = set(toks)
                    b_set = {(toks[i], toks[i + 1]) for i in range(len(toks) - 1)}
                    t_idf = sum(self._token_idf(t) for t in t_set) or 1.0
                    alias_entries.append((clean_name, t_set, b_set, t_idf))
            is_root_icd = bool(len(disease_id) == 3 and "." not in disease_id and "*" not in disease_id)
            is_residual_title = bool("khác" in d_name.lower() or "chưa được phân loại" in d_name.lower())

        w_l1_norm = sum(w for _, _, w, _, _, _ in sym_entries)
        w_l2_norm = math.sqrt(sum(w * w for _, _, w, _, _, _ in sym_entries))
        dot_wa = 0.0
        a_l2_sq = 0.0
        negated_weight_sum = 0.0
        explained_q_tokens: Set[str] = set()
        dense_sym_map = sym_cos_map or {}
        neg_toks = negated_token_set or set()
        neg_heads = negated_head_terms or set()
        neg_tok_list = negated_clean.split() if negated_clean else []
        neg_bigrams = {(neg_tok_list[i], neg_tok_list[i + 1]) for i in range(len(neg_tok_list) - 1)}

        for raw_sym, norm_sym, weight, sym_tokens, sym_bigrams, idf_norm_sq in sym_entries:
            if not sym_tokens:
                continue

            # Kiểm tra xem triệu chứng này có bị bệnh nhân PHỦ ĐỊNH tường minh ("không ...") hay không
            if neg_toks or neg_heads:
                neg_overlap = sym_tokens & neg_toks
                neg_idf_sq = sum(self._token_idf(t) ** 2 for t in neg_overlap) if neg_overlap else 0.0
                neg_r_idf = min(1.0, neg_idf_sq / idf_norm_sq) if neg_overlap else 0.0
                neg_bi_hit = bool(sym_bigrams & neg_bigrams) if (sym_bigrams and neg_bigrams) else False
                neg_sub_hit = bool(norm_sym and negated_clean and (norm_sym in negated_clean or negated_clean in norm_sym))
                # Phủ định đơn từ đầu triệu chứng (vd: "không sốt" phủ định "Sốt cao đột ngột", "không ho" phủ định "Ho khan")
                sym_first_tok = norm_sym.split()[0] if norm_sym else ""
                neg_head_hit = bool(
                    sym_first_tok
                    and sym_first_tok in neg_heads
                    and sym_first_tok not in q_token_set
                )
                if neg_sub_hit or neg_bi_hit or neg_head_hit or neg_r_idf >= 0.48 or (
                    neg_overlap and (len(neg_overlap) / float(len(sym_tokens))) >= 0.50
                ):
                    neg_strength = 1.0 if (neg_sub_hit or neg_bi_hit or neg_head_hit) else min(1.0, math.sqrt(neg_r_idf))
                    negated_weight_sum += weight * neg_strength
                    # Triệu chứng bị phủ định TUYỆT ĐỐI KHÔNG được kích hoạt dương tính
                    continue

            overlap = sym_tokens & q_token_set
            dense_sym_cos = float(dense_sym_map.get(raw_sym, 0.0))

            if not overlap and (not norm_sym or norm_sym not in q_clean) and dense_sym_cos < 0.48:
                continue

            matched_idf_sq = sum(self._token_idf(t) ** 2 for t in overlap)
            r_idf = min(1.0, matched_idf_sq / idf_norm_sq)
            if sym_bigrams:
                r_bi = len(sym_bigrams & q_bigrams) / float(len(sym_bigrams))
            else:
                r_bi = r_idf

            if norm_sym and norm_sym in q_clean:
                lex_activation = 1.0
            elif r_bi > 0.0 or r_idf >= 0.48 or (len(overlap) / float(len(sym_tokens))) >= 0.50:
                lex_activation = min(1.0, 0.70 * math.sqrt(r_idf) + 0.30 * r_bi)
            else:
                lex_activation = 0.0

            # 768-D Symptom Vector Space activation: cos(q_clause, e_symptom)
            vec_activation = (
                min(1.0, max(0.0, (dense_sym_cos - 0.44) / 0.44))
                if dense_sym_cos >= 0.48
                else 0.0
            )
            activation = max(lex_activation, 0.90 * vec_activation)

            if activation > 0.0:
                dot_wa += weight * activation
                a_l2_sq += activation * activation
                explained_q_tokens.update(overlap)
                if vec_activation >= 0.40 and not overlap:
                    # Credit semantic symptom vector alignment toward query explanation coverage
                    explained_q_tokens.update(q_token_set & sym_tokens)

        sym_recall_weighted = (dot_wa / w_l1_norm) if w_l1_norm > 0.0 else 0.0
        sym_cosine = (
            dot_wa / (w_l2_norm * max(1.0, math.sqrt(a_l2_sq)))
            if w_l2_norm > 0.0 and dot_wa > 0.0
            else 0.0
        )
        q_total_idf = sum(self._token_idf(t) for t in q_token_set)
        q_explained_idf = sum(self._token_idf(t) for t in explained_q_tokens)
        q_sym_coverage = (q_explained_idf / q_total_idf) if q_total_idf > 0.0 else 0.0

        matched_weight_mean = (
            (dot_wa / float(len(sym_entries))) if sym_entries else 0.0
        )
        matched_mass = min(1.0, dot_wa / 3.0)

        clinical_score = (
            0.30 * sym_recall_weighted
            + 0.25 * matched_weight_mean
            + 0.20 * matched_mass
            + 0.15 * sym_cosine
            + 0.10 * q_sym_coverage
        )
        # Phạt nhẹ các bệnh có triệu chứng đặc trưng bị bệnh nhân phủ định tường minh ("không ...")
        negation_penalty = (
            min(0.28, 0.22 * (negated_weight_sum / w_l1_norm))
            if (w_l1_norm > 0.0 and negated_weight_sum > 0.0)
            else 0.0
        )
        clinical_score = max(0.0, clinical_score - negation_penalty)

        # ------------------------------------------------------------------
        # TIER 1B: Query-Passage IDF-weighted lexical & bigram interaction + RRF
        # ------------------------------------------------------------------
        d_tokens = self.preprocessor.tokenize(text, remove_stopwords=True)
        d_token_set = set(d_tokens)
        d_bigrams = {(d_tokens[i], d_tokens[i + 1]) for i in range(len(d_tokens) - 1)}

        matched_doc_idf = sum(self._token_idf(t) for t in (q_token_set & d_token_set))
        unigram_cov = (matched_doc_idf / q_total_idf) if q_total_idf > 0.0 else 0.0
        bigram_cov = (len(q_bigrams & d_bigrams) / float(len(q_bigrams))) if q_bigrams else unigram_cov

        title_score = 0.0
        exact_title_bonus = 0.0
        for ca, a_toks, a_bigrams, a_idf in alias_entries:
            if len(a_toks) == 1 and next(iter(a_toks)) in _GENERIC_SINGLE_ORGAN_TOKENS:
                continue
            sub_match = 1.0 if (len(ca) >= 6 and (ca in q_clean or q_clean in ca)) else 0.0
            matched_t = q_token_set & a_toks
            if not matched_t and sub_match == 0.0:
                continue
            matched_idf = sum(self._token_idf(t) for t in matched_t)
            t_recall = matched_idf / a_idf if a_idf > 0.0 else 0.0
            if t_recall < 0.34 and sub_match == 0.0 and len(matched_t) < 2:
                continue
            b_matches = len(q_bigrams & a_bigrams)
            b_recall = (b_matches / float(len(a_bigrams))) if a_bigrams else t_recall
            cand_title_score = (
                0.50 * t_recall
                + 0.30 * b_recall
                + 0.20 * max(sub_match, min(1.0, matched_idf / 5.0))
            )
            if sub_match > 0.0 or (t_recall >= 0.99 and len(a_toks) >= 2):
                cand_title_score = max(cand_title_score, 0.92 * t_recall + 0.08)
                if not is_residual_title and t_recall >= 0.99:
                    specificity_boost = 0.045 + 0.025 * min(1.0, float(len(a_toks)) / 4.0)
                    if specificity_boost > exact_title_bonus:
                        exact_title_bonus = specificity_boost
            if is_residual_title and sub_match == 0.0:
                cand_title_score *= 0.82
            if cand_title_score > title_score:
                title_score = cand_title_score

        interaction_score = min(
            1.0,
            0.25 * unigram_cov + 0.20 * bigram_cov + 0.55 * title_score,
        )

        raw_rrf = float(candidate.get("rrf_score", candidate.get("score", 0.0)))
        max_rrf = 2.0 / 61.0
        rrf_norm = min(1.0, raw_rrf / max_rrf) if raw_rrf > 0.0 else 0.0

        raw_bm25 = float(candidate.get("bm25_score", 0.0))
        bm25_norm = min(1.0, raw_bm25 / max_bm25) if (max_bm25 > 0.0 and raw_bm25 > 0.0) else 0.0
        consensus_score = 0.55 * rrf_norm + 0.45 * bm25_norm if max_bm25 > 0.0 else rrf_norm
        hierarchy_bonus = 0.03 if (is_root_icd and not is_residual_title) else 0.0
        residual_penalty = -0.025 if is_residual_title else 0.0

        # ------------------------------------------------------------------
        # MULTI-TIER VECTOR FUSION & GEOMETRIC SAFETY GATE
        # ------------------------------------------------------------------
        # Điều kiện an toàn tối thiểu: nếu không có ICD-match, không có clinical evidence,
        # và title không khớp → dense embedding một mình không đủ để vượt gate (phòng out-of-corpus hallucination).
        # Ví dụ: "mắt đỏ sưng tấy" → D31 (u lành mắt) đạt raw_dense_eff=0.34 vì overlap "mắt"
        # nhưng clinical_score=0.0, title_score=0.0 → phải bị chặn, không để LLM tự bịa mã H10.
        clinical_signal_absent = (clinical_score == 0.0 and icd_match == 0.0 and title_score < 0.45)
        passes_vector_gate = (
            icd_match > 0.0
            or title_score >= 0.45
            or clinical_score >= 0.15
            or (
                raw_dense_eff >= 0.32
                and not clinical_signal_absent  # dense alone là không đủ khi không có clinical evidence
            )
            or (
                raw_dense_eff >= 0.25
                and (clinical_score > 0.0 or bigram_cov > 0.0 or unigram_cov >= 0.50)
                and not clinical_signal_absent
            )
        )

        if not passes_vector_gate:
            final_score = 0.08 * max(dense_semantic_score, rrf_norm)
        else:
            if raw_dense_eff > 0.0:
                raw_combined = (
                    0.22 * icd_match
                    + 0.36 * clinical_score
                    + 0.14 * dense_semantic_score
                    + 0.20 * interaction_score
                    + 0.08 * consensus_score
                    + hierarchy_bonus
                    + exact_title_bonus
                    + residual_penalty
                )
            else:
                raw_combined = (
                    0.28 * icd_match
                    + 0.40 * clinical_score
                    + 0.22 * interaction_score
                    + 0.10 * consensus_score
                    + hierarchy_bonus
                    + exact_title_bonus
                    + residual_penalty
                )
            final_score = max(0.0, min(1.0, raw_combined + (0.18 * icd_match)))
            # Guard against Chapter X (external causes / self-harm) leaking into endogenous symptom queries
            if (
                disease_id.startswith("X")
                and icd_match == 0.0
                and not _EXTERNAL_CAUSE_QUERY_RE.search(q_clean)
            ):
                final_score *= 0.22

        return {
            "rerank_score": float(final_score),
            "clinical_score": float(clinical_score),
            "negation_penalty": float(negation_penalty),
            "dot_wa": float(dot_wa),
            "sym_recall_weighted": float(sym_recall_weighted),
            "dense_semantic_score": float(dense_semantic_score),
            "raw_dense_eff": float(raw_dense_eff),
            "interaction_score": float(interaction_score),
            "title_score": float(title_score),
            "icd_match": float(icd_match),
        }

    def rerank(
        self,
        query: str,
        candidates: List[Dict[str, Any]],
        top_k: int = 3,
        deduplicate_by_disease: bool = True,
        query_clause_vectors: Optional[np.ndarray] = None,
    ) -> List[Dict[str, Any]]:
        """Score and sort RRF candidates, returning the Top-K highest-evidence passages."""
        if not candidates or top_k <= 0:
            return []

        polarity = (
            self.preprocessor.extract_polarity_clauses(query)
            if hasattr(self.preprocessor, "extract_polarity_clauses")
            else {"negated_clauses": [], "positive_clauses": [query], "negated_text": "", "negated_tokens": []}
        )
        if polarity.get("negated_clauses"):
            pos_source = "; ".join(polarity.get("positive_clauses", []))
            q_syn = self.preprocessor.apply_synonyms(pos_source) if pos_source else ""
            q_clean = self.preprocessor.clean_text(q_syn) if q_syn else ""
            q_tokens = self.preprocessor.tokenize(pos_source, remove_stopwords=True) if pos_source else []
            negated_clean = str(polarity.get("negated_text", ""))
            negated_token_set = set(polarity.get("negated_tokens", []))
            # Các triệu chứng bị phủ định bằng 1 từ khóa lõi (vd: "không sốt", "không ho", "không ngứa")
            negated_head_terms: Set[str] = set()
            for nc in polarity.get("negated_clauses", []):
                nc_toks = self.preprocessor.tokenize(nc, remove_stopwords=True)
                if len(nc_toks) == 1 and nc_toks[0] not in {"đau", "nhức", "khó", "mệt"}:
                    negated_head_terms.add(nc_toks[0])
        else:
            q_syn = self.preprocessor.apply_synonyms(query)
            q_clean = self.preprocessor.clean_text(q_syn)
            q_tokens = self.preprocessor.tokenize(query, remove_stopwords=True)
            negated_clean = ""
            negated_token_set = set()
            negated_head_terms = set()

        q_token_set = set(q_tokens)
        q_bigrams = {(q_tokens[i], q_tokens[i + 1]) for i in range(len(q_tokens) - 1)}
        q_icds = set(self.preprocessor.extract_icd_codes(query))

        sym_cos_map, _ = self.project_query_to_symptom_space(query_clause_vectors)

        neural_scores: Optional[List[float]] = None
        if self.active_mode == "cross_encoder":
            model = self._load_neural_model()
            pairs = [(query, str(c.get("document", {}).get("text", ""))) for c in candidates]
            raw_preds = model.predict(pairs)
            # Sigmoid-free min-max or direct float conversion
            neural_scores = [float(s) for s in raw_preds]

        max_bm25 = max((float(c.get("bm25_score", 0.0)) for c in candidates), default=0.0)

        scored: List[Dict[str, Any]] = []
        for idx, cand in enumerate(candidates):
            signals = self._compute_clinical_score(
                q_clean=q_clean,
                q_tokens=q_tokens,
                q_token_set=q_token_set,
                q_bigrams=q_bigrams,
                q_icds=q_icds,
                candidate=cand,
                max_bm25=max_bm25,
                sym_cos_map=sym_cos_map,
                negated_clean=negated_clean,
                negated_token_set=negated_token_set,
                negated_head_terms=negated_head_terms,
            )
            score = signals["rerank_score"]
            if neural_scores is not None:
                # Blend neural Cross-Encoder logit/probability with clinical & ICD signals
                score = 0.60 * neural_scores[idx] + 0.40 * signals["rerank_score"]

            enriched = dict(cand)
            enriched["rerank_score"] = float(score)
            enriched["score"] = float(score)
            enriched["rerank_signals"] = signals
            scored.append(enriched)

        max_dot_wa = max(
            (float(item["rerank_signals"].get("dot_wa", 0.0)) for item in scored),
            default=0.0,
        )
        if max_dot_wa >= 1.5:
            for item in scored:
                sig = item["rerank_signals"]
                if (
                    float(sig.get("dot_wa", 0.0)) >= max_dot_wa - 1e-5
                    and float(sig.get("sym_recall_weighted", 0.0)) >= 0.95
                ):
                    boosted = min(1.0, float(item["rerank_score"]) + 0.06)
                    item["rerank_score"] = boosted
                    item["score"] = boosted

        scored.sort(
            key=lambda x: (
                -x["rerank_score"],
                -float(x.get("rrf_score", 0.0)),
                str(x.get("doc_id", "")),
            )
        )

        selected: List[Dict[str, Any]] = []
        seen_diseases: Set[str] = set()
        for item in scored:
            disease_id = str(item.get("document", {}).get("disease_id", "")).strip().upper()
            if deduplicate_by_disease and disease_id:
                if disease_id in seen_diseases:
                    continue
                seen_diseases.add(disease_id)

            ranked_item = dict(item)
            ranked_item["rank"] = len(selected) + 1
            selected.append(ranked_item)
            if len(selected) >= top_k:
                break

        return selected

