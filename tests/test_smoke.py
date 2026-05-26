"""Smoke tests for rogue-ai project setup."""

import os
import sys


def test_project_root_on_path():
    """Verify the project root is importable."""
    import autonomous  # noqa: F401
    assert True


def test_utilities_importable():
    """Verify utility modules can be imported."""
    from utilities.agent_ui import AgentUI
    ui = AgentUI()
    assert ui is not None


def test_conftest_fixtures(temp_dir, sample_file):
    """Verify shared fixtures work."""
    assert os.path.isdir(temp_dir)
    assert os.path.isfile(sample_file)
    with open(sample_file) as f:
        assert f.read() == "Hello, rogue-ai!\n"


def test_env_vars_fixture(env_vars):
    """Verify env_vars fixture returns expected keys."""
    assert "MODEL" in env_vars
    assert "INFERENCE_API_URL" in env_vars
