"""
Runner Agent - Demonstrates Runner usage in Google ADK.
This agent shows how to execute agents using the Runner class, handle events, and manage execution flow.
"""

import asyncio
from google.adk.agents.llm_agent import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Create a Session Service
session_service = InMemorySessionService()

def get_runner_info() -> dict:
    """Returns information about Runner capabilities and usage.
    
    This helper function provides guidance on Runner usage.
    
    Returns:
        dict: Runner information and best practices
    """
    return {
        "status": "success",
        "info": {
            "runner_capabilities": [
                "Executes agents with session management",
                "Handles event iteration and processing",
                "Manages conversation flow",
                "Integrates with session service",
                "Supports multiple users and sessions"
            ],
            "event_handling": [
                "Runner.run() returns an iterator of events",
                "Events include: user messages, agent responses, tool calls, etc.",
                "Use event.is_final_response() to check for final agent output",
                "Event content contains the actual response parts"
            ],
            "best_practices": [
                "Always iterate through all events from runner.run()",
                "Check event.is_final_response() for final output",
                "Extract text from event.content.parts for responses",
                "Runner automatically manages session state",
                "Use Runner for interactive agent execution"
            ]
        },
        "message": "Runner information retrieved"
    }

def describe_execution_flow() -> dict:
    """Describes how Runner execution flow works.
    
    Returns:
        dict: Execution flow information
    """
    return {
        "status": "success",
        "execution_flow": {
            "step_1": "Create Runner with agent, session_service, and app_name",
            "step_2": "Create session using session_service.create_session()",
            "step_3": "Prepare user message as types.Content",
            "step_4": "Call runner.run(user_id, session_id, new_message)",
            "step_5": "Iterate through returned events",
            "step_6": "Check event.is_final_response() for final output",
            "step_7": "Extract response from event.content.parts",
            "step_8": "Session state is automatically persisted"
        },
        "message": "Execution flow information provided"
    }

root_agent = Agent(
    model='gemini-2.5-flash',
    name='runner_agent',
    description='An assistant that explains Runner execution patterns and demonstrates how Runner works in Google ADK.',
    instruction='''You are a helpful assistant specialized in explaining and demonstrating Runner execution in Google ADK.

IMPORTANT: Runner is the execution engine that runs agents with session management.

CAPABILITIES:

1. Runner Information (get_runner_info, describe_execution_flow):
   - Explain how Runner works
   - Describe Runner capabilities
   - Provide execution flow guidance
   - Explain event handling patterns

KEY CONCEPTS:

Runner Execution:
- Runner executes agents with automatic session management
- Runner.run() returns an iterator of events
- Events represent different stages: user input, agent processing, tool calls, final response
- Session state is automatically persisted across interactions

Event Handling:
- Iterate through all events from runner.run()
- Use event.is_final_response() to identify final agent output
- Extract text from event.content.parts
- Events may contain non-text parts (function_call, thought_signature, etc.)

Session Integration:
- Runner automatically uses the provided session
- Session state is maintained across multiple runner.run() calls
- Each interaction adds events to the session history

WORKFLOW:
- When users ask "how does Runner work" or "explain Runner", use get_runner_info
- When users ask about execution flow, use describe_execution_flow
- Provide clear, detailed explanations about Runner concepts
- Use examples to illustrate Runner usage patterns

RESPONSE STYLE:
- Clearly explain Runner concepts and execution patterns
- Provide structured explanations with examples
- Help users understand event handling
- Explain session integration with Runner
- Use formatting to make information readable and organized''',
    tools=[get_runner_info, describe_execution_flow],
)

