"""
src/preprocessor.py
Module tiền xử lý ngôn ngữ y tế tiếng Việt tự cài đặt (From Scratch).
Hỗ trợ: Chuẩn hóa Unicode, xử lý từ đồng nghĩa đời thường -> thuật ngữ lâm sàng, loại bỏ stopwords y khoa, bảo toàn mã ICD-10.
"""

import re
import unicodedata
from typing import List, Dict, Set


class MedicalPreprocessor:
    """
    Bộ tiền xử lý văn bản y tế tiếng Việt chuẩn KDD (Knowledge Discovery in Databases).
    Không phụ thuộc vào các thư viện NLP ngoài (như NLTK hay SpaCy).
    """

    def __init__(self):
        # 1. Từ điển ánh xạ từ ngữ đời thường/dân dã sang thuật ngữ lâm sàng chuẩn Bộ Y tế
        self.synonyms_dict: Dict[str, str] = {
            "nhức đầu": "đau đầu",
            "đau buốt đầu": "đau đầu",
            "nặng đầu": "đau đầu",
            "chóng mặt": "chóng mặt hoa mắt",
            "xây xẩm": "chóng mặt hoa mắt",
            "hoa mắt": "chóng mặt hoa mắt",
            "xây xẩm mặt mày": "chóng mặt hoa mắt",
            "buồn nôn": "buồn nôn nôn mửa",
            "mắc ói": "buồn nôn nôn mửa",
            "nôn mửa": "buồn nôn nôn mửa",
            "nôn vọt": "nôn vọt",
            "ói": "buồn nôn nôn mửa",
            "đau bao tử": "đau thượng vị dạ dày",
            "đau bụng trên": "đau thượng vị",
            "đau dạ dày": "đau thượng vị dạ dày",
            "đi ngoài": "tiêu chảy",
            "đi cầu lỏng": "tiêu chảy",
            "tiêu phân lỏng": "tiêu chảy",
            "tiêu phân sống": "tiêu chảy",
            "tiêu máu": "tiêu phân có máu",
            "đi ngoài ra máu": "tiêu phân có máu",
            "hắt hơi": "hắt hơi sổ mũi",
            "sổ mũi": "hắt hơi sổ mũi",
            "chảy nước mũi": "hắt hơi sổ mũi",
            "nghẹt mũi": "hắt hơi sổ mũi ngạt mũi",
            "đau rát họng": "đau họng rát họng",
            "viêm họng": "đau họng",
            "ho hắng": "ho",
            "ho có đờm": "ho kèm đờm",
            "ho đờm đục": "ho kèm đờm đục",
            "tức ngực": "đau tức ngực",
            "nặng ngực": "đau tức ngực",
            "đau thắt ngực": "đau tức ngực",
            "hụt hơi": "khó thở hụt hơi",
            "thở dốc": "khó thở",
            "thở gấp": "khó thở",
            "đau nhức mình mẩy": "đau mỏi cơ khớp",
            "mỏi cơ": "đau mỏi cơ khớp",
            "nhức cơ": "đau mỏi cơ khớp",
            "đau khớp": "đau mỏi cơ khớp",
            "vàng mắt": "vàng da vàng mắt",
            "da vàng": "vàng da",
            "sốt rét": "sốt cao rét run",
            "rét run": "sốt cao rét run",
            "sốt hâm hấp": "sốt nhẹ",
            "sốt cao": "sốt cao đột ngột",
            "sút cân": "sụt cân không rõ nguyên nhân",
            "giảm cân nhanh": "sụt cân",
            "chán ăn": "mất cảm giác thèm ăn chán ăn",
            "ăn không ngon": "chán ăn",
            "khó ngủ": "mất ngủ khó ngủ",
            "mất ngủ": "mất ngủ khó ngủ",
            "tim đập nhanh": "hồi hộp tim đập nhanh",
            "hồi hộp": "hồi hộp tim đập nhanh",
            "cứng gáy": "cứng gáy rối loạn ý thức",
        }

        # 2. Bộ từ dừng tiếng Việt (Stopwords) không mang ý nghĩa chẩn đoán y khoa
        self.stopwords: Set[str] = {
            "tôi", "em", "mình", "cháu", "anh", "chị", "bác", "ông", "bà", "bệnh_nhân",
            "bị", "mắc", "cảm_thấy", "thấy", "có", "dấu_hiệu", "triệu_chứng",
            "là", "của", "và", "hoặc", "hay", "nhưng", "mà", "thì", "ở", "tại",
            "trong", "cho", "với", "về", "như", "được", "bởi", "do",
            "làm_sao", "thế_nào", "gì", "sao", "nào", "mấy", "bao_lâu",
            "bác_sĩ", "bác_sĩ_ơi", "xin_hỏi", "cho_hỏi", "tư_vấn", "giúp",
            "có_phải", "khả_năng", "liệu", "xin_cảm_ơn", "cảm_ơn", "ạ", "dạ",
            "rất", "quá", "lắm", "nhiều", "ít", "hơi", "khá", "vừa", "đang", "đã", "sẽ"
        }

        # 3. Mẫu Regex nhận diện mã ICD-10 (ví dụ: J09, I10, K29.1, A00.9)
        self.icd_pattern = re.compile(r'\b[A-Z][0-9]{2}(?:\.[0-9]+)?\b', re.IGNORECASE)

    def normalize_unicode(self, text: str) -> str:
        """Chuẩn hóa văn bản về Unicode dựng sẵn (NFC)."""
        if not text:
            return ""
        return unicodedata.normalize("NFC", text)

    def clean_text(self, text: str) -> str:
        """Làm sạch văn bản cơ bản: đưa về chữ thường, chuẩn hóa khoảng trắng."""
        if not text:
            return ""
        text = self.normalize_unicode(text)
        # Giữ lại chữ cái tiếng Việt, số, dấu chấm cho mã ICD-10 và khoảng trắng
        text = text.lower()
        # Chuyển đổi các dấu ngắt câu thành khoảng trắng
        text = re.sub(r'[,;?!~/\\]+', ' ', text)
        # Bỏ các ký tự đặc biệt lạ nhưng giữ chữ cái tiếng Việt
        text = re.sub(r'[^a-z0-9àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệđìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ\s\.]', ' ', text)
        # Chuẩn hóa khoảng trắng dư thừa
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def apply_synonyms(self, text: str) -> str:
        """Thay thế các từ ngữ đời thường bằng thuật ngữ y khoa chuẩn."""
        processed = text
        # Sắp xếp các cụm từ đồng nghĩa theo độ dài giảm dần để match cụm dài trước
        sorted_synonyms = sorted(self.synonyms_dict.keys(), key=lambda k: len(k), reverse=True)
        
        for phrase in sorted_synonyms:
            pattern = re.compile(r'\b' + re.escape(phrase) + r'\b', re.IGNORECASE)
            processed = pattern.sub(self.synonyms_dict[phrase], processed)
            
        return processed

    def tokenize(self, text: str, remove_stopwords: bool = True) -> List[str]:
        """
        Tách từ và lọc từ dừng (Tokenization & Stopwords Filtering).
        Bảo toàn các cụm từ ghép y khoa và mã bệnh ICD-10.
        """
        cleaned = self.clean_text(text)
        normalized = self.apply_synonyms(cleaned)
        
        tokens = normalized.split()
        
        if remove_stopwords:
            tokens = [t for t in tokens if t not in self.stopwords and len(t) > 1 or self.icd_pattern.match(t)]
            
        return tokens

    def extract_icd_codes(self, text: str) -> List[str]:
        """Trích xuất các mã bệnh ICD-10 có mặt trong câu hỏi/văn bản."""
        matches = self.icd_pattern.findall(text)
        return [m.upper() for m in matches]

    def preprocess_query(self, query: str) -> Dict:
        """
        Tiền xử lý toàn diện một câu hỏi từ bệnh nhân.
        Trả về:
          - raw_query: Câu hỏi gốc
          - cleaned_query: Câu hỏi đã làm sạch & áp dụng từ đồng nghĩa
          - tokens: Danh sách các token có ý nghĩa lâm sàng
          - icd_codes: Các mã ICD-10 xuất hiện trực tiếp (nếu có)
        """
        icd_codes = self.extract_icd_codes(query)
        cleaned = self.clean_text(query)
        expanded = self.apply_synonyms(cleaned)
        tokens = self.tokenize(query, remove_stopwords=True)
        
        return {
            "raw_query": query,
            "cleaned_query": expanded,
            "tokens": tokens,
            "icd_codes": icd_codes
        }
