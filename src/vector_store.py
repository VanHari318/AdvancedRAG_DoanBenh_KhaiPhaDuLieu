"""Pure NumPy Vector Store implementing exact L2-normalized Cosine KNN search."""

import json
import os
from typing import Any, Dict, List, Optional

import numpy as np


class PureVectorStore:
    """In-memory vector database built from scratch with NumPy.

    Stores L2-normalized float32 embeddings as an (N, D) matrix so that
    Cosine Similarity against any normalized query vector reduces to a
    single vectorized matrix-vector dot product.
    """

    def __init__(self, dimension: Optional[int] = None) -> None:
        self.dimension: Optional[int] = dimension
        self.embeddings: Optional[np.ndarray] = None  # shape: (N, D), float32, L2-normalized
        self.documents: List[Dict[str, Any]] = []
        self._disease_chunks: Dict[str, List[int]] = {}

    def _rebuild_disease_lookup(self) -> None:
        """Build O(1) mapping from uppercase disease_id to its chunk row indices."""
        lookup: Dict[str, List[int]] = {}
        for idx, doc in enumerate(self.documents):
            d_id = str(doc.get("disease_id") or "").strip().upper()
            if d_id:
                lookup.setdefault(d_id, []).append(idx)
        self._disease_chunks = lookup

    @staticmethod
    def _l2_normalize(vectors: np.ndarray) -> np.ndarray:
        """L2-normalize a 2D matrix row-wise without dividing by zero."""
        arr = np.asarray(vectors, dtype=np.float32)
        if arr.ndim == 1:
            arr = arr.reshape(1, -1)
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        safe_norms = np.where(norms > 1e-12, norms, 1.0)
        normalized = arr / safe_norms
        # Keep zero vectors as exact zeros instead of scaled noise
        zero_mask = (norms <= 1e-12).squeeze(axis=1)
        if np.any(zero_mask):
            normalized[zero_mask] = 0.0
        return normalized.astype(np.float32, copy=False)

    @staticmethod
    def _extract_doc_id(doc: Dict[str, Any], fallback_idx: int) -> str:
        """Extract a stable document/chunk ID from a metadata dictionary."""
        for key in ("id", "chunk_id", "doc_id"):
            val = doc.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
        return str(fallback_idx)

    @property
    def size(self) -> int:
        """Return total number of indexed vectors."""
        return len(self.documents)

    def add_documents(
        self,
        documents: List[Dict[str, Any]],
        vectors: np.ndarray,
        normalize: bool = True,
    ) -> None:
        """Add documents and their corresponding embedding vectors to the store.

        Args:
            documents: List of metadata dicts matching the order of `vectors`.
            vectors: 2D array-like of shape (N, D).
            normalize: Whether to L2-normalize vectors upon insertion.
        """
        if len(documents) == 0:
            return

        vec_array = np.asarray(vectors, dtype=np.float32)
        if vec_array.ndim != 2:
            raise ValueError(f"Expected 2D vector array (N, D), got shape {vec_array.shape}")
        if vec_array.shape[0] != len(documents):
            raise ValueError(
                f"Document count ({len(documents)}) does not match vector rows ({vec_array.shape[0]})"
            )

        dim = int(vec_array.shape[1])
        if self.dimension is None:
            self.dimension = dim
        elif dim != self.dimension:
            raise ValueError(
                f"Embedding dimension mismatch: expected {self.dimension}, got {dim}"
            )

        prepared = self._l2_normalize(vec_array) if normalize else vec_array
        if self.embeddings is None:
            self.embeddings = np.ascontiguousarray(prepared, dtype=np.float32)
        else:
            self.embeddings = np.ascontiguousarray(
                np.vstack([self.embeddings, prepared]), dtype=np.float32
            )

        self.documents.extend(documents)
        self._rebuild_disease_lookup()

    def score_disease_profiles(
        self,
        query_vector: np.ndarray,
        disease_ids: List[str],
    ) -> Dict[str, Dict[str, Any]]:
        """Compute exact multi-section 768-D Cosine similarity profiles for candidate diseases.

        For each disease_id, computes:
        - dense_max_score: max cosine similarity across all chunks of the disease.
        - dense_symptom_score: max cosine similarity across Section 2 (symptom) chunks.
        - dense_mean_score: mean of the top-2 chunk cosine similarities.
        - best_symptom_doc: the highest-scoring Section 2 symptom chunk document.
        - best_doc: the highest-scoring chunk document overall.
        """
        if self.embeddings is None or self.size == 0 or not disease_ids:
            return {}

        q = np.asarray(query_vector, dtype=np.float32).reshape(-1)
        if self.dimension is not None and q.shape[0] != self.dimension:
            return {}
        q_norm_val = float(np.linalg.norm(q))
        if q_norm_val <= 1e-12:
            return {}
        q_norm = q / np.float32(q_norm_val)

        if not self._disease_chunks and self.documents:
            self._rebuild_disease_lookup()

        profiles: Dict[str, Dict[str, Any]] = {}
        for raw_id in disease_ids:
            d_id = str(raw_id or "").strip().upper()
            if not d_id or d_id in profiles:
                continue
            idxs = self._disease_chunks.get(d_id)
            if not idxs:
                continue

            sub_vecs = self.embeddings[idxs]
            sims = sub_vecs @ q_norm
            best_local_idx = int(np.argmax(sims))
            max_score = float(sims[best_local_idx])
            best_doc = self.documents[idxs[best_local_idx]]

            if len(sims) >= 2:
                top2 = np.sort(sims)[-2:]
                mean_score = float(np.mean(top2))
            else:
                mean_score = max_score

            sym_score: Optional[float] = None
            best_sym_doc: Optional[Dict[str, Any]] = None
            for local_i, global_idx in enumerate(idxs):
                doc_i = self.documents[global_idx]
                sec_title = str(doc_i.get("section_title", "")).upper()
                if "TRIỆU CHỨNG" in sec_title or "2." in sec_title:
                    s_val = float(sims[local_i])
                    if sym_score is None or s_val > sym_score:
                        sym_score = s_val
                        best_sym_doc = doc_i

            profiles[d_id] = {
                "dense_max_score": max_score,
                "dense_symptom_score": sym_score if sym_score is not None else max_score,
                "dense_mean_score": mean_score,
                "best_symptom_doc": best_sym_doc or best_doc,
                "best_doc": best_doc,
            }

        return profiles

    def search_knn(self, query_vector: np.ndarray, top_k: int = 10) -> List[Dict[str, Any]]:
        """Perform exact Top-K Cosine Similarity search over all stored vectors.

        Args:
            query_vector: 1D vector of shape (D,) or 2D vector of shape (1, D).
            top_k: Maximum number of results to return.

        Returns:
            List of dicts sorted by descending cosine similarity:
            [{"rank": int, "doc_id": str, "score": float, "document": dict}, ...]
        """
        if self.embeddings is None or self.size == 0 or top_k <= 0:
            return []

        q = np.asarray(query_vector, dtype=np.float32).reshape(-1)
        if self.dimension is not None and q.shape[0] != self.dimension:
            raise ValueError(
                f"Query dimension mismatch: expected {self.dimension}, got {q.shape[0]}"
            )

        q_norm_val = float(np.linalg.norm(q))
        if q_norm_val <= 1e-12:
            return []
        q_norm = q / np.float32(q_norm_val)

        # Single vectorized dot product on normalized rows == exact cosine similarity
        scores = self.embeddings @ q_norm

        n_docs = scores.shape[0]
        k = min(top_k, n_docs)

        if k == n_docs:
            top_indices = np.argsort(-scores)
        else:
            # O(N) partition followed by O(K log K) sort on the top K candidates
            candidate_idx = np.argpartition(scores, -k)[-k:]
            top_indices = candidate_idx[np.argsort(-scores[candidate_idx])]

        results: List[Dict[str, Any]] = []
        for rank, idx_np in enumerate(top_indices, start=1):
            idx = int(idx_np)
            doc = self.documents[idx]
            results.append(
                {
                    "rank": rank,
                    "doc_id": self._extract_doc_id(doc, idx),
                    "score": float(scores[idx]),
                    "document": doc,
                }
            )
        return results

    def save_index(self, output_dir: str) -> None:
        """Persist embeddings.npy and metadata.json into `output_dir`."""
        os.makedirs(output_dir, exist_ok=True)
        emb_path = os.path.join(output_dir, "embeddings.npy")
        meta_path = os.path.join(output_dir, "metadata.json")

        if self.embeddings is None:
            dim = self.dimension if self.dimension is not None else 0
            arr_to_save = np.zeros((0, dim), dtype=np.float32)
        else:
            arr_to_save = self.embeddings

        np.save(emb_path, arr_to_save)
        payload = {
            "dimension": self.dimension,
            "count": len(self.documents),
            "documents": self.documents,
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)

    @classmethod
    def load_index(cls, input_dir: str) -> "PureVectorStore":
        """Load embeddings.npy and metadata.json from `input_dir`."""
        emb_path = os.path.join(input_dir, "embeddings.npy")
        meta_path = os.path.join(input_dir, "metadata.json")

        if not os.path.exists(emb_path) or not os.path.exists(meta_path):
            raise FileNotFoundError(
                f"Vector store index files not found in '{input_dir}'. "
                "Expected 'embeddings.npy' and 'metadata.json'."
            )

        with open(meta_path, "r", encoding="utf-8") as f:
            payload = json.load(f)

        embeddings = np.load(emb_path).astype(np.float32, copy=False)
        documents = payload.get("documents", [])
        dimension = payload.get("dimension")
        if dimension is None and embeddings.ndim == 2 and embeddings.shape[1] > 0:
            dimension = int(embeddings.shape[1])

        if embeddings.shape[0] != len(documents):
            raise ValueError(
                f"Corrupted vector index: embeddings rows ({embeddings.shape[0]}) "
                f"!= metadata count ({len(documents)})"
            )

        store = cls(dimension=dimension)
        if len(documents) > 0:
            store.embeddings = np.ascontiguousarray(embeddings, dtype=np.float32)
            store.documents = documents
            store._rebuild_disease_lookup()
        return store

