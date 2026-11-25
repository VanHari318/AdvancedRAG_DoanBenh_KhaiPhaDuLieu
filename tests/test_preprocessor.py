"""
tests/test_preprocessor.py
Kiểm thử đơn vị cho MedicalPreprocessor.
"""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Đảm bảo import được module từ src
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.preprocessor import MedicalPreprocessor


def test_preprocessor():
    prep = MedicalPreprocessor()
    
    # Case 1: Trích xuất mã ICD-10 chính xác
    text1 = "Bệnh nhân có phải bị cúm J09 hay viêm phế quản J18.0 không?"
    res1 = prep.preprocess_query(text1)
    assert "J09" in res1["icd_codes"], f"Thất bại: J09 không có trong {res1['icd_codes']}"
    assert "J18.0" in res1["icd_codes"], f"Thất bại: J18.0 không có trong {res1['icd_codes']}"
    print("[PASS] Test 1: Trích xuất mã ICD-10 thành công.")
    
    # Case 2: Ánh xạ từ đồng nghĩa dân gian sang thuật ngữ y khoa
    text2 = "Tôi bị nhức đầu và đau bao tử, hay buồn nôn"
    res2 = prep.preprocess_query(text2)
    cleaned = res2["cleaned_query"]
    assert "đau đầu" in cleaned, f"Thất bại: 'nhức đầu' chưa đổi thành 'đau đầu' trong '{cleaned}'"
    assert "đau thượng vị" in cleaned, f"Thất bại: 'đau bao tử' chưa đổi thành 'đau thượng vị' trong '{cleaned}'"
    print("[PASS] Test 2: Ánh xạ từ đồng nghĩa y tế thành công.")
    
    # Case 3: Loại bỏ từ dừng không cần thiết
    text3 = "Bác sĩ ơi cho em hỏi tôi bị làm sao thế này ạ"
    tokens3 = prep.tokenize(text3)
    for sw in ["bác_sĩ_ơi", "em", "tôi", "ạ", "làm_sao"]:
        assert sw not in tokens3, f"Thất bại: Từ dừng '{sw}' vẫn còn trong tokens"
    print("[PASS] Test 3: Loại bỏ stopwords thành công.")

    # Case 4: Phân biệt khẳng định (CÓ) và phủ định (KHÔNG) kiểu NegEx
    text4 = "tôi bị đau họng gần 3 tháng chưa khỏi; tôi không nuốt vướng, có sốt nhẹ, có ho khan"
    res4 = prep.preprocess_query(text4)
    assert "nuốt vướng" in res4["negated_clauses"], f"Thất bại: chưa tách phủ định 'nuốt vướng': {res4}"
    assert "nuốt" not in res4["tokens"] and "vướng" not in res4["tokens"], f"Thất bại: token phủ định vẫn lọt vào tokens: {res4['tokens']}"
    assert "sốt" in res4["tokens"] and "ho" in res4["tokens"], f"Thất bại: mất triệu chứng dương tính: {res4['tokens']}"
    assert not res4["all_negated"], "Thất bại: câu vẫn có triệu chứng dương tính"

    # Case 4b: Toàn bộ triệu chứng đều phủ định
    res4b = prep.preprocess_query("tôi không bị đau đầu, không chóng mặt, không sốt")
    assert res4b["all_negated"] is True, f"Thất bại: phải nhận diện all_negated=True: {res4b}"
    assert len(res4b["negated_clauses"]) == 3, f"Thất bại: thiếu mệnh đề phủ định: {res4b['negated_clauses']}"

    # Case 4c: Bảo toàn cụm giả-phủ định dương tính ("ho không có đờm", "không ngủ được", "có phải ... không?")
    res4c = prep.preprocess_query("tôi không ngủ được, ho không có đờm. Có phải viêm họng không?")
    assert not res4c["negated_clauses"], f"Thất bại: không được đánh nhầm cụm dương tính thành phủ định: {res4c['negated_clauses']}"
    assert "mất ngủ" in res4c["cleaned_query"] and "ho khan" in res4c["cleaned_query"]
    print("[PASS] Test 4: Phân biệt khẳng định (CÓ) vs phủ định (KHÔNG) kiểu NegEx thành công.")

    # Case 5: Khôi phục dấu tiếng Việt tự động khi người dùng gõ không dấu hoàn toàn
    res5 = prep.preprocess_query("toi bi ho khan, sot cao dot ngot, dau moi co khop")
    assert "sốt cao đột ngột" in res5["cleaned_query"], f"Thất bại khôi phục dấu: {res5['cleaned_query']}"
    assert "đau mỏi cơ khớp" in res5["cleaned_query"], f"Thất bại khôi phục dấu: {res5['cleaned_query']}"
    res5_neg = prep.preprocess_query("toi khong bi dau dau, khong sot")
    assert res5_neg["all_negated"] is True, f"Thất bại NegEx không dấu: {res5_neg}"
    print("[PASS] Test 5: Khôi phục dấu tiếng Việt không dấu (data-driven) + NegEx thành công.")

    print("\n[SUCCESS] TOÀN BỘ 5 BỘ KIỂM THỬ CHO PREPROCESSOR ĐỀU VƯỢT QUA 100%!")


if __name__ == "__main__":
    test_preprocessor()
