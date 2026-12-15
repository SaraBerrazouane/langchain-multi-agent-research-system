import os
import re

import requests
import trafilatura
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain.tools import tool
from readability import Document
from tavily import TavilyClient

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

MAX_CHARS = 8000  # maximum length of text returned by scrape_url


@tool
def research(query: str) -> str:
    """Search the web and return the top results (title, URL, short snippet)."""
    results = tavily.search(query=query, max_results=5)
    out = []

    for r in results["results"]:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )

    return "\n---\n".join(out)


def _tavily_extract(url: str) -> str:
    """Backup method: let Tavily read the page (works on many blocked sites)."""
    try:
        res = tavily.extract(urls=[url])
        items = res.get("results", [])
        if items and items[0].get("raw_content"):
            return items[0]["raw_content"]
    except Exception:
        pass
    return ""


@tool
def scrape_url(url: str) -> str:
    """Open a web page from its URL and return its main text content."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }

    text = ""

    # 1. Try to download the page directly
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        html = response.text

        text = trafilatura.extract(html) or ""

        if not text:
            try:
                main_html = Document(html).summary()
                text = BeautifulSoup(main_html, "html.parser").get_text(separator="\n")
            except Exception:
                text = BeautifulSoup(html, "html.parser").get_text(separator="\n")
    except requests.RequestException:
        text = ""

    # 2. If that failed (403, 429, empty page...), use Tavily as a backup
    if not text.strip():
        text = _tavily_extract(url)

    # 3. Clean empty lines
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()

    if not text:
        return f"Error: could not read {url}"

    return text[:MAX_CHARS]