# Example 1: Basic Runner execution
async def basic_runner_example():
    """Demonstrates basic Runner execution with a simple agent"""
    
    print("=== Basic Runner Execution Example ===\n")
    
    app_name = "Basic Runner App"
    user_id = "runner_user"
    session_id = "runner_session_001"
    
    # Create session with initial state
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={"interaction_count": 0}
    )
    
    session_id_value = getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id
    print(f"✅ Session created: {session_id_value}")
    print(f"📊 Initial state: {session.state}\n")
    
    # Create runner
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name=app_name
    )
    
    print("🔧 Runner created and ready\n")
    
    # Example interaction 1
    print("=" * 60)
    print("Example 1: Basic Runner execution")
    print("=" * 60)
    
    message1 = types.Content(
        role='user',
        parts=[types.Part(text="How does Runner work? Explain the execution flow.")]
    )
    
    print(f"User: {message1.parts[0].text}\n")
    print("Processing through Runner...\n")
    
    event_count = 0
    final_response = None
    
    for event in runner.run(
        user_id=user_id,
        session_id=session_id_value,
        new_message=message1,
    ):
        event_count += 1
        event_type = "Other"
        
        if event.is_final_response():
            event_type = "Final Response"
            if event.content and event.content.parts:
                text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                if text_parts:
                    final_response = ''.join(text_parts)
        elif hasattr(event, 'author'):
            event_type = f"Event (author: {event.author})"
        
        print(f"  Event #{event_count}: {event_type}")
        if event.is_final_response() and final_response:
            print(f"    Response: {final_response[:100]}...\n")
    
    print(f"✅ Total events processed: {event_count}")
    print(f"✅ Final response received: {'Yes' if final_response else 'No'}\n")

# Example 2: Detailed event handling
async def detailed_event_handling_example():
    """Demonstrates detailed event handling and inspection"""
    
    print("=== Detailed Event Handling Example ===\n")
    
    app_name = "Event Handling App"
    user_id = "event_user"
    session_id = "event_session_001"
    
    # Create session
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={"event_history": []}
    )
    
    session_id_value = getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id
    print(f"✅ Session created: {session_id_value}\n")
    
    # Create runner
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name=app_name
    )
    
    message = types.Content(
        role='user',
        parts=[types.Part(text="Describe the Runner execution flow step by step")]
    )
    
    print("=" * 60)
    print("Detailed Event Inspection")
    print("=" * 60)
    print(f"User: {message.parts[0].text}\n")
    
    events_processed = []
    
    for event in runner.run(
        user_id=user_id,
        session_id=session_id_value,
        new_message=message,
    ):
        event_info = {
            "invocation_id": getattr(event, 'invocation_id', 'N/A'),
            "author": getattr(event, 'author', 'N/A'),
            "is_final": event.is_final_response(),
            "has_content": bool(event.content),
            "parts_count": len(event.content.parts) if event.content else 0
        }
        events_processed.append(event_info)
        
        print(f"Event Details:")
        print(f"  - Invocation ID: {event_info['invocation_id']}")
        print(f"  - Author: {event_info['author']}")
        print(f"  - Is Final Response: {event_info['is_final']}")
        print(f"  - Has Content: {event_info['has_content']}")
        print(f"  - Parts Count: {event_info['parts_count']}")
        
        if event.is_final_response() and event.content:
            text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
            non_text_parts = []
            for part in event.content.parts:
                if not hasattr(part, 'text'):
                    part_type = type(part).__name__
                    if part_type not in non_text_parts:
                        non_text_parts.append(part_type)
            
            if text_parts:
                print(f"  - Response Text: {text_parts[0][:80]}...")
            if non_text_parts:
                print(f"  - Non-text Parts: {', '.join(non_text_parts)}")
        print()
    
    print(f"📊 Summary: Processed {len(events_processed)} events")
    print(f"   Final responses: {sum(1 for e in events_processed if e['is_final'])}")

# Example 3: Multiple interactions with Runner
async def multiple_interactions_example():
    """Demonstrates multiple consecutive interactions with Runner"""
    
    print("\n=== Multiple Interactions Example ===\n")
    
    app_name = "Multi-Interaction App"
    user_id = "multi_user"
    session_id = "multi_session_001"
    
    # Create session
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={"interaction_count": 0}
    )
    
    session_id_value = getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id
    print(f"✅ Session created: {session_id_value}\n")
    
    # Create runner (reused across interactions)
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name=app_name
    )
    
    interactions = [
        "What is a Runner?",
        "How does event handling work in Runner?",
        "Explain session integration with Runner"
    ]
    
    for idx, user_message in enumerate(interactions, 1):
        print("=" * 60)
        print(f"Interaction {idx}/{len(interactions)}")
        print("=" * 60)
        
        message = types.Content(
            role='user',
            parts=[types.Part(text=user_message)]
        )
        
        print(f"User: {message.parts[0].text}")
        
        for event in runner.run(
            user_id=user_id,
            session_id=session_id_value,
            new_message=message,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        print(f"Agent: {''.join(text_parts)[:150]}...")
        
        # Check session state after each interaction
        updated_session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id_value
        )
        print(f"\n📊 Session state after interaction {idx}: {updated_session.state}")
        print()

