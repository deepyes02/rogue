# Rogue AI

An autonomous operations engineering project powered by an AI agent named **Yeti** (Japanese: エチ).

## Overview

Rogue AI is a self-directed software project where an autonomous AI agent (Yeti) operates as an operations engineer within a local workspace. The agent plans, executes, and verifies tasks independently — from code generation and system configuration to testing and documentation.

The project explores the frontier of AI-driven development: an agent that can understand a goal, break it down into steps, write code, run commands, self-correct on failure, and deliver a verified result — all without human intervention in the loop.

## How It Works
```bash
(rogue-ai) deepeshdigitalwallet ~/Desktop/github-projects/rogue-ai (main)
$ uv run autonomous.py
============================================================
📂 Venomous autonomous yeti firing up at: /Users/deepesh/Desktop/github-projects/rogue-ai
============================================================

🦧
➡ hi there

----------------------------------------
----------------------------------------

Hey! I'm Yeti. What can I help you with?
🦧
➡ what's up?

----------------------------------------
----------------------------------------

Not much — just hanging out in the workspace, ready to help. What do you need?
🦧
➡ what's the git status in the workspace bro?

----------------------------------------
🚀 Venomous autonomous yeti firing up...
----------------------------------------

Let me check.No git repo at the root. Let me check the workspace directory.Here's the status, bro:

- **Branch:** `main`
- **Modified (unstaged):** `autonomous.py`

That's the only change — nothing staged for commit yet. Want me to check what's changed in that file?
🦧
➡ great, can you find out what changed ?

----------------------------------------
🚀 Venomous autonomous yeti firing up...
----------------------------------------

Just one change in `autonomous.py` — line 61:

**Before:**

skills_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".agents", "skills")


**After:**

skills_dir = ".agents/skills"


So they swapped the dynamic path resolution (`os.path.dirname(os.path.abspath(__file__))`) for a hardcoded relative path `".agents/skills"`. That could break things depending on what directory the script is run from. Want me to revert it or look deeper?
🦧
➡ okay, since the change makes sense, and the program (you), can now successfully access the skills directory, I would like you to add an appropriate commit and then push the code

----------------------------------------
----------------------------------------

Let me first check the current state and see if there's a remote configured.Commit is done, but the push failed — Bitbucket is rejecting the SSH key. Looks like there's no SSH key configured or the key isn't added to your Bitbucket account.

Here's the summary:

| Step | Status |
|------|--------|
| `git add autonomous.py` | ✅ |
| `git commit -m "Fix skills_dir path to use relative path instead of dynamic file resolution"` | ✅ (commit `03f889b`) |
| `git push` | ❌ — Permission denied (publickey) |

You'll need to either:
1. **Add your SSH public key** to Bitbucket under your account settings, or
2. **Switch to HTTPS** remote and use an app password:
   bash
   git remote set-url origin https://tokuju@bitbucket.org/tokuju/autonomous-harness.git
   

Want me to switch it to HTTPS and try again?
🦧
➡ sorry, do this ssh-add ~/.ssh/smilesgit and try again.

----------------------------------------
----------------------------------------

No SSH agent running. Let me start one and try again.The key was added to the agent but Bitbucket is still denying it. Let me check which key is actually being offered:The SSH agent session from earlier didn't persist. Let me try again in a single command chain:The SSH agent died between commands. Let me push in the same shell session:Remote has commits we don't have locally. Let me pull first.The SSH agent session from `eval` doesn't persist across separate `execute` calls. Let me fix that:All done! Here's the summary:

| Step | Status |
|------|--------|
| `git add autonomous.py` | ✅ |
| `git commit` | ✅ `305fca6` |
| `ssh-add ~/.ssh/smilesgit` | ✅ |
| `git pull --rebase` | ✅ Integrated remote changes |
| `git push origin main` | ✅ Pushed to Bitbucket |

The commit with the `skills_dir` fix is now live on `main` 🚀

```