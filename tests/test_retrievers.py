"""Unit and performance tests for InHouseBM25 and PureVectorStore."""

import math
import os
import sys
import tempfile
import time

import numpy as np

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Allow running directly as a script from the workspace root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.bm25 import InHouseBM25
from src.preprocessor import MedicalPreprocessor
from src.vector_store import PureVectorStore


def test_bm25_j09_top1():
    """Verify BM25 returns J09 at rank 1 for exact ICD-10 code and disease name queries."""
    preprocessor = MedicalPreprocessor()
    corpus = [
        {
            "id": "J09_sec0",
            "disease_id": "J09",
            "text": "HỒ SƠ BỆNH HỌC: Cúm do virus cúm gia cầm đã định danh (J09). Sốt cao, ho khan, suy hô hấp.",
        },
        {
            "id": "J10_sec0",
            "disease_id": "J10",
            "text": "HỒ SƠ BỆNH HỌC: Cúm do virus cúm mùa đã định danh khác (J10). Sốt nhẹ, sổ mũi.",
        },
        {
            "id": "I10_sec0",
            "disease_id": "I10",
            "text": "HỒ SƠ BỆNH HỌC: Bệnh tăng huyết áp vô căn (I10). Đau đầu, chóng mặt, hồi hộp.",
        },
        {
            "id": "K29_sec0",
            "disease_id": "K29",
            "text": "HỒ SƠ BỆNH HỌC: Viêm dạ dày và tá tràng (K29). Đau vùng thượng vị, buồn nôn.",
        },
    ]

    bm25 = InHouseBM25(k1=1.5, b=0.75)
    bm25.fit(corpus, [preprocessor.tokenize(d["text"]) for d in corpus])

    res_code = bm25.search(preprocessor.tokenize("J09"), top_k=3)
    assert res_code and res_code[0]["doc_id"] == "J09_sec0", f"Expected J09_sec0 Top 1, got {res_code}"

    res_combo = bm25.search(preprocessor.tokenize("Cúm gia cầm J09"), top_k=3)
    assert res_combo and res_combo[0]["doc_id"] == "J09_sec0", f"Expected J09_sec0 Top 1, got {res_combo}"
    print("[PASS] BM25 exact ICD-10 ('J09') and disease name retrieval check passed.")


def test_vector_store_accuracy_and_latency():
    """Verify PureVectorStore exact cosine ranking, save/load round-trip, and <15ms CPU latency on 5,000 vectors."""
    rng = np.random.default_rng(seed=42)
    n_vectors = 5000
    dim = 1024  # Match worst-case heavy embedding dim (e.g., BGE-M3 1024D)

    vectors = rng.normal(size=(n_vectors, dim)).astype(np.float32)
    docs = [{"id": f"doc_{i}", "disease_id": f"D{i:04d}", "text": f"Medical chunk {i}"} for i in range(n_vectors)]

    store = PureVectorStore()
    store.add_documents(docs, vectors)
    assert store.size == n_vectors
    assert store.dimension == dim

    # Exact self-match test: querying with raw doc_1234 vector must return doc_1234 at rank 1 with score ~1.0
    query_exact = vectors[1234] * 3.5  # Test scale invariance of cosine similarity
    res_exact = store.search_knn(query_exact, top_k=5)
    assert len(res_exact) == 5
    assert res_exact[0]["doc_id"] == "doc_1234", f"Expected doc_1234 at rank 1, got {res_exact[0]}"
    assert math.isclose(res_exact[0]["score"], 1.0, abs_tol=1e-5), f"Expected cosine ~1.0, got {res_exact[0]['score']}"

    # CPU latency benchmark over 20 queries on 5,000 x 1024D vectors (warm up 1 query first)
    _ = store.search_knn(rng.normal(size=(dim,)).astype(np.float32), top_k=10)
    queries = [rng.normal(size=(dim,)).astype(np.float32) for _ in range(20)]

    t0 = time.perf_counter()
    for q in queries:
        _ = store.search_knn(q, top_k=10)
    avg_ms = ((time.perf_counter() - t0) / len(queries)) * 1000.0

    print(f"[INFO] PureVectorStore 5,000 x {dim}D CPU search latency: {avg_ms:.2f} ms/query")
    assert avg_ms < 15.0, f"Expected CPU KNN search < 15 ms, got {avg_ms:.2f} ms"

    # Zero-vector safety check
    assert store.search_knn(np.zeros(dim, dtype=np.float32), top_k=5) == []

    # Save & load fidelity check
    with tempfile.TemporaryDirectory() as tmpdir:
        store.save_index(tmpdir)
        loaded = PureVectorStore.load_index(tmpdir)
        assert loaded.size == n_vectors
        assert loaded.dimension == dim
        res_loaded = loaded.search_knn(query_exact, top_k=5)
        assert res_loaded[0]["doc_id"] == "doc_1234"
        assert math.isclose(res_loaded[0]["score"], res_exact[0]["score"], abs_tol=1e-6)

    print("[PASS] PureVectorStore accuracy, latency (<15 ms), and save/load tests passed.")


if __name__ == "__main__":
    test_bm25_j09_top1()
    test_vector_store_accuracy_and_latency()

