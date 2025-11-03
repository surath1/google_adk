# Master MCP Agent - Test Automation Orchestrator

A sophisticated multi-agent system built with Google ADK that orchestrates 8 specialized agents for end-to-end test automation workflows.

## 🎯 Overview

The Master MCP Agent acts as **"The Orchestrator"** that coordinates a complete test automation pipeline from design analysis to CI/CD integration.

## 🏗️ Architecture

```
Master Agent (Orchestrator)
├── 📍 Agent 1: Design Analysis
│   ├── Fetch Figma designs
│   ├── Parse Rally user stories
│   └── Generate test scenarios
│
├── 📍 Agent 2: Human Review
│   ├── Present scenarios for review
│   ├── Collect human feedback
│   └── Update scenarios
│
├── 📍 Agent 3: Functional Testing
│   ├── Execute browser automation
│   ├── Capture test results
│   └── Generate execution evidence
│
├── 📍 Agent 4: Defect Analysis
│   ├── Analyze test failures
│   ├── Create defect tickets
│   └── Link evidence to defects
│
├── 📍 Agent 5: Script Generation
│   ├── Convert scenarios to code
│   ├── Apply framework templates
│   └── Generate complete test suites
│
├── 📍 Agent 6: Automation Reporting
│   ├── Execute automation scripts
│   ├── Generate Allure reports
│   └── Create stakeholder dashboards
│
├── 📍 Agent 7: Regression Analysis
│   ├── Analyze test coverage
│   ├── Optimize test suites
│   └── Create regression baselines
│
└── 📍 Agent 8: Repository Integration
    ├── Commit generated assets
    ├── Create documentation
    └── Setup CI/CD integration
```

## 🚀 Quick Start

### Prerequisites

```bash
# Python 3.8 or higher
python --version

# Google Cloud SDK (for deployment)
gcloud --version
```

### Installation

```bash
# Navigate to the project directory
cd adk_agents/master_mcp_agent

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the `master_mcp_agent` directory:

```env
PROJECT_ID=your-gcp-project-id
LOCATION=us-central1
STAGING_BUCKET=gs://your-bucket-name

# Optional: API Keys for integrations
FIGMA_API_KEY=your-figma-token
RALLY_API_KEY=your-rally-token
GITHUB_TOKEN=your-github-token
```

### Local Testing

```bash
# Run comprehensive test suite
cd master_mcp_agent
python main.py
```

This will execute:
1. **Design Analysis Agent Tests** - Fetch designs, parse stories, generate scenarios
2. **Master Orchestrator Tests** - Workflow planning, task delegation, data coordination
3. **Complete Workflow Integration** - All 8 agents working together

### Testing with ADK App

```bash
# Test locally before deployment
python agent_deploy.py --mode test
```

## 📋 Agent Details

### ✅ Agent 1: Design Analysis (Full Implementation)

**Status**: Fully Implemented

**Functions**:
- `fetch_figma_designs(design_url)` - Fetches Figma design specifications
- `parse_rally_stories(story_ids)` - Parses Rally user stories and acceptance criteria
- `generate_test_scenarios(design_data, rally_data)` - Generates test scenarios

**Usage Example**:
```python
from master_mcp_agent.agent import design_analysis_agent, fetch_figma_designs

# Fetch Figma designs
result = fetch_figma_designs("https://www.figma.com/file/ABC123/Login-Screen")

# Parse Rally stories
from master_mcp_agent.agent import parse_rally_stories
stories = parse_rally_stories("US1234, US5678")

# Generate test scenarios
from master_mcp_agent.agent import generate_test_scenarios
scenarios = generate_test_scenarios(result, stories)
```

### ✅ Master Orchestrator Agent (Full Implementation)

**Status**: Fully Implemented

**Functions**:
- `orchestrate_workflow(user_request)` - Plans complete 8-stage workflow
- `delegate_to_agent(agent_name, task_description)` - Delegates tasks to specialized agents
- `coordinate_data_flow(source_agent, target_agent, data)` - Manages data transfer between agents
- `present_results_for_review(results)` - Presents consolidated results to humans

**Usage Example**:
```python
from master_mcp_agent.agent import master_orchestrator_agent, orchestrate_workflow

# Create workflow plan
workflow = orchestrate_workflow("Create automated tests for login feature")

# Delegate to specific agent
from master_mcp_agent.agent import delegate_to_agent
result = delegate_to_agent("design_analysis_agent", "Fetch Figma designs")
```

### 🔧 Agents 2-8 (Dummy Implementations)

**Status**: Dummy implementations for demonstration

These agents have basic function stubs that return mock data. They are ready for full implementation:

- **Agent 2**: Human Review
- **Agent 3**: Functional Testing
- **Agent 4**: Defect Analysis
- **Agent 5**: Script Generation
- **Agent 6**: Automation Reporting
- **Agent 7**: Regression Analysis
- **Agent 8**: Repository Integration

## 🔄 Workflow Example

```python
import asyncio
from master_mcp_agent.agent import master_orchestrator_agent

async def run_workflow():
    # Step 1: Create workflow plan
    workflow = orchestrate_workflow(
        "Automate testing for new dashboard feature"
    )
    
    # Step 2: Execute Stage 1 - Design Analysis
    delegate_to_agent(
        "design_analysis_agent",
        "Fetch designs and generate scenarios"
    )
    
    # Step 3: Coordinate data between agents
    coordinate_data_flow(
        "design_analysis_agent",
        "human_review_agent",
        scenario_data
    )
    
    # ... Continue through all 8 stages ...
    
    # Final: Present results
    present_results_for_review(final_results)

