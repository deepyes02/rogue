# ROADMAP.md — Rebuilding the Rogue UI Independently

> Goal: reach feature parity with the "office fork" (Textual TUI + more verbose
> output) **without copying any work code**. The engine (DeepAgents/LangGraph) is
> the same, so the strategy is to keep the engine and rebuild the presentation
> layer from first principles.

---

## 1. Guiding Principles

1. **Same engine, new face.** DeepAgents + LangGraph orchestration, model
   dispatch, shell sandbox, SQLite checkpointer, skills, and the researcher
   subagent stay as-is.
2. **Decouple engine from presentation.** Today `main.py` mixes agent logic with
   `print()`. The engine must emit *typed events*; the UI consumes them.
   This is what makes Textual (and future frontends) pluggable.
3. **Build independently.** No work source is copied. We infer *structure* only
   (e.g. the orphaned `rogue_ai/__pycache__` tells us the target module names:
   `agent`, `cli`, `config`, `model`, `runner`, `server`) and implement from scratch.
4. **Incremental and always-green.** Each phase ships a runnable, tested slice.

---

## 2. Current vs Target

| Axis | Current (`main.py`) | Target |
|------|--------------------|--------|
| UI framework | raw `print()` + Rich helpers (`agent_ui.py`) | **Textual** app (widgets, tabs, CSS) |
| Verbosity | streaming text + tool names only | rich panels, timing, token usage, debug/state tabs |
| Engine coupling | engine + UI mixed in one loop | engine emits events, UI renders |
| Package layout | flat `main.py` + `utilities/` | `rogue_ai/` package (agent/config/model/runner/cli/server + `ui/`) |
| HITL interrupts | raw `input()` (currently toggled off) | Textual modal approve/reject |
| Sessions | hardcoded thread id | session selector over SQLite checkpointer |

---

## 3. Target Architecture

```
rogue_ai/
├── __init__.py
├── config.py       # pydantic-settings Settings (env → typed config)
├── model.py        # load_model() — multi-provider dispatch (ported logic)
├── agent.py        # build_agent() — pure wiring, no I/O
├── runner.py       # Runner: async event generator + checkpointer + interrupts
├── events.py       # typed event dataclasses (the engine/UI contract)
├── cli.py          # entry point: chooses TUI or headless console
├── server.py       # optional future: HTTP/MCP serving of the engine
└── ui/
    ├── __init__.py
    ├── app.py      # RogueApp(Textual App)
    ├── theme.css   # Textual styles
    └── widgets/
        ├── message_log.py
        ├── tool_call_panel.py
        ├── subagent_panel.py
        ├── status_bar.py
        └── state_inspector.py
```

### Event contract (engine → UI)

The `Runner` yields one of these, and *any* UI consumes them:

- `MessageStartEvent` / `MessageDeltaEvent(text)` / `MessageEndEvent`
- `ToolCallStartEvent(name, input)` / `ToolCallDeltaEvent(text)` / `ToolCallEndEvent(output, error)`
- `SubagentStartEvent(name)` / `SubagentStatusEvent(status)` / `SubagentEndEvent(error)`
- `StateEvent(kind)` — e.g. `paused`, `resumed`, `checkpointed`
- `ErrorEvent(message, traceback)`

No UI code (no `print`, no Textual imports) lives inside the engine.

---

## 4. Phased Plan

### Phase 0 — Extract the engine (foundation)
**Why:** everything else depends on a clean runner/event layer.

- Create `rogue_ai/` package.
- `config.py`: `pydantic-settings` `Settings` model (model name, keys, base URL,
  max tokens, skills dir, memory file, db path).
- `model.py`: port `load_model()` dispatch (DeepSeek / Gemini / OpenAI-compat /
  Ollama fallback) into `build_model(settings)`.
- `agent.py`: `build_agent(model, settings)` — the `create_deep_agent(...)` wiring
  (system prompt, `LocalShellBackend`, skills, memory, subagents, interrupts).
- `runner.py`: `Runner.run(user_input, thread_id)` async generator that:
  - invokes `astream_events(..., version="v3")`,
  - consumes message/tool/subagent projections,
  - yields `events.*` dataclasses,
  - handles the interrupt/resume loop via a resume callback/queue.
- `events.py`: the dataclasses above.
- Keep `main.py` working as a thin shim (console consumer) so nothing regresses.

**Done when:** `main.py` runs through the new runner with identical behavior, and
`pytest` stays green (reuse existing `test_load_model.py`, add runner tests with a
mock model).

---

### Phase 1 — Textual app skeleton
- Add `textual` (pin latest stable) to `pyproject.toml`.
- `ui/app.py`: `RogueApp(App)` with `Header`, `Footer`, an `Input` for the prompt,
  and a main `RichLog` for messages.
- `ui/theme.css`: initial layout/colors.
- `cli.py`: `--tui` launches the app; `--headless` keeps the console consumer.
- **Done when:** app boots, accepts input, prints a static echo (engine not wired yet).

---

### Phase 2 — Stream into Textual
- Bridge `Runner` events into Textual via an async worker / message queue
  (`App.run_worker`, `post_message`, `call_from_thread`).
- `message_log.py`: token-by-token streaming.
- `tool_call_panel.py`: tool name, input, and output deltas with syntax highlighting.
- `subagent_panel.py`: subagent status + inner stream.
- **Done when:** a full agent run renders live in the TUI with no `print()`.

---

### Phase 3 — Verbosity & observability
- `TabbedContent`: **Chat / Tools / Subagents / Debug / State**.
- Tools tab: `DataTable` (name, status, duration) + expandable I/O.
- Status bar: token usage, wall-clock, current phase (planning/executing/verifying).
- Debug tab: leveled `RichLog` (info/debug/error) with traceback viewer.
- State tab: checkpoint history from SQLite (thread, step, metadata).
- **Done when:** the TUI exposes far more detail than the console without extra
  engine changes (verbosity comes from richer event metadata).

---

### Phase 4 — Human-in-the-loop UI
- Re-enable `interrupt_on` (currently `False`) behind the TUI.
- Render approval as a Textual modal: **Approve / Reject** buttons + diff preview.
- Feed the decision back into the runner's resume queue.
- **Done when:** destructive/execute actions pause for a button-click approval.

---

### Phase 5 — Sessions & history
- Session selector: list threads from the SQLite checkpointer, create/resume.
- Time-travel: load a checkpoint and continue.
- Replace the hardcoded `thread_id`.

---

### Phase 6 — Packaging & hardening
- `pyproject.toml`: `[project.scripts] rogue = "rogue_ai.cli:main"`.
- `server.py`: optional HTTP/MCP interface exposing the same engine (stretch).
- 100% test coverage (target the `pytest-coverage` skill workflow).
- Update `README.md` (TUI usage, screenshots) and `MEMORY.md`.

---

## 5. Dependencies to Add

| Package | Purpose |
|---------|---------|
| `textual` (latest stable) | TUI framework |
| `pydantic-settings` | typed env/config |
| (optional) `textual-dev` | `textual run` live-reload for development |

---

## 6. Definition of Done (overall)

- [ ] `rogue_ai/` package is the single source of engine truth.
- [ ] Both `--tui` and `--headless` run the **same** engine.
- [ ] Textual UI: streaming chat, tool/subagent panels, debug + state tabs,
      token/time metrics, modal HITL approval.
- [ ] Sessions resume across restarts via checkpointer.
- [ ] Full test coverage; no work code was copied.

---

## 7. Next Action

Start **Phase 0** (engine extraction). It is the highest-leverage step and can be
done entirely offline without any UI work.