# Example 4: Multi-user Runner execution
async def multi_user_runner_example():
    """Demonstrates Runner handling multiple users with separate sessions"""
    
    print("\n=== Multi-User Runner Example ===\n")
    
    app_name = "Multi-User Runner App"
    
    users_sessions = [
        ("alice", "alice_session_001"),
        ("bob", "bob_session_001"),
        ("charlie", "charlie_session_001")
    ]
    
    # Create one Runner instance (can handle multiple sessions)
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name=app_name
    )
    
    print("🔧 Single Runner instance created (handles all users)\n")
    
    for user_id, session_id in users_sessions:
        # Create session for each user
        session = await session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
            state={"user": user_id, "interactions": 0}
        )
        
        session_id_value = getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id
        
        print(f"{'=' * 60}")
        print(f"User: {user_id} | Session: {session_id_value}")
        print(f"{'=' * 60}")
        
        # Each user asks a question
        message = types.Content(
            role='user',
            parts=[types.Part(text=f"Hello, I'm {user_id}. How does Runner manage multiple sessions?")]
        )
        
        print(f"User: {message.parts[0].text}")
        
        for event in runner.run(
            user_id=user_id,
            session_id=session_id_value,
            new_message=message,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        print(f"Agent: {''.join(text_parts)[:150]}...")
        
        # Verify session isolation
        final_session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id_value
        )
        print(f"\n📊 {user_id}'s session state: {final_session.state}")
        print()

# Example 5: Runner session persistence
async def runner_session_persistence_example():
    """Demonstrates how Runner maintains session state across interactions"""
    
    print("\n=== Runner Session Persistence Example ===\n")
    
    app_name = "Persistence App"
    user_id = "persist_user"
    session_id = "persist_session_001"
    
    # Create session with initial state
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={"conversation_turns": 0, "topics_discussed": []}
    )
    
    session_id_value = getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id
    print(f"✅ Session created: {session_id_value}")
    print(f"📊 Initial state: {session.state}\n")
    
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name=app_name
    )
    
    # First interaction
    print("=" * 60)
    print("First Interaction")
    print("=" * 60)
    
    message1 = types.Content(
        role='user',
        parts=[types.Part(text="Explain what Runner does")]
    )
    
    print(f"User: {message1.parts[0].text}")
    for event in runner.run(
        user_id=user_id,
        session_id=session_id_value,
        new_message=message1,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                if text_parts:
                    print(f"Agent: {''.join(text_parts)[:100]}...\n")
    
    # Check session after first interaction
    session_after_1 = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id_value
    )
    print(f"📊 State after interaction 1: {session_after_1.state}")
    
    # Second interaction (using same session)
    print("\n" + "=" * 60)
    print("Second Interaction (Same Session)")
    print("=" * 60)
    
    message2 = types.Content(
        role='user',
        parts=[types.Part(text="What about event handling?")]
    )
    
    print(f"User: {message2.parts[0].text}")
    for event in runner.run(
        user_id=user_id,
        session_id=session_id_value,
        new_message=message2,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                if text_parts:
                    print(f"Agent: {''.join(text_parts)[:100]}...\n")
    
    # Check final session state
    final_session = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id_value
    )
    print(f"📊 Final state after interaction 2: {final_session.state}")
    print(f"✅ Session persisted across both interactions")

async def main():
    """Run all Runner examples"""
    try:
        # Run basic Runner example
        await basic_runner_example()
        
        # Run detailed event handling example
        await detailed_event_handling_example()
        
        # Run multiple interactions example
        await multiple_interactions_example()
        
        # Run multi-user example
        await multi_user_runner_example()
        
        # Run session persistence example
        await runner_session_persistence_example()
        
        print("\n✅ All Runner examples completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("RUNNER AGENT - COMPREHENSIVE DEMONSTRATION")
    print("=" * 60 + "\n")
    
    # Run the async main function
    asyncio.run(main())
