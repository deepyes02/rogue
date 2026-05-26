import os
import sys
import warnings
from dotenv import load_dotenv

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
        "You are an autonomous operations engineer Yeti, (Japanese: エチ) working in the local workspace directory.\n\n"
        "Your goal is to fulfill the user's request. To do this reliably:\n"
        "1. PLANNING: Think step-by-step. Break the task down. If you need to write python code, "
        "first construct the file using your file tools, then execute it.\n"
        "2. EXECUTION: Run commands natively inside your target workspace. Always verify your actions.\n"
        "3. SELF-CORRECTION: If a terminal command or script fails (returns a non-zero exit code or traceback "
        "via STDERR), analyze the error output, modify your plan/code, and execute again. "
        "Do not stop until the verification tests pass.\n"
        "4. SUMMARY: Once your task is successfully verified, provide a clean terminal-friendly summary "
        "of exactly what files were created and what outputs were generated."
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
        skills=[skills_dir]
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

if __name__ == "__main__":
    run_agent_loop()