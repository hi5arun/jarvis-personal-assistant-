from modules.chat import chat_with_gemini
from modules.summarizer import summarize_text
from modules.voice import listen_to_voice, speak_text

def main():
    while True:
        print("\n--- JARVIS ---")
        choice = input("1: Chat\n2: Summarize\n3: Voice Chat\nq: Quit\nChoose: ")

        if choice == "1":
            user_input = input("You: ")
            reply = chat_with_gemini(user_input)
            print(f"Jarvis: {reply}")

        elif choice == "2":
            text = input("Enter text to summarize: ")
            summary = summarize_text(text)
            print(f"Summary: {summary}")

        elif choice == "3":
            while True:
                query = listen_to_voice()
                if query and query.lower() in ["exit", "quit", "stop"]:
                    speak_text("Goodbye!")
                    break
                if query:
                    reply = chat_with_gemini(query)
                    print(f"Jarvis: {reply}")
                    speak_text(reply)

        elif choice.lower() == "q":
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
