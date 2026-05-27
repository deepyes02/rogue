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

### Research Subagent (Tavily Web Search)

Added a dedicated `researcher` subagent to the Deep Agent harness with web search capability:

- **New file:** `utilities/search_tool.py` — A Tavily-powered `search_web` tool that queries the web with advanced search depth and returns up to 5 results with title, URL, and content snippets.
- **Modified:** `main.py` — Registered the `researcher` subagent in the `create_deep_agent()` call with a web research specialist system prompt and the `search_web` tool.
- The subagent is available for the main agent to delegate web research tasks to, keeping the main agent's context focused while the subagent handles lookups, documentation searches, and error resolution.

### Human-in-the-Loop (Interrupt Before Code Changes)

Added interrupt functionality that pauses before the agent makes any code changes:

- **Modified:** `main.py` — Added `interrupt_on={"write_file": True, "edit_file": True, "execute_command": True}` to `create_deep_agent()`.
- **Modified:** `main.py` — After each streaming loop, checks `agent.get_state(config)` for pending interrupts. If found, prompts the user to press Enter (approve) or type "reject" (cancel).
- **Import added:** `from langgraph.types import Command` for resuming execution after interrupt.
- The agent pauses before writing files, editing files, or executing shell commands — giving the user a chance to review and approve/reject each action.

---

## Environment & Config

- **Git remote:** Bitbucket (`git@bitbucket.org:tokuju/junior-software-developer.git`)
- **SSH key:** `~/.ssh/smilesgit` — run `ssh-add ~/.ssh/smilesgit` before pushing if key is not loaded.
- **Git commit attribution:** Local repo user is set to `Yeti (エチ)` / `yeti@rogue-ai.local` for commits made by the agent. Before pushing, restore to `deepesh` / `deepesh.dhakal@digitalwallet.co.jp` to keep the user's name on manual commits.

---