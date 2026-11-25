"""Naive RAG Baseline pipeline (Query -> PureVectorStore Top-K -> Local Qwen2.5-7B)."""

import time
from typing import Any, Dict, List, Optional

from src.embedder import DEFAULT_EMBEDDING_MODEL, LocalEmbedder
from src.llm_client import DEFAULT_OLLAMA_MODEL, DEFAULT_OLLAMA_URL, OllamaClient
from src.vector_store import PureVectorStore


NAIVE_SYSTEM_PROMPT = (
    "Bạn là trợ lý AI hỗ trợ chẩn đoán y khoa dựa trên mã bệnh ICD-10. "
    "Chỉ sử dụng thông tin trong tài liệu ngữ cảnh được cung cấp để đưa ra nhận định lâm sàng. "
    "Luôn trích dẫn mã ICD-10 và tên bệnh tương ứng. Không tự suy diễn ngoài tài liệu."
)


class NaiveRAG:
    """Baseline RAG architecture using dense vector retrieval only (no BM25/RRF/KG)."""

    def __init__(
        self,
        embedder: LocalEmbedder,
        vector_store: PureVectorStore,
        llm_client: OllamaClient,
        top_k: int = 5,
    ) -> None:
        self.embedder = embedder
        self.vector_store = vector_store
        self.llm_client = llm_client
        self.top_k = top_k

    @classmethod
    def from_index_dir(
        cls,
        index_dir: str = "data/index",
        embedding_model: str = DEFAULT_EMBEDDING_MODEL,
        ollama_url: str = DEFAULT_OLLAMA_URL,
        ollama_model: str = DEFAULT_OLLAMA_MODEL,
        top_k: int = 5,
        local_files_only: bool = False,
    ) -> "NaiveRAG":
        """Instantiate NaiveRAG directly from persisted vector index files."""
        store = PureVectorStore.load_index(index_dir)
        embedder = LocalEmbedder(
            model_name=embedding_model,
            cache_dir="models",
            local_files_only=local_files_only,
        )
        llm_client = OllamaClient(base_url=ollama_url, model=ollama_model)
        return cls(embedder=embedder, vector_store=store, llm_client=llm_client, top_k=top_k)

    @staticmethod
    def build_prompt(query: str, contexts: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks and clinical query into a grounded prompt."""
        context_blocks: List[str] = []
        for item in contexts:
            doc = item.get("document", {})
            rank = item.get("rank", 0)
            score = item.get("score", 0.0)
            disease_id = doc.get("disease_id", "N/A")
            disease_name = doc.get("disease_name", "Không rõ")
            section = doc.get("section_title", "")
            text = doc.get("text", "").strip()
            context_blocks.append(
                f"[Tài liệu #{rank} | ICD-10: {disease_id} - {disease_name} | Mục: {section} | Cosine: {score:.4f}]\n{text}"
            )

        joined_context = "\n\n---\n\n".join(context_blocks) if context_blocks else "Không tìm thấy tài liệu liên quan."

        return (
            "Dựa trên các hồ sơ bệnh học ICD-10 dưới đây, hãy phân tích câu hỏi/triệu chứng của người dùng.\n\n"
            f"### NGỮ CẢNH TRUY XUẤT:\n{joined_context}\n\n"
            f"### CÂU HỎI / TRIỆU CHỨNG:\n{query}\n\n"
            "### YÊU CẦU TRẢ LỜI:\n"
            "1. Liệt kê các mã bệnh ICD-10 và tên bệnh có khả năng phù hợp nhất từ ngữ cảnh.\n"
            "2. Giải thích ngắn gọn dựa trên triệu chứng khớp trong tài liệu.\n"
            "3. Nếu tài liệu không đủ cơ sở kết luận, hãy nêu rõ giới hạn thông tin và khuyến nghị thăm khám bác sĩ."
        )

    def retrieve(self, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """Encode query and retrieve Top-K dense vector matches."""
        k = top_k if top_k is not None else self.top_k
        q_vec = self.embedder.encode_text(query, normalize=True)
        return self.vector_store.search_knn(q_vec, top_k=k)

    def answer(
        self,
        query: str,
        top_k: Optional[int] = None,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> Dict[str, Any]:
        """Run full Naive RAG pipeline: vector search -> prompt synthesis -> Ollama generation."""
        t_start = time.perf_counter()

        t_ret = time.perf_counter()
        retrieved = self.retrieve(query, top_k=top_k)
        retrieval_ms = (time.perf_counter() - t_ret) * 1000.0

        prompt = self.build_prompt(query, retrieved)
        llm_result = self.llm_client.generate(
            prompt=prompt,
            system=NAIVE_SYSTEM_PROMPT,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        total_ms = (time.perf_counter() - t_start) * 1000.0

        unique_diseases: List[str] = []
        seen = set()
        for item in retrieved:
            d_id = item.get("document", {}).get("disease_id")
            if d_id and d_id not in seen:
                seen.add(d_id)
                unique_diseases.append(d_id)

        return {
            "query": query,
            "answer": llm_result["text"],
            "retrieved_chunks": retrieved,
            "retrieved_diseases": unique_diseases,
            "model": llm_result["model"],
            "latency_ms": {
                "retrieval": round(retrieval_ms, 2),
                "generation": round(llm_result["latency_ms"], 2),
                "total": round(total_ms, 2),
            },
        }

