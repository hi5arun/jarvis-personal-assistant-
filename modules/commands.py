def process_command(text):
    text = text.lower()
    if "stop" in text or "exit" in text or "shutdown" in text:
        return "stop"
    return None
