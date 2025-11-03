"""
State Agent - Demonstrates state management in Google ADK.
This agent shows how to manage and update session state effectively.
State in ADK is stored in sessions and can be updated using EventActions with state_delta.
"""

import asyncio
from google.adk.agents.llm_agent import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.events import Event, EventActions
from google.adk.runners import Runner
from google.genai import types
from dotenv import load_dotenv
import time

load_dotenv()

# Create a Session Service
session_service = InMemorySessionService()

async def get_state_value(app_name: str = "State App", user_id: str = "demo_user", session_id: str = "demo_session", key: str = "") -> dict:
    """Retrieves a specific value from session state.
    
    When called from Runner context, use default app_name, user_id, and session_id.
    
    Args:
        app_name: The application name (default: current Runner app_name)
        user_id: User identifier (default: current Runner user_id)
        session_id: Session identifier (default: current Runner session_id)
        key: State key to retrieve (e.g., "user:login_count", "app:version")
        
    Returns:
        dict: State value or error message
    """
    if not key:
        return {
            "status": "error",
            "message": "State key is required"
        }
    
    try:
        session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        if key in session.state:
            return {
                "status": "success",
                "key": key,
                "value": session.state[key],
                "message": f"State '{key}' = {session.state[key]}"
            }
        else:
            return {
                "status": "error",
                "message": f"State key '{key}' not found in session state"
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve state: {str(e)}"
        }

async def get_all_state(app_name: str = "State App", user_id: str = "demo_user", session_id: str = "demo_session") -> dict:
    """Retrieves all state values from session.
    
    When called from Runner context, use default parameters.
    
    Args:
        app_name: The application name (default: current Runner app_name)
        user_id: User identifier (default: current Runner user_id)
        session_id: Session identifier (default: current Runner session_id)
        
    Returns:
        dict: All state key-value pairs and summary
    """
    try:
        session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        state = session.state
        return {
            "status": "success",
            "state": state,
            "keys": list(state.keys()),
            "count": len(state),
            "message": f"Session has {len(state)} state variable(s)"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve state: {str(e)}"
        }

async def update_state_value(app_name: str = "State App", user_id: str = "demo_user", session_id: str = "demo_session", key: str = "", value: str = "") -> dict:
    """Updates a specific value in session state using EventActions.
    
    When called from Runner context, use default parameters.
    State is updated using EventActions with state_delta.
    
    Args:
        app_name: The application name (default: current Runner app_name)
        user_id: User identifier (default: current Runner user_id)
        session_id: Session identifier (default: current Runner session_id)
        key: State key to update (e.g., "user:login_count", "app:theme")
        value: New value (as string, will be parsed appropriately)
        
    Returns:
        dict: Status and confirmation
    """
    if not key:
        return {
            "status": "error",
            "message": "State key is required"
        }
    
    try:
        session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        # Parse value appropriately (try int, float, bool, then string)
        parsed_value = value
        try:
            if value.lower() in ['true', 'false']:
                parsed_value = value.lower() == 'true'
            elif '.' in value and value.replace('.', '').isdigit():
                parsed_value = float(value)
            elif value.isdigit() or (value.startswith('-') and value[1:].isdigit()):
                parsed_value = int(value)
        except:
            parsed_value = value
        
        # Create state update event
        state_changes = {key: parsed_value}
        event = Event(
            invocation_id=f"inv_update_{key}_{int(time.time())}",
            author="agent",
            actions=EventActions(state_delta=state_changes),
            timestamp=time.time()
        )
        
        await session_service.append_event(session, event)
        
        return {
            "status": "success",
            "message": f"State '{key}' updated to '{parsed_value}'",
            "key": key,
            "value": parsed_value
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to update state: {str(e)}"
        }

async def increment_state_counter(app_name: str = "State App", user_id: str = "demo_user", session_id: str = "demo_session", counter_key: str = "", increment: int = 1) -> dict:
    """Increments a counter in session state.
    
    When called from Runner context, use default parameters.
    
    Args:
        app_name: The application name (default: current Runner app_name)
        user_id: User identifier (default: current Runner user_id)
        session_id: Session identifier (default: current Runner session_id)
        counter_key: Key for the counter (e.g., "user:login_count", "app:request_count")
        increment: Amount to increment (default: 1, can be negative)
        
    Returns:
        dict: Status and new counter value
    """
    if not counter_key:
        return {
            "status": "error",
            "message": "Counter key is required"
        }
    
    try:
        session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        current_value = session.state.get(counter_key, 0)
        new_value = current_value + increment
        
        # Create state update event
        state_changes = {counter_key: new_value}
        event = Event(
            invocation_id=f"inv_increment_{counter_key}_{int(time.time())}",
            author="agent",
            actions=EventActions(state_delta=state_changes),
            timestamp=time.time()
        )
        
        await session_service.append_event(session, event)
        
        return {
            "status": "success",
            "message": f"Counter '{counter_key}' incremented from {current_value} to {new_value}",
            "counter_key": counter_key,
            "previous_value": current_value,
            "new_value": new_value
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to increment counter: {str(e)}"
        }

