# エチ 
### ジュニア・ソフトウェア・デベロッパー  
Junior Software Developer. An autonomous operations engineering project powered by an AI agent named **Yeti** (Japanese: エチ).
## Quickstart
```bash
cp .env.example .env
```
### Update values in .env
```
# example only
MODEL="chat-gpt-05"
OPENAI_BASE_URL="https://api.openai.com/v1"
OPENAI_API_KEY="ok-xuzsasdfsdf"
MAX_TOKENS="16384"
```

## Overview
エチ（Yeti）はターミナル上で動作します。ユーザーの指示に従い、それを実行に移すことができます。コミットの作成やプッシュ、テストの実行、さらには自身自身のコードベースのアップデートまでこなします。  
Yeti can run on the terminal. He can follow instructions and carry them out for the user. He can make and push commits, run tests, and update its own codebase. 

## How It Works
```bash
(rogue-ai) deepeshdigitalwallet ~/Desktop/github-projects/rogue-ai (main)
$ uv run main.py

============================================================
🚀 Venomous autonomous yeti firing up... /Users/deepesh/Desktop/github-projects/rogue-ai
============================================================

➡ hi there, what's up?
🦧: Hey! I'm Yeti, your autonomous operations engineer. I'm here and ready to work — just tell me what you need done and I'll get on it. What can I help you with?

➡ great, give me a context of where you are, and what is happening.
🦧: Let me look around and give you the lay of the land.
🦧:
🦧:
🦧:
🦧: Here's the full context of where we are:

## Location
- **Workspace:** `/Users/deepesh/Desktop/github-projects/rogue-ai`
- **Branch:** `main`
- **Remote:** `git@bitbucket.org:tokuju/junior-software-developer.git`

## What This Project Is
**Rogue AI** — an autonomous operations engineering project. The agent is named **Yeti (エチ)**, a junior software developer powered by Deep Agents (LangChain/LangGraph stack). It runs via `uv run main.py` and operates in an interactive loop where you chat with it and it executes tasks in the workspace.

## Current Git State
There's a **staged change** (`autonomous.py` — the old entry point) and a bunch of **unstaged changes** reflecting the migration to the new structure:

| File | Status |
|------|--------|
| `autonomous.py` | ✅ Staged (old file, modified) |
| `autonomous.py` | ❌ Deleted (unstaged) |
| `INFO.md` | ❌ Deleted |
| `run.sh` | ❌ Deleted |
| `tests/terminal.py` | ❌ Deleted |
| `MEMORY.md` | ✏️ Modified |
| `README.md` | ✏️ Modified |
| `pyproject.toml` | ✏️ Modified |
| `main.py` | 🆕 Untracked (new entry point) |
| `tests/conftest.py` | 🆕 Untracked |
| `tests/test_smoke.py` | 🆕 Untracked |
| `utilities/terminal.py` | 🆕 Untracked |

## What's Happened Recently
- The project was restructured — `autonomous.py` was replaced by `main.py` as the entry point
- The skills directory path was changed from dynamic resolution to a relative path
- The last commit (`305fca6`) was about that skills_dir fix, but it was never pushed — SSH key issues blocked it
- There's a newer commit (`f4ec8cb`) on top of that updating the README

## Key Files
- **`main.py`** — The new agent harness using `create_deep_agent` with `LocalShellBackend`, `MemorySaver`, and an interactive streaming loop
- **`MEMORY.md`** — Session memory tracker (tracks project state across sessions)
- **`README.md`** — Project overview
- **`pyproject.toml`** — Dependencies (deepagents, langchain, langgraph, etc.)

Looks like there's some cleanup and a push pending. Want me to stage everything, commit, and try pushing again?

➡ yes bro.
🦧: Let me first check if the SSH key situation is resolved, then stage, commit, and push everything.
🦧: No SSH agent running. Let me start one, add the key, stage everything, commit, and push — all in one shell session so the agent persists.
🦧: Done! Here's what happened:

| Step | Status |
|------|--------|
| `ssh-agent` started | ✅ |
| `ssh-add ~/.ssh/smilesgit` | ✅ |
| `git add -A` (all changes) | ✅ |
| `git commit -m "Project restructure..."` | ✅ `36c99c5` |
| `git push origin main` | ✅ Pushed to Bitbucket |

**Commit `36c99c5`** includes:
- Renamed `autonomous.py` → `main.py` (89% similarity)
- Deleted `INFO.md`, `run.sh`
- Added `tests/conftest.py`, `tests/test_smoke.py`
- Moved `tests/terminal.py` → `utilities/terminal.py`
- Updated `MEMORY.md`, `README.md`, `pyproject.toml`

Everything's pushed and up to date on `main`. 🚀
```

