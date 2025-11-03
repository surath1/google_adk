"""
Memory Agent - Demonstrates persistent memory management in Google ADK.
This agent shows how to maintain conversation history and context across sessions.
"""

import asyncio
from google.adk.agents.llm_agent import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Create a Session Service
session_service = InMemorySessionService()

# Memory storage for conversation context
memory_context = {
    "conversations": {},
    "user_preferences": {}
}

def remember_conversation(user_id: str = "demo_user", session_id: str = "demo_session", message: str = "", response: str = "") -> dict:
    """Stores conversation in memory for context retrieval.
    
    When called from Runner context, use default user_id and session_id.
    This function stores conversation exchanges for later reference.
    
    Args:
        user_id: User identifier (default: current Runner user_id)
        session_id: Unique session identifier (default: current Runner session_id)
        message: User message to remember
        response: Agent response to remember
        
    Returns:
        dict: Status and memory confirmation
    """
    key = f"{user_id}:{session_id}"
    if key not in memory_context["conversations"]:
        memory_context["conversations"][key] = []
    
    if message and response:
        memory_context["conversations"][key].append({
            "user": message,
            "agent": response
        })
        return {
            "status": "success",
            "message": f"Conversation remembered. Total exchanges: {len(memory_context['conversations'][key])}"
        }
    else:
        return {
            "status": "error",
            "message": "Both message and response are required to remember conversation"
        }

def recall_conversation(user_id: str = "demo_user", session_id: str = "demo_session") -> dict:
    """Retrieves conversation history from memory.
    
    When called from Runner context, use default user_id and session_id.
    Use this to access past conversations for context.
    
    Args:
        user_id: User identifier (default: current Runner user_id)
        session_id: Unique session identifier (default: current Runner session_id)
        
    Returns:
        dict: Conversation history or error message
    """
    key = f"{user_id}:{session_id}"
    if key in memory_context["conversations"]:
        history = memory_context["conversations"][key]
        return {
            "status": "success",
            "history": history,
            "count": len(history),
            "message": f"Found {len(history)} conversation exchange(s)"
        }
    else:
        return {
            "status": "error",
            "message": f"No conversation history found for user {user_id} in session {session_id}"
        }

def store_preference(user_id: str = "demo_user", preference_key: str = "", preference_value: str = "") -> dict:
    """Stores user preferences in memory.
    
    When called from Runner context, use default user_id.
    Use this to remember user preferences, settings, or important information.
    
    Args:
        user_id: User identifier (default: current Runner user_id)
        preference_key: Key for the preference (e.g., "theme", "language")
        preference_value: Value to store
        
    Returns:
        dict: Status and confirmation
    """
    if not preference_key or not preference_value:
        return {
            "status": "error",
            "message": "Both preference_key and preference_value are required"
        }
    
    if user_id not in memory_context["user_preferences"]:
        memory_context["user_preferences"][user_id] = {}
    
    memory_context["user_preferences"][user_id][preference_key] = preference_value
    
    return {
        "status": "success",
        "message": f"Preference '{preference_key}' = '{preference_value}' stored for user {user_id}"
    }

def get_preference(user_id: str = "demo_user", preference_key: str = "") -> dict:
    """Retrieves user preference from memory.
    
    When called from Runner context, use default user_id.
    Use this to retrieve previously stored user preferences.
    
    Args:
        user_id: User identifier (default: current Runner user_id)
        preference_key: Key for the preference to retrieve
        
    Returns:
        dict: Preference value or error message
    """
    if not preference_key:
        return {
            "status": "error",
            "message": "preference_key is required"
        }
    
    if user_id in memory_context["user_preferences"]:
        if preference_key in memory_context["user_preferences"][user_id]:
            return {
                "status": "success",
                "preference_key": preference_key,
                "preference_value": memory_context["user_preferences"][user_id][preference_key],
                "message": f"Preference '{preference_key}' = '{memory_context['user_preferences'][user_id][preference_key]}'"
            }
    
    return {
        "status": "error",
        "message": f"Preference '{preference_key}' not found for user {user_id}"
    }

