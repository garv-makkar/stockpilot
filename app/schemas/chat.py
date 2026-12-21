from pydantic import BaseModel, Field

from app.core.config import Provider


class ChatRequest(BaseModel, str_strip_whitespace=True, extra="forbid"):
    message: str = Field(min_length=1, max_length=8_000)


class ChatResponse(BaseModel):
    reply: str = Field(min_length=1)
    provider: Provider
    model: str
