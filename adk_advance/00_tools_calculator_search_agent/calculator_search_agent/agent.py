from google.adk.agents.llm_agent import Agent
import math
from typing import Optional

from google.adk.tools import AgentTool

def calculate_area(shape: str, value1: float, value2: Optional[float] = None) -> dict:
    """Calculate the area of various geometric shapes.

    Args:
        shape (str): The type of shape ("circle", "square", "rectangle", or "triangle").
        value1 (float): The radius (circle), side length (square), length (rectangle), or base (triangle).
        value2 (float, optional): The width (rectangle) or height (triangle). Required for rectangle and triangle.

    Returns:
        dict: status and result or error msg.
    """
    shape_lower = shape.lower()
    
    try:
        if shape_lower == "circle":
            if value1 <= 0:
                return {"status": "error", "error_message": "Radius must be a positive number."}
            area = math.pi * value1 * value1
            return {"status": "success", "report": f"The area of the circle with radius {value1} is {area:.2f} square units."}
        
        elif shape_lower == "square":
            if value1 <= 0:
                return {"status": "error", "error_message": "Side length must be a positive number."}
            area = value1 * value1
            return {"status": "success", "report": f"The area of the square with side length {value1} is {area:.2f} square units."}
        
        elif shape_lower == "rectangle":
            if value2 is None:
                return {"status": "error", "error_message": "Width (value2) is required for rectangle area calculation."}
            if value1 <= 0 or value2 <= 0:
                return {"status": "error", "error_message": "Length and width must be positive numbers."}
            area = value1 * value2
            return {"status": "success", "report": f"The area of the rectangle with length {value1} and width {value2} is {area:.2f} square units."}
        
        elif shape_lower == "triangle":
            if value2 is None:
                return {"status": "error", "error_message": "Height (value2) is required for triangle area calculation."}
            if value1 <= 0 or value2 <= 0:
                return {"status": "error", "error_message": "Base and height must be positive numbers."}
            area = 0.5 * value1 * value2
            return {"status": "success", "report": f"The area of the triangle with base {value1} and height {value2} is {area:.2f} square units."}
        
        else:
            return {
                "status": "error",
                "error_message": f"Unsupported shape '{shape}'. Supported shapes are: circle, square, rectangle, and triangle.",
            }
    except (TypeError, ValueError) as e:
        return {
            "status": "error",
            "error_message": f"Invalid input: {str(e)}. Please provide valid numeric values.",
        }



from google.adk.tools import google_search

search_agent = Agent(
    model='gemini-2.5-flash',
    name='search_agent',
    tools=[google_search],
    description='An assistant that helps with queries and searches the internet when needed for current information.',
    instruction='''You are a helpful search assistant with access to real-time internet search capabilities.

When to use google_search tool:
- Questions about current events, news, or recent developments
- Factual information that may change over time
- Up-to-date information about companies, products, or services
- Current statistics, data, or trends
- Information that requires real-time verification

Guidelines:
- Use the google_search tool when the user asks about current or factual information
- Provide clear, concise, and accurate summaries based on search results
- If search results are unavailable or unclear, inform the user honestly
- Always cite that the information comes from internet search when applicable
- Keep responses focused and relevant to the user's query
- Combine multiple search results when needed for comprehensive answers'''
)

search_agent_tool = AgentTool(search_agent)



root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    tools=[calculate_area, search_agent_tool],
    description='A comprehensive assistant that helps with geometry calculations and information queries using internet search.',
    instruction='''You are a versatile assistant that can help with geometry calculations and information queries.

CAPABILITIES:

1. Geometry Calculations (calculate_area tool):
   - Calculate areas for: circle, square, rectangle, and triangle
   - For circle: provide radius
   - For square: provide side length
   - For rectangle: provide length and width
   - For triangle: provide base and height
   - Always verify inputs are positive numbers before calculation

2. Information Search (search_agent_tool):
   - Use when users need current information, facts, or data
   - Delegate complex queries to the search agent
   - Useful for questions beyond geometry

WORKFLOW:
- For geometry/area questions: Use the calculate_area tool directly
- For informational queries: Use the search_agent_tool to leverage internet search
- Always provide clear, step-by-step explanations
- Include the formula or method used when appropriate
- Present results in a user-friendly format

RESPONSE STYLE:
- Be clear, concise, and helpful
- Show your work when calculating areas
- If a request is unclear, ask for clarification
- Handle errors gracefully and suggest corrections'''
)
