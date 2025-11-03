"""
Script to interact with the deployed YFinance Agent on Vertex AI.
This demonstrates how to query and get responses from the remote agent.
"""
import asyncio
import vertexai
from vertexai import agent_engines
from dotenv import load_dotenv

load_dotenv()

# Configuration - Update these with your deployment details
PROJECT_ID = "main-agent-yfinance"
LOCATION = "us-central1"
STAGING_BUCKET = "gs://yfinance-bucket-latest"
RESOURCE_ID = "projects/825478231039/locations/us-central1/reasoningEngines/2691943114377003008"

# Initialize Vertex AI
vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=STAGING_BUCKET,
)

print("=" * 70)
print("🤖 Connecting to Deployed YFinance Agent")
print("=" * 70)

# Get the deployed agent
remote_agent = agent_engines.get(RESOURCE_ID)
print(f"✅ Connected to: {remote_agent.resource_name}")
print(f"📝 Display Name: {remote_agent.display_name}")
print()


async def query_agent_async(user_id: str, message: str):
    """Query the agent asynchronously with streaming support."""
    print(f"📤 User: {message}")
    print("-" * 70)
    
    # Create a session for maintaining conversation history (returns dict)
    session = await remote_agent.async_create_session(user_id=user_id)
    session_id = session.get("id") or session.get("session_id") or session
    print(f"🔗 Session ID: {session_id}\n")
    
    print("📥 Agent Response (streaming):")
    print("-" * 70)
    
    # Stream the response
    events = []
    async for event in remote_agent.async_stream_query(
        user_id=user_id,
        session_id=session_id,
        message=message,
    ):
        events.append(event)
        # Print events as they arrive (optional - can be verbose)
        # print(f"Event: {event}")
    
    # Extract the final text response
    final_text_responses = [
        e for e in events
        if e.get("content", {}).get("parts", [{}])[0].get("text")
        and not e.get("content", {}).get("parts", [{}])[0].get("function_call")
    ]
    
    if final_text_responses:
        final_response = final_text_responses[0]["content"]["parts"][0]["text"]
        print(f"💬 {final_response}")
    else:
        print("⚠️ No text response received")
    
    print()
    return events


def query_agent_sync(message: str):
    """Query the agent synchronously using asyncio.run()."""
    print(f"📤 User: {message}")
    print("-" * 70)
    
    # Run async query in sync context
    result = asyncio.run(_query_sync_helper(message))
    
    print("📥 Agent Response:")
    print("-" * 70)
    print(result)
    print()
    return result


async def _query_sync_helper(message: str):
    """Helper for sync queries."""
    session = await remote_agent.async_create_session(user_id="user_sync")
    session_id = session.get("id") or session.get("session_id") or session
    events = []
    async for event in remote_agent.async_stream_query(
        user_id="user_sync",
        session_id=session_id,
        message=message,
    ):
        events.append(event)
    
    # Extract response
    final = [e for e in events if e.get("content", {}).get("parts", [{}])[0].get("text")
             and not e.get("content", {}).get("parts", [{}])[0].get("function_call")]
    
    if final:
        return final[0]["content"]["parts"][0]["text"]
    return "No response"


async def main_async():
    """Run multiple async queries to demonstrate the agent."""
    print("🚀 Running Async Queries (with streaming support)\n")
    
    user_id = "user_async_123"
    
    # Example queries
    queries = [
        "What is the current price of AAPL stock?",
        "What is the stock price for TSLA?",
        "Tell me about Microsoft",
    ]
    
    for query in queries:
        await query_agent_async(user_id, query)
        print("=" * 70)
        print()


def main_sync():
    """Run synchronous queries (simpler approach)."""
    print("🚀 Running Sync Queries (blocking, no streaming)\n")
    
    # Example queries
    queries = [
        "What is the current price of GOOGL?",
        "Search for information about artificial intelligence",
    ]
    
    for query in queries:
        query_agent_sync(query)
        print("=" * 70)
        print()


if __name__ == "__main__":
    import sys
    
    print("\n" + "=" * 70)
    print("Choose interaction mode:")
    print("=" * 70)
    print("1. Async Mode (with streaming) - recommended")
    print("2. Sync Mode (simpler, blocking)")
    print("3. Interactive Mode (ask your own questions)")
    print("=" * 70)
    
    choice = input("\nEnter your choice (1/2/3): ").strip()
    print()
    
    if choice == "1":
        # Run async queries
        asyncio.run(main_async())
        
    elif choice == "2":
        # Run sync queries
        main_sync()
        
    elif choice == "3":
        # Interactive mode
        print("🎯 Interactive Mode - Type 'quit' or 'exit' to stop\n")
        mode = input("Use async streaming (y) or sync (n)? [y/n]: ").strip().lower()
        use_async = mode == 'y'
        
        if use_async:
            user_id = "interactive_async"
            
            async def interactive_async():
                print("📝 Using async streaming mode...\n")
                while True:
                    user_input = input("\n💬 You: ").strip()
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        print("👋 Goodbye!")
                        break
                    if user_input:
                        await query_agent_async(user_id, user_input)
            
            asyncio.run(interactive_async())
        else:
            print("📝 Using sync mode (wraps async internally)...\n")
            while True:
                user_input = input("\n💬 You: ").strip()
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                if user_input:
                    query_agent_sync(user_input)
    else:
        print("❌ Invalid choice. Exiting.")
        sys.exit(1)

