"""Async SQLite-based checkpointer for LangGraph agent state persistence."""

import os
import aiosqlite
from aiosqlite.core import _STOP_RUNNING_SENTINEL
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


def close_checkpointer_sync() -> None:
    """Synchronously stop the SQLite connection and its worker thread.

    This never awaits, so it cannot be interrupted by task cancellation (e.g. a
    Ctrl+C that cancels the running asyncio task). aiosqlite's worker thread is
    non-daemon, so it must be told to stop before the process exits or the frozen
    binary leaves a live thread referencing its temp dir.

    We replicate aiosqlite's ``Connection.stop()`` but with ``future=None``. The
    public method binds a future to the (still-open) event loop, then the worker
    resolves that future after ``asyncio.run()`` has already closed the loop —
    producing ``RuntimeError: Event loop is closed`` on stderr during shutdown.
    Passing ``None`` avoids touching the loop entirely.
    """
    global _conn
    if _conn is None:
        return
    conn = _conn
    _conn = None

    conn._running = False

    def close_and_stop():
        if conn._connection is not None:
            try:
                conn._connection.close()
            except Exception:
                pass
            conn._connection = None
        return _STOP_RUNNING_SENTINEL

    try:
        conn._tx.put_nowait((None, close_and_stop))
    except Exception:
        pass