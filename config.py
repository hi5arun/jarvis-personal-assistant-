# config.py
import os
from dotenv import load_dotenv

# Always load .env from project root
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("🚨 GOOGLE_API_KEY not found in .env file.")
