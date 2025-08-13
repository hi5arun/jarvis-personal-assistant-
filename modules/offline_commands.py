import os
import datetime
import webbrowser

def handle_offline_command(command):
    command = command.lower()

    if "time" in command:
        return f"The time is {datetime.datetime.now().strftime('%I:%M %p')}"

    elif "date" in command:
        return f"Today is {datetime.datetime.now().strftime('%A, %B %d, %Y')}"

    elif "open youtube" in command:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube."

    elif "open google" in command:
        webbrowser.open("https://google.com")
        return "Opening Google."

    elif "shutdown" in command:
        os.system("shutdown /s /t 1")
        return "Shutting down the system."

    return None  # Means no offline match
