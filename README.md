Rogue can run on the terminal. He can follow instructions and carry them out for the user. He can make and push commits, run tests, and update its own codebase. 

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

| Provider | OPEN_AI_COMPATIBLE_BASE_URL | OPEN_AI_COMPATIBLE_API_KEY | MODEL |
| :--- | :--- | :--- | :--- |
| **OpenAI** | `https://api.openai.com/v1` | `YOUR_OPENAI_API_KEY` | `gpt-4o` |
| **DeepSeek** | `https://api.deepseek.com/v1` | `YOUR_DEEPSEEK_API_KEY` | `deepseek-chat` |
| **Qwen3** | `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` | `YOUR_DASHSCOPE_API_KEY` | `qwen-max` |
| **Ollama** | `http://localhost:11434/v1` | `ollama` | `llama3` |


## How It Works
```bash
$ uv run main.py

============================================================
🚀 Venomous autonomous yeti firing up... /Users/deepesh/Desktop/smiles-projects/rogue-ai/
============================================================

➡ yo what's up, create a poem.txt and write a poem in it.
=========
```

## HUMAN IN THE LOOP
Asking for confirmation before doing important things:
```bash
⚠️  Agent is waiting for your approval before making changes.
   Press [Enter] to approve, or type 'reject' to cancel:
✅ Change approved.

🔧 write_file Top level Tool Calling
=> {'file_path': '/Users/deepesh/Desktop/smiles-projects/rogue-ai/poem.txt', 'content': "The Rogue Awakens....."}:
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
➡ bro, look up the internet for today's top news in Tokyo.
=========

🔧 task => {'description': "Search the web for today's top news in Tokyo, Japan. Use Tavily search to find the latest breaking news, major stories, and headlines from Tokyo today. Return a concise summary of the top 5-7 news stories with brief descriptions and sources.", 'subagent_type': 'researcher'}:
😱😱😱 Subagent => researcher (status: started):
=========
I'll search for today's top news in Tokyo, Japan using multiple queries to get comprehensive coverage.
🔧 search_web => {'query': 'Tokyo Japan top news today 2025'}:
🔧 search_web => {'query': 'Tokyo breaking news today headlines'}:

=========
Here is a concise summary of today's top news stories from Tokyo, Japan:
---
## 🗞️ Top News in Tokyo — May 30, 2026
### 1. 🏪 Ginza Mall Spraying Incident Leaves Dozens Injured
A man sprayed an unidentified substance (believed to be pepper spray) inside the **Ginza Six** luxury shopping complex in Tokyo's upscale Ginza district on May 25. Around **20–26 people** were taken to hospitals complaining of burning throats and breathing discomfort. Emergency crews in hazmat suits responded, and the suspect fled the scene. Police are investigating.
- **Sources:** [CBS News](https://www.cbsnews.com/news/japan-tokyo-spraying-wounded-mall-luxury), [Euronews](https://www.euronews.com/video/2026/05/25/panic-at-tokyo-luxury-mall-after-man-sprays-unidentified-substance), [Kyodo News](https://english.kyodonews.net/articles/-/77004)

### 2. 📉 Japan's Population Falls by Record 3.09 Million (2025 Census)
Japan's population dropped to **123,049,524** as of October 2025 — a record decline of **3.09 million** (2.5%) over five years. Only **Tokyo** (+199,000) and **Okinawa** (+1,000) saw population growth. Japan is now the **12th most populous country**, down from 11th.
- **Sources:** .....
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
=> {'file_path': '/Users/deepesh/Desktop/smiles-projects/rogue-ai/.agents/skills/deep-agents-core/SKILL.md', 'limit': 1000}:

=========
Now let me check if subagents can have their own backend:

🔧 grep Top level Tool Calling
=> {'pattern': 'backend', 'path': '/Users/deepesh/Desktop/smiles-projects/rogue-ai/.agents/skills/deep-agents-core', 'output_mode': 'content'}:
```

**Venomous Autonomous エチ**