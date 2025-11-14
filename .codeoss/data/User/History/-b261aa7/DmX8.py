import google.auth
from google.genai import types
from google.adk.agents import Agent
from google.adk.tools.bigquery import BigQueryCredentialsConfig, BigQueryToolset
from google.adk.tools.bigquery.config import BigQueryToolConfig, WriteMode

from .bq_schema import DB_SCHEMA
from .config import Config

GOOGLE_CLOUD_PROJECT = Config.GOOGLE_CLOUD_PROJECT
DATASET_NAME = Config.DATASET_NAME
MODEL = Config.MODEL

# Uses Application Default Credentials for BigQuery (gcloud or service account).
adc, _ = google.auth.default()
bq_credentials = BigQueryCredentialsConfig(credentials=adc)

# Read-only tool config (blocks DDL/DML). You can change to WriteMode.ALLOWED later if needed.
bq_tool_cfg = BigQueryToolConfig(write_mode=WriteMode.BLOCKED)

# Instantiate the BigQuery toolset
bq_tools = BigQueryToolset(
    credentials_config=bq_credentials,
    bigquery_tool_config=bq_tool_cfg
)

# Instruct the agent to **only** use your dataset
INSTR = f"""
You are a data analysis agent with access to BigQuery tools.
The dataset you have access to contains NOAA Global Surface Summary of the day
You are a data analysis agent with access to BigQuery tools for food and nutrient data.
The dataset you have access to contains food composition data from the USDA.
Only query the dataset `{GOOGLE_CLOUD_PROJECT}.{DATASET_NAME}`.
Fully qualify every table as `{GOOGLE_CLOUD_PROJECT}.{DATASET_NAME}.<table>`
"""

agent_generation = types.GenerateContentConfig(
    temperature=0.6,
    top_p=0.9,
    max_output_tokens=32768,
)  


usda_bigquery_agent = Agent(
    model=MODEL,         # Works with ADK; requires a Gemini API key or Vertex AI setup
    name="usda_food_information_bigquery_agent",
    description="""Analyzes tables in a BigQuery dataset that contains food information from the USDA. Tables.""",
    instruction=INSTR,
    tools=[bq_tools],
    generate_content_config=agent_generation,
)