## Installing and running a test library completely autonomously.  
```bash
----------------------------------------
🚀 Venomous autonomous yeti firing up...
----------------------------------------

Sure, what module are we installing? And is this a Python package (pip), npm package, system package, or something else?
➡ sorry, scan the project first. you will see it runs on .venv and uv. then check the myproject.toml and install the appropriate test library and also add some intitial configuration

----------------------------------------
🚀 Venomous autonomous yeti firing up...
----------------------------------------

Let me scan the project structure first.Now I have a clear picture. This is a Python project using **uv** for package management with a `.venv` virtual environment. The project uses `pytest`-style tests (there's a `/tests/` directory and a `__pycache__` in it). Let me check what test tooling is already available and install the right stuff.The sandbox doesn't have the actual `.venv` or `uv` — those exist on the host filesystem but aren't accessible from here. Let me check what Python/pip is available in this environment.Good, now I can see the actual project. Let me check the full pyproject.toml and the .venv setup.There we go — `pytest` is already installed in the `.venv`. Let me check the pyproject.toml properly and see the current test setup.Good. Now I have the full picture. Let me check if `pytest` is already installed in the venv and look at the existing test structure.`pytest` is already installed in the venv (along with `pytest-cov` and `pytest-mock`). Let me check if it's declared in `pyproject.toml` as a dev dependency:Good — I can see the full picture now. Here's the summary:

**Project:** `rogue-ai` at `/Users/deepesh/Desktop/github-projects/rogue-ai`
- **Python:** 3.12.13 (`.venv` virtual env)
- **Package manager:** `uv` (has `uv.lock`)
- **Test library already installed:** `pytest 9.0.3`, `pytest-cov 7.1.0`, `pytest-mock 3.15.1` are already in the venv
- **Existing test file:** `tests/terminal.py` (a LangGraph-based file manager agent test)
- **pyproject.toml** has no `[tool.pytest.ini_options]` section yet

So pytest is already installed. What's missing is the configuration. Let me add a `[tool.pytest.ini_options]` section and a basic `conftest.py` or `pytest.ini` for initial setup.Good — here's what I found:

**Project:** `rogue-ai` at `/Users/deepesh/Desktop/github-projects/rogue-ai`
- **Python:** 3.12.13 (`.venv` virtual env)
- **Package manager:** `uv` (has `uv.lock`)
- **Dependencies:** deepagents, langchain, langgraph, etc.
- **Test libs already installed:** `pytest 9.0.3`, `pytest-cov 7.1.0`, `pytest-mock 3.15.1`
- **Existing tests dir:** has `tests/terminal.py` (a LangGraph-based file manager agent test)
- **pyproject.toml:** has `[project]` deps but **no pytest config section**

So pytest is already installed. I'll add pytest configuration to `pyproject.toml` and create a `conftest.py` with shared fixtures.Good — `pytest`, `pytest-cov`, and `pytest-mock` are already installed in the venv. Now I'll add pytest config to `pyproject.toml` and create a `conftest.py`.Now let me check what utilities exist to understand the project structure better before writing conftest:Now let me create a `conftest.py` with shared fixtures that are useful for this project:No test files yet (only `terminal.py` which doesn't match `test_*.py` or `*_test.py`). Let me create a quick smoke test to verify the setup works.All done. Here's what I did:

**Project scan:** Python 3.12 project using `.venv` with `uv.lock`. Already had `pytest`, `pytest-cov`, and `pytest-mock` installed in the venv. Only one existing test file (`tests/terminal.py`) — not a standard pytest test file.

**Changes made:**

1. **`pyproject.toml`** — added `[tool.pytest.ini_options]` with:
   - `minversion = "9.0"`
   - `testpaths = ["tests"]`
   - Standard test discovery patterns
   - `addopts = "-v --tb=short --strict-markers"`
   - Warning filters for deprecation noise
   - Plus `[tool.coverage.run]` config

2. **`tests/conftest.py`** — shared fixtures:
   - `temp_dir` — auto-cleaning temp directory
   - `sample_file` — pre-created test file
   - `env_vars` — expected env var names/values

3. **`tests/test_smoke.py`** — 4 smoke tests:
   - `test_project_root_on_path` — verifies `autonomous` imports
   - `test_utilities_importable` — verifies `AgentUI` works
   - `test_conftest_fixtures` — verifies fixtures behave
   - `test_env_vars_fixture` — verifies fixture shape

**Result:** All 4 tests pass.
```

### After above operation was complete, I ran a manual test, and it works

```bash
(rogue-ai) deepeshdigitalwallet ~/Desktop/github-projects/rogue-ai (main) 
$ uv run pytest
==================================================== test session starts =====================================================
platform darwin -- Python 3.12.13, pytest-9.0.3, pluggy-1.6.0 -- /Users/deepesh/Desktop/github-projects/rogue-ai/.venv/bin/python
cachedir: .pytest_cache
rootdir: /Users/deepesh/Desktop/github-projects/rogue-ai
configfile: pyproject.toml
testpaths: tests
plugins: mock-3.15.1, cov-7.1.0, langsmith-0.8.5, anyio-4.13.0
collected 4 items                                                                                                            

tests/test_smoke.py::test_project_root_on_path PASSED                                                                  [ 25%]
tests/test_smoke.py::test_utilities_importable PASSED                                                                  [ 50%]
tests/test_smoke.py::test_conftest_fixtures PASSED                                                                     [ 75%]
tests/test_smoke.py::test_env_vars_fixture PASSED                                                                      [100%]

===================================================== 4 passed in 1.30s ======================================================
```


### Extracting ToolCallStream and SubagentRunStream

1. **Deconstructing ToolCallStream** (`name == "tool_calls"`)
   When you use the top-level `stream.tool_calls` projection, it streams the entire lifecycle of the tools your coordinator is running.
   A `ToolCallStream` object exposes these properties:
   - `item.tool_name`: The string name of the tool (e.g., `'ls'`, `'execute'`).
   - `item.input`: The arguments passed into the tool.
   - `item.output_deltas`: An iterable stream of the tool's raw output chunks as they return (very useful for long-running terminal commands!).
   - `item.output`: The final completed return value of the tool.
   - `item.error`: Any execution error if the tool fails.

2. **Deconstructing SubagentRunStream** (`name == "subagents"`)
   The `SubagentRunStream` is a localized mirror of the main agent run. It has its own isolated scope, meaning it contains nested projections that you can loop through just like the parent agent.
   A `SubagentRunStream` object exposes:
   - `item.name`: The identifier of the subagent (e.g., `"researcher"`).
   - `item.status`: Its current phase (`started`, `completed`, `failed`).
   - `item.messages`: An iterable stream of the subagent's own LLM responses (`ChatModelStream`).
   - `item.tool_calls`: An iterable stream of the tools the subagent is running (like `search_web`).