# MEMORY.md — Project State & Session Log

> This file tracks the ongoing state, decisions, and history of the Rogue AI project.
> It serves as persistent memory for the Yeti agent across sessions.

---

## Project Identity

- **Project Name:** Rogue AI
- **Agent Name:** Yeti (エチ)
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
- Skills provide Yeti with specialized workflows across Deep Agents, LangChain, LangGraph, RAG, orchestration, persistence, and more.

---

## Recent Changes

### Tool Call Visibility Enhancement

The `main.py` streaming loop now displays tool calls made by the agent in real-time. After each message, any finalized tool calls are printed with their name and arguments:

```python
finalized = message.tool_calls.get()
if(finalized):
    for call in finalized:
        print(f"tool calls: {call.get('name')}, {call.get('args')}")
```

This gives the user visibility into what tools the agent is invoking during execution.

---