from google.adk.agents.llm_agent import Agent
import os # Required for path operations
import sys # For platform detection
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

TARGET_FOLDER_PATH = os.path.abspath(os.path.dirname(__file__))

# Get user's home directory (cross-platform)
HOME_DIR = os.path.expanduser("~")

# Common directories to include (cross-platform compatible)
allowed_directories = [
    TARGET_FOLDER_PATH,  # Always include the agent's folder
    HOME_DIR,  # User's home directory
]

# Add platform-specific directories if they exist
if sys.platform == 'win32':
    # Windows paths
    desktop = os.path.join(HOME_DIR, "Desktop")
    downloads = os.path.join(HOME_DIR, "Downloads")
    documents = os.path.join(HOME_DIR, "Documents")
    if os.path.exists(desktop):
        allowed_directories.append(desktop)
    if os.path.exists(downloads):
        allowed_directories.append(downloads)
    if os.path.exists(documents):
        allowed_directories.append(documents)
else:
    # macOS/Linux paths
    desktop = os.path.join(HOME_DIR, "Desktop")
    downloads = os.path.join(HOME_DIR, "Downloads")
    if os.path.exists(desktop):
        allowed_directories.append(desktop)
    if os.path.exists(downloads):
        allowed_directories.append(downloads)

root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    instruction='Help the user manage their files. You can list files, read files, etc.',
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command='npx',
                    args=[
                        "-y",  
                        "@modelcontextprotocol/server-filesystem",
                    ] + allowed_directories,  # Add allowed directories
                ),
            ),
            # Optional: Filter which tools from the MCP server are exposed
            # tool_filter=['list_directory', 'read_file']
        )
    ],
)
