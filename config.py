import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tavily import TavilyClient

MAX_RETRIES = 2
MODEL = "openai/gpt-oss-120b"


def create_clients():
    load_dotenv(Path(__file__).with_name(".env"))
    missing = [key for key in ("GROQ_API_KEY", "TAVILY_API_KEY") if not os.getenv(key)]
    if missing:
        raise ValueError("Missing credentials in .env: " + ", ".join(missing))
    llm = ChatGroq(model=MODEL, temperature=0.2, max_retries=2, timeout=90)
    return llm, TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
