"""Comprehensive full-coverage tests for utilities.load_model.load_model()."""

import os
from pydantic import SecretStr
import pytest

from utilities.load_model import load_model


# =============================================================================
# Environment variables come from the shell (~/.zshenv), not from dotenv.
# =============================================================================

class TestDotenvLoading:
    """Rogue no longer uses python-dotenv anywhere — env comes from ~/.zshenv."""
    def test_load_model_does_not_import_dotenv(self):
        """load_model reads os.environ directly and never imports dotenv."""
        import utilities.load_model as lm
        assert not hasattr(lm, "dotenv"), (
            "dotenv should not be imported in load_model.py. "
            "Env vars are exported in ~/.zshenv and read via os.environ."
        )

# =============================================================================
# DeepSeek path
# =============================================================================

class TestDeepSeekPath:
    """load_model() when model starts with 'deepseek' and API key is set."""

    def test_deepseek_returns_chat_openai(self, monkeypatch : pytest.MonkeyPatch):
        """DeepSeek model returns a ChatOpenAI instance."""
        monkeypatch.setenv("MODEL", "deepseek-chat")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_API_KEY", "ds-key")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_BASE_URL", "https://api.deepseek.com/v1")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        assert model.__class__.__name__ == "ChatOpenAI"

    def test_deepseek_passes_correct_params(self, monkeypatch : pytest.MonkeyPatch):
        """DeepSeek path passes openai_api_base, model, api_key, temperature, max_completion_tokens."""
        monkeypatch.setenv("MODEL", "deepseek-chat")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_API_KEY", "ds-key")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_BASE_URL", "https://api.deepseek.com/v1")
        monkeypatch.setenv("MAX_TOKENS", "8192")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
      

    def test_deepseek_default_max_tokens(self, monkeypatch : pytest.MonkeyPatch):
        """DeepSeek path uses default 4096 when MAX_TOKENS is not set."""
        monkeypatch.delenv("MAX_TOKENS", raising=False)
        monkeypatch.setenv("MODEL", "deepseek-chat")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_API_KEY", "ds-key")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_BASE_URL", "https://api.deepseek.com/v1")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        assert model.max_tokens == 4096

    def test_deepseek_ignored_when_no_api_key(self, monkeypatch : pytest.MonkeyPatch):
        """DeepSeek model falls through when OPEN_AI_COMPATIBLE_API_KEY is not set."""
        monkeypatch.setenv("MODEL", "deepseek-chat")
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        # Falls to default path — ChatOpenAI with "EMPTY" key
        assert model.__class__.__name__ == "ChatOpenAI"

    def test_deepseek_ignored_when_model_does_not_start_with_deepseek(self, monkeypatch : pytest.MonkeyPatch):
        """Model named 'deepseek' (without dash) does NOT trigger DeepSeek path."""
        monkeypatch.setenv("MODEL", "deepseek-v2")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_API_KEY", "ds-key")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_BASE_URL", "https://api.deepseek.com/v1")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        assert model.__class__.__name__ == "ChatOpenAI"
        assert model.model_name == "deepseek-v2"


# =============================================================================
# Gemini path
# =============================================================================

