"""
src/preprocessor.py
Module tiền xử lý ngôn ngữ y tế tiếng Việt tự cài đặt (From Scratch).
Hỗ trợ: Chuẩn hóa Unicode, xử lý từ đồng nghĩa đời thường -> thuật ngữ lâm sàng, loại bỏ stopwords y khoa, bảo toàn mã ICD-10.
"""

import json
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Set


DEFAULT_LEXICON_PATH = Path(__file__).resolve().parent.parent / "config" / "medical_lexicon.json"
DEFAULT_SYMPTOM_VOCAB_PATH = Path(__file__).resolve().parent.parent / "data" / "index" / "symptom_vocab.json"
_VI_DIACRITIC_RE = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệđìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", re.IGNORECASE)


def _strip_vietnamese_accents(text: str) -> str:
    """Chuyển chuỗi tiếng Việt có dấu sang không dấu (ASCII thường) để xây bảng khôi phục tự động."""
    s = unicodedata.normalize("NFD", text.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d")


class MedicalPreprocessor:
    """
    Bộ tiền xử lý văn bản y tế tiếng Việt chuẩn KDD (Knowledge Discovery in Databases).
    Không phụ thuộc vào các thư viện NLP ngoài (như NLTK hay SpaCy).
    Từ điển đồng nghĩa y khoa và từ dừng được nạp từ file cấu hình JSON (`config/medical_lexicon.json`).
    """

    def __init__(self, lexicon_path: Optional[str] = None, symptom_vocab_path: Optional[str] = None):
        cfg_path = Path(lexicon_path) if lexicon_path else DEFAULT_LEXICON_PATH
        with open(cfg_path, "r", encoding="utf-8") as f:
            lexicon = json.load(f)

        # 1. Từ điển ánh xạ từ ngữ đời thường -> thuật ngữ triệu chứng lâm sàng chuẩn (tổng quát, không khóa tên bệnh)
        self.synonyms_dict: Dict[str, str] = dict(lexicon.get("synonyms", {}))

        # 2. Bộ từ dừng tiếng Việt (Stopwords) không mang ý nghĩa chẩn đoán y khoa
        self.stopwords: Set[str] = set(lexicon.get("stopwords", []))
        self._unaccented_function_words: Dict[str, str] = dict(
            lexicon.get("unaccented_function_words", {})
        )

        # 2b. Bảng khôi phục dấu tiếng Việt tự động từ kho triệu chứng chuẩn (symptom_vocab.json + lexicon)
        # Chỉ kích hoạt khi người dùng gõ hoàn toàn không dấu (data-driven, không hard-code từng ca test)
        self._unaccented_map: Dict[str, str] = {}
        self._unaccented_regex = None
        self._build_unaccented_restoration_index(
            Path(symptom_vocab_path) if symptom_vocab_path else DEFAULT_SYMPTOM_VOCAB_PATH
        )

        # 3. Mẫu Regex nhận diện mã ICD-10 (ví dụ: J09, I10, K29.1, A00.9)
        self.icd_pattern = re.compile(r'\b[A-Z][0-9]{2}(?:\.[0-9]+)?\b', re.IGNORECASE)

        # 4. Regex một lượt (single-pass) cho từ điển đồng nghĩa + bảo toàn cụm chuẩn để tránh lặp chuỗi
        all_phrases = set(self.synonyms_dict.keys()) | set(self.synonyms_dict.values())
        sorted_phrases = sorted(all_phrases, key=len, reverse=True)
        self._synonym_regex = re.compile(
            r'(?<!\w)(' + '|'.join(re.escape(p) for p in sorted_phrases) + r')(?!\w)',
            re.IGNORECASE,
        )

        # 5. Regex nhận diện phủ định triệu chứng kiểu NegEx tiếng Việt (phân biệt CÓ vs KHÔNG)
        self._negation_prefix_re = re.compile(
            r"^(?:(?:tôi|em|mình|cháu|anh|chị|bác|ông|bà|bệnh nhân|người bệnh|bé|trẻ|còn|nhưng|mà|tuy nhiên|cũng|hiện|hiện tại)\s+)*"
            r"(?:hoàn toàn\s+)?"
            r"(?:không|chẳng|chả|chưa)\s+"
            r"(?:hề\s+)?"
            r"(?:có\s+|bị\s+|thấy\s+|cảm thấy\s+|gặp\s+|xuất hiện\s+|mắc\s+)?"
            r"(?:triệu chứng\s+|dấu hiệu\s+|biểu hiện\s+)?"
            r"(.+)$",
            re.IGNORECASE,
        )
        # Các cụm giả-phủ định (mang nghĩa triệu chứng kéo dài/bất thường, KHÔNG phải vắng mặt triệu chứng)
        self._pseudo_negation_body_re = re.compile(
            r"^(?:rõ\s+nguyên\s+nhân|đều|khỏi|dứt|giảm|đỡ|ổn|bình\s+thường|kiểm\s+soát\s+được)\b"
            r"|\b(?:khỏi|dứt|giảm|đỡ)$",
            re.IGNORECASE,
        )
        # Tách mệnh đề phủ định nội tuyến khi người dùng không gõ dấu phẩy (vd: "đau họng không sốt không ho")
        self._inline_neg_split_re = re.compile(
            r"(?<=\S)\s+(?=(?:cũng\s+)?(?:không|chẳng|chả|chưa)\s+"
            r"(?:có|bị|thấy|hề|cảm\s+thấy|xuất\s+hiện|mắc|nuốt|sốt|ho|đau|nhức|nôn|buồn\s+nôn|chóng\s+mặt|"
            r"hoa\s+mắt|khó\s+thở|mệt|ngứa|vàng\s+da|phù|mẩn|phát\s+ban|chảy|tức|ợ|tiêu\s+chảy|táo\s+bón|ù\s+tai|khàn)\b)",
            re.IGNORECASE,
        )

    def _build_unaccented_restoration_index(self, vocab_path: Path) -> None:
        """Tự động xây dựng bảng ánh xạ không dấu -> có dấu từ symptom_vocab.json và synonyms_dict."""
        phrase_map: Dict[str, str] = {}

        # Nguồn 1: Từ vựng triệu chứng chính thức của Bộ Y tế (271 triệu chứng trong data/index/symptom_vocab.json)
        if vocab_path.exists():
            try:
                with open(vocab_path, "r", encoding="utf-8") as f:
                    vocab_list = json.load(f)
                for sym in vocab_list:
                    sym_clean = " ".join(unicodedata.normalize("NFC", str(sym)).lower().split())
                    if not sym_clean:
                        continue
                    ascii_key = _strip_vietnamese_accents(sym_clean)
                    if ascii_key != sym_clean and (" " in ascii_key or len(ascii_key) >= 3):
                        phrase_map.setdefault(ascii_key, sym_clean)
            except Exception:
                pass

        # Nguồn 2: Các cụm từ khóa trong medical_lexicon.json
        for phrase in list(self.synonyms_dict.keys()) + list(self.synonyms_dict.values()):
            p_clean = " ".join(unicodedata.normalize("NFC", str(phrase)).lower().split())
            if not p_clean:
                continue
            ascii_key = _strip_vietnamese_accents(p_clean)
            if ascii_key != p_clean and " " in ascii_key:
                phrase_map.setdefault(ascii_key, p_clean)

        # Các từ chức năng / phủ định cơ bản cho câu tiếng Việt không dấu (nạp từ config/medical_lexicon.json)
        for k, v in self._unaccented_function_words.items():
            phrase_map.setdefault(k, v)

        self._unaccented_map = phrase_map
        if phrase_map:
            sorted_keys = sorted(phrase_map.keys(), key=len, reverse=True)
            self._unaccented_regex = re.compile(
                r"(?<!\w)(" + "|".join(re.escape(k) for k in sorted_keys) + r")(?!\w)",
                re.IGNORECASE,
            )

    def restore_unaccented_clinical_text(self, text: str) -> str:
        """Khôi phục dấu tiếng Việt cho cụm triệu chứng y khoa khi câu đầu vào hoàn toàn không dấu."""
        if not text or self._unaccented_regex is None:
            return text
        if _VI_DIACRITIC_RE.search(text):
            return text  # Văn bản đã có dấu tiếng Việt -> giữ nguyên 100%
        return self._unaccented_regex.sub(
            lambda m: self._unaccented_map.get(m.group(0).lower(), m.group(0)),
            text,
        )

    def normalize_unicode(self, text: str) -> str:
        """Chuẩn hóa văn bản về Unicode dựng sẵn (NFC)."""
        if not text:
            return ""
        return unicodedata.normalize("NFC", text)

    def clean_text(self, text: str) -> str:
        """Làm sạch văn bản cơ bản: đưa về chữ thường, loại dấu câu dư và chuẩn hóa khoảng trắng."""
        if not text:
            return ""
        text = self.normalize_unicode(text)
        text = self.restore_unaccented_clinical_text(text)
        text = text.lower()
        # Chuyển đổi các dấu ngắt câu thành khoảng trắng
        text = re.sub(r'[,;?!~/\\:()\[\]"\']+', ' ', text)
        # Chỉ giữ dấu chấm thập phân / mã ICD-10 (đứng trước chữ số), loại dấu chấm cuối câu
        text = re.sub(r'\.(?![0-9])', ' ', text)
        text = re.sub(r'(?<![a-z0-9])\.', ' ', text)
        # Bỏ các ký tự đặc biệt lạ nhưng giữ chữ cái tiếng Việt và số
        text = re.sub(r'[^a-z0-9àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệđìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ\s\.]', ' ', text)
        # Chuẩn hóa lỗi gõ thiếu dấu đ / thiếu chữ g phổ biến ("dau đầu", "nón hừng hực"...)
        text = re.sub(
            r'\bdau(?=\s+(?:đầu|lưng|bụng|ngực|họng|dạ|bao|thượng|khớp|gối|cơ|vai|gáy|mắt|răng|tai|nhức|tức|âm|dữ|rát|quặn|thắt|mỏi|vùng)\b)',
            'đau',
            text,
        )
        text = re.sub(
            r'\bnón(?=\s+(?:hừng|ran|bừng|hầm|sốt|bừng)\b)',
            'nóng',
            text,
        )
        # Chuẩn hóa khoảng trắng dư thừa
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def apply_synonyms(self, text: str) -> str:
        """Thay thế một lượt (single-pass) các cụm từ đời thường sang thuật ngữ y khoa chuẩn."""
        if not text:
            return ""
        return self._synonym_regex.sub(
            lambda m: self.synonyms_dict.get(m.group(0).lower(), m.group(0).lower()),
            text,
        )

    def tokenize(self, text: str, remove_stopwords: bool = True) -> List[str]:
        """
        Tách từ và lọc từ dừng (Tokenization & Stopwords Filtering).
        Bảo toàn các cụm từ ghép y khoa và mã bệnh ICD-10.
        """
        cleaned = self.clean_text(text)
        normalized = self.apply_synonyms(cleaned)

        tokens = normalized.split()

        if remove_stopwords:
            tokens = [
                t for t in tokens
                if (t not in self.stopwords and len(t) > 1) or self.icd_pattern.match(t)
            ]

        return tokens

    def extract_icd_codes(self, text: str) -> List[str]:
        """Trích xuất các mã bệnh ICD-10 có mặt trong câu hỏi/văn bản."""
        matches = self.icd_pattern.findall(text)
        return [m.upper() for m in matches]

    def extract_polarity_clauses(self, query: str) -> Dict:
        """Phân tách câu hỏi y tế thành triệu chứng KHẲNG ĐỊNH (CÓ) và triệu chứng PHỦ ĐỊNH (KHÔNG).

        Áp dụng nguyên lý NegEx cho tiếng Việt:
        - Bước 1: Áp dụng từ điển đồng nghĩa trước để bảo toàn các cụm dương tính chứa từ 'không'
          (ví dụ: 'ho không có đờm' -> 'ho khan', 'không ngủ được' -> 'mất ngủ', 'ăn không ngon' -> 'chán ăn').
        - Bước 2: Tách mệnh đề theo dấu câu, liên từ ('nhưng', 'và', 'còn', 'kèm'...) và mốc phủ định nội tuyến.
        - Bước 3: Phân loại từng mệnh đề vào positive_clauses hoặc negated_clauses.
        """
        if not query or not query.strip():
            return {
                "positive_clauses": [],
                "negated_clauses": [],
                "positive_text": "",
                "negated_text": "",
                "negated_tokens": [],
                "all_negated": False,
            }

        norm = self.restore_unaccented_clinical_text(self.normalize_unicode(query).strip())
        # Tách thô theo dấu câu & liên từ
        raw_parts = re.split(
            r"[,;?!.\n]+|\b(?:nhưng|tuy\s+nhiên|và|kèm\s+theo|kèm|đồng\s+thời)\b",
            norm,
            flags=re.IGNORECASE,
        )

        # Tiếp tục tách nếu có mệnh đề phủ định viết liền không dấu phẩy (vd: "đau họng không bị sốt")
        expanded_parts: List[str] = []
        for part in raw_parts:
            p = part.strip()
            if not p:
                continue
            p_clean = self.clean_text(p)
            p_syn_preview = self.apply_synonyms(p_clean)
            # Nếu cả mệnh đề đã bắt đầu bằng phủ định (vd: "tôi không nuốt vướng") thì giữ nguyên, không cắt rời "tôi"
            if self._negation_prefix_re.match(p_syn_preview):
                expanded_parts.append(p)
                continue
            # Bảo vệ các cụm đồng nghĩa dương tính trước khi tách phủ định nội tuyến
            if p_syn_preview != p_clean:
                expanded_parts.append(p)
                continue
            sub_parts = self._inline_neg_split_re.split(p)
            for sp in sub_parts:
                sp = sp.strip()
                if sp:
                    expanded_parts.append(sp)

        positive_clauses: List[str] = []
        negated_clauses: List[str] = []

        for part in expanded_parts:
            cleaned_part = self.clean_text(part)
            if not cleaned_part:
                continue
            # Áp dụng đồng nghĩa trước (vd: "không ngủ được" -> "mất ngủ", "ho không có đờm" -> "ho khan")
            syn_part = self.apply_synonyms(cleaned_part)

            m_neg = self._negation_prefix_re.match(syn_part)
            if m_neg:
                body = m_neg.group(1).strip()
                # Bỏ qua nếu phần sau chỉ là cụm giả-phủ định hoặc từ hỏi ("thì sao", "phải không"...)
                if body and not self._pseudo_negation_body_re.search(body):
                    # Làm đẹp bản hiển thị từ câu gốc (bỏ tiền tố "tôi không...")
                    raw_match = self._negation_prefix_re.match(cleaned_part)
                    display_body = raw_match.group(1).strip() if raw_match else body
                    if display_body and display_body not in negated_clauses:
                        negated_clauses.append(display_body)
                    continue

            positive_clauses.append(part)

        positive_text = " ".join(
            self.apply_synonyms(self.clean_text(c)) for c in positive_clauses
        ).strip()
        negated_text = " ".join(
            self.apply_synonyms(self.clean_text(c)) for c in negated_clauses
        ).strip()

        negated_tokens: List[str] = []
        if negated_text:
            negated_tokens = [
                t
                for t in negated_text.split()
                if (t not in self.stopwords and t not in {"không", "chưa", "chẳng", "chả"} and len(t) > 1)
                or self.icd_pattern.match(t)
            ]

        # Xác định trường hợp người dùng CHỈ đưa ra triệu chứng phủ định (không có triệu chứng dương tính nào)
        pos_meaningful_tokens = [
            t
            for t in positive_text.split()
            if (t not in self.stopwords and t not in {"không", "chưa", "chẳng", "chả"} and len(t) > 1)
            or self.icd_pattern.match(t)
        ] if positive_text else []
        all_negated = bool(negated_clauses) and len(pos_meaningful_tokens) == 0

        return {
            "positive_clauses": positive_clauses,
            "negated_clauses": negated_clauses,
            "positive_text": positive_text,
            "negated_text": negated_text,
            "negated_tokens": negated_tokens,
            "all_negated": all_negated,
        }

    def split_clinical_clauses(self, query: str) -> List[str]:
        """Tách câu hỏi tự nhiên thành các mệnh đề triệu chứng DƯƠNG TÍNH để nhúng Vector 768 chiều."""
        if not query:
            return []
        polarity = self.extract_polarity_clauses(query)
        positive_parts = polarity["positive_clauses"]
        if not positive_parts:
            return []

        clauses: List[str] = []
        seen: Set[str] = set()
        # Nếu có phủ định, chỉ ghép các mệnh đề khẳng định làm câu tổng thể; nếu không, giữ nguyên query gốc
        full_pos = "; ".join(positive_parts) if polarity["negated_clauses"] else self.normalize_unicode(query)
        for part in [full_pos] + positive_parts:
            cleaned = self.apply_synonyms(self.clean_text(part))
            if len(cleaned) >= 3 and cleaned not in seen:
                seen.add(cleaned)
                clauses.append(cleaned)
        return clauses[:8]

    def preprocess_query(self, query: str) -> Dict:
        """
        Tiền xử lý toàn diện một câu hỏi từ bệnh nhân (có hỗ trợ NegEx tách triệu chứng CÓ vs KHÔNG).
        Trả về:
          - raw_query: Câu hỏi gốc
          - cleaned_query: Câu hỏi đã làm sạch & áp dụng từ đồng nghĩa (chỉ gồm triệu chứng khẳng định)
          - tokens: Danh sách các token có ý nghĩa lâm sàng (đã loại triệu chứng bị phủ định)
          - icd_codes: Các mã ICD-10 xuất hiện trực tiếp (nếu có)
          - positive_clauses / negated_clauses / negated_text / negated_tokens / all_negated
        """
        icd_codes = self.extract_icd_codes(query)
        polarity = self.extract_polarity_clauses(query)

        if polarity["negated_clauses"]:
            positive_source = "; ".join(polarity["positive_clauses"])
            cleaned = self.clean_text(positive_source)
            expanded = self.apply_synonyms(cleaned)
            tokens = self.tokenize(positive_source, remove_stopwords=True) if positive_source else []
        else:
            cleaned = self.clean_text(query)
            expanded = self.apply_synonyms(cleaned)
            tokens = self.tokenize(query, remove_stopwords=True)

        return {
            "raw_query": query,
            "cleaned_query": expanded,
            "tokens": tokens,
            "icd_codes": icd_codes,
            "positive_clauses": polarity["positive_clauses"],
            "negated_clauses": polarity["negated_clauses"],
            "negated_text": polarity["negated_text"],
            "negated_tokens": polarity["negated_tokens"],
            "all_negated": polarity["all_negated"],
        }
