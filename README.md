# Rogue AI — Autonomous Terminal Agent

Rogue is a Python-based autonomous agent that runs directly in the terminal. It interprets natural language instructions into executable actions — writing code, running shell commands, managing files, searching the web, and interacting with Git. It processes each request through a plan → execute → verify loop with real-time streaming observability.

## Architecture

```
User Input  →  DeepAgent (LangGraph)  →  Concurrent Stream Consumers
                   │                          ├─ Messages
                   ├─ LocalShellBackend       ├─ Tool Calls
                   ├─ Skills Directory         └─ Subagents
                   ├─ SQLite Checkpointer
                   └─ Subagents (researcher, ...)
```

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Agent framework | [DeepAgents](https://github.com/langchain-ai/deepagents) + LangGraph | Orchestration, tool calling, subagents |
| Model layer | LangChain (`ChatOpenAI`, `ChatGoogleGenerativeAI`) | Multi-provider LLM dispatch |
| Shell sandbox | `LocalShellBackend` | Confines all shell/file operations to workspace root |
| Persistence | `AsyncSqliteSaver` (aiosqlite) | Survives restarts, stores agent state |
| Web search | Tavily API | Researcher subagent for live information |
| Streaming | `AsyncGraphRunStream` (v3 protocol) | Real-time interleaved output (messages, tools, subagents) |
| CLI | `rich` | Syntax-highlighted output, progress bars, formatted panels |

## Getting Started

### Prerequisites

- **Python ≥ 3.12** (managed via `.python-version`)
- **[uv](https://docs.astral.sh/uv/)** — fast Python package manager and runner
- An API key from one of the supported providers (see below)

### 1. Clone and install

```bash
git clone <repo-url> rogue-ai
cd rogue-ai
uv sync
```

`uv sync` reads `pyproject.toml` and `uv.lock`, creates a virtual environment, and installs all pinned dependencies.

### 2. Configure environment

Rogue reads configuration from the shell environment (exported in `~/.zshenv`),
not from a `.env` file. This keeps the compiled binary working from any directory.

Open `~/.zshenv` and add the required exports. At minimum you need a model
provider:

```sh
# Provider: choose one of the supported combinations below
export OPEN_AI_COMPATIBLE_BASE_URL="https://api.deepseek.com/v1"
export OPEN_AI_COMPATIBLE_API_KEY="sk-xxx"
export MODEL="deepseek-chat"
export MAX_TOKENS="16384"

# Optional: web search (get a free key at https://tavily.com)
export TAVITY_SEARCH_API_KEY="tvly-dev-xxxx"

# Optional: observability via LangSmith
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY="ls__xxx"
export LANGSMITH_PROJECT="rogue-ai"
```

Then reload the shell: `exec zsh` (or open a new terminal).

### 3. Run

```bash
uv run main.py
```

You'll see the agent boot and drop into an interactive prompt:

```
============================================================
🚀 Venomous autonomous yeti firing up... /Users/deepesh/Desktop/rogue-ai/
============================================================

➡
```

Type a natural language request and the agent will plan, execute, and verify it.

### Supported Model Providers

| Provider | `OPEN_AI_COMPATIBLE_BASE_URL` | `MODEL` | Notes |
|----------|-------------------------------|---------|-------|
| **OpenAI** | `https://api.openai.com/v1` | `gpt-4o` | Requires `OPEN_AI_COMPATIBLE_API_KEY` |
| **DeepSeek** | `https://api.deepseek.com/v1` | `deepseek-chat` | Triggers DeepSeek-specific path |
| **Google Gemini** | — | `gemini-2.0-flash` | Requires `GOOGLE_AI_STUDIO_KEY` (not OpenAI-compatible) |
| **Qwen (DashScope)** | `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` | `qwen-max` | Requires `OPEN_AI_COMPATIBLE_API_KEY` |
| **Ollama (local)** | `http://localhost:11434/v1` | `llama3` or `qwen2.5-coder:latest` | Requires `OPEN_AI_COMPATIBLE_API_KEY` (can be any value, e.g. `ollama`) |

The model loader in [`utilities/load_model.py`](utilities/load_model.py) dispatches to the correct LangChain class based on the `MODEL` prefix and available environment variables.

## Features

### Human-in-the-Loop Approval

The agent pauses before executing shell commands, writing files, or editing files. Each write/execute operation requires explicit approval:

```
⚠️  Agent is waiting for your approval before making changes.
   Press [Enter] to approve, or type 'reject' to cancel:
✅ Change approved.
```

Interrupts are configured in [`main.py`](main.py) via `interrupt_on={"write_file": True, "edit_file": True, "execute_command": True}`.

### Specialized Subagents

The agent can delegate to subagents for specific tasks. The built-in `researcher` subagent uses Tavily to search the web:

```
➡ search for today's top AI news
# The agent spawns a researcher subagent with Tavily search
```

Subagents are defined in [`main.py`](main.py) as a list of `{name, description, system_prompt, tools}` configurations.

### On-Demand Skills

Skills live in `.agents/skills/` and are loaded by the agent at runtime. When a task requires domain knowledge (e.g., React patterns, LangChain idioms, FastAPI conventions), the agent reads the relevant skill file before writing code.

### Git Operations

The agent can stage, commit, and push changes — it temporarily switches the local Git config to its own identity before committing, then restores the user's config afterward.

### Workspace Sandboxing

All shell commands and file operations are confined to the project root directory via `LocalShellBackend(root_dir=workspace_dir, virtual_mode=False)`. The agent's system prompt explicitly instructs it to operate only within this boundary.

## Stream Architecture

The main loop in [`main.py`](main.py) uses LangGraph's v3 streaming protocol (`AsyncGraphRunStream`) with three concurrent consumers:

| Stream | Contents |
|--------|----------|
| `stream.messages` | Agent thinking and response text, streamed token-by-token |
| `stream.tool_calls` | Tool name, input, and output deltas for each invocation |
| `stream.subagents` | Subagent status, their inner messages and tool calls |

All three streams interleave in real time via `asyncio.TaskGroup`, giving full observability into the agent's internal reasoning, tool usage, and delegated work.

## Project Structure

```
rogue-ai/
├── main.py                  # Entry point: async agent loop with streaming
├── pyproject.toml           # Dependencies and tool config (pytest, coverage)
├── build.sh                 # Compile + version + install to ~/Desktop/bin
├── utilities/
│   ├── load_model.py        # Multi-provider LLM factory
│   ├── search_tool.py       # Tavily web search tool
│   ├── sqlite_store.py      # Async SQLite checkpointer singleton
│   ├── agent_ui.py          # Rich terminal UI helpers
│   └── terminal.py          # Standalone LangGraph file-manager agent
├── .agents/skills/          # On-demand skill files loaded at runtime
├── .claude/skills/          # Claude Code integration skills (GitNexus)
├── tests/
│   └── test_load_model.py   # load_model() tests (DeepSeek, Gemini, fallback)
└── MEMORY.md                # Agent persistent memory
```

## Development

### Run tests

```bash
uv run pytest
```

Tests use `pytest` with `monkeypatch` for environment isolation. Coverage configuration is in `pyproject.toml` under `[tool.coverage.run]`.

### Run the standalone file-manager agent

An alternative LangGraph-based agent (generator → executor → verifier → summarizer with retry logic) is available at [`utilities/terminal.py`](utilities/terminal.py):

```bash
uv run utilities/terminal.py
```

This agent generates Python code for file operations, executes it, verifies the output against the request, and retries up to 3 times if verification fails.

**Venomous Autonomous エチ**