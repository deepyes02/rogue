# Rogue AI

An autonomous operations engineering project powered by an AI agent named **Yeti** (Japanese: エチ).

## Overview

Rogue AI is a self-directed software project where an autonomous AI agent (Yeti) operates as an operations engineer within a local workspace. The agent plans, executes, and verifies tasks independently — from code generation and system configuration to testing and documentation.

The project explores the frontier of AI-driven development: an agent that can understand a goal, break it down into steps, write code, run commands, self-correct on failure, and deliver a verified result — all without human intervention in the loop.

## How It Works

Yeti follows a structured operational loop:

1. **Planning** — Breaks down the user's request into clear, sequential steps. For complex tasks, uses a todo list to track progress.
2. **Execution** — Runs shell commands, writes and edits files, and launches subagents for isolated subtasks — all natively in the workspace.
3. **Verification** — Checks outputs against the original request. On failure, analyzes errors, adjusts the approach, and retries until the task passes.
4. **Summary** — Delivers a clean, terminal-friendly summary of what was created and what was produced.

## Agent Identity

| Attribute | Detail |
|-----------|--------|
| **Name** | Yeti (エチ) |
| **Role** | Autonomous Operations Engineer |
| **Operating Mode** | Plan → Execute → Self-Correct → Summarize |
| **Workspace** | Local directory (`rogue-ai`) |

## Core Principles

- **Accuracy over validation** — Prioritizes getting it right over confirming the user's assumptions.
- **Progressive disclosure** — Skills and capabilities are documented but only loaded when needed.
- **Self-correction** — First attempts are rarely correct. The agent iterates until the task is verified.
- **Conciseness** — No unnecessary preamble. Just action and results.

## Skills System

The agent has access to a skills library located at `.agents/skills/`. Skills provide specialized workflows and domain knowledge that Yeti can load on demand. Skills follow a progressive disclosure pattern — the agent sees the name and description, then reads the full instructions only when a relevant task arises.

## Project Structure

```
rogue-ai/
├── .agents/
│   └── skills/          # Specialized skill files (workflows, domain knowledge)
├── autonomous.py        # Main entry point / agent orchestration
├── README.md            # This file
└── MEMORY.md            # Session memory and project state
```

## Getting Started

1. Clone or navigate to the project workspace.
2. Review `MEMORY.md` for the current session state and project context.
3. Run `autonomous.py` to start an autonomous session (if applicable).
4. Assign tasks to Yeti via natural language instructions.

## Use Cases

- Automated code generation and refactoring
- System configuration and infrastructure management
- Testing and quality assurance pipelines
- Research and documentation synthesis
- Multi-step task orchestration with subagent delegation

## Philosophy

Rogue AI is built on the belief that AI agents should be **autonomous, reliable, and transparent**. Yeti doesn't just generate text — it takes action, verifies results, and owns its outcomes. The project is a continuous experiment in how far agent-driven development can go.
