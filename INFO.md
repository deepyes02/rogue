# Rogue AI — Comprehensive Project Report

> **Generated:** 2026-05-22  
> **Project Root:** `/Users/deepesh/Desktop/github-projects/rogue-ai`  
> **Current Directory:** `agent-filesystem/` (empty sandbox)

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Directory Structure](#3-directory-structure)
4. [Source Files Breakdown](#4-source-files-breakdown)
5. [Dependencies](#5-dependencies)
6. [Configuration & Environment](#6-configuration--environment)
7. [Tests](#7-tests)
8. [Git History & Development Timeline](#8-git-history--development-timeline)
9. [Key Design Decisions](#9-key-design-decisions)
10. [Security Considerations](#10-security-considerations)
11. [Quick Start](#11-quick-start)

---

## 1. Project Overview

**Rogue AI** is an autonomous file management agent built with **LangGraph** and **LangChain**. It interprets natural language requests from users, generates Python code on the fly to fulfill those requests, executes the code in a sandboxed subprocess, and verifies the result — all in a self-correcting loop.

| Attribute | Value |
|---|---|
| **Name** | `rogue-ai` |
| **Version** | `0.1.0` |
| **Python** | `>=3.12` |
| **License** | Apache 2.0 |
| **Package Manager** | `uv` |
| **Total Files** | 19 (excluding ignored) |
| **Total Directories** | 7 |
| **Total Size** | ~935 KB (project), ~167 MB (with `.venv` + `uv.lock`) |
| **Git Commits** | 24 |
| **Author** | deepyes02 |

### Core Capabilities

- **Autonomous Code Generation** — Translates natural language into executable Python for file system operations.
- **Self-Correcting Loop** — Up to 3 retry attempts with LLM-driven failure analysis.
- **Secure Execution** — Code runs in temporary files via `subprocess` with 60-second timeout.
- **Intelligent Verification** — An LLM verifies output matches the original request.
- **Rich Terminal UI** — `terminal.py` provides a polished CLI experience with progress bars, syntax highlighting, and color-coded output.

---

## 2. Architecture

### State Graph (LangGraph)

The agent uses a `StateGraph` with four nodes in a cyclic flow:

```
┌──────────┐     ┌──────────┐     ┌──────────┐
│Generator │────▶│ Executor │────▶│ Verifier │
└──────────┘     └──────────┘     └────┬─────┘
      ▲                                │
      │        ┌──────────┐            │
      ├────────│ Retry?   │◀───────────┘
      │        │ (≤3x)    │
      │        └──────────┘
      │                               
      └──────────────────▶ ┌──────────┐
                           │Summarizer│
                           └──────────┘
```

#### Node Descriptions

| Node | File | Purpose |
|---|---|---|
| **`code_generator_node`** | `main.py:65` / `terminal.py:61` | Takes user request + optional failure context, invokes LLM to generate raw Python code |
| **`code_executor_node`** | `main.py:125` / `terminal.py:119` | Writes code to a temp `.py` file, runs via `subprocess`, captures stdout/stderr |
| **`verifier_node`** | `main.py:154` / `terminal.py:164` | Asks LLM to check if output matches the original request |
| **`summarizer_node`** | `main.py:186` / `terminal.py:217` | Produces final user-facing message (success or failure explanation) |

### Two Entry Points

The project has **two parallel implementations** of the same agent:

| File | Features |
|---|---|
| **`main.py`** | Minimal version — basic input prompt, no UI enhancements |
| **`terminal.py`** | Full-featured — Rich-based terminal UI, progress bars, syntax highlighting, dangerous-operation confirmation, color-coded output |

### Deep Agent Variants

Two additional agent harnesses use the `deepagents` library (a higher-level abstraction):

| File | Backend | Purpose |
|---|---|---|
| **`harness.py`** | `FilesystemBackend` (virtual mode) | Isolated file operations in `agent-filesystem/` directory |
| **`http-server.py`** | `LocalShellBackend` | HTTP server on port 8000 for VS Code extension integration |
| **`autonomous.py`** | `LocalShellBackend` | Interactive ReAct loop with live streaming observability |

---

## 3. Directory Structure

```
rogue-ai/
├── .agents/
│   └── skills/
│       └── rogue-ai-core/
│           └── SKILL.md              # Agent skill definition
├── agent-filesystem/                 # Sandbox directory (currently empty)
├── tests/
│   ├── myip.py                       # Fetch public IP test
│   ├── pdf_plumber.py                # PDF text extraction test
│   ├── text_splitter.py              # Text chunking test
│   ├── translate.py                  # OpenAI-based translation test
│   └── translate-gemini.py           # Gemini-based translation test
├── utilities/
│   ├── agent_ui.py                   # Rich terminal UI components
│   └── load_model.py                 # Multi-provider model loader
├── .env                              # Environment variables (gitignored)
├── .env.example                      # Environment template
├── .gitignore
├── .python-version                   # Python 3.12
├── LICENSE                           # Apache 2.0
├── README.md                         # Project documentation
├── autonomous.py                     # Deep agent interactive loop
├── harness.py                        # Deep agent with FilesystemBackend
├── http-server.py                    # HTTP server for VS Code extension
├── main.py                           # Minimal LangGraph agent
├── project_summary.txt               # Auto-generated project stats
├── pyproject.toml                    # Project config & dependencies
├── run.sh                            # Convenience run script
├── screenshot.png                    # Terminal screenshot
├── skills-lock.json                  # LangChain skills lockfile
├── terminal.py                       # Full-featured terminal agent
└── uv.lock                           # uv dependency lockfile
```

---

## 4. Source Files Breakdown

### `main.py` — Minimal Agent (8460 bytes)

The original LangGraph agent implementation. Key characteristics:

- **State:** `FileManagerState` TypedDict with fields for user request, generated code, execution output, verification results, and attempt tracking.
- **Code Execution:** Writes generated Python to a `tempfile.NamedTemporaryFile`, runs via `subprocess.run([sys.executable, temp_path], timeout=60)`, captures stdout/stderr.
- **Code Extraction:** Strips markdown code fences (` ```python `) via regex before execution.
- **Verification:** LLM-based — asks the model to check if output matches the request. Parses `SUCCESS: yes/no` and `MATCH: yes/no` from the response.
- **Retry Logic:** Up to 3 attempts. On failure, feeds previous code + output + verification back to the generator as context.
- **Output Truncation:** Caps at 15,000 characters to prevent token overflow.
- **Entry:** Simple `input()` prompt, no UI enhancements.

### `terminal.py` — Full-Featured Agent (17068 bytes)

Enhanced version of `main.py` with a polished terminal experience:

- **Rich UI:** Uses `AgentUI` class from `utilities/agent_ui.py` for banners, progress bars, syntax-highlighted code panels, verification tables, and color-coded output.
- **Dangerous Operation Confirmation:** Prompts user before destructive operations (delete, remove).
- **Better Error Handling:** Catches `subprocess.TimeoutExpired` and general exceptions separately.
- **Output Truncation:** 10,000 character limit with truncation notice.
- **Verification Table:** Displays operation success, match status, and issue details in a Rich table.
- **Progress Indicators:** Spinner + progress bar during code generation, execution, verification, and summarization.

### `harness.py` — Deep Agent (FilesystemBackend)

Uses the `deepagents` library instead of manual LangGraph nodes:

- **Backend:** `FilesystemBackend` with `virtual_mode=True`, sandboxed to `agent-filesystem/` directory.
- **Tools:** Includes `internet_search` via Tavily API.
- **System Prompt:** Guides the agent to use `write_todos` for planning multi-step tasks.
- **Checkpointing:** Uses `MemorySaver` for session persistence.
- **Output:** Prints agent response, todo list state, and filesystem tree after execution.

### `http-server.py` — HTTP Server (LocalShellBackend)

Exposes the agent as an HTTP API:

- **Backend:** `LocalShellBackend` sandboxed to `agent-filesystem/`.
- **Server:** Python `http.server.HTTPServer` on port 8000.
- **Endpoint:** `POST /runs` — accepts JSON payload with `input.messages[0].content`, returns agent response as JSON.
- **Purpose:** Designed for VS Code extension integration.

### `autonomous.py` — Interactive Deep Agent Loop

Interactive ReAct loop with live streaming:

- **Backend:** `LocalShellBackend` sandboxed to `~/Desktop/agent_sandbox`.
- **Streaming:** Uses `agent.stream()` with `stream_mode="updates"` for real-time observability of tool calls and agent thoughts.
- **Checkpointing:** `MemorySaver` for state persistence.
- **Output:** Prints tool calls, system outputs, agent thoughts, and final summary.

### `utilities/load_model.py` — Model Loader

Multi-provider LLM loader supporting:

| Provider | Env Variable | Model Prefix |
|---|---|---|
| **DeepSeek** | `DEEPSEEK_API_KEY` + `OPENAI_BASE_URL` | `deepseek-*` |
| **Google Gemini** | `GOOGLE_AI_STUDIO_KEY` | `gemini-*` |
| **OpenAI-compatible** (Ollama, vLLM, etc.) | `INFERENCE_API_URL` + `OPENAI_API_KEY` | Any other |

- Default model: `qwen2.5-coder:latest` (local via Ollama)
- Configurable via `MODEL` env variable
- Temperature: 0.2, Max Tokens: configurable (default 4096)

### `utilities/agent_ui.py` — Rich UI Components

Comprehensive terminal UI manager:

- **Banner:** Welcome panel with capabilities and warnings
- **Progress:** Spinner + progress bar + time elapsed
- **Code Display:** Syntax-highlighted Python with line numbers
- **Output Display:** Truncated execution output in styled panels
- **Verification Table:** Operation success, match status, issue details
- **Final Result:** Success/failure panels with attempt count
- **User Input:** Styled prompt with confirmation for dangerous operations

---

## 5. Dependencies

### Core Dependencies (from `pyproject.toml`)

| Package | Version | Purpose |
|---|---|---|
| `deepagents` | >=0.6.3 | High-level agent harness abstraction |
| `google-genai` | >=1.73.1 | Google Gemini SDK |
| `langchain` | >=1.2.17 | LLM framework |
| `langchain-core` | >=1.3.0 | Core LangChain abstractions |
| `langchain-google-genai` | >=4.2.2 | Google Gemini LangChain integration |
| `langchain-modal` | >=0.0.4 | Modal.com integration |
| `langchain-openai` | >=1.1.14 | OpenAI LangChain integration |
| `langchain-text-splitters` | >=1.1.2 | Text chunking utilities |
| `langgraph` | >=1.1.8 | State graph framework |
| `pdfplumber` | >=0.11.9 | PDF text extraction |
| `psutil` | >=7.2.2 | System information |
| `pydantic` | >=2.13.2 | Data validation |
| `pypdf` | >=6.10.2 | PDF processing |
| `python-dotenv` | >=1.2.2 | Environment variable loading |
| `rich` | >=15.0.0 | Terminal UI |
| `tavily-python` | >=0.7.24 | Web search API |

### LangChain Skills (from `skills-lock.json`)

10 skills loaded from `langchain-ai/langchain-skills`:

- `deep-agents-core`, `deep-agents-memory`, `deep-agents-orchestration`
- `framework-selection`, `langchain-dependencies`, `langchain-fundamentals`
- `langchain-middleware`, `langchain-rag`
- `langgraph-fundamentals`, `langgraph-human-in-the-loop`, `langgraph-persistence`
- `swarm`

---

## 6. Configuration & Environment

### Environment Variables (`.env.example`)

| Variable | Description | Default |
|---|---|---|
| `MODEL` | LLM model name | `deepseek-chat` |
| `OPENAI_BASE_URL` | API base URL | `https://api.deepseek.com/v1` |
| `DEEPSEEK_API_KEY` | DeepSeek API key | — |
| `MAX_TOKENS` | Max output tokens | `16384` |
| `INFERENCE_API_URL` | Local inference URL | (for Ollama/vLLM) |
| `OPENAI_API_KEY` | OpenAI API key | `EMPTY` |
| `GOOGLE_AI_STUDIO_KEY` | Google AI Studio key | — |
| `LANGSMITH_TRACING` | Enable LangSmith tracing | `true` |
| `LANGSMITH_ENDPOINT` | LangSmith endpoint | `https://api.smith.langchain.com` |
| `LANGSMITH_API_KEY` | LangSmith API key | — |
| `LANGSMITH_PROJECT` | LangSmith project name | — |
| `POSTGRES_DB` | Database name | `ai_agent` |
| `POSTGRES_USER` | Database user | `deepyes02` |
| `POSTGRES_PASSWORD` | Database password | `yeti` |
| `POSTGRESQL_URL` | Database connection URL | `postgresql://...` |
| `TAVITY_SEARCH_API_KEY` | Tavily search API key | — |

### `.gitignore`

Ignores: `__pycache__/`, `*.py[oc]`, `build/`, `dist/`, `wheels/`, `*.egg-info`, `.venv`, `.env`, `assets/intro.pdf`, `temp/*`, `agent-filesystem/`, `agent-filesystem/*`

### `.python-version`

Python 3.12

---

## 7. Tests

All test files are located in `tests/`:

| File | Description | Dependencies |
|---|---|---|
| `translate.py` | Translates English text to 6 languages (Japanese, Nepali, Hindi, Indonesian, Tagalog, Vietnamese) using OpenAI-compatible API | `langchain-openai` |
| `translate-gemini.py` | Same translation task using Google Gemini API with JSON-structured output | `google-genai` |
| `myip.py` | Fetches public IP address via `api.ipify.org` | `requests` |
| `text_splitter.py` | Demonstrates `RecursiveCharacterTextSplitter` for chunking PDF text | `langchain-text-splitters` |
| `pdf_plumber.py` | Extracts text from PDF using `pdfplumber` and saves to file | `pdfplumber` |

These are standalone scripts, not automated test suites (no pytest or unittest framework).

---

## 8. Git History & Development Timeline

**24 commits** by **deepyes02** over ~3 weeks (May 1 – May 21, 2026).

### Development Phases

#### Phase 1: Foundation (May 1)
- `0693b9d` — First commit
- `50872d2` — Fixed config files
- `bf5fa47` — Updated libraries for LangSmith integration
- `89edefb` — First agent written
- `5c39def` — First agent WIP, completed writing nodes
- `e1016d3` — **First agent complete**
- `8a82667` — Fixed false-positive verification (lowercase parsing fix)
- `e6cb734` — Added `psutil` dependency, system info gathering
- `654511b` — Refactored: moved scripts to `tests/`, renamed main file
- `83d0da4` — Output truncation, timeout increase, directory summary
- `b75fe44` — Agent generates HTML report from festival registration data
- `2b159a6` — Removed redundant analysis file

#### Phase 2: Documentation & UI (May 11)
- `3705985` — Added user input capability, updated README
- `a575207` — README updated with code preview
- `7e53967` — Quick start instructions
- `ff51f60` — License and warnings added
- `49c3e88` — README updated with more respectable warning
- `3f7ffdd` — **Terminal UI added via `terminal.py`** (WIP)

#### Phase 3: Deep Agents & Backends (May 21)
- `03d0a72` — Harness created
- `5f385c7` — LangChain skills added
- `55e6113` — Backend, filesystem added
- `4cea558` — Updated filesystem
- `e34a257` — **Introduced deep agent, updated README**

---

## 9. Key Design Decisions

### 1. Two Parallel Implementations
The project maintains both a minimal (`main.py`) and a full-featured (`terminal.py`) version of the same agent. This allows quick testing without UI overhead while providing a polished experience for end users.

### 2. Code Generation Over Tool Calling
Instead of defining individual tools for each file operation (create, delete, move, etc.), the agent generates arbitrary Python code. This provides maximum flexibility but introduces security risks (see Security Considerations).

### 3. Sandboxed Execution
Generated code runs in temporary files via `subprocess` with a 60-second timeout. The `agent-filesystem/` directory serves as a sandbox for the deep agent variants, preventing accidental modification of project files.

### 4. LLM-Based Verification
Rather than writing deterministic verification logic, the project uses the LLM itself to verify outputs. This is more flexible but can produce false positives/negatives (a known issue fixed in commit `8a82667`).

### 5. Multi-Provider Model Support
The `load_model.py` utility supports DeepSeek, Google Gemini, and any OpenAI-compatible endpoint (Ollama, vLLM, etc.), making the project provider-agnostic.

### 6. Deep Agents Abstraction
Later commits introduced the `deepagents` library, which replaces manual LangGraph node definitions with a higher-level ReAct loop. This simplifies the code but adds a dependency.

### 7. VS Code Extension Integration
The `http-server.py` file exposes the agent as an HTTP API, suggesting planned or existing VS Code extension integration.

---

## 10. Security Considerations

### Risks

| Risk | Severity | Mitigation |
|---|---|---|
| **Arbitrary code execution** | **Critical** | LLM-generated Python is executed directly via `subprocess`. A malicious prompt could delete files, exfiltrate data, or install malware. |
| **No input sanitization** | High | User input is passed directly to the LLM without sanitization. Prompt injection could override system instructions. |
| **No execution sandboxing** | High | Code runs with the same privileges as the user. No containerization, no seccomp, no resource limits beyond a 60-second timeout. |
| **API key exposure** | Medium | API keys are stored in `.env` (gitignored) but loaded into memory and passed to the LLM. |
| **Output truncation** | Low | Large outputs are truncated at 10k-15k characters, which could hide partial failures. |

### Existing Safeguards

- **Timeout:** 60-second `subprocess` timeout prevents runaway code.
- **Temp files:** Code is written to temporary files that are deleted after execution.
- **Sandbox directory:** Deep agent variants are confined to `agent-filesystem/`.
- **Dangerous operation confirmation:** `terminal.py` prompts before destructive operations.
- **Retry limit:** Maximum 3 attempts to prevent infinite loops.

### Recommendations

1. **Containerize execution** — Run generated code in a Docker container or gVisor sandbox.
2. **Add allowlist/blocklist** — Restrict which modules and system calls the generated code can use.
3. **Implement prompt injection detection** — Scan user input for known injection patterns.
4. **Add rate limiting** — Prevent abuse of the HTTP server endpoint.
5. **Audit logging** — Log all generated code and execution results for review.

---

## 11. Quick Start

### Prerequisites

- Python 3.12+
- `uv` package manager (or `pip`)
- An LLM provider (Ollama, DeepSeek, Gemini, or OpenAI-compatible)

### Setup

```bash
# Clone the repository
cd /Users/deepesh/Desktop/github-projects/rogue-ai

# Create virtual environment and install dependencies
uv sync

# Configure environment
cp .env.example .env
# Edit .env with your API keys and model preferences

# Run the minimal agent
uv run python main.py

# Run the full-featured terminal agent
uv run python terminal.py

# Run the deep agent harness
uv run python harness.py

# Start the HTTP server (for VS Code extension)
uv run python http-server.py
```

### Usage Examples

```bash
# Pipe a request to the terminal agent
echo "List all files in the current directory" | uv run terminal.py

# Interactive mode
uv run terminal.py
# Then type: "Create a directory called 'projects' and add a README.md"

# Via HTTP API
curl -X POST http://localhost:8000/runs \
  -H "Content-Type: application/json" \
  -d '{"input": {"messages": [{"content": "Show me the disk usage"}]}}'
```

---

## Appendix: `agent-filesystem/` Directory

The current working directory (`agent-filesystem/`) is intentionally empty. It serves as a **sandbox workspace** for the deep agent variants (`harness.py`, `http-server.py`) to perform file operations without affecting the project root. Files created by the agent during execution will appear here.
