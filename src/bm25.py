"""
src/bm25.py
Động cơ tìm kiếm văn bản Okapi BM25 tự cài đặt từ đầu (From Scratch / Pure Python).
Cơ sở khoa học:
- Robertson et al. (Okapi at TREC-3, NIST Special Publication 500-225, 1994).
- Manning, Raghavan, Schütze (Introduction to Information Retrieval, Cambridge University Press, 2008).

Tính năng:
- Xây dựng bảng chỉ mục ngược (Inverted Index) dạng Hash Map thuần.
- Tính toán tần suất từ nghịch đảo (IDF) có làm mượt tránh số âm.
- Chuẩn hóa độ dài tài liệu theo tham số b và độ bão hòa tần số từ theo k1.
- Hỗ trợ lưu trữ/nạp chỉ mục ra đĩa (JSON serialization).
"""

import math
import json
import os
from typing import List, Dict, Tuple, Any, Optional
from pathlib import Path


class InHouseBM25:
    """
    Động cơ xếp hạng văn bản Okapi BM25 tự xây dựng, không phụ thuộc thư viện ngoài.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        """
        Khởi tạo động cơ BM25 với các siêu tham số chuẩn thực nghiệm NIST:
        :param k1: Hệ số hiệu chỉnh độ bão hòa tần suất từ (thường trong đoạn [1.2, 2.0], mặc định 1.5).
        :param b: Hệ số phạt độ dài tài liệu (thường trong đoạn [0.6, 0.8], mặc định 0.75).
        """
        self.k1 = k1
        self.b = b

        # Tổng số tài liệu trong tập ngữ liệu (N)
        self.corpus_size: int = 0

        # Độ dài trung bình của các tài liệu trong kho ngữ liệu (avgdl)
        self.avgdl: float = 0.0

        # Độ dài của từng tài liệu: {doc_id: length}
        self.doc_lengths: Dict[str, int] = {}

        # Bảng chỉ mục ngược (Inverted Index):
        # Cấu trúc: {term: {doc_id: term_frequency}}
        self.inverted_index: Dict[str, Dict[str, int]] = {}

        # Bảng lưu trữ giá trị IDF đã tính sẵn của từng từ vựng: {term: idf_value}
        self.idf_cache: Dict[str, float] = {}

        # Bảng metadata và nội dung gốc của từng tài liệu: {doc_id: doc_info}
        self.documents: Dict[str, Dict[str, Any]] = {}

    def fit(self, docs: List[Dict[str, Any]], tokenized_texts: List[List[str]]) -> None:
        """
        Xây dựng chỉ mục ngược và tính toán các tham số thống kê trên toàn bộ kho ngữ liệu.

        :param docs: Danh sách thông tin tài liệu gốc, mỗi phần tử tối thiểu có 'id' và 'text'.
        :param tokenized_texts: Danh sách các mảng token tương ứng của từng tài liệu sau khi tiền xử lý.
        """
        if len(docs) != len(tokenized_texts):
            raise ValueError("Số lượng tài liệu và số lượng mảng tokens phải khớp nhau.")

        self.corpus_size = len(docs)
        if self.corpus_size == 0:
            return

        total_length = 0
        self.doc_lengths.clear()
        self.inverted_index.clear()
        self.documents.clear()
        self.idf_cache.clear()

        # Bước 1: Xây dựng Inverted Index và tính độ dài từng tài liệu
        for doc, tokens in zip(docs, tokenized_texts):
            doc_id = str(doc.get("id", ""))
            if not doc_id:
                continue

            doc_len = len(tokens)
            self.doc_lengths[doc_id] = doc_len
            total_length += doc_len
            self.documents[doc_id] = doc

            # Đếm tần suất xuất hiện của từng từ trong tài liệu (Term Frequency - TF)
            term_freqs: Dict[str, int] = {}
            for token in tokens:
                term_freqs[token] = term_freqs.get(token, 0) + 1

            # Nạp vào Inverted Index
            for term, freq in term_freqs.items():
                if term not in self.inverted_index:
                    self.inverted_index[term] = {}
                self.inverted_index[term][doc_id] = freq

        # Bước 2: Tính độ dài trung bình toàn bộ kho ngữ liệu (avgdl)
        self.avgdl = total_length / self.corpus_size if self.corpus_size > 0 else 0.0

        # Bước 3: Tính toán trước giá trị IDF (Inverse Document Frequency) cho toàn bộ từ điển
        # Công thức Robertson-Spärck Jones có làm mượt tránh số âm:
        # IDF(q) = ln( (N - n(q) + 0.5) / (n(q) + 0.5) + 1 )
        for term, posting_list in self.inverted_index.items():
            n_q = len(posting_list)  # Số lượng tài liệu chứa từ term
            self.idf_cache[term] = math.log((self.corpus_size - n_q + 0.5) / (n_q + 0.5) + 1.0)

    def get_idf(self, term: str) -> float:
        """Lấy giá trị IDF của một từ vựng (trả về 0 nếu từ chưa từng xuất hiện)."""
        return self.idf_cache.get(term, 0.0)

    def score_document(self, query_tokens: List[str], doc_id: str) -> float:
        """
        Tính điểm Okapi BM25 cho một tài liệu cụ thể đối với một câu truy vấn.

        Công thức:
        Score(D, Q) = sum_{q in Q} IDF(q) * [ f(q, D) * (k1 + 1) ] / [ f(q, D) + k1 * (1 - b + b * (|D| / avgdl)) ]
        """
        if doc_id not in self.doc_lengths or self.avgdl == 0.0:
            return 0.0

        score = 0.0
        doc_len = self.doc_lengths[doc_id]
        len_norm = 1.0 - self.b + self.b * (doc_len / self.avgdl)

        for token in query_tokens:
            if token not in self.inverted_index:
                continue

            posting = self.inverted_index[token]
            if doc_id not in posting:
                continue

            f_q_D = posting[doc_id]  # Tần số xuất hiện của từ trong doc
            idf = self.get_idf(token)

            # Công thức BM25 thành phần
            numerator = f_q_D * (self.k1 + 1.0)
            denominator = f_q_D + self.k1 * len_norm
            score += idf * (numerator / denominator)

        return score

    def search(self, query_tokens: List[str], top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Tìm kiếm và xếp hạng các tài liệu có điểm BM25 cao nhất đối với câu truy vấn.

        :param query_tokens: Danh sách các token của câu truy vấn sau khi làm sạch.
        :param top_k: Số lượng tài liệu tối đa cần trả về.
        :return: Danh sách các bản ghi tài liệu đã được sắp xếp giảm dần theo điểm BM25 Score.
        """
        if not query_tokens or self.corpus_size == 0:
            return []

        # Tối ưu hóa: Chỉ tính điểm cho các tài liệu có chứa ít nhất 1 từ trong truy vấn
        candidate_doc_ids = set()
        for token in query_tokens:
            if token in self.inverted_index:
                candidate_doc_ids.update(self.inverted_index[token].keys())

        if not candidate_doc_ids:
            return []

        scored_results: List[Tuple[str, float]] = []
        for doc_id in candidate_doc_ids:
            score = self.score_document(query_tokens, doc_id)
            if score > 0.0:
                scored_results.append((doc_id, score))

        # Sắp xếp giảm dần theo điểm BM25 Score
        scored_results.sort(key=lambda item: item[1], reverse=True)

        # Lấy Top K kết quả đầu tiên
        top_results = scored_results[:top_k]

        formatted_output = []
        for rank, (doc_id, score) in enumerate(top_results, start=1):
            doc_data = self.documents.get(doc_id, {}).copy()
            formatted_output.append({
                "rank": rank,
                "doc_id": doc_id,
                "score": round(score, 4),
                "document": doc_data
            })

        return formatted_output

    def save_index(self, output_filepath: str) -> None:
        """Lưu toàn bộ bảng chỉ mục và thống kê ra file JSON trên đĩa."""
        out_path = Path(output_filepath)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        data_to_save = {
            "k1": self.k1,
            "b": self.b,
            "corpus_size": self.corpus_size,
            "avgdl": self.avgdl,
            "doc_lengths": self.doc_lengths,
            "idf_cache": self.idf_cache,
            "inverted_index": self.inverted_index,
            "documents": self.documents
        }

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data_to_save, f, ensure_ascii=False, indent=2)

    @classmethod
    def load_index(cls, input_filepath: str) -> "InHouseBM25":
        """Nạp lại chỉ mục BM25 từ file JSON đã lưu trên đĩa."""
        in_path = Path(input_filepath)
        if not in_path.exists():
            raise FileNotFoundError(f"Không tìm thấy file chỉ mục BM25 tại: {input_filepath}")

        with open(in_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        instance = cls(k1=data.get("k1", 1.5), b=data.get("b", 0.75))
        instance.corpus_size = data.get("corpus_size", 0)
        instance.avgdl = data.get("avgdl", 0.0)
        instance.doc_lengths = data.get("doc_lengths", {})
        instance.idf_cache = data.get("idf_cache", {})
        instance.inverted_index = data.get("inverted_index", {})
        instance.documents = data.get("documents", {})

        return instance

