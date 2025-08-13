from modules.chat import chat_with_gemini

def summarize_text(text):
    """
    Summarizes given text using Gemini.
    """
    prompt = f"Summarize this text in 3 sentences:\n\n{text}"
    return chat_with_gemini(prompt)
