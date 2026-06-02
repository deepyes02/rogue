# MEMORY.md — Project State & Session Log

> This file tracks the ongoing state, decisions, and history of the Rogue AI project.
> It serves as persistent memory for the Rogue agent across sessions.

---

## Project Identity

- **Project Name:** Rogue
- **Agent Name:** Rogue
- **Workspace:** `./`
- **Role:** Autonomous Operations Engineer
- **environment** .venv/bin/activate
- **main script** `uv run main.py`

---

## Current State

### Files in Workspace

| File | Status | Description |
|------|--------|-------------|
| `README.md` | ✅ Created | Project overview, philosophy, structure |
| `MEMORY.md` | ✅ Created | This file — session memory and state |
| `main.py` | ✅ Created | Main entry point / agent orchestration file |
| `utilities/load_model.py` | ✅ Created | Model loader (OpenAI, Gemini, DeepSeek) |
| `utilities/terminal.py` | ✅ Created | Terminal utilities |
| `tests/conftest.py` | ✅ Created | Pytest configuration |
| `tests/test_smoke.py` | ✅ Created | Smoke tests |

### Skills Directory

- **Path:** `.agents/skills/`
- **Status:** Populated — 13 skill modules available.
- Skills provide Rogue with specialized workflows across Deep Agents, LangChain, LangGraph, RAG, orchestration, persistence, and more.


## Linked Memory Files

- [Project Overview](.claude/projects/rogue-ai/memory/project-overview.md) — Full tech stack, file map, git config, run instructions
