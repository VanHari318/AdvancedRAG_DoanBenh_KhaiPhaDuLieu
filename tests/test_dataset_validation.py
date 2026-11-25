"""
tests/test_dataset_validation.py
Data Quality Gate chuẩn CRISP-DM / Data Mining:
1. Kiểm tra tính duy nhất khóa chính (0 trùng lặp trong corpus_master.json).
2. Kiểm tra chuẩn Unicode NFC và đồng bộ 1:1 giữa data/corpus/*.md với corpus_master.json.
3. Kiểm định 50/50 ca Golden Testset khớp hoàn toàn với kho tri thức ICD-10.
"""

import json
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def test_corpus_quality_and_testset():
    base_dir = Path(__file__).resolve().parent.parent
    corpus_dir = base_dir / "data" / "corpus"
    corpus_file = base_dir / "data" / "corpus_master.json"
    testset_file = base_dir / "data" / "test_dataset_50.json"

    assert corpus_dir.exists(), "Thư mục data/corpus chưa được tạo"
    assert corpus_file.exists(), "Tệp corpus_master.json chưa được tạo"
    assert testset_file.exists(), "Tệp test_dataset_50.json chưa được tạo"

    with open(corpus_file, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    # 1. Kiểm tra khóa chính duy nhất (0 duplicate disease IDs)
    corpus_ids = [item["id"] for item in corpus]
    corpus_disease_ids = set(corpus_ids)
    assert len(corpus_ids) == len(corpus_disease_ids), (
        f"Phát hiện trùng lặp trong corpus_master.json: "
        f"{len(corpus_ids)} bản ghi nhưng chỉ có {len(corpus_disease_ids)} mã duy nhất!"
    )

    # 2. Kiểm tra chuẩn hóa Unicode NFC
    non_nfc = [
        item["id"]
        for item in corpus
        if not (
            unicodedata.is_normalized("NFC", item["id"])
            and unicodedata.is_normalized("NFC", item["name"])
            and unicodedata.is_normalized("NFC", item["text"])
        )
    ]
    assert not non_nfc, f"Phát hiện bản ghi chưa chuẩn hóa NFC: {non_nfc[:5]}"

    # 3. Kiểm tra đồng bộ 1:1 giữa thư mục Markdown và corpus_master.json
    md_files = list(corpus_dir.glob("*.md"))
    assert len(md_files) == len(corpus), (
        f"Lệch số lượng giữa data/corpus/ ({len(md_files)} .md) "
        f"và corpus_master.json ({len(corpus)} bản ghi)!"
    )

    # 4. Kiểm định không còn chuỗi nhiễu "như Không rõ" trong corpus
    noisy_records = [item["id"] for item in corpus if "như Không rõ" in item.get("text", "")]
    assert not noisy_records, f"Phát hiện bản ghi chứa chuỗi nhiễu 'như Không rõ': {noisy_records[:5]}"

    # 5. Kiểm định Golden Testset 50 ca
    with open(testset_file, "r", encoding="utf-8") as f:
        testset = json.load(f)

    assert len(testset) == 50, f"Số lượng test case phải bằng 50, thực tế: {len(testset)}"

    corpus_by_id = {item["id"]: item for item in corpus}
    categories_count = {}
    missing_in_corpus = []
    zero_symptom_in_testset = []

    for case in testset:
        for field in [
            "id",
            "category",
            "question",
            "symptoms",
            "expected_disease_id",
            "expected_disease_name",
            "ground_truth",
        ]:
            assert field in case and case[field], f"Ca bệnh {case.get('id')} thiếu trường '{field}'"

        cat = case["category"]
        categories_count[cat] = categories_count.get(cat, 0) + 1

        exp_id = case["expected_disease_id"]
        base_id = exp_id.split(".")[0]
        if exp_id not in corpus_disease_ids and base_id not in corpus_disease_ids:
            missing_in_corpus.append(exp_id)
        else:
            rec = corpus_by_id.get(exp_id) or corpus_by_id.get(base_id)
            if not rec or not rec.get("symptoms"):
                zero_symptom_in_testset.append(f"{case.get('id')}:{exp_id}")

    assert not missing_in_corpus, f"Có mã bệnh trong testset không khớp corpus: {missing_in_corpus}"
    assert not zero_symptom_in_testset, (
        f"Có ca kiểm thử trỏ tới mã ICD-10 rỗng triệu chứng: {zero_symptom_in_testset}"
    )

    print(
        f"[PASS] Data Quality Gate đạt chuẩn: {len(corpus)} mã ICD-10 duy nhất, "
        f"100% NFC Unicode, đồng bộ 1:1 với {len(md_files)} tệp Markdown."
    )
    print(f"[PASS] Golden Testset 50/50 ca khớp hoàn toàn ({categories_count}).")


if __name__ == "__main__":
    test_corpus_quality_and_testset()
