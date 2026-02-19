from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3
import aiosqlite

conn = aiosqlite.connect("database.db", check_same_thread=False)

checkpointer = AsyncSqliteSaver(conn=conn)

# conn = sqlite3.connect("database.db", check_same_thread=False)

# checkpointer = SqliteSaver(conn=conn)
