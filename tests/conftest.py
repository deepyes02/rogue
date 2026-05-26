"""Shared fixtures and configuration for rogue-ai tests."""

import os
import sys
import tempfile
import pytest

# Ensure project root is on sys.path for imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


@pytest.fixture
def temp_dir():
    """Provide a temporary directory that cleans up after the test."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_file(temp_dir):
    """Create a sample text file in a temp dir and return its path."""
    filepath = os.path.join(temp_dir, "sample.txt")
    with open(filepath, "w") as f:
        f.write("Hello, rogue-ai!\n")
    return filepath


@pytest.fixture
def env_vars():
    """Return a dict of expected environment variable names used by the project."""
    return {
        "MODEL": "qwen2.5-coder:latest",
        "INFERENCE_API_URL": "http://localhost:11434/v1",
        "OPENAI_API_KEY": "",
        "MAX_TOKENS": "4096",
    }
