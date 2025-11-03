"""
Agent Deployment Script for Master MCP Agent
Deploys the master orchestrator agent to Vertex AI
"""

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
# Normalize path separators to forward slashes
normalized_temp = str(TEMP_DIR).replace('\\', '/')
os.environ['TEMP'] = normalized_temp
os.environ['TMP'] = normalized_temp
os.environ['TMPDIR'] = normalized_temp
tempfile.tempdir = normalized_temp

PROJECT_ID = os.getenv("PROJECT_ID", "master-mcp-agent-project")
LOCATION = os.getenv("LOCATION", "us-central1")
STAGING_BUCKET = os.getenv("STAGING_BUCKET", "gs://master-mcp-bucket")

# Initialize the Vertex AI SDK
vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=STAGING_BUCKET,
)

import asyncio

# Try to import AdkApp - may not be available in all environments
try:
    from vertexai import agent_engines
    ADK_APP_AVAILABLE = True
except ImportError:
    ADK_APP_AVAILABLE = False
    print("Warning: vertexai.agent_engines.AdkApp not available. Using alternative approach.")

# Wrap the agent in an AdkApp object if available
if ADK_APP_AVAILABLE:
    try:
        app = agent_engines.AdkApp(
            agent=root_agent,
            enable_tracing=True,
        )
    except Exception as e:
        print(f"Warning: Could not create AdkApp: {e}")
        ADK_APP_AVAILABLE = False
        app = None
else:
    app = None


async def test_local():
    """Test the agent locally before deployment"""
    print("\n" + "="*80)
    print("🧪 TESTING MASTER MCP AGENT LOCALLY")
    print("="*80)
    
    if not ADK_APP_AVAILABLE or app is None:
        print("⚠️  AdkApp not available. Testing agent functions directly...")
        from agent import orchestrate_workflow, delegate_to_agent
        
        print("\n--- Testing Orchestration Query ---")
        workflow = orchestrate_workflow(
            "Create a complete test automation workflow for a new login feature with Figma designs and Rally stories"
        )
        print("Workflow Plan:")
        print(workflow[:500] + "..." if len(workflow) > 500 else workflow)
        
        print("\n--- Testing Agent Delegation ---")
        result = delegate_to_agent(
            "design_analysis_agent",
            "Fetch Figma designs and generate test scenarios"
        )
        print("Delegation Result:")
        print(result[:500] + "..." if len(result) > 500 else result)
        
        print("\n" + "="*80)
        print("✅ LOCAL TEST COMPLETED (Direct Function Testing)")
        print("="*80)
        return
    
    # Create a local session
    session = await app.async_create_session(user_id="test_user_001")
    print(f"✓ Session created: {session.id}")
    
    print("\n--- Testing Orchestration Query ---")
    events = []
    async for event in app.async_stream_query(
        user_id="test_user_001",
        session_id=session.id,
        message="Create a complete test automation workflow for a new login feature with Figma designs and Rally stories",
    ):
        events.append(event)
        # Print key events
        if event.get("content"):
            print(".", end="", flush=True)
    
    # Extract final response
    final_text_responses = [
        e for e in events
        if e.get("content", {}).get("parts", [{}])[0].get("text")
        and not e.get("content", {}).get("parts", [{}])[0].get("function_call")
    ]
    
    if final_text_responses:
        print("\n\n--- Final Response ---")
        print(final_text_responses[0]["content"]["parts"][0]["text"])
    
    print("\n" + "="*80)
    print("✅ LOCAL TEST COMPLETED")
    print("="*80)


async def test_design_analysis():
    """Test Agent 1: Design Analysis"""
    print("\n" + "="*80)
    print("🎨 TESTING DESIGN ANALYSIS AGENT")
    print("="*80)
    
    if not ADK_APP_AVAILABLE or app is None:
        print("⚠️  AdkApp not available. Testing design analysis functions directly...")
        from agent import fetch_figma_designs, parse_rally_stories, generate_test_scenarios
        
        figma_url = "https://www.figma.com/file/ABC123/Login-Dashboard"
        print(f"\n--- Fetching Figma designs from: {figma_url} ---")
        design_data = fetch_figma_designs(figma_url)
        print("Figma Data:")
        print(design_data[:300] + "..." if len(design_data) > 300 else design_data)
        
        story_ids = "US1234, US5678"
        print(f"\n--- Parsing Rally stories: {story_ids} ---")
        rally_data = parse_rally_stories(story_ids)
        print("Rally Data:")
        print(rally_data[:300] + "..." if len(rally_data) > 300 else rally_data)
        
        print("\n--- Generating test scenarios ---")
        scenarios = generate_test_scenarios(design_data, rally_data)
        print("Test Scenarios:")
        print(scenarios[:500] + "..." if len(scenarios) > 500 else scenarios)
        return
    
    session = await app.async_create_session(user_id="test_user_002")
    
    events = []
    async for event in app.async_stream_query(
        user_id="test_user_002",
        session_id=session.id,
        message="Fetch Figma designs from https://www.figma.com/file/ABC123 and parse Rally stories US1234, US5678, then generate test scenarios",
    ):
        events.append(event)
        print(".", end="", flush=True)
    
    final_text_responses = [
        e for e in events
        if e.get("content", {}).get("parts", [{}])[0].get("text")
        and not e.get("content", {}).get("parts", [{}])[0].get("function_call")
    ]
    
    if final_text_responses:
        print("\n\n--- Design Analysis Result ---")
        print(final_text_responses[0]["content"]["parts"][0]["text"])


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Deploy Master MCP Agent")
    parser.add_argument(
        "--mode",
        choices=["test", "deploy"],
        default="test",
        help="Run in test mode (local) or deploy mode"
    )
    
    args = parser.parse_args()
    
    if args.mode == "test":
        print("Running in LOCAL TEST mode...")
        asyncio.run(test_local())
        asyncio.run(test_design_analysis())
    else:
        print("Deployment to Vertex AI not yet implemented.")
        print("Use the deployment/deploy.py script for full deployment.")

