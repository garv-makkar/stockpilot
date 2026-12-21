import argparse
import sys

from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import ValidationError

from app.chains.chat import ChatProviderError, respond
from app.core.config import Settings
from app.core.llm_factory import create_chat_model
from app.schemas.chat import ChatRequest


def print_reply(message: str, model: BaseChatModel, settings: Settings) -> int:
    try:
        result = respond(ChatRequest(message=message), model, settings)
    except ValidationError:
        print("Enter a message between 1 and 8,000 characters.", file=sys.stderr)
        return 2
    except ChatProviderError as exc:
        print(exc, file=sys.stderr)
        return 1

    print(f"StockPilot ({result.provider}/{result.model})> {result.reply}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Chat with StockPilot AI.")
    parser.add_argument("--message", help="Send one message and exit.")
    args = parser.parse_args()

    try:
        settings = Settings()
    except ValidationError as exc:
        print(exc, file=sys.stderr)
        return 2

    model = create_chat_model(settings)
    if args.message is not None:
        return print_reply(args.message, model, settings)

    print(f"StockPilot AI [{settings.provider}/{settings.model_name}]  /exit to quit")
    while True:
        try:
            message = input("You> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if message.strip() == "/exit":
            return 0

        print_reply(message, model, settings)


if __name__ == "__main__":
    raise SystemExit(main())
