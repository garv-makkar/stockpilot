import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from pydantic import ValidationError

from app.core.config import Settings
from app.core.llm_factory import create_chat_model


@pytest.fixture(autouse=True)
def isolate_settings(monkeypatch):
    # Developer machine settings should never affect these unit tests.
    from os import environ

    for name in list(environ):
        if name.upper().startswith("STOCKPILOT_"):
            monkeypatch.delenv(name)


def test_environment_overrides_dotenv(tmp_path, monkeypatch):
    dotenv = tmp_path / ".env"
    dotenv.write_text("STOCKPILOT_PROVIDER=ollama\n", encoding="utf-8")
    monkeypatch.setenv("STOCKPILOT_PROVIDER", "demo")

    settings = Settings(_env_file=dotenv)

    assert isinstance(create_chat_model(settings), FakeListChatModel)


def test_ollama_configuration():
    settings = Settings(
        _env_file=None, provider="ollama", ollama_model="test-model", temperature=0.4
    )

    model = create_chat_model(settings)

    assert isinstance(model, ChatOllama)
    assert model.model == "test-model"
    assert model.temperature == 0.4


def test_openai_compatible_configuration():
    settings = Settings(
        _env_file=None,
        provider="openai",
        openai_model="test-model",
        openai_base_url="https://provider.example/v1",
        openai_api_key="test-fixture",
    )

    model = create_chat_model(settings)

    assert isinstance(model, ChatOpenAI)
    assert model.model_name == "test-model"
    assert model.openai_api_base == "https://provider.example/v1"
    assert "test-fixture" not in repr(settings)


def test_hosted_provider_requires_an_api_key():
    with pytest.raises(ValidationError, match="STOCKPILOT_OPENAI_API_KEY"):
        Settings(_env_file=None, provider="openai", openai_model="test-model")
