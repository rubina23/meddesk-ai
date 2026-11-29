from typing import Any

import httpx

from app.config import settings
from app.shared.exceptions import AppException


class LLMClient:
    def __init__(self) -> None:
        self.api_key = settings.LLM_API_KEY.strip()
        self.model = settings.LLM_MODEL.strip()
        self.provider = settings.LLM_PROVIDER.strip().lower()
        self.base_url = self._resolve_base_url(settings.LLM_BASE_URL.strip())

    def _resolve_base_url(self, configured_url: str) -> str:
        if configured_url:
            return configured_url.rstrip("/")
        if self.provider == "groq" or self.api_key.startswith("gsk_"):
            return "https://api.groq.com/openai/v1"
        return "https://api.openai.com/v1"

    async def chat_completion(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        if not self.api_key:
            raise AppException(
                status_code=503,
                message="LLM_API_KEY is not configured. Please set it in .env.",
            )

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
        except httpx.RequestError as exc:
            raise AppException(
                status_code=502,
                message=f"Unable to reach the LLM service ({type(exc).__name__}: {exc}).",
            ) from exc

        if response.status_code >= 400:
            raise AppException(
                status_code=502,
                message=f"LLM provider rejected the request ({response.status_code}) for model='{self.model}' at '{self.base_url}': {response.text}",
            )

        data = response.json()
        choices = data.get("choices") or []
        if not choices:
            raise AppException(
                status_code=502,
                message="Empty response received from LLM provider.",
            )

        return choices[0]["message"]



# from typing import Any

# import httpx

# from app.config import settings
# from app.shared.exceptions import AppException


# class LLMClient:
#     def __init__(self) -> None:
#         self.api_key = settings.LLM_API_KEY.strip()
#         self.model = settings.LLM_MODEL.strip()
#         self.provider = settings.LLM_PROVIDER.strip().lower()
#         self.base_url = self._resolve_base_url(settings.LLM_BASE_URL.strip())

#     def _resolve_base_url(self, configured_url: str) -> str:
#         if configured_url:
#             return configured_url.rstrip("/")
#         if self.provider == "groq":
#             return "https://api.groq.com/openai/v1"
#         return "https://api.openai.com/v1"

#     async def chat_completion(
#         self,
#         messages: list[dict[str, Any]],
#         tools: list[dict[str, Any]] | None = None,
#     ) -> dict[str, Any]:
#         if not self.api_key:
#             raise AppException(
#                 status_code=503,
#                 message="LLM_API_KEY is not configured. Please set it in .env.",
#             )

#         payload: dict[str, Any] = {
#             "model": self.model,
#             "messages": messages,
#             "temperature": 0.2,
#         }
#         if tools:
#             payload["tools"] = tools
#             payload["tool_choice"] = "auto"

#         headers = {
#             "Authorization": f"Bearer {self.api_key}",
#             "Content-Type": "application/json",
#         }

#         try:
#             async with httpx.AsyncClient(timeout=30.0) as client:
#                 response = await client.post(
#                     f"{self.base_url}/chat/completions",
#                     headers=headers,
#                     json=payload,
#                 )
#         except httpx.RequestError as exc:
#             raise AppException(
#                 status_code=502,
#                 message="Unable to reach the LLM service.",
#             ) from exc

#         if response.status_code >= 400:
#             raise AppException(
#                 status_code=502,
#                 message="LLM provider rejected the request.",
#             )

#         data = response.json()
#         choices = data.get("choices") or []
#         if not choices:
#             raise AppException(
#                 status_code=502,
#                 message="Empty response received from LLM provider.",
#             )

#         return choices[0]["message"]