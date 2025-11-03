# SQLite Local MCP Agent

SQLite database agent using Model Context Protocol (MCP) for database operations.

## Files

### Core Files (Required)
- `agent.py` - Main agent definition
- `server.py` - MCP server implementation for SQLite operations
- `prompt.py` - Agent instructions and prompts
- `database.db` - SQLite database file
- `create_db.py` - Script to create database with sample data
- `__init__.py` - Python package marker

### Optional Files
- `start_agent_windows.py` - Windows-specific startup script (only if using ADK CLI)

## Setup

1. **Create the database** (if it doesn't exist):
```bash
python create_db.py
```

This creates `database.db` with sample tables:
- `users` - User accounts
- `todos` - Todo items

## Usage

### Import and Use the Agent

```python
from sqlight_local_mcp.agent import root_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
import asyncio

async def run():
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="SQLite App",
        user_id="user1",
        session_id="session1"
    )
    
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name="SQLite App"
    )
    
    message = types.Content(
        role='user',
        parts=[types.Part(text="List all tables in the database")]
    )
    
    for event in runner.run(
        user_id="user1",
        session_id=session.id,
        new_message=message
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                if text_parts:
                    print("".join(text_parts))

asyncio.run(run())
```

## Database Operations

The agent can perform:
- **List tables** - `list_db_tables()`
- **Get table schema** - `get_table_schema(table_name)`
- **Query tables** - `query_db_table(table_name, columns, condition)`
- **Insert data** - `insert_data(table_name, data)`
- **Delete data** - `delete_data(table_name, condition)`

## Database Schema

Sample schema created by `create_db.py`:

**users table:**
- `id` (INTEGER PRIMARY KEY)
- `username` (TEXT UNIQUE)
- `email` (TEXT)

**todos table:**
- `id` (INTEGER PRIMARY KEY)
- `user_id` (INTEGER, FOREIGN KEY)
- `task` (TEXT)
- `completed` (BOOLEAN)

## Notes

- The MCP server runs as a separate process via stdio
- Windows requires `WindowsSelectorEventLoopPolicy` (handled automatically)
- Database operations are logged to `mcp_server_activity.log`

