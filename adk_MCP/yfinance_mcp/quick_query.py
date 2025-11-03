"""
Quick and simple script to query the deployed YFinance Agent.
Just run this file to ask a question!
"""
import asyncio
import vertexai
from vertexai import agent_engines

# Configuration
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

# Connect to the deployed agent
print("🤖 Connecting to deployed agent...")
agent = agent_engines.get(RESOURCE_ID)
print(f"✅ Connected to: {agent.resource_name}\n")

async def query_agent():
    # Query the agent
    question = "What is the current price of AAPL stock?"
    print(f"❓ Question: {question}\n")
    
    print("💬 Response:")
    print("-" * 50)
    
    # Create a session (returns a dict)
    session = await agent.async_create_session(user_id="quick_user")
    session_id = session.get("id") or session.get("session_id") or session
    
    # Stream the query
    events = []
    async for event in agent.async_stream_query(
        user_id="quick_user",
        session_id=session_id,
        message=question,
    ):
        events.append(event)
    
    # Extract final text response
    final_responses = [
        e for e in events
        if e.get("content", {}).get("parts", [{}])[0].get("text")
        and not e.get("content", {}).get("parts", [{}])[0].get("function_call")
    ]
    
    if final_responses:
        print(final_responses[0]["content"]["parts"][0]["text"])
    else:
        print("No response received")

# Run the async query
if __name__ == "__main__":
    asyncio.run(query_agent())

