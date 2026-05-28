"""Shared fixtures and configuration for rogue-ai tests."""

import os
import sys
import json
import tempfile
from unittest.mock import MagicMock, patch

import pytest

# Ensure project root is on sys.path for imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# =============================================================================
# Environment & config fixtures
# =============================================================================

@pytest.fixture(autouse=True)
def mock_env_vars(monkeypatch):
    """Set minimal env vars for all tests to avoid real API calls."""
    monkeypatch.setenv("MODEL", "test-model")
    monkeypatch.setenv("INFERENCE_API_URL", "http://localhost:9999/v1")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("MAX_TOKENS", "4096")
    monkeypatch.setenv("TAVITY_SEARCH_API_KEY", "test-tavily-key")


# =============================================================================
# Filesystem fixtures
# =============================================================================

@pytest.fixture
def temp_workspace():
    """Provide a temporary workspace directory that auto-cleans up."""
    with tempfile.TemporaryDirectory() as tmpdir:
        os.makedirs(os.path.join(tmpdir, "subdir"))
        os.makedirs(os.path.join(tmpdir, ".agents/skills"))
        yield tmpdir


@pytest.fixture
def sample_file(temp_workspace):
    """Create a sample text file in the temp workspace and return its path."""
    filepath = os.path.join(temp_workspace, "sample.txt")
    with open(filepath, "w") as f:
        f.write("Hello, rogue-ai!\n")
    return filepath


@pytest.fixture
def sample_json_file(temp_workspace):
    """Create a sample JSON file in the temp workspace."""
    filepath = os.path.join(temp_workspace, "config.json")
    data = {"name": "rogue-ai", "version": "0.1.0", "active": True}
    with open(filepath, "w") as f:
        json.dump(data, f)
    return filepath


# =============================================================================
# Mock model fixtures
# =============================================================================

@pytest.fixture
def mock_llm():
    """Return a MagicMock that simulates a LangChain chat model."""
    mock = MagicMock()
    mock.invoke.return_value.content = "Mock response"
    return mock


@pytest.fixture
def mock_llm_response():
    """Create a mock AIMessage-like response object."""
    from langchain_core.messages import AIMessage

    def _make(content: str = "Mock response", tool_calls: list | None = None):
        msg = AIMessage(content=content)
        if tool_calls:
            msg.tool_calls = tool_calls
        return msg

    return _make


# =============================================================================
# Mock search tool fixture
# =============================================================================

@pytest.fixture
def mock_search_tool():
    """Patch the search_web tool to return canned results."""
    with patch("utilities.search_tool.search_web") as mock:
        mock.return_value = "Mock search results for testing"
        yield mock


# =============================================================================
# Patch external dependencies for agent tests
# =============================================================================

@pytest.fixture(autouse=True)
def patch_tavily():
    """Prevent any real Tavily imports from hitting the network."""
    with patch.dict("sys.modules", {"tavily": MagicMock()}):
        yield
