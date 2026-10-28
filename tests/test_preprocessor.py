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

    print("\n[SUCCESS] TOÀN BỘ 3 BỘ KIỂM THỬ CHO PREPROCESSOR ĐỀU VƯỢT QUA 100%!")


if __name__ == "__main__":
    test_preprocessor()
