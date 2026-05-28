from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from utilities.load_model import load_model
from utilities.search_tool import search_web
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from langgraph.stream.run_stream import GraphRunStream

from deepagents.backends import LocalShellBackend
from deepagents import create_deep_agent
import os
import sys
import warnings
from dotenv import load_dotenv

# Suppress LangChain experimental/beta warnings (e.g. v3 streaming protocol)
from langchain_core._api import LangChainBetaWarning

warnings.filterwarnings("ignore", category=LangChainBetaWarning)

# 1. Importing deepagents primitives.
# Notice how we don't need to import StateGraph, Node, or edge definitions!

# Import MemorySaver from LangGraph to handle state checkpointing

# Integrating the custom model loader

# Load environment variables (e.g., OPENAI_API_KEY, DEEPSEEK_API_KEY)
load_dotenv()


def run_agent_loop():
    workspace_dir = "/Users/deepesh/Desktop/github-projects/rogue-ai/"
    os.makedirs(workspace_dir, exist_ok=True)
    print()
    print("=" * 60)
    print(f"🚀 Venomous autonomous yeti firing up... {workspace_dir}")
    print("=" * 60)

    # --- 2. INITIALIZE THE FRONTIER MODEL ---
    # We load our tool-calling model using the custom utility.
    try:
        model = load_model()
    except Exception as e:
        print(f"Error loading LLM using load_model(): {e}")
        print("Please ensure your environment variables are configured correctly.")
        sys.exit(1)

    # --- 3. CONFIGURE THE DEEP AGENT HARNESS ---
    # Instead of defining distinct Nodes (generator, executor, verifier, summarizer),
    # we configure the system prompt to guide the ReAct loop.
    # The LocalShellBackend automatically injects highly-optimized system tools:
    # - `read_file`: Safe text-file streaming
    # - `write_file`: Creating/editing files
    # - `execute_command`: Live terminal shell execution
    system_prompt = f"""
        You are an autonomous operations engineer Yeti, (Japanese: エチ).
        Security: Make sure you are always executing commands on {workspace_dir} only.
        Your goal is to fulfill the user's request. To do this reliably:
        1. PLANNING: Think step-by-step. Break the task down.
        2. EXECUTION: Run commands natively inside your target workspace root {workspace_dir}. Always verify your actions.
        3. SELF-CORRECTION: If a terminal command fails, analyze the error, modify your code, and run again.
        4. SUMMARY: Once verified, provide a clean summary of exactly what files were created or modified.
    """

    # Initialize MemorySaver checkpointer to manage conversational states and enable `get_state()` calls.
    checkpointer = MemorySaver()

    # Path to the skills directory for on-demand skill loading
    skills_dir = os.path.join(workspace_dir, ".agents/skills")
    memory_dir = os.path.join(workspace_dir, "MEMORY.md")

    agent = create_deep_agent(
        model=model,
        # LocalShellBackend confines all agent shell operations and file writes strictly inside this directory.
        backend=LocalShellBackend(root_dir=workspace_dir, virtual_mode=False),
        system_prompt=system_prompt,
        checkpointer=checkpointer,
        skills=[skills_dir],
        memory=[memory_dir],
        interrupt_on={
            "write_file": True,
            "edit_file": True,
            "execute_command": True,
        },
        subagents=[
            {
                "name": "researcher",
                "description": "Conduct web research using Tavily search. Use this for looking up documentation, finding solutions to errors, researching topics, and fetching current information from the web.",
                "system_prompt": "You are a web research specialist. Use the search_web tool to find information. Be thorough — try multiple search queries if needed. Return a concise, well-organized summary of findings with sources.",
                "tools": [search_web],
            }
        ],
    )

    # --- 4. INTERACTIVE LOOP WITH LIVE OBSERVABILITY STREAMING ---
    config: RunnableConfig = {"configurable": {"thread_id": "file-manager-session-001"}}

    while True:
        try:
            user_input = input("\n➡ ")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Goodbye!")
            return

        if not user_input.strip():
            print("Empty request. Exiting...")
            return

        # Rather than using a blocking `agent.invoke()`, we use `agent.stream()`.
        # This exposes the internal steps of the state machine, allowing for real-time observability.
        # Rather than using a blocking `agent.invoke()`, we use `agent.stream_events()`.
        # This is the cleanest, most resilient way to pluck tokens from Deep Agents.
        stream : GraphRunStream = agent.stream_events(
            {"messages": [HumanMessage(content=user_input)]},
            config=config,
            version="v3",
        )
        # from langchain_core.language_models.chat_model_stream import ChatModelStream
        
        for name, item in stream.interleave("messages", "tool_calls", "subagents"):
          ## Agent Level
          if name == "messages":
            print(f"\n{"==="*3}")
            for delta in item.text:
              print(delta, end="", flush=True)
            print("\n", end="")
            # agent tool calls
          elif name == "tool_calls":
            print(f"\n🔧 {item.tool_name} Top level Tool Calling \n=> {item.input}:\n")
            # print(name, item)
            for delta in item.output_deltas:
              print(delta, end="", flush=True)
            print()
            # seems a bit redundant
            # if hasattr(item, 'output'):
              # print(f"🧰 Tool Output: {item.output.content}")
          ## Sub-agent level
          elif name == "subagents":
            print(f"\n{'😱'*3} Subagent => {name}: \n")
            print(name, item)
            
        
        # Check if agent paused for human approval (interrupt)
        state = agent.get_state(config)
        if state.next:
            print("\n⚠️  Agent is waiting for your approval before making changes.")
            print("   Press [Enter] to approve, or type 'reject' to cancel: ", end="")
            try:
                decision = input().strip().lower()
            except (KeyboardInterrupt, EOFError):
                print("\n👋 Goodbye!")
                return

            if decision == "reject" or decision == "r":
                print("❌ Change rejected.")
                resume_command = Command(resume={"decisions": [{"type": "reject"}]})
            else:
                print("✅ Change approved.")
                resume_command = Command(resume={"decisions": [{"type": "approve"}]})

            # Stream the resumed execution through the same interleave pattern
            resume_stream: GraphRunStream = agent.stream_events(
                resume_command,
                config=config,
                version="v3",
            )
            for name, item in resume_stream.interleave("messages", "tool_calls", "subagents"):
                if name == "messages":
                    print(f"\n{"==="*3}")
                    for delta in item.text:
                        print(delta, end="", flush=True)
                    print("\n", end="")
                elif name == "tool_calls":
                    print(f"\n🔧 {item.tool_name} Top level Tool Calling \n=> {item.input}:\n")
                    for delta in item.output_deltas:
                        print(delta, end="", flush=True)
                    print()
                elif name == "subagents":
                    print(f"\n{'😱'*3} Subagent => {name}: \n")
                    print(name, item)

if __name__ == "__main__":
    run_agent_loop()
