"""Quick test: run agent with a single query, no interactive loop."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from utilities.load_model import load_model
from utilities.search_tool import search_web
from utilities.sqlite_store import get_checkpointer
from deepagents.backends import LocalShellBackend
from deepagents import create_deep_agent
import warnings
from langchain_core._api import LangChainBetaWarning
warnings.filterwarnings("ignore", category=LangChainBetaWarning)

workspace_dir = os.getcwd() + "/"
model = load_model()
checkpointer = get_checkpointer()
skills_dir = os.path.join(workspace_dir, ".agents/skills")
memory_dir = os.path.join(workspace_dir, "MEMORY.md")

system_prompt = f"""You are an autonomous operations engineer Yeti, (Japanese: エチ).
Security: Make sure you are always executing commands on {workspace_dir} only.
Your goal is to fulfill the user's request."""

agent = create_deep_agent(
    model=model,
    backend=LocalShellBackend(root_dir=workspace_dir, virtual_mode=False),
    system_prompt=system_prompt,
    checkpointer=checkpointer,
    skills=[skills_dir],
    memory=[memory_dir],
    interrupt_on={"write_file": True, "edit_file": True, "execute_command": True},
    subagents=[{
        "name": "researcher",
        "description": "Conduct web research using Tavily search.",
        "system_prompt": "You are a web research specialist. Use the search_web tool to find information.",
        "tools": [search_web],
    }],
)

config = {"configurable": {"thread_id": "test-search-001"}}

stream = agent.stream_events(
    {"messages": [HumanMessage(content="search the internet for digital wallet corporation")]},
    config=config,
    version="v3",
)

for name, item in stream.interleave("messages", "tool_calls", "subagents"):
    if name == "messages":
        for delta in item.text:
            print(delta, end="", flush=True)
        print()
    elif name == "tool_calls":
        print(f"\n🔧 {item.tool_name} => {item.input}\n")
        for delta in item.output_deltas:
            print(delta, end="", flush=True)
        print()
    elif name == "subagents":
        print(f"\n😱 Subagent => {item.name} (status: {item.status}):\n")
        for sub_name, sub_item in item.interleave("messages", "tool_calls"):
            if sub_name == "messages":
                for delta in sub_item.text:
                    print(delta, end="", flush=True)
                print()
            elif sub_name == "tool_calls":
                print(f"  🔧 [{item.name}] {sub_item.tool_name}({sub_item.input})")
                for delta in sub_item.output_deltas:
                    print(f"     {delta}", end="", flush=True)
                print()