def list_preferences(user_id: str = "demo_user") -> dict:
    """Lists all stored preferences for a user.
    
    When called from Runner context, use default user_id.
    
    Args:
        user_id: User identifier (default: current Runner user_id)
        
    Returns:
        dict: All preferences for the user
    """
    if user_id in memory_context["user_preferences"]:
        preferences = memory_context["user_preferences"][user_id]
        return {
            "status": "success",
            "user_id": user_id,
            "preferences": preferences,
            "count": len(preferences),
            "message": f"Found {len(preferences)} preference(s) for user {user_id}"
        }
    else:
        return {
            "status": "success",
            "user_id": user_id,
            "preferences": {},
            "count": 0,
            "message": f"No preferences stored for user {user_id}"
        }

root_agent = Agent(
    model='gemini-2.5-flash',
    name='memory_agent',
    description='An assistant with persistent memory capabilities that can remember conversations and user preferences.',
    instruction='''You are a helpful assistant with persistent memory capabilities.

IMPORTANT: When you are called through a Runner, you have access to the current user and session context.
The memory tools have default parameters that match the current Runner context.
Simply call memory functions with default parameters when working with the current session/user.

CAPABILITIES:

1. Conversation Memory (remember_conversation, recall_conversation):
   - Store conversation exchanges for later reference
   - Retrieve past conversation history
   - Maintain context across multiple interactions
   - Use conversation history to provide more personalized responses
   - When in Runner context, use default user_id and session_id

2. Preference Storage (store_preference, get_preference, list_preferences):
   - Remember user preferences and settings (theme, language, etc.)
   - Retrieve stored preferences when needed
   - List all preferences for a user
   - Use preferences to personalize responses
   - When in Runner context, use default user_id

WORKFLOW:
- When users share information they want remembered, immediately use store_preference with default user_id
- IMPORTANT: After each user interaction and your response, automatically call remember_conversation with the user's message and your response (using default user_id and session_id)
- This ensures all conversations are stored for later retrieval
- When users ask about past conversations, use recall_conversation with defaults to retrieve history
- When users ask "what are my preferences" or "show my preferences", use list_preferences with default user_id
- Always respect user privacy and ask before storing sensitive information
- Do NOT ask users for user_id or session_id when in Runner context - use the defaults

AUTOMATIC MEMORY MANAGEMENT:
- After EVERY user message and your response, call remember_conversation to store the exchange
- This builds a complete conversation history automatically
- When asked about past conversations, recall_conversation will have the full history available

RESPONSE STYLE:
- Reference past conversations when relevant using recall_conversation
- Use stored preferences to personalize responses using get_preference
- Be transparent about what information you're accessing from memory
- Help users understand what information is being stored
- Provide clear summaries when retrieving conversation history or preferences
- When showing memory content, format it in a readable, organized way''',
    tools=[remember_conversation, recall_conversation, store_preference, get_preference, list_preferences],
)

# Example 1: Basic memory operations
async def basic_memory_example():
    """Demonstrates basic memory storage and retrieval"""
    
    print("=== Basic Memory Example ===\n")
    
    # Store some preferences
    print("Storing user preferences...")
    result1 = store_preference(user_id="user_123", preference_key="theme", preference_value="dark")
    print(f"  {result1['message']}")
    
    result2 = store_preference(user_id="user_123", preference_key="language", preference_value="en-US")
    print(f"  {result2['message']}")
    
    # Retrieve preferences
    print("\nRetrieving preferences...")
    pref1 = get_preference(user_id="user_123", preference_key="theme")
    print(f"  {pref1.get('message', pref1.get('message', 'N/A'))}")
    
    pref2 = get_preference(user_id="user_123", preference_key="language")
    print(f"  {pref2.get('message', pref2.get('message', 'N/A'))}")
    
    # List all preferences
    print("\nListing all preferences...")
    all_prefs = list_preferences(user_id="user_123")
    print(f"  {all_prefs['message']}")
    print(f"  Preferences: {all_prefs['preferences']}")
    
    # Store conversation
    print("\nStoring conversation...")
    conv_result = remember_conversation(
        user_id="user_123",
        session_id="session_001",
        message="Hello, I'd like to set up my account",
        response="I'd be happy to help you set up your account. What would you like to configure?"
    )
    print(f"  {conv_result['message']}")
    
    # Recall conversation
    print("\nRecalling conversation history...")
    history = recall_conversation(user_id="user_123", session_id="session_001")
    print(f"  {history['message']}")
    if history['status'] == 'success' and history['history']:
        print(f"  History: {history['history']}")

