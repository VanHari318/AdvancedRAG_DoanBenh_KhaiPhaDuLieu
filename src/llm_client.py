"""Lightweight local Ollama HTTP client (/api/generate) — 100% offline inference."""

import time
from typing import Any, Dict, List, Optional

import requests


DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "qwen2.5:7b"


class OllamaClient:
    """HTTP client communicating with a local Ollama server via /api/generate."""

    def __init__(
        self,
        base_url: str = DEFAULT_OLLAMA_URL,
        model: str = DEFAULT_OLLAMA_MODEL,
        timeout: int = 300,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def list_models(self) -> List[str]:
        """Return list of model names currently installed on the Ollama server."""
        url = f"{self.base_url}/api/tags"
        try:
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            data = resp.json()
            return [m.get("name", "") for m in data.get("models", []) if m.get("name")]
        except requests.RequestException as exc:
            raise ConnectionError(
                f"Cannot connect to Ollama server at {self.base_url}. "
                "Make sure Ollama is running (`ollama serve`)."
            ) from exc

    def is_available(self, check_model: bool = True) -> bool:
        """Check whether the Ollama server (and optionally the configured model) is ready."""
        try:
            models = self.list_models()
        except ConnectionError:
            return False

        if not check_model:
            return True
        return any(m == self.model or m.startswith(f"{self.model}:") for m in models)

    def build_generate_payload(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 512,
        num_ctx: Optional[int] = 2048,
        seed: Optional[int] = 42,
        num_gpu: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Construct the JSON payload for Ollama /api/generate."""
        options: Dict[str, Any] = {
            "temperature": temperature,
            "num_predict": max_tokens,
        }
        if num_ctx is not None:
            options["num_ctx"] = num_ctx
        if seed is not None:
            options["seed"] = seed
        if num_gpu is not None:
            options["num_gpu"] = num_gpu

        payload: Dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": options,
        }
        if system:
            payload["system"] = system
        return payload

    @staticmethod
    def _is_vram_or_cuda_crash(status_code: int, detail: str) -> bool:
        """Detect Ollama llama-server CUDA/VRAM allocation crashes eligible for CPU fallback."""
        if status_code < 500:
            return False
        lowered = detail.lower()
        crash_markers = (
            "cuda error",
            "0xc0000409",
            "out of memory",
            "ggml_cuda",
            "shared object initialization failed",
            "llama-server process has terminated",
            "unable to allocate",
        )
        return any(marker in lowered for marker in crash_markers)

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 512,
        num_ctx: Optional[int] = 2048,
        seed: Optional[int] = 42,
        num_gpu: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Call Ollama /api/generate synchronously with automatic CPU fallback on CUDA/VRAM crashes."""
        url = f"{self.base_url}/api/generate"
        payload = self.build_generate_payload(
            prompt=prompt,
            system=system,
            temperature=temperature,
            max_tokens=max_tokens,
            num_ctx=num_ctx,
            seed=seed,
            num_gpu=num_gpu,
        )

        t0 = time.perf_counter()
        used_cpu_fallback = False
        try:
            resp = requests.post(url, json=payload, timeout=self.timeout)
            if not resp.ok:
                detail = resp.text.strip()
                try:
                    detail = resp.json().get("error", detail)
                except ValueError:
                    pass

                # Industrial resilience: if GPU VRAM fails to initialize CUDA, retry once on CPU (num_gpu=0)
                if num_gpu is None and self._is_vram_or_cuda_crash(resp.status_code, detail):
                    fallback_payload = self.build_generate_payload(
                        prompt=prompt,
                        system=system,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        num_ctx=min(num_ctx or 2048, 1536),
                        seed=seed,
                        num_gpu=0,
                    )
                    resp_retry = requests.post(url, json=fallback_payload, timeout=self.timeout)
                    if resp_retry.ok:
                        resp = resp_retry
                        used_cpu_fallback = True
                    else:
                        retry_detail = resp_retry.text.strip()
                        try:
                            retry_detail = resp_retry.json().get("error", retry_detail)
                        except ValueError:
                            pass
                        raise ConnectionError(
                            f"Ollama HTTP {resp_retry.status_code} for model '{self.model}' at {self.base_url} "
                            f"(after CPU fallback): {retry_detail}"
                        )
                else:
                    raise ConnectionError(
                        f"Ollama HTTP {resp.status_code} for model '{self.model}' at {self.base_url}: {detail}"
                    )
            data = resp.json()
        except requests.Timeout as exc:
            raise TimeoutError(
                f"Ollama request to '{self.model}' timed out after {self.timeout}s."
            ) from exc
        except requests.RequestException as exc:
            raise ConnectionError(
                f"Failed calling Ollama /api/generate for model '{self.model}' at {self.base_url}: {exc}"
            ) from exc

        latency_ms = (time.perf_counter() - t0) * 1000.0
        return {
            "text": data.get("response", "").strip(),
            "model": data.get("model", self.model),
            "latency_ms": latency_ms,
            "prompt_eval_count": int(data.get("prompt_eval_count", 0)),
            "eval_count": int(data.get("eval_count", 0)),
            "used_cpu_fallback": used_cpu_fallback,
        }

