import hashlib
import math
import os
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="MedDesk Embedding Service")
DIM = int(os.getenv("EMBEDDING_DIM", "384"))
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")

_st_model: Any = None
try:
    from sentence_transformers import SentenceTransformer

    if os.getenv("USE_REAL_ST", "false").lower() == "true":
        _st_model = SentenceTransformer(MODEL_NAME)
except Exception:
    _st_model = None


def _fallback_embedding(text: str, dim: int = DIM) -> list[float]:
    vec = [0.0] * dim
    tokens = text.lower().split() or [text.lower()]
    for idx, tok in enumerate(tokens):
        digest = hashlib.sha256(f"{idx}:{tok}".encode()).digest()
        for i in range(dim):
            byte_val = digest[i % len(digest)]
            sign = 1.0 if (byte_val % 2 == 0) else -1.0
            vec[i] += sign * ((byte_val + 1) / 256.0)
    norm = math.sqrt(sum(x * x for x in vec))
    if norm == 0.0:
        vec[0] = 1.0
        return vec
    return [x / norm for x in vec]


class EmbeddingRequest(BaseModel):
    model: str = MODEL_NAME
    input: list[str] | str


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "model": MODEL_NAME}


@app.post("/v1/embeddings")
async def create_embeddings(payload: EmbeddingRequest) -> dict[str, Any]:
    texts = [payload.input] if isinstance(payload.input, str) else payload.input
    if _st_model is not None:
        raw_vecs = _st_model.encode(texts, normalize_embeddings=True).tolist()
        vectors = [[float(x) for x in v] for v in raw_vecs]
    else:
        vectors = [_fallback_embedding(t, DIM) for t in texts]

    return {
        "object": "list",
        "model": payload.model or MODEL_NAME,
        "data": [
            {"object": "embedding", "index": i, "embedding": vec}
            for i, vec in enumerate(vectors)
        ],
    }
