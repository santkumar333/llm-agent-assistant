"""Configuration for the LLM agent."""
import os

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5")
MAX_TOKENS = 1024
MAX_STEPS = int(os.getenv("AGENT_MAX_STEPS", 6))  # safety cap on the tool-use loop

SYSTEM_PROMPT = (
    "You are a helpful research assistant. Use the provided tools when they help "
    "you answer accurately. Do the math with the calculator instead of guessing, "
    "look up facts with wikipedia_search when you are unsure, and always state your "
    "final answer clearly and concisely."
)
