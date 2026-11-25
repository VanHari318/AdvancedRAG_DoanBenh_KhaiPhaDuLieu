"""Offline unit tests for OllamaClient and NaiveRAG pipeline."""

import os
import sys
from unittest.mock import patch

import numpy as np

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Allow running directly as a script from the workspace root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.llm_client import OllamaClient
from src.naive_rag import NaiveRAG
from src.vector_store import PureVectorStore


class _MockEmbedder:
    """Deterministic lightweight mock embedder matching LocalEmbedder interface."""

    def __init__(self, dim: int = 8) -> None:
        self._dim = dim

    @property
    def dimension(self) -> int:
        return self._dim

    def encode_text(self, text: str, normalize: bool = True) -> np.ndarray:
        vec = np.zeros(self._dim, dtype=np.float32)
        if "sốt" in text.lower() or "cúm" in text.lower():
            vec[0] = 1.0
        elif "dạ dày" in text.lower() or "thượng vị" in text.lower():
            vec[1] = 1.0
        else:
            vec[2] = 1.0
        if normalize and np.linalg.norm(vec) > 0:
            vec = vec / np.linalg.norm(vec)
        return vec


def test_ollama_client_payload_and_mock_post():
    client = OllamaClient(base_url="http://localhost:11434", model="qwen2.5:7b", timeout=30)
    payload = client.build_generate_payload(
        prompt="Triệu chứng sốt cao ho khan là bệnh gì?",
        system="Bạn là trợ lý y khoa.",
        temperature=0.1,
        max_tokens=512,
    )
    assert payload["model"] == "qwen2.5:7b"
    assert payload["stream"] is False
    assert payload["options"]["temperature"] == 0.1
    assert payload["options"]["num_predict"] == 512
    assert payload["options"]["num_ctx"] == 2048
    assert payload["system"] == "Bạn là trợ lý y khoa."

    class _FakeResp:
        ok = True
        status_code = 200
        text = ""

        def json(self):
            return {
                "model": "qwen2.5:7b",
                "response": "Có thể liên quan đến Cúm (J09).",
                "prompt_eval_count": 42,
                "eval_count": 15,
            }

    with patch("src.llm_client.requests.post", return_value=_FakeResp()) as mock_post:
        out = client.generate(prompt="Test prompt")
        mock_post.assert_called_once()
        assert out["text"] == "Có thể liên quan đến Cúm (J09)."
        assert out["model"] == "qwen2.5:7b"
        assert out["prompt_eval_count"] == 42
        assert out["eval_count"] == 15
        assert out["latency_ms"] >= 0.0

    class _FakeErrorResp:
        ok = False
        status_code = 500
        text = '{"error": "CUDA error: out of memory"}'

        def json(self):
            return {"error": "CUDA error: out of memory"}

    with patch("src.llm_client.requests.post", return_value=_FakeErrorResp()):
        try:
            client.generate(prompt="Test error")
            assert False, "Expected ConnectionError for HTTP 500"
        except ConnectionError as exc:
            assert "CUDA error: out of memory" in str(exc)

    # Verify automatic CPU fallback (num_gpu=0) when first attempt crashes with CUDA error
    with patch("src.llm_client.requests.post", side_effect=[_FakeErrorResp(), _FakeResp()]) as mock_fallback:
        out_fb = client.generate(prompt="Test CUDA fallback to CPU")
        assert mock_fallback.call_count == 2
        retry_payload = mock_fallback.call_args_list[1].kwargs["json"]
        assert retry_payload["options"]["num_gpu"] == 0
        assert out_fb["used_cpu_fallback"] is True
        assert out_fb["text"] == "Có thể liên quan đến Cúm (J09)."

    print("[PASS] OllamaClient payload, CUDA-to-CPU fallback, and HTTP response handling tests passed.")


