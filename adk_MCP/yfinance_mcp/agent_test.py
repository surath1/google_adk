from google.adk.agents.llm_agent import Agent


def test_tool(query: str) -> str:
    """A simple test tool that echoes the query."""
    return f"Test tool received: {query}"


root_agent = Agent(
    model="gemini-2.5-flash",
    name='test_agent',
    description='A simple test agent.',
    instruction='Use the test_tool for all queries.',
    tools=[test_tool],
)

