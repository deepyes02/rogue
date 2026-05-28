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
# example only
MODEL="chat-gpt-05"
OPENAI_BASE_URL="https://api.openai.com/v1"
OPENAI_API_KEY="ok-xuzsasdfsdf"
MAX_TOKENS="16384"
```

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

### CI/CD 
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

Built with langchain deep-agents