import datetime
from zoneinfo import ZoneInfo
from google.adk.agents.llm_agent import Agent

def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city for which to retrieve the weather report.

    Returns:
        dict: status and result or error msg.
    """
    city_lower = city.lower()
    
    if city_lower == "new york":
        return {
            "status": "success",
            "report": (
                "The weather in New York is sunny with a temperature of 25 degrees"
                " Celsius (77 degrees Fahrenheit)."
            ),
        }
    elif city_lower == "london":
        return {
            "status": "success",
            "report": (
                "The weather in London is partly cloudy with a temperature of 18 degrees"
                " Celsius (64 degrees Fahrenheit)."
            ),
        }
    elif city_lower == "tokyo":
        return {
            "status": "success",
            "report": (
                "The weather in Tokyo is clear with a temperature of 22 degrees"
                " Celsius (72 degrees Fahrenheit)."
            ),
        }
    elif city_lower in ["new delhi", "delhi"]:
        return {
            "status": "success",
            "report": (
                "The weather in New Delhi is sunny with a temperature of 32 degrees"
                " Celsius (90 degrees Fahrenheit)."
            ),
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather information for '{city}' is not available.",
        }


def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city.

    Args:
        city (str): The name of the city for which to retrieve the current time.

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
                f"Sorry, I don't have timezone information for {city}."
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
    description=(
        "Agent to answer questions about the time and weather in a city."
    ),
    instruction=(
        "You are a helpful agent who can answer user questions about the time and weather in a city."
    ),
    tools=[get_weather, get_current_time],
)