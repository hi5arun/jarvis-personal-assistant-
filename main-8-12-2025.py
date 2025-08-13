from modules.voice import listen_to_voice, speak_text
from modules.gemini import ask_gemini

if __name__ == "__main__":
    while True:
        user_input = listen_to_voice()
        if user_input.lower() in ["exit", "quit", "stop"]:
            speak_text("Goodbye!")
            break
        
        response = ask_gemini(user_input)
        print("Jarvis:", response)
        speak_text(response)
