"""Async SQLite-based checkpointer for LangGraph agent state persistence."""

import os
import aiosqlite
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

_conn: aiosqlite.Connection | None = None


async def get_checkpointer(db_dir: str = ".db", db_name: str = "checkpoint.db") -> AsyncSqliteSaver:
    """Return a singleton AsyncSqliteSaver backed by a local SQLite file.

    The connection is opened once and reused across calls.  The checkpointer
    persists agent thread state (messages, config, metadata) so conversations
    survive process restarts.

    Args:
        db_dir: Directory to store the SQLite database file.
        db_name: Name of the SQLite database file.
    """
    global _conn
    if _conn is None:
        os.makedirs(db_dir, exist_ok=True)
        db_path = os.path.join(db_dir, db_name)
        _conn = await aiosqlite.connect(db_path)
    return AsyncSqliteSaver(_conn)