def get_state_info() -> dict:
    """Returns information about state management conventions and best practices.
    
    This is a helper function that provides guidance on state management.
    
    Returns:
        dict: State management information
    """
    return {
        "status": "success",
        "info": {
            "state_prefixes": {
                "user:": "User-specific data (e.g., user:login_count, user:preferences)",
                "app:": "Application-level state (e.g., app:version, app:last_activity)",
                "temp:": "Temporary state (will be discarded after session)"
            },
            "best_practices": [
                "Use prefixes to organize state (user:, app:, temp:)",
                "State is persisted across interactions in a session",
                "Use EventActions with state_delta to update state",
                "temp: prefixed state is automatically discarded",
                "State updates are atomic and safe"
            ],
            "common_state_keys": [
                "user:login_count",
                "user:preferences",
                "user:last_activity",
                "app:version",
                "app:theme",
                "app:last_activity"
            ]
        },
        "message": "State management information retrieved"
    }

root_agent = Agent(
    model='gemini-2.5-flash',
    name='state_agent',
    description='An assistant that manages and tracks session state, including user preferences, counters, and application state.',
    instruction='''You are a helpful assistant specialized in state management.

IMPORTANT: When you are called through a Runner, you have access to the current session context.
The state tools have default parameters that match the current Runner session.
Simply call state functions with default parameters when working with the current session.

CAPABILITIES:

1. State Retrieval (get_state_value, get_all_state):
   - Retrieve specific values from session state using get_state_value
   - View all state variables at once using get_all_state
   - Access state keys and their values
   - When in Runner context, use default app_name, user_id, and session_id

2. State Updates (update_state_value, increment_state_counter):
   - Update state values dynamically using update_state_value
   - Increment counters and track metrics using increment_state_counter
   - Manage user preferences in state
   - Maintain application state across interactions
   - When in Runner context, use default parameters

3. State Information (get_state_info):
   - Get information about state management conventions
   - Understand state prefixes and best practices
   - Learn about common state patterns

WORKFLOW:
- When users ask "what is my state" or "show my state", use get_all_state with defaults
- When users ask about a specific state value, use get_state_value with the key
- When users want to update state, use update_state_value with defaults
- When users want to increment a counter, use increment_state_counter
- When users ask about state management, use get_state_info
- Do NOT ask users for app_name, user_id, or session_id when in Runner context - use the defaults

STATE CONVENTIONS:
- Use prefixes for state organization: user:, app:, temp:
- user: for user-specific data (e.g., user:login_count, user:preferences)
- app: for application-level state (e.g., app:version, app:theme)
- temp: for temporary state (will be discarded automatically)
- State is persisted across interactions within a session

RESPONSE STYLE:
- Clearly present state information in an organized format
- Show state changes transparently (previous value → new value)
- Explain state management concepts when needed
- Use state to provide personalized responses
- Help users understand how state affects their experience
- When showing state, group by prefix (user:, app:, temp:) for clarity''',
    tools=[get_state_value, get_all_state, update_state_value, increment_state_counter, get_state_info],
)

# Example 1: Basic state management
async def basic_state_example():
    """Demonstrates basic state management operations"""
    
    print("=== Basic State Management Example ===\n")
    
    app_name = "State Demo App"
    user_id = "user_123"
    session_id = "state_session_001"
    
    # Create session with initial state
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={
            "user:login_count": 0,
            "user:preferences": {"theme": "light"},
            "app:version": "1.0.0",
            "app:theme": "default",
            "counter": 0
        }
    )
    
    session_id_value = getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id
    print(f"✅ Session created: {session_id_value}")
    print(f"📊 Initial state: {session.state}\n")
    
    # Retrieve all state
    print("Retrieving all state...")
    all_state = await get_all_state(app_name, user_id, session_id_value)
    print(f"  {all_state['message']}")
    print(f"  State keys: {', '.join(all_state['keys'])}\n")
    
    # Get specific state value
    print("Retrieving specific state value...")
    login_count = await get_state_value(app_name, user_id, session_id_value, "user:login_count")
    print(f"  {login_count['message']}\n")
    
    # Update state
    print("Updating state...")
    update_result = await update_state_value(app_name, user_id, session_id_value, "user:login_count", "1")
    print(f"  {update_result['message']}")
    
    # Increment counter
    print("\nIncrementing counter...")
    increment_result = await increment_state_counter(app_name, user_id, session_id_value, "counter", 1)
    print(f"  {increment_result['message']}")
    
    # Retrieve updated state
    print("\nRetrieving updated state...")
    updated_session = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id_value
    )
    print(f"  Updated state: {updated_session.state}")

