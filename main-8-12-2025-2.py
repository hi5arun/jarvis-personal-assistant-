from modules.voice import listen_to_voice, speak_text
from modules.gemini import ask_gemini
from modules.offline_commands import handle_offline_command

while True:
    try:
        text = listen_to_voice()  # This may already print "Listening..."
        print(f"🗣 You said: {text}")

        # Try offline commands first
        offline_response = handle_offline_command(text)
        if offline_response:
            print(f"Jarvis (Offline): {offline_response}")
            speak_text(offline_response)
            continue

        # AI response
        response = ask_gemini(text)
        print(f"Jarvis: {response}")
        speak_text(response)

    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        break