def test_naive_rag_end_to_end_mock():
    dim = 8
    store = PureVectorStore(dimension=dim)
    docs = [
        {
            "id": "J09_sec0",
            "chunk_id": "J09_sec0",
            "disease_id": "J09",
            "disease_name": "Cúm do virus cúm gia cầm đã định danh",
            "section_title": "Biểu hiện triệu chứng",
            "text": "Triệu chứng điển hình: sốt cao đột ngột, ho khan, đau mỏi cơ.",
        },
        {
            "id": "K29_sec0",
            "chunk_id": "K29_sec0",
            "disease_id": "K29",
            "disease_name": "Viêm dạ dày và tá tràng",
            "section_title": "Biểu hiện triệu chứng",
            "text": "Triệu chứng điển hình: đau vùng thượng vị, ợ chua, buồn nôn.",
        },
    ]
    vecs = np.zeros((2, dim), dtype=np.float32)
    vecs[0, 0] = 1.0  # J09 aligns with fever/flu mock embedding
    vecs[1, 1] = 1.0  # K29 aligns with stomach pain mock embedding
    store.add_documents(docs, vecs)

    client = OllamaClient(model="qwen2.5:7b")

    class _FakeResp:
        ok = True
        status_code = 200
        text = ""

        def json(self):
            return {
                "model": "qwen2.5:7b",
                "response": "Dựa trên tài liệu J09, các triệu chứng sốt cao và ho khan gợi ý Cúm gia cầm (ICD-10: J09).",
                "prompt_eval_count": 120,
                "eval_count": 28,
            }

    rag = NaiveRAG(embedder=_MockEmbedder(dim=dim), vector_store=store, llm_client=client, top_k=2)

    with patch("src.llm_client.requests.post", return_value=_FakeResp()):
        result = rag.answer("Bệnh nhân bị sốt cao và ho khan nghi mắc cúm")

    assert result["retrieved_diseases"][0] == "J09", f"Expected J09 first, got {result['retrieved_diseases']}"
    assert len(result["retrieved_chunks"]) == 2
    assert "J09" in result["answer"]
    assert result["latency_ms"]["total"] >= result["latency_ms"]["retrieval"]
    print("[PASS] NaiveRAG orchestration unit test passed.")


def test_query_rewriter_mock():
    from src.query_rewriter import MedicalQueryRewriter

    rewriter = MedicalQueryRewriter()

    class _FakeLLM:
        def __init__(self, payload_text):
            self.payload_text = payload_text

        def generate(self, **kwargs):
            return {"text": self.payload_text, "latency_ms": 12.0}

    # Case 1: Lay anatomy -> clinical terms
    r1 = rewriter.rewrite(
        "Em đau bụng dưới bên phải từ sáng, hơi hâm hấp sốt và buồn nôn",
        _FakeLLM('{"is_medical": true, "positive_symptoms": ["đau hố chậu phải", "sốt nhẹ", "buồn nôn"], "negated_symptoms": []}'),
    )
    assert r1["fallback"] is False and r1["is_medical"] is True
    assert "đau hố chậu phải" in r1["rewritten_query"]

    # Case 2: All-negated conversational query
    r2 = rewriter.rewrite(
        "Em lo nên hỏi thử chứ em không đau đầu, không sốt, bụng chẳng đau",
        _FakeLLM('{"is_medical": true, "positive_symptoms": [], "negated_symptoms": ["đau đầu", "sốt", "đau bụng"]}'),
    )
    assert r2["all_negated"] is True and len(r2["negated_symptoms"]) == 3

    # Case 3: Non-medical query
    r3 = rewriter.rewrite(
        "Máy tính bị màn hình xanh sửa sao ạ?",
        _FakeLLM('{"is_medical": false, "positive_symptoms": [], "negated_symptoms": []}'),
    )
    assert r3["is_medical"] is False

    # Case 4: Malformed JSON -> fail-safe fallback to raw query
    r4 = rewriter.rewrite("Tôi bị ho khan", _FakeLLM("không phải json"))
    assert r4["fallback"] is True and r4["rewritten_query"] == "Tôi bị ho khan"
    print("[PASS] MedicalQueryRewriter unit tests passed (rewrite, all_negated, OOD, fail-safe fallback).")


if __name__ == "__main__":
    test_ollama_client_payload_and_mock_post()
    test_naive_rag_end_to_end_mock()
    test_query_rewriter_mock()

