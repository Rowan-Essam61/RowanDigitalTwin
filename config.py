import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Read API configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NTFY_TOPIC = os.getenv("NTFY_TOPIC")

MODEL_NAME = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
)

# Check API key
if not OPENAI_API_KEY:
    raise ValueError("OpenAI API key is missing!")