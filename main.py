"""Rogue AI — autonomous operations engineer."""

import asyncio
import os
import sys
import warnings

import dotenv

# Load environment variables from .env at program startup, before any other
# imports that depend on them. This ensures env vars are available across
# the entire program regardless of import order.
dotenv.load_dotenv()

from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from utilities.load_model import load_model
from utilities.search_tool import search_web
from utilities.sqlite_store import get_checkpointer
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


async def run_agent_loop():
    workspace_dir = os.getcwd() + "/"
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

    while True:
        try:
            user_input = input("\n➡ ")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Goodbye!")
            return

        if not user_input.strip():
            print("Empty request. Exiting...")
            return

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


if __name__ == "__main__":
    asyncio.run(run_agent_loop())