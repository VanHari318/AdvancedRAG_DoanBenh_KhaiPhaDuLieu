"""
tests/test_chunker.py
Kiểm thử đơn vị cho MedicalSemanticChunker.
"""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.chunker import MedicalSemanticChunker


def test_chunker():
    chunker = MedicalSemanticChunker(chunk_size=300, chunk_overlap=50)

    sample_doc = """# HỒ SƠ BỆNH HỌC: CÚM A
- Mã phân loại: J09

## 1. MÔ TẢ ĐẶC ĐIỂM BỆNH LÝ
Cúm A là bệnh nhiễm trùng đường hô hấp cấp tính do virus cúm A gây ra trên người.

## 2. CÁC DẤU HIỆU VÀ TRIỆU CHỨNG LÂM SÀNG ĐẶC TRƯNG
- Sốt cao đột ngột (90%)
- Đau mỏi cơ khớp (85%)
- Ho khan kéo dài (75%)

## 3. KHUYẾN CÁO VÀ ĐỊNH HƯỚNG CHẨN ĐOÁN
Cần cách ly và điều trị bằng thuốc kháng virus nếu có biến chứng viêm phổi.
"""

    metadata = {
        "id": "J09",
        "name": "Cúm A",
        "chapter": "Bệnh hệ hô hấp"
    }

    chunks = chunker.chunk_by_sections(sample_doc, metadata)

    assert len(chunks) >= 3, f"Thất bại: Số chunk phải >= 3, thực tế: {len(chunks)}"
    for c in chunks:
        assert "disease_id" in c and c["disease_id"] == "J09"
        assert "Bệnh: Cúm A" in c["text"], f"Thất bại: Chunk thiếu context đầu trang trong '{c['text']}'"

    print(f"[PASS] Phân đoạn thành công {len(chunks)} chunks ngữ nghĩa có metadata bảo toàn.")
    print("\n[SUCCESS] TOÀN BỘ KIỂM THỬ CHO CHUNKER ĐỀU VƯỢT QUA 100%!")


if __name__ == "__main__":
    test_chunker()
