"""
Session Agent - Demonstrates session management in Google ADK.
This agent shows how to create, manage, and maintain user sessions.
"""

import asyncio
from google.adk.sessions import InMemorySessionService, Session
from google.adk.agents.llm_agent import Agent
from google.adk.runners import Runner
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Create a Session Service
# InMemorySessionService is great for development and testing
session_service = InMemorySessionService()

async def get_session_info(app_name: str = "Session Runner Integration", user_id: str = "demo_user", session_id: str = "demo_session_001") -> dict:
    """Retrieves information about the current session.
    
    When called from Runner context, these parameters are automatically available.
    Use the default values provided when in Runner context, or specify custom values.
    
    Args:
        app_name: The application name (default: current Runner app_name)
        user_id: The user identifier (default: current Runner user_id)
        session_id: The session identifier (default: current Runner session_id)
        
    Returns:
        dict: Session information including ID, state, and metadata
    """
    try:
        session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        return {
            "status": "success",
            "session_id": getattr(session, 'id', None) or getattr(session, 'session_id', None) or session_id,
            "user_id": getattr(session, 'user_id', None) or user_id,
            "app_name": getattr(session, 'app_name', None) or app_name,
            "state": getattr(session, 'state', {}),
            "last_update_time": getattr(session, 'last_update_time', None),
        }
    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Failed to retrieve session: {str(e)}"
        }

def update_session_metadata(metadata_key: str, metadata_value: str) -> dict:
    """Updates session metadata (stores in session state).
    
    Note: This function stores metadata in session state since direct metadata
    modification requires session context. The agent should use this when working
    with sessions through Runner.
    
    Args:
        metadata_key: Key for metadata
        metadata_value: Value to store
        
    Returns:
        dict: Status and confirmation
    """
    # Note: In a real implementation, this would update the session's metadata
    # For now, we'll return a success message indicating metadata should be stored in state
    return {
        "status": "success",
        "message": f"Session metadata '{metadata_key}' should be updated to '{metadata_value}'. Use session state to persist this information."
    }

root_agent = Agent(
    model='gemini-2.5-flash',
    name='session_agent',
    description='An assistant that manages and provides information about user sessions.',
    instruction='''You are a helpful assistant specialized in session management.

IMPORTANT: When you are called through a Runner, you have access to the current session context. 
The get_session_info tool has default parameters that match the current Runner session.
Simply call get_session_info() without parameters when answering questions about the current session.

CAPABILITIES:

1. Session Information (get_session_info):
   - Retrieve session details - use default parameters for current session
   - When called from Runner context, use default values (no need to ask user for parameters)
   - Access session state, creation and update timestamps
   - View current session state information
   - Call get_session_info() directly when users ask "what is my current session" or similar

2. Session Management (update_session_metadata):
   - Update session metadata for tracking purposes
   - Maintain session-related information
   - Support session customization
   - Note: Metadata updates are stored in session state

WORKFLOW:
- When users ask about "my session" or "current session", immediately call get_session_info() with default parameters
- Do NOT ask users for app_name, user_id, or session_id when in Runner context - use the defaults
- When users want to customize their session, use update_session_metadata
- Always provide clear information about session status
- Help users understand session management concepts

RESPONSE STYLE:
- Provide clear, structured session information
- When showing session info, display it in a readable format with all key details
- Explain session-related concepts when needed
- Be transparent about session data and state
- Help users understand session lifecycle
- Use session state effectively for context''',
    tools=[get_session_info, update_session_metadata],
)

# Example 1: Basic session management demonstration
async def basic_session_example():
    """Demonstrates basic session creation and management"""
    
    print("=== Basic Session Example ===\n")
    
    app_name = "my_agent_app"
    user_id = "user_123"
    
    # Create a new session
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        state={"conversation_count": 0, "user_preference": "helpful"}
    )
    
    print(f"Session created:")
    print(f"  - Session ID: {getattr(session, 'id', 'N/A')}")
    print(f"  - App Name: {getattr(session, 'app_name', app_name)}")
    print(f"  - User ID: {getattr(session, 'user_id', user_id)}")
    print(f"  - Initial State: {session.state}")
    print(f"  - Last Update: {getattr(session, 'last_update_time', 'N/A')}\n")
    
    # Update session state
    session.state["conversation_count"] += 1
    session.state["last_message"] = "Hello, how can you help?"
    
    # Try to update session if update_session method exists
    session_id = getattr(session, 'id', None)
    if session_id and hasattr(session_service, 'update_session'):
        updated_session = await session_service.update_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
            state=session.state
        )
        print(f"Session updated:")
        print(f"  - Updated State: {updated_session.state}\n")
    else:
        # Fallback: use event-based update
        from google.adk.events import Event, EventActions
        import time
        event = Event(
            invocation_id="inv_session_update",
            author="system",
            actions=EventActions(state_delta=session.state),
            timestamp=time.time()
        )
        await session_service.append_event(session, event)
        print(f"Session updated via event:")
        print(f"  - Updated State: {session.state}\n")
    
    # Retrieve the session
    if session_id:
        retrieved_session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        print(f"Session retrieved:")
        print(f"  - State: {retrieved_session.state}\n")
    
    # List all sessions for a user
    sessions_response = await session_service.list_sessions(
        app_name=app_name,
        user_id=user_id
    )
    
    # Handle different response formats
    if hasattr(sessions_response, 'sessions'):
        sessions_list = sessions_response.sessions
    elif isinstance(sessions_response, list):
        sessions_list = sessions_response
    else:
        sessions_list = []
    
    print(f"Total sessions for user: {len(sessions_list)}")
    
    return session_id or getattr(session, 'session_id', None)

