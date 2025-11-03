# Google ADK: Session, State, Memory, and Runner Explained

## Quick Comparison Table

| Concept | Purpose | Scope | Lifespan | Analogy |
|---------|---------|-------|----------|---------|
| **Session** | Container for a conversation thread | Single conversation | Until deleted | A phone call with support |
| **State** | Temporary data for current conversation | Within one session | During the session | Agent's scratchpad |
| **Memory** | Long-term knowledge across sessions | All past conversations | Persistent | Searchable archive |
| **Runner** | Orchestrator that executes the agent | Manages execution flow | Per interaction | The conductor |

---

## 1. Session 🗨️

**What it is:** A single, ongoing conversation between a user and your agent.

**Think of it as:** One phone call with customer support. Each time you call, you get a new session (even if it's the same representative).

**Contains:**

- **Identification** (`id`, `app_name`, `user_id`)
- **Events** - chronological history of all messages and actions
- **State** - temporary data specific to this conversation
- **Timestamps** - when it was created and last updated

**Example:**

```python
# Creating a session
session = await session_service.create_session(
    app_name="MyApp",
    user_id="user_123",
    state={"question_count": 0, "user_name": "Alice"}
)

# Session properties
print(session.id)          # "abc-123-def"
print(session.user_id)     # "user_123"
print(session.events)      # [Event1, Event2, ...]
print(session.state)       # {"question_count": 0, "user_name": "Alice"}
```

**Storage options:**

- `InMemorySessionService` - Development/testing (lost on restart)
- `DatabaseSessionService` - SQLite/PostgreSQL (persisted locally)
- `VertexAiSessionService` - Google Cloud (scalable production)

---

## 2. State 📝

**What it is:** Temporary data storage within a specific session - the agent's "scratchpad" for the current conversation.

**Think of it as:** The notes customer support takes during YOUR specific phone call. Once the call ends and you call back, those notes are gone (unless saved to Memory).

**Key characteristics:**

- Stored as key-value pairs in `session.state`
- Only exists during the session
- Can be updated throughout the conversation
- NOT shared across sessions

**Example:**

```python
# Initial state when creating session
session = await session_service.create_session(
    app_name="QuizApp",
    user_id="student_1",
    state={
        "current_question": 1,
        "score": 0,
        "quiz_started": True
    }
)

# Updating state during conversation
session.state["current_question"] = 2
session.state["score"] += 10

# State is automatically saved by the runner
```

**Common use cases:**

- Quiz progress (current question, score)
- Multi-step workflows (which step user is on)
- User preferences for this conversation
- Temporary flags and counters

---

## 3. Memory 🧠

**What it is:** Long-term knowledge storage that persists ACROSS sessions - like a searchable database of past conversations.

**Think of it as:** The complete customer history that the support representative can look up - all your past calls, issues, preferences from EVERY conversation you've ever had.

**Key differences from State:**

- **State** = short-term (one session)
- **Memory** = long-term (many sessions)

**How it works:**

1. Session completes with important information
2. Session is added to memory: `memory_service.add_session_to_memory(session)`
3. Agent can search memory: `memory_service.search_memory("query")`
4. Relevant past information is retrieved

**Example:**

```python
from google.adk.memory import InMemoryMemoryService
from google.adk.tools import load_memory

# Create memory service
memory_service = InMemoryMemoryService()

# Agent that can search memory
agent = LlmAgent(
    name="CustomerServiceAgent",
    model="gemini-2.0-flash",
    instruction="Answer using past conversation history",
    tools=[load_memory]  # Built-in tool to search memory
)

# After session ends, save to memory
await memory_service.add_session_to_memory(session)

# Later, in a NEW session, agent can search:
# "What was my previous order?"
# The agent uses load_memory to find relevant past conversations
```

**Storage options:**

- `InMemoryMemoryService` - Development (keyword matching)
- `VertexAiRagMemoryService` - Production (semantic search with embeddings)

**Common use cases:**

- Customer history across multiple support tickets
- Student's quiz performance over time
- User preferences that should persist
- Learning from past conversations

---

## 4. Runner 🎭

**What it is:** The orchestrator that executes your agent code and manages the interaction between your agent, session, and services.

**Think of it as:** The stage manager or conductor - coordinates everything, makes sure actors (agents) perform at the right time, saves changes, handles events.

**Key responsibilities:**

1. **Initializes** the execution environment (session, state)
2. **Receives** user input
3. **Executes** the agent with the message
4. **Processes events** from the agent (tool calls, state updates)
5. **Commits changes** to session/state via SessionService
6. **Returns** responses to the user

**Example:**

```python
from google.adk.runners import Runner

# Create runner
runner = Runner(
    agent=my_agent,
    app_name="MyApp",
    session_service=session_service
)

# Runner orchestrates the entire flow
events = runner.run(
    user_id="user_123",
    session_id="session_456",
    new_message=Content(parts=[Part(text="Hello!")])
)

# Behind the scenes, the runner:
# 1. Gets the session
# 2. Adds user message to events
# 3. Calls the agent
# 4. Processes agent's actions
# 5. Updates session state
# 6. Saves everything
# 7. Returns response events
```

**The Event Loop:**

```
User Input → Runner → Load Session → Agent Processes → 
Tool Calls → State Updates → Runner Commits → Response → User
```

---

## How They Work Together 🔄

Here's a complete example showing all four concepts:

```python
import asyncio
from google.adk.agents import LlmAgent
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.tools import load_memory
from google.genai.types import Content, Part

async def complete_example():
    # 1. SESSION SERVICE - Manages sessions
    session_service = InMemorySessionService()
    
    # 2. MEMORY SERVICE - Manages long-term knowledge
    memory_service = InMemoryMemoryService()
    
    # 3. AGENT - Can search memory
    agent = LlmAgent(
        name="SupportAgent",
        model="gemini-2.0-flash",
        instruction="Help users, remember context, search past conversations",
        tools=[load_memory]
    )
    
    # 4. RUNNER - Orchestrates everything
    runner = Runner(
        agent=agent,
        app_name="SupportApp",
        session_service=session_service
    )
    
    # Create a SESSION with initial STATE
    session = await session_service.create_session(
        app_name="SupportApp",
        user_id="customer_1",
        state={"issue_count": 0, "satisfaction": "unknown"}
    )
    
    print(f"Session ID: {session.id}")
    print(f"Initial State: {session.state}")
    
    # User interaction 1
    events = runner.run(
        user_id="customer_1",
        session_id=session.id,
        new_message=Content(parts=[Part(text="I need help with my order")])
    )
    
    # State is updated during conversation
    session = await session_service.get_session(
        app_name="SupportApp",
        user_id="customer_1",
        session_id=session.id
    )
    print(f"Updated State: {session.state}")
    
    # Save session to MEMORY after it ends
    await memory_service.add_session_to_memory(session)
    print("Session saved to long-term memory")
    
    # NEW session - different conversation
    new_session = await session_service.create_session(
        app_name="SupportApp",
        user_id="customer_1",
        state={"issue_count": 0}  # Fresh state!
    )
    
    # Agent can search memory from previous session
    events = runner.run(
        user_id="customer_1",
        session_id=new_session.id,
        new_message=Content(parts=[Part(text="What was my last issue about?")])
    )
    # The agent uses load_memory to find info from the previous session

asyncio.run(complete_example())
```

---

## Key Takeaways 🎯

1. **Session** = One conversation thread
2. **State** = Temporary notes during that conversation  
3. **Memory** = Long-term knowledge from ALL conversations
4. **Runner** = The orchestrator that makes everything work

**Persistence:**

- State lives in Session (temporary)
- Memory lives beyond sessions (permanent)
- Runner doesn't store data (just coordinates)

**When to use what:**

- Use **State** for: current conversation context, workflow progress, temporary data
- Use **Memory** for: customer history, learning over time, cross-session knowledge
- Use **Runner** to: execute your agent and manage the flow
- **Session** wraps it all: contains state, events, and can be saved to memory

---

## Folder Structure

This folder contains separate implementations for each concept:

```
04_Session, State, Memory and Runner/
├── README.md (this file)
├── Session/
│   └── agent.py (Session management examples)
├── State/
│   └── agent.py (State management examples)
├── Memory/
│   └── agent.py (Memory management examples)
└── Runner/
    └── agent.py (Runner execution examples)
```

Each `agent.py` file contains:
- Specific tools related to that concept
- Comprehensive examples demonstrating usage
- Runner integration examples
- `root_agent` for standalone execution

## Running the Examples

### Session Agent
```bash
python "adk_advance\04_Session, State, Memory and Runner\Session\agent.py"
```

### State Agent
```bash
python "adk_advance\04_Session, State, Memory and Runner\State\agent.py"
```

### Memory Agent
```bash
python "adk_advance\04_Session, State, Memory and Runner\Memory\agent.py"
```

### Runner Agent
```bash
python "adk_advance\04_Session, State, Memory and Runner\Runner\agent.py"
```

## Prerequisites

- Google ADK installed
- `.env` file with `GOOGLE_API_KEY`
- Python 3.10+

## Additional Resources

- [Google ADK Documentation](https://github.com/google/adk)
- Session Service API Reference
- Memory Service API Reference
- Runner API Reference

