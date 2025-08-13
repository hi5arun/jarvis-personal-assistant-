import google.generativeai as genai
import os

# Configure Gemini API
genai.configure(api_key=os.getenv("AIzaSyAKLCa1oqE73XaveAXYXd19FKlsBcTEOX0"))  # Make sure your API key is set in environment variables

# Chat with Gemini
def ask_gemini(prompt):
    model = genai.GenerativeModel("gemini-1.5-flash")  # Or whichever model you tested earlier
    response = model.generate_content(prompt)
    return response.text
