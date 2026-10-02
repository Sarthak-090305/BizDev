import os

import requests
from crewai.tools import tool

SERPAPI_URL = "https://serpapi.com/search.json"


@tool("Google Search")
def google_search(query: str, num_results: int = 6) -> str:
    """Search Google via SerpAPI and return a list of results (title, link, snippet).

    Use this to find companies matching a goal, e.g. "AI startups in India
    building RAG or agentic AI products".
    """
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return "ERROR: SERPAPI_API_KEY is not set."

    params = {
        "q": query,
        "api_key": api_key,
        "engine": "google",
        "num": num_results,
    }
    response = requests.get(SERPAPI_URL, params=params, timeout=30)
    if not response.ok:
        return f"ERROR: SerpAPI request failed ({response.status_code}): {response.text[:500]}"

    data = response.json()
    results = data.get("organic_results", [])
    if not results:
        return "No results found."

    lines = []
    for r in results[:num_results]:
        title = r.get("title", "")
        link = r.get("link", "")
        snippet = r.get("snippet", "")[:150]
        lines.append(f"- {title}\n  URL: {link}\n  {snippet}")
    return "\n".join(lines)