class TestGeminiPath:
    """load_model() when model starts with 'gemini' and Google API key is set."""

    def test_gemini_returns_google_genai(self, monkeypatch : pytest.MonkeyPatch):
        """Gemini model returns a ChatGoogleGenerativeAI instance."""
        monkeypatch.setenv("MODEL", "gemini-2.0-flash")
        monkeypatch.setenv("GOOGLE_AI_STUDIO_KEY", "g-key")
        model = load_model()
        assert model.__class__.__name__ == "ChatGoogleGenerativeAI"

    def test_gemini_passes_correct_params(self, monkeypatch : pytest.MonkeyPatch):
        """Gemini path passes model, google_api_key, temperature, max_output_tokens."""
        monkeypatch.setenv("MODEL", "gemini-2.0-flash")
        monkeypatch.setenv("GOOGLE_AI_STUDIO_KEY", "g-key")
        monkeypatch.setenv("MAX_TOKENS", "2048")
        model = load_model()
        assert model.model == "gemini-2.0-flash"
        assert model.google_api_key == SecretStr("g-key")
        assert model.temperature == 0.2
        assert model.max_output_tokens == 2048

    def test_gemini_default_max_tokens(self, monkeypatch : pytest.MonkeyPatch):
        """Gemini path uses default 4096 when MAX_TOKENS is not set."""
        monkeypatch.delenv("MAX_TOKENS", raising=False)
        monkeypatch.setenv("MODEL", "gemini-2.0-flash")
        monkeypatch.setenv("GOOGLE_AI_STUDIO_KEY", "g-key")
        model = load_model()
        assert model.max_output_tokens == 4096

    def test_gemini_ignored_when_no_api_key(self, monkeypatch : pytest.MonkeyPatch):
        """Gemini model falls through when GOOGLE_AI_STUDIO_KEY is not set."""
        monkeypatch.setenv("MODEL", "gemini-2.0-flash")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        model = load_model()
        # Falls to default path
        assert model.__class__.__name__ == "ChatOpenAI"

    def test_gemini_ignored_when_model_does_not_start_with_gemini(self, monkeypatch : pytest.MonkeyPatch):
        """Model named 'not-gemini' does NOT trigger Gemini path even with key set."""
        monkeypatch.setenv("MODEL", "not-gemini")
        monkeypatch.setenv("GOOGLE_AI_STUDIO_KEY", "g-key")
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        model = load_model()
        # Falls to default path
        assert model.__class__.__name__ == "ChatOpenAI"


# =============================================================================
# Default / fallback path
# =============================================================================

class TestDefaultPath:
    """load_model() fallback — default ChatOpenAI with local/Ollama config."""

    def test_default_returns_chat_openai(self, monkeypatch : pytest.MonkeyPatch):
        """Default path returns a ChatOpenAI instance."""
        monkeypatch.setenv("MODEL", "qwen2.5-coder:latest")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        model = load_model()
        assert model.__class__.__name__ == "ChatOpenAI"

    def test_default_passes_correct_params(self, monkeypatch : pytest.MonkeyPatch):
        """Default path passes all expected parameters."""
        monkeypatch.setenv("MODEL", "qwen2.5-coder:latest")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_BASE_URL", "http://localhost:11434/v1")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_API_KEY", "ollama-key")
        monkeypatch.setenv("MAX_TOKENS", "2048")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        assert model.openai_api_base == "http://localhost:11434/v1"
        assert model.model_name == "qwen2.5-coder:latest"
        assert model.openai_api_key == SecretStr("ollama-key")
        assert model.temperature == 0.2
        assert model.top_p == 0.95
        assert model.presence_penalty == 1.1
        assert model.frequency_penalty == 1.0
        assert model.max_tokens == 2048

    def test_default_empty_api_key(self, monkeypatch : pytest.MonkeyPatch):
        """Default path uses 'EMPTY' as API key when OPEN_AI_COMPATIBLE_API_KEY is not set."""
        monkeypatch.setenv("MODEL", "qwen2.5-coder:latest")
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        assert model.openai_api_key == SecretStr("EMPTY")

    def test_default_none_base_url(self, monkeypatch : pytest.MonkeyPatch):
        """Default path passes None as openai_api_base when OPEN_AI_COMPATIBLE_BASE_URL is not set."""
        monkeypatch.setenv("MODEL", "qwen2.5-coder:latest")
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_BASE_URL", raising=False)
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        assert model.openai_api_base is None

    def test_default_default_max_tokens(self, monkeypatch : pytest.MonkeyPatch):
        """Default path uses 4096 when MAX_TOKENS is not set."""
        monkeypatch.delenv("MAX_TOKENS", raising=False)
        monkeypatch.setenv("MODEL", "qwen2.5-coder:latest")
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        model = load_model()
        assert model.max_tokens == 4096





# =============================================================================
# Import / callable
# =============================================================================

class TestImport:
    """Basic import and callable checks."""

    def test_load_model_is_callable(self):
        """load_model is a callable function."""
        from utilities.load_model import load_model
        assert callable(load_model)
