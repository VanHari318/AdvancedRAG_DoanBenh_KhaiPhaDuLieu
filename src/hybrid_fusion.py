"""Reciprocal Rank Fusion (RRF) for combining sparse BM25 and dense vector rankings.

Reference:
    Cormack, Clarke, Buettcher (ACM SIGIR 2009):
    "Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods."
"""

from typing import Any, Dict, List


def reciprocal_rank_fusion(
    sparse_results: List[Dict[str, Any]],
    dense_results: List[Dict[str, Any]],
    k: int = 60,
    top_n: int = 20,
    sparse_weight: float = 1.0,
    dense_weight: float = 1.0,
) -> List[Dict[str, Any]]:
    """Fuse sparse (BM25) and dense (Cosine KNN) chunk-level ranked lists via RRF.

    Args:
        sparse_results: Ranked candidate dicts from InHouseBM25.search().
        dense_results: Ranked candidate dicts from PureVectorStore.search_knn().
        k: RRF smoothing constant (default 60 per Cormack et al., SIGIR 2009).
        top_n: Maximum number of fused candidates to return.
        sparse_weight: Multiplier for sparse rank contribution.
        dense_weight: Multiplier for dense rank contribution.

    Returns:
        Sorted list of fused candidate dicts with keys:
        rank, doc_id, score (rrf_score), rrf_score, bm25_rank, bm25_score,
        dense_rank, dense_score, document.
    """
    if k <= 0:
        raise ValueError(f"RRF smoothing constant k must be positive, got {k}")
    if top_n <= 0:
        return []

    fused: Dict[str, Dict[str, Any]] = {}

    def _accumulate(results: List[Dict[str, Any]], source: str, weight: float) -> None:
        for fallback_rank, item in enumerate(results, start=1):
            doc_id = str(item.get("doc_id", "")).strip()
            if not doc_id:
                continue

            rank = int(item.get("rank") or fallback_rank)
            raw_score = float(item.get("score", 0.0))
            rrf_contrib = weight / float(k + rank)

            if doc_id not in fused:
                fused[doc_id] = {
                    "doc_id": doc_id,
                    "rrf_score": 0.0,
                    "bm25_rank": None,
                    "bm25_score": 0.0,
                    "dense_rank": None,
                    "dense_score": 0.0,
                    "document": item.get("document", {}),
                }

            entry = fused[doc_id]
            entry["rrf_score"] += rrf_contrib
            if not entry["document"] and item.get("document"):
                entry["document"] = item["document"]

            if source == "bm25":
                entry["bm25_rank"] = rank
                entry["bm25_score"] = raw_score
            else:
                entry["dense_rank"] = rank
                entry["dense_score"] = raw_score

    _accumulate(sparse_results, source="bm25", weight=sparse_weight)
    _accumulate(dense_results, source="dense", weight=dense_weight)

    sorted_items = sorted(
        fused.values(),
        key=lambda x: (-x["rrf_score"], -x["dense_score"], -x["bm25_score"], x["doc_id"]),
    )[:top_n]

    output: List[Dict[str, Any]] = []
    for final_rank, entry in enumerate(sorted_items, start=1):
        output.append(
            {
                "rank": final_rank,
                "doc_id": entry["doc_id"],
                "score": float(entry["rrf_score"]),
                "rrf_score": float(entry["rrf_score"]),
                "bm25_rank": entry["bm25_rank"],
                "bm25_score": float(entry["bm25_score"]),
                "dense_rank": entry["dense_rank"],
                "dense_score": float(entry["dense_score"]),
                "document": entry["document"],
            }
        )
    return output


def disease_level_rrf(
    sparse_results: List[Dict[str, Any]],
    dense_results: List[Dict[str, Any]],
    k: int = 60,
    top_n: int = 30,
    sparse_weight: float = 1.2,
    dense_weight: float = 0.8,
) -> List[Dict[str, Any]]:
    """Aggregate each retriever to unique-disease rankings before applying RRF.

    Eliminates multi-chunk bias where a disease split across 4-5 sections would
    otherwise fragment its sparse vs dense rank across different chunk_ids or
    crowd other diseases out of Top-K.
    """
    if k <= 0:
        raise ValueError(f"RRF smoothing constant k must be positive, got {k}")
    if top_n <= 0:
        return []

    def _collapse_to_diseases(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        seen = set()
        unique_entries: List[Dict[str, Any]] = []
        for item in results:
            doc = item.get("document", {})
            key = str(doc.get("disease_id") or item.get("doc_id") or "").strip().upper()
            if not key or key in seen:
                continue
            seen.add(key)
            copied = dict(item)
            copied["rank"] = len(unique_entries) + 1
            copied["_disease_key"] = key
            unique_entries.append(copied)
        return unique_entries

    sparse_diseases = _collapse_to_diseases(sparse_results)
    dense_diseases = _collapse_to_diseases(dense_results)

    fused: Dict[str, Dict[str, Any]] = {}

    def _accumulate(entries: List[Dict[str, Any]], source: str, weight: float) -> None:
        for item in entries:
            key = item["_disease_key"]
            rank = int(item["rank"])
            raw_score = float(item.get("score", 0.0))
            rrf_contrib = weight / float(k + rank)

            if key not in fused:
                fused[key] = {
                    "doc_id": str(item.get("doc_id", key)),
                    "rrf_score": 0.0,
                    "bm25_rank": None,
                    "bm25_score": 0.0,
                    "dense_rank": None,
                    "dense_score": 0.0,
                    "document": item.get("document", {}),
                }

            entry = fused[key]
            entry["rrf_score"] += rrf_contrib
            if source == "bm25":
                entry["bm25_rank"] = rank
                entry["bm25_score"] = raw_score
                # Prefer sparse representative chunk if it matched symptom/header directly
                if item.get("document"):
                    entry["document"] = item["document"]
                    entry["doc_id"] = str(item.get("doc_id", entry["doc_id"]))
            else:
                entry["dense_rank"] = rank
                entry["dense_score"] = raw_score
                if not entry["document"] and item.get("document"):
                    entry["document"] = item["document"]
                    entry["doc_id"] = str(item.get("doc_id", entry["doc_id"]))

    _accumulate(sparse_diseases, source="bm25", weight=sparse_weight)
    _accumulate(dense_diseases, source="dense", weight=dense_weight)

    sorted_items = sorted(
        fused.values(),
        key=lambda x: (-x["rrf_score"], -x["bm25_score"], -x["dense_score"], x["doc_id"]),
    )[:top_n]

    output: List[Dict[str, Any]] = []
    for final_rank, entry in enumerate(sorted_items, start=1):
        output.append(
            {
                "rank": final_rank,
                "doc_id": entry["doc_id"],
                "score": float(entry["rrf_score"]),
                "rrf_score": float(entry["rrf_score"]),
                "bm25_rank": entry["bm25_rank"],
                "bm25_score": float(entry["bm25_score"]),
                "dense_rank": entry["dense_rank"],
                "dense_score": float(entry["dense_score"]),
                "document": entry["document"],
            }
        )
    return output
