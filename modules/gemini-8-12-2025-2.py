import os
from dotenv import load_dotenv
import google.generativeai as genai
from modules.memory import get_history_as_text

# Load .env from project root (two levels up from this file)
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# Get API key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError(f"🚨 GOOGLE_API_KEY not found in .env file at {dotenv_path}")

# Configure Gemini API
genai.configure(api_key=GOOGLE_API_KEY)

# Ask Gemini with conversation history
def ask_gemini(prompt):
    history_text = get_history_as_text()
    full_prompt = f"{history_text}\nUser: {prompt}\nJarvis:"

    model = genai.GenerativeModel("gemini-1.5-pro")
    response = model.generate_content(full_prompt)

    return response.text.strip()
