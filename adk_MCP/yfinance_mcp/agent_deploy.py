import os
import sys
import vertexai
import pathlib
import tempfile
from dotenv import load_dotenv

# Add current directory to path
sys.path.insert(0, str(pathlib.Path(__file__).parent))

from agent import root_agent

load_dotenv()

# Convert all paths to proper Path objects
WORKSPACE_DIR = pathlib.Path(__file__).parent.absolute()
# Normalize workspace path to avoid backslashes being embedded in generated code
WORKSPACE_DIR = pathlib.Path(str(WORKSPACE_DIR).replace('\\', '/'))

# Ensure TEMP_DIR is valid; fallback to the user's home if not set
TEMP_DIR = pathlib.Path(os.environ.get('TEMP') or os.environ.get('TMP') or pathlib.Path.home()).absolute()
# Normalize path separators to forward slashes. Some SDKs generate Python files
# embedding these paths as string literals; on Windows backslashes like "\\U" can
# be interpreted as Unicode escapes, causing the 'unicodeescape' error.
normalized_temp = str(TEMP_DIR).replace('\\', '/')
os.environ['TEMP'] = normalized_temp
os.environ['TMP'] = normalized_temp
os.environ['TMPDIR'] = normalized_temp
# Also set the tempfile module's tempdir so Python tempfile.* helpers use it
tempfile.tempdir = normalized_temp

PROJECT_ID = "main-agent-yfinance"
LOCATION = "us-central1"  
STAGING_BUCKET = "gs://yfinance-bucket-latest"

# Initialize the Vertex AI SDK
vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=STAGING_BUCKET,
)

from vertexai import agent_engines
import asyncio

# Wrap the agent in an AdkApp object
app = agent_engines.AdkApp(
    agent=root_agent,
    enable_tracing=True,
)

async def main():
    # Create a local session to maintain conversation history
    session = await app.async_create_session(user_id="skr_12345")
    print(session)

    print("\n--- Streaming Response ---")
    # Stream the response events asynchronously
    events = []
    async for event in app.async_stream_query(
        user_id="skr_12345",
        session_id=session.id,
        message="What is the current price of AAPL stock?",
    ):
        events.append(event)
        print("Received event:", event)  # Print events as they arrive

    # The full event stream shows the agent's thought process
    print("\n--- Full Event Stream ---")
    for event in events:
        print(event)

    # For quick tests, you can extract just the final text response
    final_text_responses = [
        e for e in events
        if e.get("content", {}).get("parts", [{}])[0].get("text")
        and not e.get("content", {}).get("parts", [{}])[0].get("function_call")
    ]
    if final_text_responses:
        print("\n--- Final Response ---")
        print(final_text_responses[0]["content"]["parts"][0]["text"])

if __name__ == "__main__":
    # Run the async function using asyncio
    asyncio.run(main())