# Example 2: State with Runner
async def state_with_runner_example():
    """Demonstrates state agent with Runner"""
    
    print("\n=== State with Runner Example ===\n")
    
    app_name = "State App"
    user_id = "demo_user"
    session_id = "demo_session"
    
    # Create session with initial state
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={
            "user:login_count": 0,
            "user:preferences": {},
            "app:version": "1.0.0"
        }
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
    
    # Example interaction 1: Get all state
    print("=" * 60)
    print("Example 1: Retrieving all state")
    print("=" * 60)
    
    message1 = types.Content(
        role='user',
        parts=[types.Part(text="What is my current session state?")]
    )
    
    print(f"User: {message1.parts[0].text}")
    agent_response1 = ""
    if session_id_value:
        for event in runner.run(
            user_id=user_id,
            session_id=session_id_value,
            new_message=message1,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        agent_response1 = ''.join(text_parts)
                        print(f"Agent: {agent_response1}\n")
    
    # Example interaction 2: Update state
    print("=" * 60)
    print("Example 2: Updating state")
    print("=" * 60)
    
    message2 = types.Content(
        role='user',
        parts=[types.Part(text="Update my login count to 5")]
    )
    
    print(f"User: {message2.parts[0].text}")
    agent_response2 = ""
    if session_id_value:
        for event in runner.run(
            user_id=user_id,
            session_id=session_id_value,
            new_message=message2,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        agent_response2 = ''.join(text_parts)
                        print(f"Agent: {agent_response2}\n")
    
    # Example interaction 3: Increment counter
    print("=" * 60)
    print("Example 3: Incrementing state counter")
    print("=" * 60)
    
    message3 = types.Content(
        role='user',
        parts=[types.Part(text="Increment the login count by 1")]
    )
    
    print(f"User: {message3.parts[0].text}")
    agent_response3 = ""
    if session_id_value:
        for event in runner.run(
            user_id=user_id,
            session_id=session_id_value,
            new_message=message3,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        agent_response3 = ''.join(text_parts)
                        print(f"Agent: {agent_response3}\n")
    
    # Show final state
    print("=" * 60)
    print("Final Session State:")
    print("=" * 60)
    final_session = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id_value
    )
    print(f"State: {final_session.state}")

# Example 3: State prefixes demonstration
async def state_prefixes_example():
    """Demonstrates state prefixes (user:, app:, temp:)"""
    
    print("\n=== State Prefixes Example ===\n")
    
    app_name = "State Prefixes App"
    user_id = "user_456"
    session_id = "prefix_session"
    
    # Create session with initial state using prefixes
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={
            "user:login_count": 0,
            "user:last_login": None,
            "app:version": "1.0.0",
            "app:theme": "light",
            "temp:session_token": None
        }
    )
    
    session_id_value = getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id
    print(f"✅ Session created with prefixed state")
    print(f"📊 Initial state: {session.state}\n")
    
    # Update user state
    print("Updating user state...")
    await update_state_value(app_name, user_id, session_id_value, "user:login_count", "1")
    await update_state_value(app_name, user_id, session_id_value, "user:last_login", str(time.time()))
    
    # Update app state
    print("Updating app state...")
    await update_state_value(app_name, user_id, session_id_value, "app:theme", "dark")
    
    # Update temp state
    print("Updating temp state...")
    await update_state_value(app_name, user_id, session_id_value, "temp:session_token", "abc123")
    
    # Show final state
    final_session = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id_value
    )
    
    print("\n📊 Final state (after updates):")
    print(f"  User state (user:*):")
    for key, value in final_session.state.items():
        if key.startswith("user:"):
            print(f"    {key}: {value}")
    
    print(f"\n  App state (app:*):")
    for key, value in final_session.state.items():
        if key.startswith("app:"):
            print(f"    {key}: {value}")
    
    print(f"\n  Temp state (temp:*):")
    temp_keys = [key for key in final_session.state.keys() if key.startswith("temp:")]
    if temp_keys:
        for key in temp_keys:
            print(f"    {key}: {final_session.state[key]}")
    else:
        print("    (temp: keys are typically discarded)")

async def main():
    """Run all state examples"""
    try:
        # Run basic state example
        await basic_state_example()
        
        # Run state with Runner example
        await state_with_runner_example()
        
        # Run state prefixes example
        await state_prefixes_example()
        
        print("\n✅ All state examples completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("STATE AGENT - COMPREHENSIVE DEMONSTRATION")
    print("=" * 60 + "\n")
    
    # Run the async main function
    asyncio.run(main())
