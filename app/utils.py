import os

from agents import OpenAIChatCompletionsModel, RunConfig
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

oc = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)

model = OpenAIChatCompletionsModel(
    openai_client=oc, model="openrouter/google/gemini-2.5-pro"
)

runner_config = RunConfig(model=model, tracing_disabled=True, model_provider=oc)
