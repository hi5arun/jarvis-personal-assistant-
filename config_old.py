import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Read API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("🚨 No GEMINI_API_KEY found in .env file")
