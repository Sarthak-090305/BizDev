import os

import requests
from crewai.tools import tool

FIRECRAWL_URL = "https://api.firecrawl.dev/v1/scrape"


@tool("Scrape Website")
def scrape_website(url: str) -> str:
    """Fetch a URL and return its content as clean markdown, via Firecrawl.

    Use this to read a company's website (about page, blog, careers page) to
    gather research context: what they build, tech stack signals, recent news.
    """
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        return "ERROR: FIRECRAWL_API_KEY is not set."

    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {"url": url, "formats": ["markdown"]}

    response = requests.post(FIRECRAWL_URL, json=payload, headers=headers, timeout=45)
    if not response.ok:
        return f"ERROR: Firecrawl request failed ({response.status_code}): {response.text[:500]}"

    data = response.json()
    markdown = data.get("data", {}).get("markdown", "")
    if not markdown:
        return "ERROR: No content returned for this URL."

    # Keep responses bounded so agent context stays manageable.
    return markdown[:8000]