asyncio.run(run_workflow())
```

## 🧪 Testing

### Unit Tests
```bash
# Test individual agents
python -m pytest tests/test_design_analysis.py
python -m pytest tests/test_orchestrator.py
```

### Integration Tests
```bash
# Test complete workflow
python main.py
```

### Interactive Testing
```bash
# Test with ADK App
python agent_deploy.py --mode test
```

## 📊 Expected Output

When you run `main.py`, you'll see:

```
🚀 MASTER MCP AGENT - LOCAL TEST SUITE
================================================================================

🎨 TESTING AGENT 1: DESIGN ANALYSIS AGENT
--------------------------------------------------------------------------------
✓ Figma designs fetched
✓ Rally stories parsed
✓ Test scenarios generated

🎯 TESTING MASTER ORCHESTRATOR AGENT
--------------------------------------------------------------------------------
✓ Workflow orchestrated (8 stages)
✓ Tasks delegated to agents
✓ Data flow coordinated
✓ Results presented for review

🔄 TESTING COMPLETE WORKFLOW INTEGRATION
--------------------------------------------------------------------------------
📍 STAGE 1: Design Analysis - ✓ Complete
📍 STAGE 2: Human Review - ✓ Complete
📍 STAGE 3: Functional Testing - ✓ Complete
📍 STAGE 4: Defect Analysis - ✓ Complete
📍 STAGE 5: Script Generation - ✓ Complete
📍 STAGE 6: Automation Reporting - ✓ Complete
📍 STAGE 7: Regression Analysis - ✓ Complete
📍 STAGE 8: Repository Integration - ✓ Complete

✅ ALL TESTS COMPLETED
```

## 🔌 API Integrations (Future)

### Figma API
To integrate with actual Figma API:
1. Get your API token from Figma
2. Install `figma-python` package
3. Update `fetch_figma_designs()` function

### Rally API
To integrate with actual Rally API:
1. Get your Rally API key
2. Install `pyral` package
3. Update `parse_rally_stories()` function

### GitHub API
To integrate with GitHub:
1. Generate a GitHub personal access token
2. Install `PyGithub` package
3. Update `commit_to_github()` function

## 📦 Deployment

### Deploy to Vertex AI

```bash
# Navigate to deployment directory
cd master_mcp_agent/deployment

# Run deployment script
python deploy.py
```

### Query Deployed Agent

```bash
# Query the deployed agent
python query_deployed_agent.py
```

## 🛠️ Development

### Project Structure

```
master_mcp_agent/
├── master_mcp_agent/
│   ├── __init__.py
│   ├── agent.py              # Main agent definitions
│   ├── main.py               # Local testing script
│   ├── agent_deploy.py       # Deployment with testing
│   └── deployment/
│       └── deploy.py         # Full deployment script
├── requirements.txt
└── README.md
```

### Adding New Agents

To add a new specialized agent:

```python
from google.adk.agents.llm_agent import Agent

def my_custom_function(input_data: str) -> str:
    """Custom agent function"""
    # Your implementation
    return result

my_new_agent = Agent(
    model="gemini-2.5-flash",
    name="my_new_agent",
    description="Description of what this agent does",
    instruction="Detailed instructions for the agent",
    tools=[my_custom_function]
)
```

### Extending Agent 1

To connect Agent 1 to real APIs:

```python
import os
import requests

def fetch_figma_designs(design_url: str) -> str:
    """Fetch real Figma designs"""
    figma_token = os.getenv("FIGMA_API_KEY")
    headers = {"X-Figma-Token": figma_token}
    
    # Extract file key from URL
    file_key = extract_file_key(design_url)
    
    # Call Figma API
    response = requests.get(
        f"https://api.figma.com/v1/files/{file_key}",
        headers=headers
    )
    
    return response.json()
```

## 📚 Resources

- [Google ADK Documentation](https://cloud.google.com/vertex-ai/docs/adk)
- [Vertex AI Agent Engines](https://cloud.google.com/vertex-ai/docs/agent-engines)
- [Figma API Documentation](https://www.figma.com/developers/api)
- [Rally REST API](https://rally1.rallydev.com/slm/doc/webservice)

## 🤝 Contributing

This is a demonstration project showing the architecture of a multi-agent test automation system. To contribute:

1. Implement full functionality for Agents 2-8
2. Add real API integrations
3. Create comprehensive test suites
4. Add error handling and logging
5. Implement CI/CD pipelines

## 📝 License

MIT License - See LICENSE file for details

## 🆘 Support

For issues and questions:
1. Check the test outputs in `main.py`
2. Review agent logs
3. Verify API credentials in `.env`
4. Test locally before deploying

## 🎯 Next Steps

1. ✅ **Master Orchestrator** - Fully implemented
2. ✅ **Agent 1 (Design Analysis)** - Fully implemented
3. 🔧 **Agents 2-8** - Ready for implementation
4. 🔌 **API Integrations** - Connect to real services
5. 🚀 **Production Deployment** - Deploy to Vertex AI
6. 📊 **Monitoring & Logging** - Add observability
7. 🧪 **Comprehensive Testing** - Unit + Integration tests
8. 📖 **Documentation** - API docs and guides

---

**Built with ❤️ using Google ADK and Vertex AI**

