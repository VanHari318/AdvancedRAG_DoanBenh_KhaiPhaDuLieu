"""Unit tests for the from-scratch InHouseBM25 module."""

import math
import os
import sys
import tempfile

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Allow running directly as a script from the workspace root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.bm25 import InHouseBM25
from src.preprocessor import MedicalPreprocessor


def test_bm25_math_and_ranking():
    preprocessor = MedicalPreprocessor()
    docs = [
        {
            "id": "J09_sec0",
            "disease_id": "J09",
            "text": "HỒ SƠ BỆNH HỌC: Cúm do virus cúm gia cầm đã định danh (J09). Triệu chứng: sốt cao, ho khan, đau cơ.",
        },
        {
            "id": "J10_sec0",
            "disease_id": "J10",
            "text": "HỒ SƠ BỆNH HỌC: Cúm do virus cúm mùa đã định danh (J10). Triệu chứng: sốt, sổ mũi, mệt mỏi.",
        },
        {
            "id": "J10_long",
            "disease_id": "J10",
            "text": (
                "Bệnh cúm thông thường có nhiều biểu hiện lâm sàng đa dạng ở đường hô hấp trên và dưới, "
                "bao gồm các triệu chứng toàn thân kéo dài nhiều ngày kèm theo mệt mỏi suy nhược cơ thể "
                "và biến chứng thứ phát nếu không được theo dõi và chăm sóc đúng cách tại cơ sở y tế."
            ),
        },
        {
            "id": "K29_sec0",
            "disease_id": "K29",
            "text": "HỒ SƠ BỆNH HỌC: Viêm dạ dày và tá tràng (K29). Triệu chứng: đau thượng vị, ợ chua, buồn nôn.",
        },
    ]

    tokenized = [preprocessor.tokenize(d["text"]) for d in docs]
    bm25 = InHouseBM25(k1=1.5, b=0.75)
    bm25.fit(docs, tokenized)

    # 1. Verify smoothed RSJ IDF formula: ln((N - df + 0.5) / (df + 0.5) + 1)
    # "j09" appears in exactly 1 document out of N=4
    expected_idf_j09 = math.log((4 - 1 + 0.5) / (1 + 0.5) + 1.0)
    assert math.isclose(bm25.get_idf("j09"), expected_idf_j09, rel_tol=1e-6), (
        f"Expected IDF {expected_idf_j09}, got {bm25.get_idf('j09')}"
    )
    assert bm25.get_idf("khong_ton_tai") == 0.0

    # 2. Exact ICD-10 query "J09" must rank J09_sec0 at Top 1
    q_j09 = preprocessor.tokenize("J09")
    res_j09 = bm25.search(q_j09, top_k=3)
    assert len(res_j09) == 1, f"Expected 1 match for J09, got {len(res_j09)}"
    assert res_j09[0]["doc_id"] == "J09_sec0"
    assert res_j09[0]["rank"] == 1

    # 3. Document length normalization check: shorter focused doc scores >= verbose doc for single term
    q_cum = preprocessor.tokenize("cúm")
    score_short = bm25.score_document(q_cum, "J10_sec0")
    score_long = bm25.score_document(q_cum, "J10_long")
    assert score_short > score_long, (
        f"Expected shorter doc ({score_short:.4f}) to outscore longer doc ({score_long:.4f}) "
        "when term appears with higher density"
    )

    # 4. Term frequency saturation check: repeated terms saturate sublinearly
    docs_sat = [
        {"id": "d1", "text": "sốt"},
        {"id": "d2", "text": "sốt sốt"},
        {"id": "d10", "text": " ".join(["sốt"] * 10)},
    ]
    bm25_sat = InHouseBM25(k1=1.5, b=0.0)  # disable length norm to isolate TF saturation
    bm25_sat.fit(docs_sat, [d["text"].split() for d in docs_sat])
    s1 = bm25_sat.score_document(["sốt"], "d1")
    s2 = bm25_sat.score_document(["sốt"], "d2")
    s10 = bm25_sat.score_document(["sốt"], "d10")
    assert s1 < s2 < s10
    # Gain from 1->2 is larger than gain from 2->10 (despite +8 occurrences) divided linearly
    assert (s2 - s1) > (s10 - s2) / 8.0

    # 5. Save & load round-trip
    with tempfile.TemporaryDirectory() as tmpdir:
        idx_path = os.path.join(tmpdir, "bm25_test.json")
        bm25.save_index(idx_path)
        loaded = InHouseBM25.load_index(idx_path)

        res_orig = bm25.search(preprocessor.tokenize("đau thượng vị K29"), top_k=2)
        res_load = loaded.search(preprocessor.tokenize("đau thượng vị K29"), top_k=2)
        assert res_orig[0]["doc_id"] == "K29_sec0"
        assert res_load[0]["doc_id"] == res_orig[0]["doc_id"]
        assert math.isclose(res_load[0]["score"], res_orig[0]["score"], rel_tol=1e-9)

    print("[PASS] InHouseBM25 unit tests passed (IDF, J09 exact match, length norm, TF saturation, save/load).")


if __name__ == "__main__":
    test_bm25_math_and_ranking()

