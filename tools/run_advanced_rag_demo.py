"""Interactive/CLI runner for Week 3 Advanced RAG (Hybrid BM25 + Dense + RRF + Reranker + Citations)."""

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
from src.rag_pipeline import AdvancedRAGPipeline, VALID_CONFIG_MODES


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Advanced RAG diagnosis query with citations.")
    parser.add_argument(
        "--query",
        default=None,
        help="Clinical query in Vietnamese (if omitted, prompts interactively)",
    )
    parser.add_argument(
        "--mode",
        default="M4_full_advanced",
        choices=sorted(VALID_CONFIG_MODES),
        help="Pipeline configuration mode",
    )
    parser.add_argument("--index-dir", default="data/index", help="Index directory path")
    parser.add_argument("--corpus", default="data/corpus_master.json", help="Corpus master JSON path")
    parser.add_argument("--model", default=DEFAULT_EMBEDDING_MODEL, help="Embedding model name")
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL, help="Ollama server URL")
    parser.add_argument("--ollama-model", default=DEFAULT_OLLAMA_MODEL, help="Ollama model name")
    parser.add_argument("--top-k", type=int, default=3, help="Number of evidence passages")
    parser.add_argument("--temperature", type=float, default=0.0, help="LLM temperature (default 0.0 deterministic)")
    parser.add_argument("--retrieval-only", action="store_true", help="Skip LLM generation and print retrieval stages only")
    args = parser.parse_args()
    query_text = (args.query or "").strip()
    if not query_text:
        query_text = input("Nhập câu hỏi / triệu chứng lâm sàng: ").strip()
    if not query_text:
        print("[ERROR] Câu hỏi không được để trống.")
        sys.exit(1)

    pipeline = AdvancedRAGPipeline.from_index_dir(
        index_dir=args.index_dir,
        corpus_master_path=args.corpus,
        embedding_model=args.model,
        reranker_mode="auto",
        ollama_url=args.ollama_url,
        ollama_model=args.ollama_model,
        final_top_k=args.top_k,
    )

    if args.retrieval_only:
        ret = pipeline.retrieve(query_text, config_mode=args.mode, top_k=args.top_k)
        print(f"[INFO] Mode={args.mode} | Reranker={pipeline.reranker.active_mode}")
        for item in ret["evidence"]:
            doc = item.get("document", {})
            print(
                f"  #{item['rank']} | {doc.get('disease_id')} - {doc.get('disease_name')} "
                f"| score={item.get('score', 0.0):.4f} (rrf={item.get('rrf_score', 0.0):.5f})"
            )
        print(f"[INFO] Timings (ms): {ret['timings_ms']}")
        return

    if not pipeline.llm_client or not pipeline.llm_client.is_available():
        print(f"[ERROR] Ollama model '{args.ollama_model}' is not reachable at {args.ollama_url}.")
        sys.exit(1)

    print(f"[INFO] Running {args.mode} (reranker={pipeline.reranker.active_mode}) | Query: {query_text}")
    res = pipeline.answer(query_text, config_mode=args.mode, top_k=args.top_k, temperature=args.temperature)

    print("\n--- TOP EVIDENCE & CITATIONS ---")
    for cit in res["citations"]:
        print(
            f"  [{cit['citation_id']}] {cit['disease_id']} - {cit['disease_name']} "
            f"({cit['section_title']}) | score={cit['score']:.4f}"
        )

    print(f"\n--- {res['model'].upper()} RESPONSE (gated_refusal={res['gated_refusal']}) ---")
    print(res["answer"])
    print(f"\n[INFO] Latency (ms): {res['latency_ms']}")


if __name__ == "__main__":
    main()

