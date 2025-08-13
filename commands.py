from modules.gemini import ask_gemini
from modules.websearch import web_search

def process_command(user_input, context_memory):
    ui_lower = user_input.lower()

    # Summarize command
    if ui_lower.startswith("summarize:"):
        text_to_summarize = user_input[len("summarize:"):].strip()
        return ask_gemini(f"Summarize this text concisely:\n{text_to_summarize}")

    # Search command
    if ui_lower.startswith("search:"):
        query = user_input[len("search:"):].strip()
        search_results = web_search(query)
        return f"🔍 Search results for '{query}':\n{search_results}"

    # Normal conversational AI with memory
    context_memory.append({"role": "user", "content": user_input})
    response = ask_gemini("\n".join([f"{m['role']}: {m['content']}" for m in context_memory]))
    context_memory.append({"role": "assistant", "content": response})
    return response
