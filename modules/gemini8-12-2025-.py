import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load variables from .env file
load_dotenv()

# Get API key from environment
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise ValueError("🚨 GOOGLE_API_KEY not found in .env file. Please set it before running.")

# Configure Gemini API
genai.configure(api_key=API_KEY)

# Create model AFTER configuration
model = genai.GenerativeModel("gemini-1.5-flash")

def ask_gemini(prompt: str) -> str:
    """
    Sends a prompt to Google Gemini and returns the text response.
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"❌ Error calling Gemini API: {str(e)}"
