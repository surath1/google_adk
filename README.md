# Google ADK Project

Google Agent Development Kit (ADK) examples and MCP agents. This project contains comprehensive examples demonstrating Google ADK capabilities from basic chat agents to advanced multi-agent orchestrations with Model Context Protocol (MCP) integration.

## 📁 Folder Structure

```
google_adk/
├── adk_simple/                    # Simple ADK examples for beginners
│   ├── simple_chat_agent/         # Basic chat agent
│   ├── structure_output/          # Structured output with Pydantic
│   └── tools_get-weather-timezone_agents/  # Weather and timezone tools
│
├── adk_advance/                   # Advanced ADK examples
│   ├── 00_tools_calculator_search_agent/  # Calculator and search tools
│   └── 01_Session, State, Memory and Runner/  # Core ADK concepts
│       ├── Session/               # Session management examples
│       ├── State/                 # State management examples
│       ├── Memory/                # Memory management examples
│       ├── Runner/                # Runner execution examples
│       └── README.md              # Detailed explanation of concepts
│
└── adk_MCP/                       # Model Context Protocol agents
    ├── airbnb_mcp/                # Airbnb listings and data
    ├── file_system_mcp/           # Cross-platform file operations
    ├── google_maps_mcp/           # Google Maps integration
    ├── master_agent_mcp/          # Multi-agent orchestrator (test_agent.py available)
    ├── my_server_mcp/             # Custom MCP server (test_agent.py available)
    ├── sqlight_local_mcp/         # SQLite database operations
    ├── weather_mcp/               # Weather information (multiple cities)
    └── yfinance_mcp/              # Stock market data (graceful fallback if yfinance not installed)
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Google ADK installed
- `.env` file with `GOOGLE_API_KEY`

### Installation

1. Install core dependencies:
```bash
pip install -r requirements.txt
```

2. Install optional dependencies (for specific agents):
```bash
# For yfinance_mcp agent
pip install yfinance

# For file_system_mcp, airbnb_mcp (requires Node.js/npx)
# These work automatically via npx if Node.js is installed
```

3. Set up environment variables:
```bash
# Create .env file in project root
GOOGLE_API_KEY=your_api_key_here

# For Google Maps MCP (optional)
GOOGLE_MAPS_API_KEY=your_maps_api_key_here
```

4. Run any agent:
```bash
# Simple example
python adk_simple/simple_chat_agent/agent.py

# Advanced example
python "adk_advance/01_Session, State, Memory and Runner/Session/agent.py"

# MCP example
python adk_MCP/weather_mcp/agent.py

# Test scripts (for agents with test files)
python adk_MCP/master_agent_mcp/master_mcp_agent/test_agent.py
python adk_MCP/my_server_mcp/test_agent.py
```

## 📚 Project Sections

### adk_simple/

Beginner-friendly examples demonstrating basic ADK functionality:
- **simple_chat_agent**: Basic conversational agent
- **structure_output**: Using Pydantic models for structured outputs
- **tools_get-weather-timezone_agents**: Custom tool implementation with weather and timezone functions (supports New York, London, Tokyo, New Delhi)

### adk_advance/

Advanced examples covering core ADK concepts:

#### Tools & Agents
- **Calculator & Search Agent**: Multi-tool agent with geometry calculations (circle, square, rectangle, triangle) and web search

#### Session, State, Memory, and Runner
Complete guide and examples for the four core ADK concepts:
- **Session**: Conversation thread management with comprehensive examples
- **State**: Temporary data storage using EventActions with state_delta
- **Memory**: Long-term persistent knowledge with conversation history and user preferences
- **Runner**: Execution orchestrator with event handling and multi-session support

Each concept has dedicated `agent.py` files with working examples. See `adk_advance/01_Session, State, Memory and Runner/README.md` for detailed explanations.

### adk_MCP/

Model Context Protocol (MCP) agents integrating external services:

- **airbnb_mcp**: Search and fetch Airbnb listings (requires npx/@openbnb/mcp-server-airbnb)
- **file_system_mcp**: Cross-platform file operations (Windows/macOS/Linux compatible)
- **google_maps_mcp**: Maps, directions, and location services (requires GOOGLE_MAPS_API_KEY)
- **master_agent_mcp**: Multi-agent orchestrator for test automation workflows
  - Includes `test_agent.py` for easy testing
  - Supports graceful fallback if AdkApp not available
- **my_server_mcp**: Custom MCP server implementation example
  - Includes `test_agent.py` for validation
  - Demonstrates web page fetching via MCP
- **sqlight_local_mcp**: SQLite database operations via MCP
  - Run `create_db.py` to initialize sample database
  - Supports list, query, insert, delete operations
- **weather_mcp**: Weather information for multiple cities (New York, London, Tokyo, New Delhi)
- **yfinance_mcp**: Stock market data and financial information
  - Graceful fallback to web search if yfinance not installed
  - Install with: `pip install yfinance`

## 🔧 Configuration

### Model Configuration

All agents use `gemini-2.5-flash` by default for consistency. Model can be changed in each `agent.py` file:

```python
root_agent = Agent(
    model='gemini-2.5-flash',  # Change this to use different models
    # ...
)
```

### Import Pattern

All agents use the standard import pattern:
```python
from google.adk.agents.llm_agent import Agent
```

### MCP Server Setup

Some MCP agents require additional setup:

- **File System MCP**: Uses `@modelcontextprotocol/server-filesystem` via npx
- **Airbnb MCP**: Uses `@openbnb/mcp-server-airbnb` via npx
- **Google Maps MCP**: Requires `GOOGLE_MAPS_API_KEY` in `.env`
- **SQLite MCP**: Run `create_db.py` first to create sample database
- **Custom MCP Servers**: Already configured, no additional setup needed

## 🧪 Testing

Several agents include test scripts:

```bash
# Master Agent MCP
python adk_MCP/master_agent_mcp/master_mcp_agent/test_agent.py

