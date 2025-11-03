import os
import asyncio
from google.adk.agents.llm_agent import Agent
from dotenv import load_dotenv
from pathlib import Path
import logging
from vertexai.preview import reasoning_engines
from vertexai import agent_engines
#from weather_agent.agent import root_agent
import vertexai

load_dotenv()
BASEDIR = os.path.abspath(os.path.dirname(__file__))

# Convert all paths to proper Path objects
PROJECT_ID = "main-agent-yfinance"
LOCATION = "us-central1"  
STAGING_BUCKET = "gs://yfinance-bucket-latest"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info("Initializing the root agent...")


# Initialize the root agent
root_agent = Agent(
    model='gemini-2.5-flash',
    name='figma_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
    )

logger.info("Root agent initialized successfully.")

logger.info("Initializing the Vertex AI SDK...")
# Initialize the Vertex AI SDK
vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=STAGING_BUCKET,
)

logger.info("Vertex AI SDK initialized successfully.")

# deploy_agent_engine.py

vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=STAGING_BUCKET,
)

adk_app = reasoning_engines.AdkApp(
    agent=root_agent,
    enable_tracing=True,
)


remote_app = agent_engines.create(
    agent_engine=adk_app,
    extra_packages=[
        "./yfinance_agent",
    ],
    requirements=[
        "google-cloud-aiplatform[adk,agent_engines]",
    ],
)