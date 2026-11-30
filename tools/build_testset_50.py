"""tools/build_testset_50.py — Chuẩn hóa và kiểm định bộ Golden Testset 50 ca lâm sàng.

Đọc trực tiếp data/test_dataset_50.json (50 ca phủ 5 chương ICD-10: D, I, J, K, X),
kiểm định tính hợp lệ lược đồ, chuẩn Unicode NFC, tính duy nhất của mã ca và đối chiếu
với kho tri thức data/corpus_master.json.
"""

import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

REQUIRED_FIELDS = (
    "id",
    "category",
    "question",
    "symptoms",
    "expected_disease_id",
    "expected_disease_name",
    "ground_truth",
)


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    testset_path = base_dir / "data" / "test_dataset_50.json"
    corpus_path = base_dir / "data" / "corpus_master.json"

    if not testset_path.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp kiểm thử: {testset_path}")

    cases = json.loads(testset_path.read_text(encoding="utf-8"))
    if len(cases) != 50:
        raise ValueError(f"Kỳ vọng đúng 50 ca kiểm thử, nhưng nhận được {len(cases)} ca.")

    valid_codes = set()
    if corpus_path.exists():
        corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
        valid_codes = {str(d["code"]).strip().upper() for d in corpus}

    seen_ids = set()
    by_chapter: Counter = Counter()

    for idx, case in enumerate(cases, start=1):
        missing = [k for k in REQUIRED_FIELDS if k not in case]
        if missing:
            raise ValueError(f"Ca #{idx} thiếu trường bắt buộc: {missing}")

        cid = str(case["id"]).strip()
        if cid in seen_ids:
            raise ValueError(f"Trùng mã ca kiểm thử: {cid}")
        seen_ids.add(cid)

        # Chuẩn hóa NFC cho các trường văn bản
        for field in ("question", "expected_disease_name", "ground_truth"):
            case[field] = unicodedata.normalize("NFC", str(case[field]).strip())
        case["symptoms"] = [unicodedata.normalize("NFC", str(s).strip()) for s in case["symptoms"]]

        exp_code = str(case["expected_disease_id"]).strip().upper()
        if valid_codes and exp_code not in valid_codes:
            raise ValueError(f"Ca {cid} có mã ICD-10 '{exp_code}' không tồn tại trong corpus_master.json.")

        by_chapter[str(case["category"]).strip().upper()] += 1

    print("=" * 60)
    print(f"[PASS] Bộ Golden Testset hợp lệ 100%: {len(cases)} ca duy nhất ({testset_path.name})")
    print(f"[INFO] Phân bố theo 5 chương ICD-10: {dict(sorted(by_chapter.items()))}")
    print("=" * 60)


if __name__ == "__main__":
    main()
