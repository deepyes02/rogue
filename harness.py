import os
from utilities.load_model import load_model
from typing import Literal
from tavily import TavilyClient
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langgraph.checkpoint.memory import MemorySaver
import dotenv

dotenv.load_dotenv()
TAVITY_SEARCH_API_KEY = os.getenv("TAVITY_SEARCH_API_KEY")
tavily_client = TavilyClient(api_key=TAVITY_SEARCH_API_KEY)
llm = load_model() # llm loaded

##tavity search function
def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["finance", "news", "general"] = "news",
    include_raw_content : bool = False
):
    """Run a web search"""
    return tavily_client.search(
        query, max_results=max_results, include_raw_content=include_raw_content, topic=topic
    )

### Create a deep agent
# Prompt that explicitly guides the agent to plan and track its work using its planning tools
research_instructions = """
You are a highly capable project organizer and file manager.
For multi-step requests, you MUST first use the write_todos tool to outline your execution plan.
As you progress, update your todos to 'in_progress' and 'completed'.
"""

# Configure FilesystemBackend with virtual_mode=True and point it to the clean agent-filesystem folder
# Restricting to this subdirectory prevents cluttering the root and provides clean isolation
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'agent-filesystem')
os.makedirs(backend_dir, exist_ok=True)

agent = create_deep_agent(
    model=llm,
    system_prompt=research_instructions,
    backend=FilesystemBackend(root_dir=backend_dir, virtual_mode=True),
    checkpointer=MemorySaver(),
    tools=[internet_search]
)

# Use a consistent thread_id to allow todo lists and session state persistence
config = {"configurable": {"thread_id": "visualization-session-1"}}

# We provide a multi-step project creation instruction to trigger both write_todos and write_file
task_prompt = (
    "Help me create a django project in the directory"
)

print("=" * 60)
print("🚀 STARTING DEEP AGENT INVOCATION")
print("=" * 60)

result = agent.invoke({"messages": [{"role": "user", "content": task_prompt}]}, config=config)

print("\n" + "=" * 60)
print("🤖 AGENT FINAL RESPONSE:")
print("=" * 60)
print(result["messages"][-1].content)

print("\n" + "=" * 60)
print("📝 VISUALIZING TODOLIST STATE:")
print("=" * 60)
todos = result.get("todos", [])
if todos:
    for idx, todo in enumerate(todos, start=1):
        status_emoji = "✅" if todo['status'] == 'completed' else "⏳" if todo['status'] == 'in_progress' else "❌"
        print(f"{idx}. [{status_emoji} {todo['status'].upper()}] {todo['content']}")
else:
    print("No todos found in the final state. Make sure the agent was prompted to plan.")

print("\n" + "=" * 60)
print("📁 VISUALIZING FILESYSTEM AFTER EXECUTION:")
print("=" * 60)
# Walk agent-filesystem directory and print hierarchy
for root, dirs, files in os.walk(backend_dir):
    rel_path = os.path.relpath(root, backend_dir)
    indent = "  " * (0 if rel_path == "." else rel_path.count(os.sep) + 1)
    dir_name = os.path.basename(root)
    if rel_path == ".":
        print(f"📂 agent-filesystem/")
    else:
        print(f"{indent}📂 {dir_name}/")
    for file in files:
        file_path = os.path.join(root, file)
        file_size = os.path.getsize(file_path)
        print(f"{indent}  📄 {file} ({file_size} bytes)")

print("=" * 60)