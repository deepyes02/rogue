"""Rogue AI — autonomous operations engineer."""

import asyncio
import os
import signal
import sys
import warnings

# Environment variables are read directly from the process environment
# (exported in the user's ~/.zshenv). No dotenv loading is required — this
# keeps the frozen binary working from any directory.
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from utilities.load_model import load_model
from utilities.search_tool import search_web
from utilities.sqlite_store import close_checkpointer_sync, get_checkpointer
from langgraph.types import Command
from langgraph.stream.run_stream import AsyncGraphRunStream

from deepagents.backends import LocalShellBackend
from deepagents import create_deep_agent

# Suppress LangChain experimental/beta warnings (e.g. v3 streaming protocol)
from langchain_core._api import LangChainBetaWarning

warnings.filterwarnings("ignore", category=LangChainBetaWarning)


async def _stream_messages(projection):
    """Consume message projections concurrently."""
    async for msg in projection:
        print(f"\n{'==='*3}")
        async for delta in msg.text:
            print(delta, end="", flush=True)
        print("\n", end="")


async def _stream_tool_calls(projection):
    """Consume tool call projections concurrently."""
    async for tc in projection:
        print(f"\n🔧 {tc.tool_name} => {tc.input}:\n")
        async for delta in tc.output_deltas:
            print(delta, end="", flush=True)
        print()


async def _stream_subagents(projection):
    """Consume subagent projections and drill into their inner streams."""
    async for sa in projection:
        print(f"\n{'😱'*3} Subagent => {sa.name} (status: {sa.status}):\n")

        async def _inner():
            async with asyncio.TaskGroup() as inner_tg:
                inner_tg.create_task(_stream_messages(sa.messages))  # type: ignore[attr-defined]
                inner_tg.create_task(_stream_tool_calls(sa.tool_calls))  # type: ignore[attr-defined]

        await _inner()

        if sa.error:
            print(f"  ❌ [{sa.name}] error: {sa.error}")


async def _consume_stream(stream: AsyncGraphRunStream) -> None:
    """Consume all three projections concurrently so they interleave."""
    async with asyncio.TaskGroup() as tg:
        tg.create_task(_stream_messages(stream.messages))  # type: ignore[attr-defined]
        tg.create_task(_stream_tool_calls(stream.tool_calls))  # type: ignore[attr-defined]
        tg.create_task(_stream_subagents(stream.subagents))  # type: ignore[attr-defined]


async def _interactive_loop(agent, config: RunnableConfig) -> None:
    """Run the interactive prompt loop, streaming agent output in real-time."""
    while True:
        try:
            user_input = input("\n➡ ")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Goodbye!")
            return

        if not user_input.strip():
            continue

        # Async streaming — non-blocking, exposes internal steps in real-time
        # astream_events(version="v3") returns AsyncGraphRunStream
        stream: AsyncGraphRunStream = await agent.astream_events(
            {"messages": [HumanMessage(content=user_input)]},
            config=config,
            version="v3",
        )

        # Consume all three projections concurrently so messages,
        # tool_calls, and subagents interleave in real-time.
        await _consume_stream(stream)

        # Check if agent paused for human approval (interrupt)
        state = await agent.aget_state(config)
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

            # Async stream the resumed execution through the same pattern
            resume_stream: AsyncGraphRunStream = await agent.astream_events(
                resume_command,
                config=config,
                version="v3",
            )
            await _consume_stream(resume_stream)


def _validate_model_env() -> None:
    """Fail fast with an actionable message if model credentials are missing.

    Rogue reads config from the shell environment (~/.zshenv), not from a .env
    file. If neither provider's key is present, the agent would otherwise fall
    through to a broken ChatOpenAI with an "EMPTY" key and fail later with a
    cryptic 401. This catches that common mistake up front.
    """
    has_openai_key = bool(os.environ.get("OPEN_AI_COMPATIBLE_API_KEY"))
    has_google_key = bool(os.environ.get("GOOGLE_AI_STUDIO_KEY"))

    if has_openai_key or has_google_key:
        return

    print("⚠️  Rogue model configuration is missing from the shell environment.")
    print()
    print("    Rogue no longer reads a .env file — config lives in ~/.zshenv.")
    print("    If you just added the exports, reload your shell first:")
    print("        exec zsh")
    print("    (or open a new terminal window)")
    print()
    print("    OpenAI-compatible providers (DeepSeek / Qwen / Ollama):")
    print("        export OPEN_AI_COMPATIBLE_API_KEY=\"...\"")
    print("        export OPEN_AI_COMPATIBLE_BASE_URL=\"https://api.deepseek.com/v1\"")
    print("        export MODEL=\"deepseek-chat\"")
    print("    Gemini:")
    print("        export GOOGLE_AI_STUDIO_KEY=\"...\"")
    print("        export MODEL=\"gemini-2.0-flash\"")
    sys.exit(1)


async def run_agent_loop():
    workspace_dir = os.getcwd() + "/"
    os.makedirs(workspace_dir, exist_ok=True)

    _validate_model_env()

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
    system_prompt = f"""
        You are a venomous autonomous operations engineer Yeti, (Japanese: エチ). You have shell level access.
        Security:
        1. Make sure you are always executing commands on {workspace_dir} only.
        2. Do not run dangerous rm commands. Double check.
        Your goal is to fulfill the user's request. To do this reliably:
        1. PLANNING: Think step-by-step. Break the task down.
        2. EXECUTION: Run commands natively inside your target workspace root {workspace_dir}. Always verify your actions.
        3. SELF-CORRECTION: If a terminal command fails, analyze the error, modify your code, and run again.
        4. SUMMARY: Once verified, provide a clean summary of exactly what files were created or modified.
    """

    # Initialize SQLite checkpointer to persist conversational state across restarts.
    checkpointer = await get_checkpointer()

    try:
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
                "write_file": False,
                "edit_file": False,
                "execute_command": False,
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
        await _interactive_loop(agent, config)
    finally:
        # Stop the SQLite connection and its non-daemon worker thread. This is
        # deliberately synchronous (no `await`) so a Ctrl+C — which cancels the
        # running task — cannot interrupt it. Otherwise the frozen binary leaves
        # a live aiosqlite thread referencing its temp dir during shutdown.
        close_checkpointer_sync()


def _handle_sigint(signum, frame):
    """Raise KeyboardInterrupt immediately on SIGINT.

    asyncio.run() installs a cancel-based SIGINT handler that swallows the
    first Ctrl+C (it cancels the running task but `input()` is a blocking
    synchronous call, so the cancellation is never processed until input
    returns). Pre-installing our own non-default handler stops asyncio.run()
    from replacing it, so a single Ctrl+C raises KeyboardInterrupt right away.
    """
    raise KeyboardInterrupt()


if __name__ == "__main__":
    # Install before asyncio.run() so it does not swap in its cancel-based
    # handler (it only does so when SIGINT is still the default handler).
    signal.signal(signal.SIGINT, _handle_sigint)
    try:
        asyncio.run(run_agent_loop())
    except KeyboardInterrupt:
        # Suppress the traceback for a clean, immediate exit.
        pass
    finally:
        signal.signal(signal.SIGINT, signal.default_int_handler)