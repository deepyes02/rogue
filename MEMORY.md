# MEMORY.md — Project State & Session Log

> This file tracks the ongoing state, decisions, and history of the Rogue AI project.
> It serves as persistent memory for the Rogue agent across sessions.

---

## Project Identity

- **Project Name:** Rogue
- **Agent Name:** Rogue
- **Workspace:** `./`
- **Role:** Autonomous Operations Engineer
- **environment** `.venv/bin/activate`
- **main script** `uv run main.py`
- **config source** shell environment via `~/.zshenv` (NOT `.env`/dotenv)

---

## Fork Context & Direction (important)

- There is an **"office fork"** of Rogue that has evolved ahead of this copy.
- It has: **Textual TUI** and **more verbose output**.
- Its **engine is the same** (DeepAgents + LangGraph).
- Constraint: the office code **cannot be copied** — we must rebuild that state independently.
- Plan lives in **[ROADMAP.md](ROADMAP.md)**. Strategy = keep the engine, rebuild the presentation layer, decouple engine from UI via a typed event contract.
- Orphaned `rogue_ai/__pycache__/*.pyc` reveals the *target module names* (agent, cli, config, model, runner, server) — structural hint only, no code copied.

---

## Current State

### Key Files

| File | Description |
|------|-------------|
| `main.py` | Entry point: async agent loop (fail-fast env check, clean exit cleanup) |
| `ROADMAP.md` | Rebuild plan: engine extraction → Textual TUI → verbosity → HITL → sessions |
| `build.sh` | Compile → version → install to `~/Desktop/bin/rogue` |
| `utilities/load_model.py` | Model loader (DeepSeek, Gemini, OpenAI-compat, Ollama fallback) |
| `utilities/search_tool.py` | Tavily web search tool |
| `utilities/sqlite_store.py` | Async SQLite checkpointer + `close_checkpointer_sync()` |
| `utilities/agent_ui.py` | Rich terminal UI helpers |
| `utilities/terminal.py` | Standalone LangGraph file-manager agent |
| `tests/test_load_model.py` | 17 model-loader tests, all passing |

### Build & Packaging

- **`build.sh`** — compiles Rogue to a single binary, versions it, installs to `~/Desktop/bin`.
- **Install dir:** `~/Desktop/bin/rogue` (replaced on every `./build.sh` run).
- **PATH:** `~/Desktop/bin` is prepended to `PATH` in `~/.zshrc`, so `rogue` runs from any directory.
- **Tooling:** PyInstaller (`[dependency-groups].dev`), invoked via `.venv/bin/python -m PyInstaller` — NOT `uv run` (which strips system `PATH` and breaks PyInstaller's macOS `arch` resolution).
- **Version source:** `pyproject.toml` `version` field; overridable via `ROGUE_VERSION=1.0.1`.
- **Artifact:** `build/rogue-<version>.zip` (ignored by git).

### Env Config (2026 change)

- `python-dotenv` removed. All config is exported in `~/.zshenv` (auto-managed `# >>> rogue env >>>` block), so the frozen binary reads secrets/models from any working directory.
- `.env` and `.env.example` are deleted — `~/.zshenv` is the single source of truth.
- `main.py._validate_model_env()` fails fast with guidance if no provider key is set.

### Notable Repo Facts

- `main.py` `interrupt_on` flags are `False` (HITL gate disabled for dev mode).
- `rogue_ai/` contains only orphaned `__pycache__` (no source tracked).
- `.claude/settings.local.json` is untracked.
- **Exit bug (FIXED):** the hang-on-exit / `threading` "Exception ignored" was the aiosqlite non-daemon worker thread never being stopped. `run_agent_loop` now closes it in a `finally` via `close_checkpointer_sync()` (synchronous, cancellation-safe). Ctrl+C and EOF exit cleanly (returncode 0, empty stderr).

### Skills Directory

- **Path:** `.agents/skills/`
- **Status:** Populated — 15 skill modules available.
- Skills provide Rogue with specialized workflows across Deep Agents, LangChain, LangGraph, RAG, orchestration, persistence, and more.

---

## Linked Memory Files

- [Project Overview](.claude/projects/rogue-ai/memory/project-overview.md) — Full tech stack, file map, git config, run instructions
