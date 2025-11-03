"""
Test script for my_server_mcp agent
Tests the MCP server connection and functionality
"""

import asyncio
import sys
from pathlib import Path

# Fix for Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from agent import root_agent

async def test_mcp_server():
    """Test the MCP server agent"""
    print("=" * 60)
    print("Testing My Server MCP Agent")
    print("=" * 60)
    
    # Check if server file exists
    server_path = Path(__file__).parent / "web_page_server.py"
    if not server_path.exists():
        print(f"❌ Error: web_page_server.py not found at {server_path}")
        return
    
    print(f"✅ Found MCP server script: {server_path}")
    
    # Create session and runner
    session_service = InMemorySessionService()
    
    session = await session_service.create_session(
        app_name="MCP Test App",
        user_id="test_user",
        session_id="test_session"
    )
    
    session_id = getattr(session, 'id', None) or getattr(session, 'session_id', None) or "test_session"
    print(f"✅ Session created: {session_id}")
    
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name="MCP Test App"
    )
    
    print("\n--- Testing MCP Agent ---")
    print("Query: Fetch content from https://www.example.com")
    
    message = types.Content(
        role='user',
        parts=[types.Part(text="Fetch content from https://www.example.com")]
    )
    
    try:
        event_count = 0
        for event in runner.run(
            user_id="test_user",
            session_id=session_id,
            new_message=message,
        ):
            event_count += 1
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        print(f"\nAgent Response:")
                        print("".join(text_parts)[:500])
        
        print(f"\n✅ Test completed. Processed {event_count} events.")
        
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
        print("\n💡 Tips:")
        print("1. Check that web_page_server.py exists and is executable")
        print("2. Verify Python path is correct")
        print("3. Check web_page_server.log for MCP server errors")

if __name__ == "__main__":
    print("\n🚀 My Server MCP Agent Test\n")
    asyncio.run(test_mcp_server())

