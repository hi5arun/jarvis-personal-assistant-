import threading
import time

current_mode = None
mode_selected = threading.Event()

def get_user_mode():
    global current_mode
    print("Press 1 for Voice Mode, 2 for Chat Mode.")
    print("Switching to Voice Mode in 10 seconds if no selection is made.")
    choice = input("Enter choice (1/2): ").strip()

    if choice == "1":
        current_mode = "voice"
    elif choice == "2":
        current_mode = "chat"
    else:
        print("Invalid choice. Defaulting to Voice Mode.")
        current_mode = "voice"
    mode_selected.set()

def mode_selector_with_timeout():
    # Start input in a thread
    t = threading.Thread(target=get_user_mode)
    t.start()

    # Wait 10 seconds for input
    if not mode_selected.wait(timeout=10):
        global current_mode
        current_mode = "voice"
        print("\nNo input detected. Switching to Voice Mode.")
        mode_selected.set()

# Call mode selector at startup
mode_selector_with_timeout()

print(f"Jarvis is now running in {current_mode.upper()} mode.")

# Example mode switch logic while running
while True:
    if current_mode == "voice":
        command = input("Simulating voice input (type here for now): ").lower().strip()
    else:
        command = input("Chat: ").lower().strip()

    if "switch to chat" in command:
        current_mode = "chat"
        print("Switched to Chat Mode.")
    elif "switch to voice" in command:
        current_mode = "voice"
        print("Switched to Voice Mode.")
