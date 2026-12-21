# StockPilot AI

StockPilot AI is a local learning project for building a stock research assistant with LangChain and LangGraph. It is designed for educational research, without brokerage or trading integration.

Phase 1 provides a terminal chatbot and a FastAPI API. Both use the same LangChain chat service. The default scripted demo works without credentials or a running model. Set the provider to Ollama or an OpenAI-compatible chat endpoint to generate answers. Each request is independent in this phase.

## Run locally

From the repository root in PowerShell, with Python 3.12+ and uv installed:

```powershell
uv sync --locked
uv run --locked python -m app.cli
uv run --locked pytest
```

Type `/exit` to leave the chatbot. Pass `--message "What is free cash flow?"` to send a single message.

To serve the API on loopback:

```powershell
uv run --locked uvicorn app.backend.main:create_app --factory --host 127.0.0.1 --port 8000
```

Open [interactive API documentation](http://127.0.0.1:8000/docs) and try `POST /chat` with `{"message": "What is operating cash flow?"}`.

Read the [setup guide](docs/setup_guide.md) to switch providers and the [architecture guide](docs/architecture.md) to follow the code from a request to a reply.
