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

### Post-Interrupt Resume Uses Streaming (Not Invoke)

The post-interrupt resume flow was changed from `agent.invoke(Command(resume=...))` to `agent.stream_events(Command(resume=...), version="v3")` with the same `.interleave("messages", "tool_calls", "subagents")` pattern as the main loop. This ensures token deltas, tool calls, and subagent activity are printed in real-time after approval/rejection, rather than being hidden by a blocking invoke.

---

## Environment & Config

- **Git remote:** Bitbucket (`git@bitbucket.org:tokuju/junior-software-developer.git`)
- **Git commit attribution:** Set repo user to: `Yeti (エチ)` / `yeti@rogue-ai.local` for commits made by you. 
- **Pushing code** Ask beforehand, use `~/.ssh/smilesgit` — run `ssh-add ~/.ssh/smilesgit` before pushing if key is not loaded.
- Restore git to `deepesh` / `deepesh.dhakal@digitalwallet.co.jp` to keep the user's name on manual commits.

---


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
