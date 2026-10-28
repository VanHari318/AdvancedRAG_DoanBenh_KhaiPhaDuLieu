"""
src/chunker.py
Module phân đoạn văn bản y tế ngữ nghĩa (Medical Semantic Chunker) tự cài đặt.
Phân đoạn theo cấu trúc bệnh học (Định nghĩa, Triệu chứng, Khuyến cáo) và Sliding Window có Overlap.
"""

import re
from typing import List, Dict, Any


class MedicalSemanticChunker:
    """
    Bộ phân đoạn ngữ nghĩa y khoa.
    Tự động bóc tách tài liệu hồ sơ bệnh học thành các đơn vị tri thức (Knowledge Chunks)
    bảo toàn tính toàn vẹn thông tin cho quá trình truy xuất RAG.
    """

    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 64):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_by_sections(self, doc_text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Phân đoạn văn bản dựa trên các tiêu đề mục y khoa (#, ##).
        Mỗi mục (Triệu chứng, Mô tả, Khuyến cáo) tạo thành một chunk độc lập nhưng kế thừa metadata chung.
        """
        chunks = []
        disease_id = metadata.get("id", "UNKNOWN")
        disease_name = metadata.get("name", "UNKNOWN")
        chapter = metadata.get("chapter", "UNKNOWN")

        # Tách theo các tiêu đề markdown (## 1. ..., ## 2. ..., ## 3. ...)
        sections = re.split(r'\n(?=##\s+)', doc_text)
        
        # Section 0 thường là phần tiêu đề đầu hồ sơ
        header_context = f"Bệnh: {disease_name} (Mã ICD-10: {disease_id}, Nhóm: {chapter})\n"
        
        for idx, sec in enumerate(sections):
            sec_text = sec.strip()
            if not sec_text:
                continue

            # Lấy tiêu đề mục nếu có
            first_line = sec_text.split('\n')[0]
            section_title = first_line.replace('#', '').strip() if first_line.startswith('#') else f"Mục {idx}"

            # Kết hợp context đầu trang để chunk không bị mất ngữ cảnh khi đứng độc lập
            full_chunk_text = f"{header_context}{sec_text}"

            # Nếu mục quá dài hơn chunk_size, áp dụng sliding window
            if len(full_chunk_text) > self.chunk_size:
                sub_chunks = self.sliding_window(full_chunk_text)
                for sub_idx, sub_text in enumerate(sub_chunks):
                    chunks.append({
                        "chunk_id": f"{disease_id}_sec{idx}_part{sub_idx}",
                        "disease_id": disease_id,
                        "disease_name": disease_name,
                        "chapter": chapter,
                        "section_title": f"{section_title} (Phần {sub_idx + 1})",
                        "text": sub_text,
                        "token_count_approx": len(sub_text.split())
                    })
            else:
                chunks.append({
                    "chunk_id": f"{disease_id}_sec{idx}",
                    "disease_id": disease_id,
                    "disease_name": disease_name,
                    "chapter": chapter,
                    "section_title": section_title,
                    "text": full_chunk_text,
                    "token_count_approx": len(full_chunk_text.split())
                })

        return chunks

    def sliding_window(self, text: str) -> List[str]:
        """Cắt một chuỗi văn bản dài theo cửa sổ trượt có độ gối đầu (overlap)."""
        words = text.split()
        if not words:
            return []

        word_chunk_size = self.chunk_size // 5  # Ước lượng 1 từ tiếng Việt ~ 5 ký tự
        word_overlap = self.chunk_overlap // 5

        result = []
        start = 0
        while start < len(words):
            end = min(start + word_chunk_size, len(words))
            chunk_words = words[start:end]
            result.append(" ".join(chunk_words))
            if end == len(words):
                break
            start += (word_chunk_size - word_overlap)

        return result
