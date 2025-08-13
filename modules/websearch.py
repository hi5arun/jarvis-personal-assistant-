import requests

def web_search(query):
    """Perform a quick DuckDuckGo search and return top results."""
    url = f"https://duckduckgo.com/html/?q={query}"
    headers = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=headers)
    if res.status_code != 200:
        return "Search failed."
    return f"Results available online for {query}."
