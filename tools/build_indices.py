"""Offline indexing pipeline: chunks corpus_master.json and builds BM25 + Vector indices."""

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Allow running directly as a script from the workspace root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import numpy as np

from src.bm25 import InHouseBM25
from src.chunker import MedicalSemanticChunker
from src.embedder import DEFAULT_EMBEDDING_MODEL, LocalEmbedder
from src.preprocessor import MedicalPreprocessor
from src.vector_store import PureVectorStore


def load_and_chunk_corpus(
    corpus_path: str,
    chunk_size: int = 512,
    chunk_overlap: int = 64,
) -> List[Dict[str, Any]]:
    """Load corpus_master.json and split every medical dossier into semantic chunks."""
    if not os.path.exists(corpus_path):
        raise FileNotFoundError(
            f"Corpus file not found at '{corpus_path}'. Run tools/synthesize_corpus.py first."
        )

    with open(corpus_path, "r", encoding="utf-8") as f:
        records = json.load(f)

    chunker = MedicalSemanticChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    all_chunks: List[Dict[str, Any]] = []

    for rec in records:
        doc_text = rec.get("text", "")
        if not doc_text.strip():
            continue
        chunks = chunker.chunk_by_sections(doc_text, rec)
        for ch in chunks:
            # Standardize 'id' key so InHouseBM25 and PureVectorStore share identical doc_id values
            ch["id"] = ch["chunk_id"]
            all_chunks.append(ch)

    return all_chunks


def build_bm25_index(chunks: List[Dict[str, Any]], output_dir: str) -> str:
    """Tokenize all chunks and fit + save InHouseBM25 index."""
    t0 = time.perf_counter()
    preprocessor = MedicalPreprocessor()
    tokenized_texts = [preprocessor.tokenize(ch["text"]) for ch in chunks]

    bm25 = InHouseBM25(k1=1.5, b=0.75)
    bm25.fit(chunks, tokenized_texts)

    out_path = os.path.join(output_dir, "bm25_index.json")
    bm25.save_index(out_path)
    elapsed = time.perf_counter() - t0
    print(
        f"[SUCCESS] Built BM25 index: {bm25.corpus_size} chunks, "
        f"{len(bm25.inverted_index)} unique terms in {elapsed:.2f}s -> {out_path}"
    )
    return out_path


def build_vector_index(
    chunks: List[Dict[str, Any]],
    output_dir: str,
    model_name: str = DEFAULT_EMBEDDING_MODEL,
    batch_size: int = 32,
) -> str:
    """Encode all chunks with LocalEmbedder and save PureVectorStore embeddings + metadata."""
    t0 = time.perf_counter()
    embedder = LocalEmbedder(model_name=model_name, cache_dir="models")

    emb_path = os.path.join(output_dir, "embeddings.npy")
    meta_path = os.path.join(output_dir, "metadata.json")
    cached_by_text: Dict[str, np.ndarray] = {}
    if os.path.exists(emb_path) and os.path.exists(meta_path):
        try:
            old_embs = np.load(emb_path)
            with open(meta_path, "r", encoding="utf-8") as f:
                old_meta = json.load(f)
            if len(old_embs) == len(old_meta) and old_embs.shape[1] == embedder.dimension:
                for idx, m in enumerate(old_meta):
                    key = f"{m.get('chunk_id', '')}||{m.get('text', '')}"
                    cached_by_text[key] = old_embs[idx]
        except Exception:
            cached_by_text = {}

    vectors = np.zeros((len(chunks), embedder.dimension), dtype=np.float32)
    missing_indices: List[int] = []
    missing_texts: List[str] = []
    for i, ch in enumerate(chunks):
        key = f"{ch.get('chunk_id', '')}||{ch.get('text', '')}"
        if key in cached_by_text:
            vectors[i] = cached_by_text[key]
        else:
            missing_indices.append(i)
            missing_texts.append(ch["text"])

    if missing_texts:
        print(
            f"[INFO] Encoding {len(missing_texts)}/{len(chunks)} new/updated chunks "
            f"(reused {len(chunks) - len(missing_texts)} cached vectors) using '{model_name}'..."
        )
        new_vecs = embedder.encode_batch(
            missing_texts, batch_size=batch_size, normalize=True, show_progress_bar=True
        )
        for idx_pos, vec in zip(missing_indices, new_vecs):
            vectors[idx_pos] = vec
    else:
        print(f"[INFO] All {len(chunks)} chunk vectors matched existing cache.")

    store = PureVectorStore(dimension=embedder.dimension)
    store.add_documents(chunks, vectors, normalize=False)  # already L2-normalized by embedder
    store.save_index(output_dir)

    elapsed = time.perf_counter() - t0
    print(
        f"[SUCCESS] Built Vector index: {store.size} vectors (dim={store.dimension}) "
        f"in {elapsed:.2f}s -> {output_dir}"
    )
    return output_dir


