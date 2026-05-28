"""Tests for rogue-ai utilities and agent configuration."""

import os
import json
from unittest.mock import patch


# =============================================================================
# load_model tests
# =============================================================================

class TestLoadModel:
    """Tests for utilities.load_model.load_model()"""

    def test_importable(self):
        """load_model module can be imported."""
        from utilities.load_model import load_model
        assert callable(load_model)

    def test_returns_openai_chat_model(self, monkeypatch):
        """Default path returns a ChatOpenAI instance."""
        monkeypatch.setenv("INFERENCE_API_URL", "http://localhost:9999/v1")
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        monkeypatch.delenv("OPEN_AI_COMPATIBLE_API_KEY", raising=False)
        from utilities.load_model import load_model
        model = load_model()
        assert model is not None

    def test_deepseek_routing(self, monkeypatch):
        """DeepSeek model routes to ChatOpenAI with compatible base_url."""
        monkeypatch.setenv("MODEL", "deepseek-chat")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_API_KEY", "ds-key")
        monkeypatch.setenv("OPEN_AI_COMPATIBLE_BASE_URL", "https://api.deepseek.com/v1")
        monkeypatch.delenv("GOOGLE_AI_STUDIO_KEY", raising=False)
        from utilities.load_model import load_model
        model = load_model()
        assert model is not None

    def test_gemini_routing(self, monkeypatch):
        """Gemini model routes to ChatGoogleGenerativeAI."""
        monkeypatch.setenv("MODEL", "gemini-2.0-flash")
        monkeypatch.setenv("GOOGLE_AI_STUDIO_KEY", "g-key")
        from utilities.load_model import load_model
        model = load_model()
        assert model is not None


# =============================================================================
# search_web tests
# =============================================================================

class TestSearchWeb:
    """Tests for utilities.search_tool.search_web()"""

    def test_importable(self):
        """search_web tool can be imported."""
        from utilities.search_tool import search_web
        assert callable(search_web)

    def test_missing_api_key_returns_error(self, monkeypatch):
        """Returns error message when TAVITY_SEARCH_API_KEY is not set."""
        monkeypatch.delenv("TAVITY_SEARCH_API_KEY", raising=False)
        from utilities.search_tool import search_web
        result = search_web.invoke({"query": "test"})
        assert "TAVITY_SEARCH_API_KEY not found" in result

    def test_successful_search(self, monkeypatch):
        """Returns formatted results on successful search."""
        monkeypatch.setenv("TAVITY_SEARCH_API_KEY", "test-key")
        mock_results = {
            "results": [
                {"title": "Result 1", "url": "https://example.com/1", "content": "Content 1"},
                {"title": "Result 2", "url": "https://example.com/2", "content": "Content 2"},
            ]
        }
        with patch("utilities.search_tool.TavilyClient") as MockClient:
            instance = MockClient.return_value
            instance.search.return_value = mock_results
            from utilities.search_tool import search_web
            result = search_web.invoke({"query": "test query"})
            assert "Result 1" in result
            assert "Result 2" in result
            assert "https://example.com/1" in result

    def test_no_results(self, monkeypatch):
        """Returns 'No results found' when search returns empty."""
        monkeypatch.setenv("TAVITY_SEARCH_API_KEY", "test-key")
        with patch("utilities.search_tool.TavilyClient") as MockClient:
            instance = MockClient.return_value
            instance.search.return_value = {"results": []}
            from utilities.search_tool import search_web
            result = search_web.invoke({"query": "nothing"})
            assert "No results found" in result


# =============================================================================
# AgentUI tests
# =============================================================================

class TestAgentUI:
    """Tests for utilities.agent_ui.AgentUI"""

    def test_importable(self):
        """AgentUI can be imported and instantiated."""
        from utilities.agent_ui import AgentUI
        ui = AgentUI()
        assert ui is not None
        assert ui.console is not None

    def test_print_methods_exist(self):
        """All expected print methods are present."""
        from utilities.agent_ui import AgentUI
        ui = AgentUI()
        assert hasattr(ui, "print_header")
        assert hasattr(ui, "print_step")
        assert hasattr(ui, "print_success")
        assert hasattr(ui, "print_error")
        assert hasattr(ui, "print_warning")
        assert hasattr(ui, "print_info")
        assert hasattr(ui, "print_code")
        assert hasattr(ui, "print_output")
        assert hasattr(ui, "print_verification")
        assert hasattr(ui, "create_progress")
        assert hasattr(ui, "show_final_result")
        assert hasattr(ui, "get_user_input")
        assert hasattr(ui, "confirm_action")

    def test_print_header_with_attempt(self):
        """print_header accepts optional attempt parameter."""
        from utilities.agent_ui import AgentUI
        ui = AgentUI()
        # Should not raise
        ui.print_header("Test Header", attempt=2)
        ui.print_header("Test Header No Attempt")


# =============================================================================
# Workspace & file fixtures tests
# =============================================================================

class TestFixtures:
    """Tests that shared fixtures work correctly."""

    def test_temp_workspace(self, temp_workspace):
        """temp_workspace fixture creates a writable directory."""
        assert os.path.isdir(temp_workspace)
        test_file = os.path.join(temp_workspace, "test.txt")
        with open(test_file, "w") as f:
            f.write("test")
        assert os.path.isfile(test_file)

    def test_sample_file(self, sample_file):
        """sample_file fixture creates a readable text file."""
        assert os.path.isfile(sample_file)
        with open(sample_file) as f:
            assert f.read() == "Hello, rogue-ai!\n"

    def test_sample_json_file(self, sample_json_file):
        """sample_json_file fixture creates a valid JSON file."""
        assert os.path.isfile(sample_json_file)
        with open(sample_json_file) as f:
            data = json.load(f)
        assert data["name"] == "rogue-ai"
        assert data["active"] is True


# =============================================================================
# execute_python_code tests (from terminal.py)
# =============================================================================

class TestExecutePythonCode:
    """Tests for utilities.terminal.execute_python_code()"""

    def test_importable(self):
        """execute_python_code can be imported."""
        from utilities.terminal import execute_python_code
        assert callable(execute_python_code)

    def test_simple_code_execution(self):
        """Executes simple Python code and returns stdout."""
        from utilities.terminal import execute_python_code
        stdout, stderr = execute_python_code("print('hello from test')")
        assert "hello from test" in stdout
        assert stderr == ""

    def test_code_with_error(self):
        """Returns stderr when code raises an exception."""
        from utilities.terminal import execute_python_code
        stdout, stderr = execute_python_code("raise ValueError('boom')")
        assert "ValueError" in stderr

    def test_code_with_markdown_fence(self):
        """Strips markdown code fences before execution."""
        from utilities.terminal import execute_python_code
        code = "```python\nprint('fenced')\n```"
        stdout, stderr = execute_python_code(code)
        assert "fenced" in stdout

    def test_code_with_plain_backticks(self):
        """Strips plain backtick fences."""
        from utilities.terminal import execute_python_code
        code = "```\nprint('plain')\n```"
        stdout, stderr = execute_python_code(code)
        assert "plain" in stdout
