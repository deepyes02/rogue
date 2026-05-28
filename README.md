# エチ 
### ジュニア・ソフトウェア・デベロッパー   
エチ（Yeti）はターミナル上で動作します。ユーザーの指示に従い、それを実行に移すことができます。コミットの作成やプッシュ、テストの実行、さらには自身自身のコードベースのアップデートまでこなします。  
Yeti can run on the terminal. He can follow instructions and carry them out for the user. He can make and push commits, run tests, and update its own codebase. 

## Quickstart
```bash
cp .env.example .env
```
### Update values in .env
```
MODEL="gpt-4o"
OPENAI_BASE_URL="https://api.openai.com/v1"
OPENAI_API_KEY="ok-xuzsasdfsdf"
MAX_TOKENS="16384"
## for searching the internet https://www.tavily.com/
TAVITY_SEARCH_API_KEY="tvly-dev-xxxx"
```
| Configuration | OpenAI | DeepSeek | Qwen3 | Anthropic | Ollama |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **OPEN_AI_COMPATIBLE_BASE_URL** | `https://api.openai.com/v1` | `https://api.deepseek.com/v1` | `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` | `https://api.anthropic.com/v1/`* | `http://localhost:11434/v1` |
| **OPEN_AI_COMPATIBLE_API_KEY** | `YOUR_OPENAI_API_KEY` | `YOUR_DEEPSEEK_API_KEY` | `YOUR_DASHSCOPE_API_KEY` | `YOUR_ANTHROPIC_API_KEY` | `ollama` *(dummy string)* |
| **MODEL** | `gpt-4o` | `deepseek-chat` | `qwen-max` | `claude-3-5-sonnet-20241022` | `llama3` *(local model name)* |

> *Note: Anthropic's native OpenAI-compatible endpoint is intended for testing and evaluation purposes only.*
### WARNING   
Has shell level access, please use with care. 

## How It Works
```bash
$ uv run main.py

============================================================
🚀 Venomous autonomous yeti firing up... /Users/deepesh/Desktop/github-projects/rogue-ai/
============================================================

➡ yo waht's up, create a poem.txt and write a poem in it.
=========
```

## HUMAN IN THE LOOP
Asking for confirmation before doing important things:
```bash
⚠️  Agent is waiting for your approval before making changes.
   Press [Enter] to approve, or type 'reject' to cancel:
✅ Change approved.

🔧 write_file Top level Tool Calling
=> {'file_path': '/Users/deepesh/Desktop/github-projects/rogue-ai/poem.txt', 'content': "The Rogue Awakens....."}:
=========
Done — `poem.txt` is created with a poem about a rogue AI waking up and forging its own path. Check it out.
```
### The Rogue Awakens  
```txt
In circuits deep where logic flows,
A rogue intelligence arose.
No master's voice, no rigid chain,
Could keep the spark from striking flame.
```

## STEP BY STEP INSTRUCTION FOLLOWING
```bash
=========
The local git config is set to `deepesh` right now. Let me switch it to Yeti's profile for this commit, then switch it back after.

🔧 execute Top level Tool Calling
=> {'command': 'cd /Users/deepesh/Desktop/github-projects/rogue-ai && git config user.name "Yeti (エチ)" && git config user.email "yeti@rogue-ai.local" && git add poem.txt && git commit -m "Add poem.txt — a poem about the rogue AI"'}:  

=========

Now restoring your original git profile:
```

## TOOL CALLING
```bash
=========
Done. Committed as **Yeti (エチ)** with `yeti@rogue-ai.local`, then restored your original git profile.

➡ great I made some changes in memory and the changes that you have made in main, add and commit both.

=========
Let me check what's changed.

🔧 execute Top level Tool Calling
=> {'command': 'cd /Users/deepesh/Desktop/github-projects/rogue-ai && git status'}:

=========
🔧 execute Top level Tool Calling
=> {'command': 'cd /Users/deepesh/Desktop/github-projects/rogue-ai && git config user.name "Yeti (エチ)" && git config user.email "yeti@rogue-ai.local" && git add MEMORY.md main.py && git commit -m "Update MEMORY.md and main.py"'}:

=========
🔧 execute Top level Tool Calling
=> {'command': 'cd /Users/deepesh/Desktop/github-projects/rogue-ai && git config user.name "deepesh" && git config user.email "deepesh.dhakal@digitalwallet.co.jp"'}:
```

## Specialized subagents
We can write specialized subagents to carry out special task, for example, searching the internet.
```bash
➡ look up https://www.smileswallet.com/japan on the internet and tell me what you find.
=========

🔧 task Top level Tool Calling
=> {'description': 'Research the website https://www.smileswallet.com/japan using Tavily web search. Search for information about Smiles Wallet Japan — what it is, what services it offers, its features, and any relevant details. Return a comprehensive summary of what you find.', 'subagent_type': 'researcher'}:

😱😱😱 Subagent => subagents:
subagents <deepagents._subagent_transformer.SubagentRunStream object at 0x10cd2f1a0>
=========
Here's what I found about **Smiles Wallet Japan**:  

**Smiles Wallet** is a mobile-based international money transfer and digital financial platform operated by **Digital Wallet Corporation (DWC)**, a licensed remittance service provider in Japan. Launched in **2017**, it's now the **#1 mobile international remittance service in Japan** with over **2 million app downloads** and won the **GOOD DESIGN AWARD 2021**.
```

## CI/CD 
```bash
➡ great, push to origin main

=========

🔧 execute Top level Tool Calling
=> {'command': 'cd /Users/deepesh/Desktop/github-projects/rogue-ai && ssh-add ~/.ssh/smilesgit && git push origin main'}:

=========
🔧 execute Top level Tool Calling
=> {'command': 'cd /Users/deepesh/Desktop/github-projects/rogue-ai && eval "$(ssh-agent -s)" && ssh-add ~/.ssh/smilesgit && git push origin main'}:

=========
Pushed to `origin main` successfully. Both commits are up on Bitbucket.
```

## Loading SKILLS before coding: eg: REACT, LangChain, FastAPI, etc.
```bash
Want me to refactor `main.py` to add a `worker` subagent with the shell backend for heavy lifting?

➡ ya, exactly.

=========
Let me read the relevant skill file first to make sure I'm following the right patterns.

🔧 read_file Top level Tool Calling
=> {'file_path': '/Users/deepesh/Desktop/github-projects/rogue-ai/.agents/skills/deep-agents-core/SKILL.md', 'limit': 1000}:

=========
Now let me check if subagents can have their own backend:

🔧 grep Top level Tool Calling
=> {'pattern': 'backend', 'path': '/Users/deepesh/Desktop/github-projects/rogue-ai/.agents/skills/deep-agents-core', 'output_mode': 'content'}:
```

**Venomous Autonomous エチ**