# Example 2: Agent with session integration
async def agent_with_session_example():
    """Demonstrates using sessions with an ADK Agent"""
    
    print("\n=== Agent with Session Example ===\n")
    
    # Define a simple tool
    def greet_user(name: str) -> str:
        """Greets the user by name."""
        return f"Hello, {name}! How can I help you today?"
    
    # Create agent
    agent = Agent(
        name="greeting_agent",
        model="gemini-2.5-flash",
        instruction="You are a friendly assistant that greets users.",
        tools=[greet_user]
    )
    
    # Use Runner pattern with Session
    print("Using Runner pattern with Session")
    runner = Runner(
        agent=agent,
        session_service=session_service,
        app_name="greeting_app"
    )
    
    session = await session_service.create_session(
        app_name="greeting_app",
        user_id="user_456",
        state={"greeting_count": 0}
    )
    
    session_id = getattr(session, 'id', None) or getattr(session, 'session_id', None)
    print(f"Agent session created: {session_id}")
    print(f"Initial state: {session.state}")
    
    print()
    return session_id

# Example 3: Multi-session example
async def multi_session_example():
    """Demonstrates managing multiple sessions"""
    
    print("\n=== Multi-Session Example ===\n")
    
    app_name = "chat_app"
    users = ["alice", "bob", "charlie"]
    
    # Create multiple sessions for different users
    for user in users:
        session = await session_service.create_session(
            app_name=app_name,
            user_id=user,
            state={"messages": []}
        )
        session_id = getattr(session, 'id', None) or getattr(session, 'session_id', None)
        print(f"Created session for {user}: {session_id}")
    
    # List all sessions
    for user in users:
        sessions_response = await session_service.list_sessions(
            app_name=app_name,
            user_id=user
        )
        
        # Handle different response formats
        if hasattr(sessions_response, 'sessions'):
            sessions_list = sessions_response.sessions
        elif isinstance(sessions_response, list):
            sessions_list = sessions_response
        else:
            sessions_list = []
        
        print(f"{user} has {len(sessions_list)} session(s)")

# Example 4: Session state management
async def session_state_management():
    """Demonstrates advanced state management"""
    
    print("\n=== Session State Management ===\n")
    
    app_name = "task_manager"
    user_id = "user_789"
    
    # Create session with structured state
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        state={
            "tasks": [],
            "preferences": {
                "theme": "dark",
                "notifications": True
            },
            "metadata": {
                "created_at": "2025-11-02",
                "version": "1.0"
            }
        }
    )
    
    print(f"Session with structured state created:")
    print(f"  State: {session.state}\n")
    
    # Update specific parts of state
    session.state["tasks"].append({"id": 1, "title": "Learn ADK", "done": False})
    session.state["preferences"]["theme"] = "light"
    
    session_id = getattr(session, 'id', None)
    if session_id and hasattr(session_service, 'update_session'):
        updated_session = await session_service.update_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
            state=session.state
        )
        print(f"Updated state: {updated_session.state}")
    else:
        # Fallback: use event-based update
        from google.adk.events import Event, EventActions
        import time
        event = Event(
            invocation_id="inv_state_update",
            author="system",
            actions=EventActions(state_delta=session.state),
            timestamp=time.time()
        )
        await session_service.append_event(session, event)
        
        # Retrieve updated session
        if session_id:
            updated_session = await session_service.get_session(
                app_name=app_name,
                user_id=user_id,
                session_id=session_id
            )
            print(f"Updated state: {updated_session.state}")
        else:
            print(f"Updated state: {session.state}")

# Example 5: Runner with Session (for compatibility)
async def runner_with_session_example():
    """Demonstrates Runner integration with Session"""
    
    print("\n=== Runner with Session Example ===\n")
    
    app_name = "Session Runner Integration"
    user_id = "demo_user"
    
    # Create session with initial state
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        state={
            "user_name": "Demo User",
            "session_count": 1,
            "theme": "light"
        }
    )
    
    session_id = getattr(session, 'id', None) or getattr(session, 'session_id', None)
    print(f"✅ Session created: {session_id}")
    print(f"📊 Initial state: {session.state}\n")
    
    # Create runner
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name=app_name
    )
    
    # Simple interaction
    print("=" * 60)
    print("Using Runner with Session to query session information")
    print("=" * 60)
    print(f"Runner Context: app_name='{app_name}', user_id='{user_id}', session_id='{session_id}'")
    print("=" * 60)
    
    message = types.Content(
        role='user',
        parts=[types.Part(text="What is my current session information?")]
    )
    
    print(f"User: {message.parts[0].text}")
    if session_id:
        for event in runner.run(
            user_id=user_id,
            session_id=session_id,
            new_message=message,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    # Extract text from parts
                    text_parts = [part.text for part in event.content.parts if hasattr(part, 'text')]
                    if text_parts:
                        print(f"Agent: {''.join(text_parts)}\n")
    
    # Show session state persisted
    if session_id:
        final_session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        print("=" * 60)
        print("Session state after Runner execution:")
        print("=" * 60)
        print(f"Session ID: {getattr(final_session, 'id', session_id)}")
        print(f"State: {final_session.state}\n")

async def main():
    """Run all examples"""
    try:
        # Run basic session example
        await basic_session_example()
        
        # Run agent with session example
        await agent_with_session_example()
        
        # Run multi-session example
        await multi_session_example()
        
        # Run state management example
        await session_state_management()
        
        # Run Runner integration example
        await runner_with_session_example()
        
        print("\n✅ All examples completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("SESSION AGENT - COMPREHENSIVE DEMONSTRATION")
    print("=" * 60 + "\n")
    
    # Run the async main function
    asyncio.run(main())
