# modules/memory.py

conversation_history = []

def add_to_history(user_input, assistant_response):
    conversation_history.append({"user": user_input, "assistant": assistant_response})
    if len(conversation_history) > 10:  # Keep only last 10 turns
        conversation_history.pop(0)

def get_history_as_text():
    history_text = ""
    for turn in conversation_history:
        history_text += f"User: {turn['user']}\nAssistant: {turn['assistant']}\n"
    return history_text