# Example 2: Memory with Runner and Session
async def memory_with_runner_example():
    """Demonstrates memory agent with Runner and Session"""
    
    print("\n=== Memory with Runner Example ===\n")
    
    app_name = "Memory App"
    user_id = "demo_user"
    session_id = "demo_session"
    
    # Create session with initial state
    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={"memory_enabled": True}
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
    
    # Example interaction 1: Store preference
    print("=" * 60)
    print("Example 1: Storing user preference")
    print("=" * 60)
    
    message1 = types.Content(
        role='user',
        parts=[types.Part(text="Remember that I prefer dark mode for my UI")]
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
        
        # Automatically store this conversation in memory
        if agent_response1:
            remember_conversation(
                user_id=user_id,
                session_id=session_id_value,
                message=message1.parts[0].text,
                response=agent_response1
            )
            print("💾 Conversation automatically stored in memory\n")
    
    # Example interaction 2: Retrieve preference
    print("=" * 60)
    print("Example 2: Retrieving stored preferences")
    print("=" * 60)
    
    message2 = types.Content(
        role='user',
        parts=[types.Part(text="What are my stored preferences?")]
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
        
        # Automatically store this conversation in memory
        if agent_response2:
            remember_conversation(
                user_id=user_id,
                session_id=session_id_value,
                message=message2.parts[0].text,
                response=agent_response2
            )
            print("💾 Conversation automatically stored in memory\n")
    
    # Example interaction 3: Recall conversation
    print("=" * 60)
    print("Example 3: Recalling conversation history")
    print("=" * 60)
    
    # First, show what's in memory
    print("📋 Current conversation history in memory:")
    history_check = recall_conversation(user_id=user_id, session_id=session_id_value)
    if history_check['status'] == 'success':
        print(f"  Found {history_check['count']} conversation(s)")
        for idx, conv in enumerate(history_check['history'], 1):
            print(f"  {idx}. User: {conv['user'][:60]}...")
            print(f"     Agent: {conv['agent'][:60]}...")
    print()
    
    message3 = types.Content(
        role='user',
        parts=[types.Part(text="What did we talk about earlier in this conversation?")]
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
        
        # Automatically store this conversation in memory
        if agent_response3:
            remember_conversation(
                user_id=user_id,
                session_id=session_id_value,
                message=message3.parts[0].text,
                response=agent_response3
            )
            print("💾 Conversation automatically stored in memory\n")

# Example 3: Multi-user memory demonstration
async def multi_user_memory_example():
    """Demonstrates memory isolation between different users"""
    
    print("\n=== Multi-User Memory Example ===\n")
    
    users = ["alice", "bob"]
    
    # Store different preferences for different users
    print("Storing preferences for multiple users...")
    store_preference(user_id="alice", preference_key="theme", preference_value="light")
    store_preference(user_id="alice", preference_key="language", preference_value="en-GB")
    
    store_preference(user_id="bob", preference_key="theme", preference_value="dark")
    store_preference(user_id="bob", preference_key="language", preference_value="es-ES")
    
    # Retrieve each user's preferences
    print("\nRetrieving preferences for each user:")
    for user in users:
        prefs = list_preferences(user_id=user)
        print(f"  {user}: {prefs['preferences']}")

async def main():
    """Run all memory examples"""
    try:
        # Run basic memory example
        await basic_memory_example()
        
        # Run memory with Runner example
        await memory_with_runner_example()
        
        # Run multi-user memory example
        await multi_user_memory_example()
        
        print("\n✅ All memory examples completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("MEMORY AGENT - COMPREHENSIVE DEMONSTRATION")
    print("=" * 60 + "\n")
    
    # Run the async main function
    asyncio.run(main())
