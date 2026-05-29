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

## Environment & Config

- **Git remote:** Bitbucket (`git@bitbucket.org:tokuju/junior-software-developer.git`)
- **Git commit attribution:** Set repo user to: `Yeti (エチ)` / `yeti@rogue-ai.local` for commits made by you. 
- **Pushing code** Ask beforehand, use `~/.ssh/smilesgit` — run `ssh-add ~/.ssh/smilesgit` before pushing if key is not loaded.
- **Restore git to** `deepesh` / `deepesh.dhakal@digitalwallet.co.jp` to keep the user's name on manual commits.
