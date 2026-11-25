"""Local in-process embedding encoder built on SentenceTransformer with local ./models/ caching."""

import os
from typing import List, Optional

import numpy as np


DEFAULT_EMBEDDING_MODEL = "bkai-foundation-models/vietnamese-bi-encoder"


class LocalEmbedder:
    """In-process text embedding wrapper with local `./models/` weight caching.

    On first use, if the model directory does not exist inside `cache_dir`,
    downloads weights from HuggingFace Hub and saves a clean local copy under
    `<cache_dir>/<sanitized_model_name>` so subsequent runs work 100% offline.
    """

    def __init__(
        self,
        model_name: str = DEFAULT_EMBEDDING_MODEL,
        cache_dir: str = "models",
        device: Optional[str] = "cpu",
        local_files_only: bool = False,
    ) -> None:
        self.model_name = model_name
        self.cache_dir = cache_dir
        self.sanitized_name = model_name.replace("/", "__").replace("\\", "__")
        self.local_model_path = os.path.join(cache_dir, self.sanitized_name)
        self.device = device
        self.local_files_only = local_files_only
        self._model = None
        self._dimension: Optional[int] = None

    def _load_model(self):
        """Lazy-load SentenceTransformer from local ./models/ cache or HuggingFace."""
        if self._model is not None:
            return self._model

        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise ImportError(
                "sentence-transformers is required for LocalEmbedder. "
                "Install dependencies via: pip install -r requirements.txt"
            ) from exc

        # 1. Prefer explicit local directory path if user passed one directly
        if os.path.isdir(self.model_name):
            self._model = SentenceTransformer(
                self.model_name,
                device=self.device,
                local_files_only=True,
            )
        # 2. Prefer already cached local copy inside ./models/<sanitized_name>
        elif os.path.isdir(self.local_model_path) and os.path.exists(
            os.path.join(self.local_model_path, "modules.json")
        ):
            self._model = SentenceTransformer(
                self.local_model_path,
                device=self.device,
                local_files_only=True,
            )
        else:
            if self.local_files_only:
                raise FileNotFoundError(
                    f"Local embedding model cache not found at '{self.local_model_path}'. "
                    "Run indexing/download once with network access to populate ./models/."
                )
            # 3. Download once from HuggingFace and persist into ./models/<sanitized_name>
            self._model = SentenceTransformer(self.model_name, device=self.device)
            os.makedirs(self.local_model_path, exist_ok=True)
            self._model.save(self.local_model_path)

        if hasattr(self._model, "get_embedding_dimension"):
            self._dimension = int(self._model.get_embedding_dimension())
        else:
            self._dimension = int(self._model.get_sentence_embedding_dimension())
        return self._model

    @property
    def dimension(self) -> int:
        """Return embedding vector dimensionality."""
        if self._dimension is None:
            self._load_model()
        assert self._dimension is not None
        return self._dimension

    def encode_text(self, text: str, normalize: bool = True) -> np.ndarray:
        """Encode a single text string into a 1D float32 numpy vector."""
        model = self._load_model()
        vec = model.encode(
            text,
            normalize_embeddings=normalize,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return np.asarray(vec, dtype=np.float32).reshape(-1)

    def encode_batch(
        self,
        texts: List[str],
        batch_size: int = 32,
        normalize: bool = True,
        show_progress_bar: bool = True,
    ) -> np.ndarray:
        """Encode a list of texts into a 2D float32 numpy matrix of shape (N, D)."""
        if not texts:
            dim = self._dimension if self._dimension is not None else 0
            return np.zeros((0, dim), dtype=np.float32)

        model = self._load_model()
        vecs = model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=normalize,
            convert_to_numpy=True,
            show_progress_bar=show_progress_bar,
        )
        return np.asarray(vecs, dtype=np.float32)

