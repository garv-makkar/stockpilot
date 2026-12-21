from fastapi import FastAPI, HTTPException

from app.chains.chat import ChatProviderError, respond
from app.core.config import Settings
from app.core.llm_factory import create_chat_model
from app.schemas.chat import ChatRequest, ChatResponse


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings if settings is not None else Settings()
    model = create_chat_model(config)
    app = FastAPI(title="StockPilot AI", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "provider": config.provider, "model": config.model_name}

    @app.post("/chat")
    def chat(request: ChatRequest) -> ChatResponse:
        try:
            return respond(request, model, config)
        except ChatProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    return app
