import os
import sys
from dotenv import load_dotenv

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
    """
    Sets up and executes the deepagents harness, replacing manual nodes 
    (generator, executor, verifier, summarizer) with an autonomous tool-calling loop.
    """
    
    # --- 1. SET UP THE WORKSPACE ---
    # We will target a specific sandbox folder on your Desktop to keep things clean.
    workspace_dir = os.path.abspath(os.path.expanduser("~/Desktop/agent_sandbox"))
    os.makedirs(workspace_dir, exist_ok=True)
    
    print("=" * 60)
    print(f"📂 Initializing Workspace at: {workspace_dir}")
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
        "You are an autonomous operations engineer working in the local workspace directory.\n\n"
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

    agent = create_deep_agent(
        model=model,
        # LocalShellBackend confines all agent shell operations and file writes strictly inside this directory.
        backend=LocalShellBackend(root_dir=workspace_dir),
        system_prompt=system_prompt,
        # Supply the checkpointer to allow thread-based state storage and session persistence
        checkpointer=checkpointer
    )

    # --- 4. INTERACTIVE LOOP WITH LIVE OBSERVABILITY STREAMING ---
    user_input = input("\n🦧 How may I help you today?\n➡ ")
    if not user_input.strip():
        print("Empty request. Exiting...")
        return

    print("\n" + "-"*40)
    print("🚀 Starting Autonomous Execution Loop...")
    print("  (Observe live tool execution, status updates, and outputs below)")
    print("-"*40 + "\n")

    # Rather than using a blocking `agent.invoke()`, we use `agent.stream()`.
    # This exposes the internal steps of the state machine, allowing for real-time observability.
    config = {"configurable": {"thread_id": "file-manager-session-001"}}
    
    stream = agent.stream(
        {"messages": [HumanMessage(content=user_input)]},
        config=config,
        stream_mode="updates"  # Yields state updates at every node transition
    )

    for chunk in stream:
        # Check if the state update contains newly appended messages
        if "messages" in chunk:
            for message in chunk["messages"]:
                # If the AI is calling a tool (e.g. running a script or terminal command)
                if hasattr(message, "tool_calls") and message.tool_calls:
                    for tool_call in message.tool_calls:
                        print(f"⚙️ [Agent Call] -> Tool: {tool_call['name']}")
                        print(f"              Args: {tool_call['args']}")
                        print("-" * 50)
                
                # If the message is the output returned from a tool (STDOUT/STDERR)
                elif message.type == "tool":
                    # Truncate output representation in terminal for readability
                    output_summary = message.content[:300] + "..." if len(message.content) > 300 else message.content
                    print(f"🖥️ [System Output] -> From Tool: {message.name}")
                    print(f"                    Result: {output_summary.strip()}")
                    print("=" * 50)
                
                # If the message is a standard thinking/reasoning text block from the model
                elif message.type == "ai" and message.content:
                    print(f"🤖 [Agent Thought]:\n{message.content.strip()}")
                    print("-" * 50)

    # Fetch final state to display the ultimate summary message
    final_state = agent.get_state(config)
    final_message = final_state.values["messages"][-1].content
    
    print("\n🏆 [Final Summary Output]:")
    print("=" * 60)
    print(final_message)
    print("=" * 60)

if __name__ == "__main__":
    run_agent_loop()