def build_symptom_vector_index(
    corpus_path: str,
    output_dir: str,
    model_name: str = DEFAULT_EMBEDDING_MODEL,
    batch_size: int = 64,
) -> str:
    """Encode all unique clinical symptoms in corpus_master.json into a 768-D matrix."""
    t0 = time.perf_counter()
    with open(corpus_path, "r", encoding="utf-8") as f:
        records = json.load(f)

    unique_symptoms = sorted(
        {str(s).strip() for rec in records for s in (rec.get("symptoms") or []) if str(s).strip()}
    )
    embedder = LocalEmbedder(model_name=model_name, cache_dir="models")
    sym_vecs = embedder.encode_batch(
        unique_symptoms, batch_size=batch_size, normalize=True, show_progress_bar=False
    )

    emb_out = os.path.join(output_dir, "symptom_embeddings.npy")
    vocab_out = os.path.join(output_dir, "symptom_vocab.json")
    np.save(emb_out, sym_vecs.astype(np.float32))
    with open(vocab_out, "w", encoding="utf-8") as f:
        json.dump(unique_symptoms, f, ensure_ascii=False, indent=2)

    elapsed = time.perf_counter() - t0
    print(
        f"[SUCCESS] Built 768-D Symptom Vector index: {len(unique_symptoms)} symptom vectors "
        f"(dim={sym_vecs.shape[1]}) in {elapsed:.2f}s -> {emb_out}"
    )
    return emb_out


def main() -> None:
    parser = argparse.ArgumentParser(description="Build offline BM25 and Vector indices for Medical RAG.")
    parser.add_argument("--corpus", default="data/corpus_master.json", help="Path to corpus_master.json")
    parser.add_argument("--index-dir", default="data/index", help="Output directory for index files")
    parser.add_argument("--model", default=DEFAULT_EMBEDDING_MODEL, help="SentenceTransformer model name")
    parser.add_argument("--batch-size", type=int, default=32, help="Embedding batch size")
    parser.add_argument("--bm25-only", action="store_true", help="Only build BM25 index")
    parser.add_argument("--vector-only", action="store_true", help="Only build Vector index")
    parser.add_argument("--symptoms-only", action="store_true", help="Only build 768-D Symptom Vector index")
    args = parser.parse_args()

    os.makedirs(args.index_dir, exist_ok=True)
    if args.symptoms_only:
        build_symptom_vector_index(args.corpus, args.index_dir, model_name=args.model)
        return

    print(f"[INFO] Loading and chunking corpus from '{args.corpus}'...")
    chunks = load_and_chunk_corpus(args.corpus)
    print(f"[INFO] Produced {len(chunks)} semantic chunks.")

    if not args.vector_only:
        build_bm25_index(chunks, args.index_dir)

    if not args.bm25_only:
        build_vector_index(
            chunks,
            args.index_dir,
            model_name=args.model,
            batch_size=args.batch_size,
        )
        build_symptom_vector_index(args.corpus, args.index_dir, model_name=args.model)


if __name__ == "__main__":
    main()
