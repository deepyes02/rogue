import os
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from dotenv import load_dotenv
from utilities.load_model import load_model
from deepagents import create_deep_agent
from deepagents.backends import LocalShellBackend

load_dotenv()

# 1. Initialize the Brain & Local Muscle Engine
# We'll use local disk for file management to act like a real workspace
model = load_model()
workspace_dir = os.path.abspath("./agent-filesystem")

print(f"Initializing Deep Agent workspace at: {workspace_dir}")

agent = create_deep_agent(
    model=model,
    backend=LocalShellBackend(root_dir=workspace_dir),
    system_prompt=(
        "You are an autonomous terminal assistant. You have raw bash execution access "
        "via your local tools. Help the user create directories, initialize virtual "
        "environments, and manage their system safely."
    )
)

# 2. Set up a simple local HTTP server for the VS Code extension to hit
class AgentServer(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/runs':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            payload = json.loads(post_data.decode('utf-8'))
            
            # Extract user text from extension payload
            user_message = payload['input']['messages'][0]['content']
            print(f"\n[Extension Request]: {user_message}")
            
            # Run it through the LangGraph State Machine
            config = {"configurable": {"thread_id": "vscode-session-001"}}
            result = agent.invoke(
                {"messages": [{"role": "user", "content": user_message}]}, 
                config=config
            )
            
            # Send the final output back to the extension
            final_reply = result["messages"][-1].content
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"text": final_reply}).encode('utf-8'))

def run():
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, AgentServer)
    print("🚀 Rogue-AI LangGraph Server running on http://localhost:8000...")
    httpd.serve_forever()

if __name__ == '__main__':
    run()