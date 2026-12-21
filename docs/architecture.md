# StockPilot AI architecture

## Phase 1 request flow

The terminal and HTTP layers handle input and presentation. The shared chat service owns message composition and model invocation. A model factory adapts environment settings to LangChain's `BaseChatModel` interface, which lets the service use the same `invoke(messages)` call with every provider.

```mermaid
flowchart LR
    CLI["Terminal chatbot"] --> Chat["Chat service"]
    API["FastAPI POST /chat"] --> Chat
    Config["Pydantic Settings"] --> Factory["Model factory"]
    Factory --> Model["BaseChatModel implementation"]
    Chat --> Model
    Model --> Demo["Scripted demo"]
    Model --> Ollama["Local Ollama"]
    Model --> Hosted["OpenAI-compatible endpoint"]
```

1. The CLI or FastAPI parses the incoming value into `ChatRequest`. Pydantic trims surrounding whitespace and enforces a length of 1 to 8,000 characters.
2. `respond()` sends a `SystemMessage` from the project prompt and a `HumanMessage` containing the validated request. Keeping the two messages separate preserves the role information that provider adapters translate into their wire format.
3. The chat model's synchronous `invoke()` returns an `AIMessage`. The service extracts its text and creates the typed `ChatResponse` with the configured model and provider. In this phase Pydantic validates the API payloads. Model-generated structured outputs are a separate technique for Phase 2.
4. The CLI prints the result and the API serializes it as JSON. The API returns HTTP 422 for invalid requests and HTTP 502 when the configured provider fails or returns empty text. `GET /health` describes the running API and selected model. It performs no upstream probe.

```mermaid
sequenceDiagram
    actor User
    participant Entry as CLI or FastAPI
    participant Service as Chat service
    participant Model as LangChain chat model
    User->>Entry: Send a message
    Entry->>Service: Validated ChatRequest
    Service->>Model: invoke([SystemMessage, HumanMessage])
    Model-->>Service: AIMessage
    Service-->>Entry: ChatResponse
    Entry-->>User: Text and provider identity
```

## Design choices

- **Provider switching.** `app/core/config.py` reads defaults, `.env`, and process environment variables. The environment takes precedence over the dotenv file. The chosen provider is instantiated once per CLI or API process. The model name in responses identifies the configured model. Hosted compatibility depends on the endpoint supporting the standard chat-completions interface and accepting the selected model settings.
- **Demo behavior.** LangChain's `FakeListChatModel` always returns the same educational response. This exercises the actual message and response path with deterministic output. Provider failures surface as errors so a demo answer cannot masquerade as one from a real model.
- **Interface choice.** The CLI makes the call path easy to follow. FastAPI adds a reusable HTTP boundary for Streamlit. One service keeps prompt behavior consistent across them. A direct provider SDK would also work for simple chat, while the LangChain interface gives later phases a common way to compose prompts and attach tools.
- **Execution and limitations.** The Phase 1 request sends only the current user message and system prompt. Replies are returned as a whole. The API runs synchronous chat handlers in worker threads and is intended for local use. The prompt declares that the model has no live market data. Its wording alone cannot guarantee factual accuracy.

## Next phases

| Phase | Extension |
| --- | --- |
| 2 | Build prompt templates and LCEL chains. Add streaming, typed model outputs, and tool calling. |
| 3 | Add validated stock data and calculation tools with sample data, then connect a research assistant. |
| 4 | Ingest documents, store embeddings in a local vector index, and return evidence with citations. |
| 5 | Use LangGraph for routing, research and RAG workflows, and add SQLite-backed conversations and checkpoints. |
| 6 | Add specialized agents that work in parallel on shared evidence and a critic that can request revisions. |
| 7 | Interrupt at an approval gate and resume from a checkpoint with the user's decision. |
| 8 | Add evaluation datasets, execution traces, and usage metrics with optional LangSmith tracing. |
| 9 | Connect Streamlit to the API, exercise end-to-end flows, and finish the learning guides. |

## Exercise

Run the same prompt twice in demo mode, then switch to Ollama and run it again. Follow `create_chat_model()` and `respond()` in the code. Identify which parts of the message and response path are shared and which part depends on the provider.

References for the provider adapters. [ChatOllama](https://docs.langchain.com/oss/python/integrations/chat/ollama) · [ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai)
