import os
import sys
import warnings
from dotenv import load_dotenv
import json

# Suppress LangChain experimental/beta warnings (e.g. v3 streaming protocol)
from langchain_core._api import LangChainBetaWarning
warnings.filterwarnings("ignore", category=LangChainBetaWarning)

# 1. Importing deepagents primitives.
# Notice how we don't need to import StateGraph, Node, or edge definitions!
from deepagents import create_deep_agent
from deepagents.backends import LocalShellBackend

# Import MemorySaver from LangGraph to handle state checkpointing
from langgraph.checkpoint.memory import MemorySaver

# Integrating the custom model loader
from utilities.load_model import load_model
from langchain_core.messages import HumanMessage

# Load environment variables (e.g., OPENAI_API_KEY, DEEPSEEK_API_KEY)
load_dotenv()

def run_agent_loop():
    workspace_dir = "/Users/deepesh/Desktop/github-projects/rogue-ai"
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
    system_prompt = (
        "You are an autonomous operations engineer Yeti, (Japanese: エチ).\n\n"
        "🚨 CRITICAL ARCHITECTURE NOTE: You are running inside a virtualized path sandbox (`virtual_mode=True`). "
        "The project root directory has been mounted directly as the literal root directory ('/'). "
        "Do NOT look for paths starting with '/Users/deepesh/'. Your active workspace is simply '/'. "
        "All file operations, reads, writes, and shell executions happen relative to '/' or './'.\n\n"
        "Your goal is to fulfill the user's request. To do this reliably:\n"
        "1. PLANNING: Think step-by-step. Break the task down.\n"
        "2. EXECUTION: Run commands natively inside your target workspace root ('/'). Always verify your actions.\n"
        "3. SELF-CORRECTION: If a terminal command fails, analyze the error, modify your code, and run again.\n"
        "4. SUMMARY: Once verified, provide a clean summary of exactly what files were created or modified."
    )

    # Initialize MemorySaver checkpointer to manage conversational states and enable `get_state()` calls.
    checkpointer = MemorySaver()

    # Path to the skills directory for on-demand skill loading
    skills_dir = ".agents/skills"

    agent = create_deep_agent(
        model=model,
        # LocalShellBackend confines all agent shell operations and file writes strictly inside this directory.
        backend=LocalShellBackend(root_dir=workspace_dir, virtual_mode=True),
        system_prompt=system_prompt,
        # Supply the checkpointer to allow thread-based state storage and session persistence
        checkpointer=checkpointer,
        # Load skills from .agents/skills/ for on-demand specialized knowledge
        skills=[skills_dir],
        memory=["MEMORY.md"]
    )

    # --- 4. INTERACTIVE LOOP WITH LIVE OBSERVABILITY STREAMING ---
    config = {"configurable": {"thread_id": "file-manager-session-001"}}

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
        stream = agent.stream_events(
            {"messages": [HumanMessage(content=user_input)]},
            config=config,
            version="v3"
        )

        for message in stream.messages:
            print("🦧: ", end="")
            for delta in message.text:
                print(delta, end="", flush=True)
            print("\n", end="") 

            finalized = message.tool_calls.get()
            if(finalized):
                for call in finalized:
                    print(f"tool calls: {call.get('name')}, {call.get('args')}")

               

if __name__ == "__main__":
    run_agent_loop()
