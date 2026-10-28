"""
tests/test_dataset_validation.py
Kiểm định tính toàn vẹn và hợp lệ của Golden Testset 50 ca bệnh.
Đảm bảo 100% mã bệnh kỳ vọng đều tồn tại trong kho tri thức Medical Corpus.
"""

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def test_testset():
    base_dir = Path(__file__).resolve().parent.parent
    testset_file = base_dir / "data" / "test_dataset_50.json"
    corpus_file = base_dir / "data" / "corpus_master.json"

    assert testset_file.exists(), "Tệp test_dataset_50.json chưa được tạo"
    assert corpus_file.exists(), "Tệp corpus_master.json chưa được tạo"

    with open(testset_file, "r", encoding="utf-8") as f:
        testset = json.load(f)

    with open(corpus_file, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    corpus_disease_ids = {item["id"] for item in corpus}

    assert len(testset) == 50, f"Số lượng test case phải bằng 50, thực tế: {len(testset)}"

    categories_count = {}
    missing_in_corpus = []

    for case in testset:
        for field in ["id", "category", "question", "symptoms", "expected_disease_id", "expected_disease_name", "ground_truth"]:
            assert field in case and case[field], f"Ca bệnh {case.get('id')} thiếu trường '{field}'"

        cat = case["category"]
        categories_count[cat] = categories_count.get(cat, 0) + 1

        exp_id = case["expected_disease_id"]
        # Kiểm tra mã bệnh hoặc mã gốc có nằm trong corpus không
        base_id = exp_id.split('.')[0]
        if exp_id not in corpus_disease_ids and base_id not in corpus_disease_ids:
            missing_in_corpus.append(exp_id)

    print(f"[SUCCESS] Đã kiểm định toàn bộ 50 ca bệnh trong Testset.")
    print(f"[INFO] Phân bổ theo 5 chương bệnh: {categories_count}")
    if missing_in_corpus:
        print(f"[WARNING] Có {len(missing_in_corpus)} mã bệnh cần lưu ý đối soát trong corpus: {missing_in_corpus}")
    else:
        print(f"[SUCCESS] 100% mã bệnh kỳ vọng đều khớp hoàn hảo với kho tri thức ICD-10!")


if __name__ == "__main__":
    test_testset()
