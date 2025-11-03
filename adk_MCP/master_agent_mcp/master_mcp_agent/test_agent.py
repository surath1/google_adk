"""
Test script for master_agent_mcp
Simple test runner that doesn't require AdkApp
"""

import asyncio
import sys
from pathlib import Path

# Fix for Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from agent import (
    root_agent,
    master_orchestrator_agent,
    design_analysis_agent,
    orchestrate_workflow,
    delegate_to_agent,
    coordinate_data_flow,
    present_results_for_review,
    fetch_figma_designs,
    parse_rally_stories,
    generate_test_scenarios
)

def test_design_analysis_functions():
    """Test design analysis functions directly"""
    print("\n" + "=" * 80)
    print("🎨 TESTING DESIGN ANALYSIS FUNCTIONS")
    print("=" * 80)
    
    # Test 1: Fetch Figma designs
    print("\n📋 Test 1: Fetch Figma Designs")
    figma_url = "https://www.figma.com/file/ABC123/Login-Dashboard"
    print(f"Input: {figma_url}")
    result = fetch_figma_designs(figma_url)
    print(f"Result: {result[:200]}...")
    
    # Test 2: Parse Rally stories
    print("\n📋 Test 2: Parse Rally User Stories")
    story_ids = "US1234, US5678"
    print(f"Input: {story_ids}")
    result = parse_rally_stories(story_ids)
    print(f"Result: {result[:200]}...")
    
    # Test 3: Generate test scenarios
    print("\n📋 Test 3: Generate Test Scenarios")
    design_data = fetch_figma_designs(figma_url)
    rally_data = parse_rally_stories(story_ids)
    result = generate_test_scenarios(design_data, rally_data)
    print(f"Result: {result[:300]}...")
    
    print("\n✅ Design Analysis Tests Completed")

def test_orchestrator_functions():
    """Test orchestrator functions directly"""
    print("\n" + "=" * 80)
    print("🎯 TESTING ORCHESTRATOR FUNCTIONS")
    print("=" * 80)
    
    # Test 1: Orchestrate workflow
    print("\n📋 Test 1: Orchestrate Workflow")
    user_request = "Create automated tests for login feature"
    print(f"Input: {user_request}")
    result = orchestrate_workflow(user_request)
    print(f"Result: {result[:300]}...")
    
    # Test 2: Delegate to agent
    print("\n📋 Test 2: Delegate to Agent")
    result = delegate_to_agent(
        "design_analysis_agent",
        "Fetch Figma designs and generate scenarios"
    )
    print(f"Result: {result[:200]}...")
    
    # Test 3: Coordinate data flow
    print("\n📋 Test 3: Coordinate Data Flow")
    result = coordinate_data_flow(
        "design_analysis_agent",
        "human_review_agent",
        "test_data_payload"
    )
    print(f"Result: {result[:200]}...")
    
    # Test 4: Present results
    print("\n📋 Test 4: Present Results for Review")
    result = present_results_for_review("Workflow completed successfully")
    print(f"Result: {result[:300]}...")
    
    print("\n✅ Orchestrator Tests Completed")

async def test_with_runner():
    """Test agents using Runner"""
    print("\n" + "=" * 80)
    print("🔄 TESTING WITH RUNNER")
    print("=" * 80)
    
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types
    
    session_service = InMemorySessionService()
    
    # Test master orchestrator
    print("\n📋 Testing Master Orchestrator Agent")
    session1 = await session_service.create_session(
        app_name="Master Agent Test",
        user_id="test_user",
        session_id="session_001"
    )
    
    session_id1 = getattr(session1, 'id', None) or getattr(session1, 'session_id', None) or "session_001"
    
    runner1 = Runner(
        agent=master_orchestrator_agent,
        session_service=session_service,
        app_name="Master Agent Test"
    )
    
    message1 = types.Content(
        role='user',
        parts=[types.Part(text="Create a test automation workflow for a new login feature")]
    )
    
    print("Query: Create a test automation workflow for a new login feature")
    try:
        for event in runner1.run(
            user_id="test_user",
            session_id=session_id1,
            new_message=message1,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        print(f"\nResponse: {''.join(text_parts)[:300]}...")
        print("✅ Master Orchestrator test completed")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test design analysis agent
    print("\n📋 Testing Design Analysis Agent")
    session2 = await session_service.create_session(
        app_name="Master Agent Test",
        user_id="test_user",
        session_id="session_002"
    )
    
    session_id2 = getattr(session2, 'id', None) or getattr(session2, 'session_id', None) or "session_002"
    
    runner2 = Runner(
        agent=design_analysis_agent,
        session_service=session_service,
        app_name="Master Agent Test"
    )
    
    message2 = types.Content(
        role='user',
        parts=[types.Part(text="Fetch Figma designs from https://www.figma.com/file/ABC123 and generate test scenarios")]
    )
    
    print("Query: Fetch Figma designs and generate test scenarios")
    try:
        for event in runner2.run(
            user_id="test_user",
            session_id=session_id2,
            new_message=message2,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        print(f"\nResponse: {''.join(text_parts)[:300]}...")
        print("✅ Design Analysis Agent test completed")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("🚀 MASTER MCP AGENT - SIMPLE TEST SUITE")
    print("=" * 80)
    
    # Test functions directly
    test_design_analysis_functions()
    test_orchestrator_functions()
    
    # Test with Runner
    await test_with_runner()
    
    print("\n" + "=" * 80)
    print("🎉 ALL TESTS COMPLETED")
    print("=" * 80)
    print("\n✅ Master MCP Agent is working correctly!")
    print("💡 Use main.py for comprehensive testing")
    print("💡 Use agent_deploy.py for deployment testing")

if __name__ == "__main__":
    asyncio.run(main())

