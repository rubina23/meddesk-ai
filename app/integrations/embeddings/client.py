import httpx

from app.config import settings
from app.shared.exceptions import AppException


class EmbeddingClient:
    def __init__(self) -> None:
        raw_url = settings.EMBEDDING_BASE_URL.strip()
        if raw_url.startswith("[") and "](" in raw_url:
            raw_url = raw_url.split("](", 1)[1].rstrip(")").strip()
        if not raw_url.startswith(("http://", "https://")):
            raw_url = f"https://{raw_url.lstrip('/')}"
        self.base_url = raw_url.rstrip("/")

        self.model = settings.EMBEDDING_MODEL.strip().removeprefix("models/")
        self.api_key = settings.EMBEDDING_API_KEY.strip()
        self.dim = settings.EMBEDDING_DIM

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        if "generativelanguage.googleapis.com" in self.base_url:
            return await self._embed_with_gemini_native(texts)

        return await self._embed_with_openai_compatible(texts)

    async def _embed_with_gemini_native(self, texts: list[str]) -> list[list[float]]:
        endpoint = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:batchEmbedContents?key={self.api_key}"
        )
        payload = {
            "requests": [
                {
                    "model": f"models/{self.model}",
                    "content": {"parts": [{"text": text}]},
                    "outputDimensionality": self.dim,
                }
                for text in texts
            ]
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(endpoint, json=payload)
        except httpx.RequestError as exc:
            raise AppException(
                status_code=502,
                message=f"Unable to reach Gemini embedding service ({type(exc).__name__}: {exc})",
            ) from exc

        if response.status_code >= 400:
            raise AppException(
                status_code=502,
                message=f"Gemini embedding rejected request ({response.status_code}) for model='{self.model}': {response.text}",
            )

        embeddings = response.json().get("embeddings") or []
        if len(embeddings) != len(texts):
            raise AppException(
                status_code=502,
                message="Embedding response count did not match input texts.",
            )

        return [item["values"] for item in embeddings]

    async def _embed_with_openai_compatible(self, texts: list[str]) -> list[list[float]]:
        payload = {
            "model": self.model,
            "input": texts,
            "dimensions": self.dim,
        }
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/embeddings",
                    json=payload,
                    headers=headers,
                )
        except httpx.RequestError as exc:
            raise AppException(
                status_code=502,
                message=f"Unable to reach embedding service ({type(exc).__name__}: {exc})",
            ) from exc

        if response.status_code >= 400:
            raise AppException(
                status_code=502,
                message=f"Embedding service rejected the request ({response.status_code}): {response.text}",
            )

        data = response.json().get("data") or []
        if len(data) != len(texts):
            raise AppException(
                status_code=502,
                message="Embedding response count did not match input texts.",
            )

        return [item["embedding"] for item in data]

    async def embed_query(self, text: str) -> list[float]:
        vectors = await self.embed_texts([text])
        return vectors[0]



# import httpx

# from app.config import settings
# from app.shared.exceptions import AppException


# class EmbeddingClient:
#     def __init__(self) -> None:
#         raw_url = settings.EMBEDDING_BASE_URL.strip()
#         if raw_url.startswith("[") and "](" in raw_url:
#             raw_url = raw_url.split("](", 1)[1].rstrip(")").strip()
#         if not raw_url.startswith(("http://", "https://")):
#             raw_url = f"https://{raw_url.lstrip('/')}"
#         self.base_url = raw_url.rstrip("/")

#         self.model = settings.EMBEDDING_MODEL.strip()
#         self.api_key = settings.EMBEDDING_API_KEY.strip()
#         self.dim = settings.EMBEDDING_DIM

#     async def embed_texts(self, texts: list[str]) -> list[list[float]]:
#         if not texts:
#             return []

#         payload = {
#             "model": self.model,
#             "input": texts,
#             "dimensions": self.dim,
#         }
#         headers = {}
#         if self.api_key:
#             headers["Authorization"] = f"Bearer {self.api_key}"

#         try:
#             async with httpx.AsyncClient(timeout=30.0) as client:
#                 response = await client.post(
#                     f"{self.base_url}/embeddings",
#                     json=payload,
#                     headers=headers,
#                 )
#         except httpx.RequestError as exc:
#             raise AppException(
#                 status_code=502,
#                 message=f"Unable to reach embedding service at {self.base_url}/embeddings ({type(exc).__name__}: {exc})",
#             ) from exc

