from google.adk.agents.llm_agent import Agent
import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from pathlib import Path
import os
load_dotenv()
BASEDIR = os.path.abspath(os.path.dirname(__file__))

# root_agent = Agent(
#     model='gemini-2.5-flash',
#     name='root_agent',
#     description='A helpful assistant for user questions.',
#     instruction='Answer user questions to the best of your knowledge',
# )

# @title Define the get_weather Tool
def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city (e.g., "New York", "London", "Tokyo").

    Returns:
        dict: A dictionary containing the weather information.
              Includes a 'status' key ('success' or 'error').
              If 'success', includes a 'report' key with weather details.
              If 'error', includes an 'error_message' key.
    """
    print(f"--- Tool: get_weather called for city: {city} ---") # Log tool execution
    city_normalized = city.lower().replace(" ", "") # Basic normalization

    # Mock weather data
    mock_weather_db = {
        "newyork": {"status": "success", "report": "The weather in New York is sunny with a temperature of 25°C (77°F)."},
        "london": {"status": "success", "report": "It's partly cloudy in London with a temperature of 18°C (64°F)."},
        "tokyo": {"status": "success", "report": "Tokyo is clear with a temperature of 22°C (72°F)."},
        "newdelhi": {"status": "success", "report": "The weather in New Delhi is sunny with a temperature of 32°C (90°F)."},
        "delhi": {"status": "success", "report": "The weather in New Delhi is sunny with a temperature of 32°C (90°F)."},
    }

    if city_normalized in mock_weather_db:
        return mock_weather_db[city_normalized]
    else:
        return {"status": "error", "error_message": f"Sorry, I don't have weather information for '{city}'."}


def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city.

    Args:
        city (str): The name of the city for which to retrieve the current time.
                    Supported cities: New York, London, Tokyo, New Delhi (or Delhi).

    Returns:
        dict: status and result or error msg.
    """
    city_lower = city.lower()
    
    if city_lower == "new york":
        tz_identifier = "America/New_York"
    elif city_lower == "london":
        tz_identifier = "Europe/London"
    elif city_lower == "tokyo":
        tz_identifier = "Asia/Tokyo"
    elif city_lower in ["new delhi", "delhi"]:
        tz_identifier = "Asia/Kolkata"
    else:
        return {
            "status": "error",
            "error_message": (
                f"Sorry, I don't have timezone information for '{city}'. "
                "Supported cities: New York, London, Tokyo, and New Delhi."
            ),
        }

    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    report = (
        f'The current time in {city} is {now.strftime("%Y-%m-%d %H:%M:%S %Z%z")}'
    )
    return {"status": "success", "report": report}


root_agent = Agent(
    name="weather_time_agent",
    model="gemini-2.5-flash",
    description="Provides weather information for specific cities.",
    instruction="You are a helpful weather assistant. "
                "When the user asks for the weather in a specific city, "
                "use the 'get_weather' tool to find the information. "
                "When the user asks for the current time in a city, "
                "use the 'get_current_time' tool. "
                "Supported cities: New York, London, Tokyo, and New Delhi. "
                "If a tool returns an error, inform the user politely. "
                "If a tool is successful, present the information clearly.",
    tools=[get_weather, get_current_time], 
)