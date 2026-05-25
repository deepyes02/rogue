# MEMORY.md — Project State & Session Log

> This file tracks the ongoing state, decisions, and history of the Rogue AI project.
> It serves as persistent memory for the Yeti agent across sessions.

---

## Project Identity

- **Project Name:** Rogue AI
- **Agent Name:** Yeti (エチ)
- **Workspace:** `/Users/deepesh/Desktop/github-projects/rogue-ai`
- **Role:** Autonomous Operations Engineer

---

## Current State

### Files in Workspace

| File | Status | Description |
|------|--------|-------------|
| `README.md` | ✅ Created | Project overview, philosophy, structure |
| `MEMORY.md` | ✅ Created | This file — session memory and state |
| `autonomous.py` | ❌ Not yet created | Main entry point / agent orchestration file |

### Skills Directory

- **Path:** `.agents/skills/`
- **Status:** Empty — no skills have been created yet.
- Skills can be added to provide Yeti with specialized workflows (e.g., web research, code review, deployment).

---

## Session History

### Session 1 — Initial Setup

**Date:** First session

**Objective:** Create comprehensive README.md and MEMORY.md for the project.

**Actions Taken:**
1. Explored the workspace — found it empty (no `autonomous.py` present despite being mentioned in the prompt).
2. Created `README.md` with full project documentation including overview, architecture, agent identity, principles, skills system, and project structure.
3. Created `MEMORY.md` with session tracking, project state, and persistent memory.

**Decisions Made:**
- README.md should serve as the public-facing project documentation.
- MEMORY.md should serve as the agent's persistent memory across sessions, tracking state, decisions, and history.
- The skills directory is documented but left empty — skills will be added organically as the project grows.

**Notes:**
- The `autonomous.py` file was mentioned in the initial prompt but does not yet exist in the workspace. It should be created in a future session as the main entry point.
- The `.agents/` directory exists but is empty.

---

## Conventions & Standards

### File Naming
- Python files: `snake_case.py`
- Documentation: `UPPERCASE.md` (README.md, MEMORY.md)
- Skills: `kebab-case.md` within `.agents/skills/`

### Code Style
- Follow PEP 8 for Python
- Type hints preferred
- Docstrings for all public functions

### Documentation Style
- README.md: Public-facing, comprehensive project overview
- MEMORY.md: Internal, persistent session memory
- Terminal-friendly summaries after each task completion

---

## Future Roadmap

- [ ] Create `autonomous.py` — main entry point with agent orchestration loop
- [ ] Add initial skills to `.agents/skills/` (e.g., web-research, code-review)
- [ ] Implement testing framework
- [ ] Add CI/CD configuration
- [ ] Expand agent capabilities with additional tool integrations

---

*Last updated: Session 1*
