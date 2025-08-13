# main.py
from dotenv import load_dotenv
import os

load_dotenv()  # this loads .env into environment variables

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("🚨 GOOGLE_API_KEY not found in .env file.")
    
from modules.voice import listen_to_voice, speak_text
from modules.gemini import ask_gemini
from modules.memory import add_to_history
from modules.commands import run_command

print("🎤 Jarvis is ready... (Press Ctrl+C to stop)")

while True:
    try:
        user_input = listen_to_voice()
        if not user_input:
            continue

        print(f"🗣 You said: {user_input}")

        # Check if it's a local command
        command_result = run_command(user_input)
        if command_result:
            print(f"Jarvis: {command_result}")
            speak_text(command_result)
            add_to_history(user_input, command_result)
            continue

        # Otherwise, ask Gemini
        response = ask_gemini(user_input)
        print(f"Jarvis: {response}")
        speak_text(response)
        add_to_history(user_input, response)

    except KeyboardInterrupt:
        print("\n🛑 Exiting Jarvis.")
        break
