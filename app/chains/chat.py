import httpx
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from ollama import ResponseError as OllamaResponseError
from openai import APIError as OpenAIError

from app.core.config import Settings
from app.prompts.chat import RESEARCH_SYSTEM_PROMPT
from app.schemas.chat import ChatRequest, ChatResponse


class ChatProviderError(RuntimeError):
    """The selected model could not produce a user-facing reply."""


def respond(request: ChatRequest, model: BaseChatModel, settings: Settings) -> ChatResponse:
    messages = [
        SystemMessage(content=RESEARCH_SYSTEM_PROMPT),
        HumanMessage(content=request.message),
    ]
    try:
        result = model.invoke(messages)
    except (httpx.HTTPError, OpenAIError, OllamaResponseError, ConnectionError) as exc:
        raise ChatProviderError(
            f"The {settings.provider} provider could not complete the request. "
            "Check its availability, model name, and credentials."
        ) from exc

    reply = result.text.strip()
    if not reply:
        raise ChatProviderError("The model returned no displayable text.")

    return ChatResponse(reply=reply, provider=settings.provider, model=settings.model_name)
