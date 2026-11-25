"""Interactive/CLI smoke test for NaiveRAG baseline against local Vector Index + Ollama Qwen2.5-7B."""

import argparse
import os
import sys

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Allow running directly as a script from the workspace root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.embedder import DEFAULT_EMBEDDING_MODEL
from src.llm_client import DEFAULT_OLLAMA_MODEL, DEFAULT_OLLAMA_URL
from src.naive_rag import NaiveRAG


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a live Naive RAG query against local indices and Ollama.")
    parser.add_argument(
        "--query",
        default=None,
        help="Clinical query in Vietnamese (if omitted, prompts interactively)",
    )
    parser.add_argument("--index-dir", default="data/index", help="Path to vector index directory")
    parser.add_argument("--model", default=DEFAULT_EMBEDDING_MODEL, help="SentenceTransformer model name")
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL, help="Ollama server URL")
    parser.add_argument("--ollama-model", default=DEFAULT_OLLAMA_MODEL, help="Ollama model name")
    parser.add_argument("--top-k", type=int, default=5, help="Number of chunks to retrieve")
    args = parser.parse_args()
    query_text = (args.query or "").strip()
    if not query_text:
        query_text = input("Nhập câu hỏi / triệu chứng lâm sàng: ").strip()
    if not query_text:
        print("[ERROR] Câu hỏi không được để trống.")
        sys.exit(1)

    rag = NaiveRAG.from_index_dir(
        index_dir=args.index_dir,
        embedding_model=args.model,
        ollama_url=args.ollama_url,
        ollama_model=args.ollama_model,
        top_k=args.top_k,
    )

    if not rag.llm_client.is_available():
        print(f"[ERROR] Ollama model '{args.ollama_model}' is not reachable at {args.ollama_url}.")
        sys.exit(1)

    print(f"[INFO] Running NaiveRAG query: {query_text}")
    res = rag.answer(query_text)

    print("\n--- RETRIEVED CANDIDATES ---")
    for item in res["retrieved_chunks"]:
        doc = item["document"]
        print(
            f"  #{item['rank']} | {doc.get('disease_id')} - {doc.get('disease_name')} "
            f"({doc.get('section_title')}) | score={item['score']:.4f}"
        )

    print("\n--- QWEN2.5-7B RESPONSE ---")
    print(res["answer"])
    print(f"\n[INFO] Latency (ms): {res['latency_ms']}")


if __name__ == "__main__":
    main()