#         # if response.status_code >= 400:
#         #     raise AppException(
#         #         status_code=502,
#         #         message=f"Embedding service rejected the request ({response.status_code}): {response.text}",
#         #     )
#         if response.status_code >= 400:
#             raise AppException(
#                 status_code=502,
#                 message=f"Embedding service rejected the request ({response.status_code}) for model='{self.model}' at '{self.base_url}/embeddings': {response.text}",
#             )
        
#         data = response.json().get("data") or []
#         if len(data) != len(texts):
#             raise AppException(
#                 status_code=502,
#                 message="Embedding response count did not match input texts.",
#             )

#         return [item["embedding"] for item in data]

#     async def embed_query(self, text: str) -> list[float]:
#         vectors = await self.embed_texts([text])
#         return vectors[0]



# import httpx

# from app.config import settings
# from app.shared.exceptions import AppException


# class EmbeddingClient:
#     def __init__(self) -> None:
#         self.base_url = settings.EMBEDDING_BASE_URL.rstrip("/")
#         self.model = settings.EMBEDDING_MODEL.strip()
#         self.api_key = settings.EMBEDDING_API_KEY.strip()
#         self.dim = settings.EMBEDDING_DIM

#     async def embed_texts(self, texts: list[str]) -> list[list[float]]:
#         if not texts:
#             return []

#         payload = {
#             "model": self.model,
#             "input": texts,
#             "dimensions": self.dim,
#         }
#         headers = {}
#         if self.api_key:
#             headers["Authorization"] = f"Bearer {self.api_key}"

#         try:
#             async with httpx.AsyncClient(timeout=30.0) as client:
#                 response = await client.post(
#                     f"{self.base_url}/embeddings",
#                     json=payload,
#                     headers=headers,
#                 )
#         # except httpx.RequestError as exc:
#         #     raise AppException(
#         #         status_code=502,
#         #         message="Unable to reach the embedding service.",
#         #     ) from exc

#         except httpx.RequestError as exc:
#             raise AppException(
#                 status_code=502,
#                 message=f"Unable to reach embedding service at {self.base_url}/embeddings ({type(exc).__name__}: {exc})",
#             ) from exc
        
#         if response.status_code >= 400:
#             raise AppException(
#                 status_code=502,
#                 message=f"Embedding service rejected the request ({response.status_code}): {response.text}",
#             )

#         data = response.json().get("data") or []
#         if len(data) != len(texts):
#             raise AppException(
#                 status_code=502,
#                 message="Embedding response count did not match input texts.",
#             )

#         return [item["embedding"] for item in data]

#     async def embed_query(self, text: str) -> list[float]:
#         vectors = await self.embed_texts([text])
#         return vectors[0]







# import httpx

# from app.config import settings
# from app.shared.exceptions import AppException


# class EmbeddingClient:
#     def __init__(self) -> None:
#         self.base_url = settings.EMBEDDING_BASE_URL.rstrip("/")
#         self.model = settings.EMBEDDING_MODEL.strip()

#     async def embed_texts(self, texts: list[str]) -> list[list[float]]:
#         if not texts:
#             return []

#         payload = {
#             "model": self.model,
#             "input": texts,
#         }

#         try:
#             async with httpx.AsyncClient(timeout=30.0) as client:
#                 response = await client.post(f"{self.base_url}/v1/embeddings", json=payload)
#         except httpx.RequestError as exc:
#             raise AppException(
#                 status_code=502,
#                 message="Unable to reach the embedding service.",
#             ) from exc

#         if response.status_code >= 400:
#             raise AppException(
#                 status_code=502,
#                 message="Embedding service rejected the request.",
#             )

#         data = response.json().get("data") or []
#         if len(data) != len(texts):
#             raise AppException(
#                 status_code=502,
#                 message="Embedding response count did not match input texts.",
#             )

#         return [item["embedding"] for item in data]

#     async def embed_query(self, text: str) -> list[float]:
#         vectors = await self.embed_texts([text])
#         return vectors[0]
    