# My Server MCP
python adk_MCP/my_server_mcp/test_agent.py

# YFinance MCP (if you want to test deployment)
python adk_MCP/yfinance_mcp/agent_test.py
```

## 📖 Usage Examples

### Running a Simple Agent
```bash
cd adk_simple/simple_chat_agent
python agent.py
```

### Running Session Management
```bash
cd "adk_advance/01_Session, State, Memory and Runner/Session"
python agent.py
```

### Running an MCP Agent
```bash
# Weather agent (works immediately)
cd adk_MCP/weather_mcp
python agent.py

# SQLite agent (create DB first)
cd adk_MCP/sqlight_local_mcp
python create_db.py  # One-time setup
python -c "from agent import root_agent; print('Agent loaded successfully')"
```

## 🐛 Fixed Issues

All projects have been tested and fixed:

- ✅ **yfinance_mcp**: Graceful handling when yfinance package not installed
- ✅ **master_agent_mcp**: Fixed AdkApp import handling with fallback
- ✅ **my_server_mcp**: Fixed MCP server error handling
- ✅ **file_system_mcp**: Cross-platform path compatibility (Windows/macOS/Linux)
- ✅ **weather_mcp**: Added support for multiple cities (London, Tokyo, New Delhi)
- ✅ **Windows Compatibility**: All async operations use WindowsSelectorEventLoopPolicy

## 🛠️ Development

### Code Style

- All agents use `from google.adk.agents.llm_agent import Agent`
- Model version: `gemini-2.5-flash`
- Consistent error handling and graceful fallbacks
- Windows-compatible async operations

### Adding New Agents

1. Create new folder in appropriate section (`adk_simple/`, `adk_advance/`, or `adk_MCP/`)
2. Create `agent.py` with `root_agent` export
3. Follow existing code patterns
4. Add test script if needed (e.g., `test_agent.py`)
5. Add appropriate documentation

### Required Files for New Agents

- `agent.py` - Main agent definition with `root_agent`
- `__init__.py` - Python package marker
- Optional: `test_agent.py`, `README.md`, `requirements.txt`

## 📝 Notes

- All MCP projects tested and fixed for cross-platform compatibility
- Windows-specific fixes included for async operations (WindowsSelectorEventLoopPolicy)
- Graceful fallbacks implemented for missing optional dependencies
- All agents ready to run with proper environment setup
- Test scripts available for complex agents

## 🔗 Resources

- [Google ADK Documentation](https://github.com/google/adk)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- Individual agent folders contain specific READMEs and usage instructions
- See `adk_advance/01_Session, State, Memory and Runner/README.md` for core concept explanations

## 📋 Requirements

See `requirements.txt` for core dependencies. Optional dependencies:
- `yfinance` - For yfinance_mcp agent
- `uvx` or `mcp-server-reddit` - For reddit MCP (if using MCP-based reddit agent)

## ✅ Project Status

- **adk_simple/**: ✅ All agents working
- **adk_advance/**: ✅ All agents working with comprehensive examples
- **adk_MCP/**: ✅ All agents tested and fixed
  - All cross-platform compatible
  - Graceful error handling
  - Test scripts where applicable
