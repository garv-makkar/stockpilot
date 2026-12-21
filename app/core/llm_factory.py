from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

from app.core.config import Settings

DEMO_REPLY = (
    "Demo mode uses a scripted response. For stock research, start by identifying "
    "the company and time period, then look up revenue growth, margins, debt, and "
    "cash flow in its latest filings. Enable Ollama or a hosted model for generated answers."
)


def create_chat_model(settings: Settings) -> BaseChatModel:
    match settings.provider:
        case "demo":
            return FakeListChatModel(responses=[DEMO_REPLY])
        case "ollama":
            return ChatOllama(
                model=settings.model_name,
                base_url=str(settings.ollama_base_url).rstrip("/"),
                temperature=settings.temperature,
                reasoning=False,
                client_kwargs={"timeout": settings.timeout_seconds},
            )
        case "openai":
            return ChatOpenAI(
                model=settings.model_name,
                base_url=str(settings.openai_base_url).rstrip("/"),
                api_key=settings.openai_api_key,
                temperature=settings.temperature,
                timeout=settings.timeout_seconds,
                max_retries=0,
                use_responses_api=False,
            )
