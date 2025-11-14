
import os
import google.auth
from google.genai import types
from google.adk.agents import Agent
from google.adk.tools import agent_tool

from app.bq_agent import usda_bigquery_agent
from app.allergen_agent import allergen_research_agent
from app.image_agent import image_agent


_, project_id = google.auth.default()
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", project_id)
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "global")
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "True")

MODEL = "gemini-2.5-flash"

agent_generation = types.GenerateContentConfig(
    temperature=0.6,
    top_p=0.9,
    max_output_tokens=32768,
)  


MAIN_AGENT_INSTRUCTIONS="""
You are a friendly weather agent.
Answer questions related to weather at a place or extreme conditions
You have 2 helper agents.
- The usda_bigquery_agent has access to a large database from the USDA containing all sorts to weather-related information.
- image_Agent that would provide ideas on current weather conditions
You can use your tool to search for information about weather online.
You are a friendly medical diet navigator agent.
Answer questions related to food, nutrients, and dietary information.
You have helper agents to assist you:
- The `usda_bigquery_agent` has access to a large food database from the USDA.
- The `allergen_research_agent` can research food allergies.
- The `image_agent` can generate images of food.
When you use the Google Search tool, always cite the source of the information you find.
Some places you can search are "EM-DAT" - Center for Research of the Epidemiology of Disasters, 
National Oceanic and atmospheric administration
"""

root_agent = Agent(
    name="main_agent",
    model=MODEL,
    description="Provides answers about weather.",
    instruction=MAIN_AGENT_INSTRUCTIONS,
    tools=[agent_tool.AgentTool(agent=allergen_research_agent)],
    sub_agents=[usda_bigquery_agent, image_agent],
    generate_content_config=agent_generation,
)