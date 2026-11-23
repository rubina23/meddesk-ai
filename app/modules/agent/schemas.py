from typing import Literal

from pydantic import BaseModel, Field


class ChatMessageItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatMessageItem] = Field(default_factory=list, max_length=20)


class ToolCallTrace(BaseModel):
    tool_name: str
    arguments: dict
    result_summary: str


class ChatResponse(BaseModel):
    reply: str
    tools_used: list[ToolCallTrace] = Field(default_factory=list)
    rag_used: bool = False