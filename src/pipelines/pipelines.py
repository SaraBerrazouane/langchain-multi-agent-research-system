import logging
import re
from typing import Callable, Optional

from src.agents.agents import (
    build_reader_agent,
    build_research_agent,
    reviewer_chain,
    writer_chain,
)
from src.tools.tools import research, scrape_url

logger = logging.getLogger(__name__)

# Step indexes, used for progress reporting
STEP_SEARCH, STEP_READ, STEP_WRITE, STEP_REVIEW = range(4)

MIN_TOPIC_CHARS = 3
MIN_CONTENT_CHARS = 200
PAGES_NEEDED = 5

ProgressFn = Callable[[int, str], None]


class ResearchError(Exception):
    """A problem the user can understand and act on (empty topic, no sources...)."""


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def _text(content) -> str:
    """Message content can be a string or a list of blocks, depending on the model."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(parts)
    return str(content)


def extract_urls(text: str, max_urls: int = 15) -> list:
    """Find complete URLs in the text, remove duplicates and PDFs."""
    found = re.findall(r'https?://[^\s<>"\)\]]+', text)

    urls = []
    for u in found:
        u = u.rstrip(".,;:*")
        if u.lower().endswith(".pdf"):
            continue
        if u not in urls:
            urls.append(u)

    return urls[:max_urls]


def scrape_best_pages(urls: list, needed: int = 3, on_page: Optional[Callable] = None):
    """Try the URLs one by one. Skip failed ones until we have enough pages.

    Returns (pages, scraped_urls, failed_urls).
    """
    pages, scraped, failed = [], [], []

    for url in urls:
        if len(pages) >= needed:
            break

        if on_page:
            on_page(len(pages), needed)

        logger.info("scraping %s", url)
        content = _text(scrape_url.invoke({"url": url}))

        if content.startswith("Error:"):
            logger.info("failed, skipping %s", url)
            failed.append(url)
            continue

        scraped.append(url)
        pages.append(f"SOURCE URL: {url}\n\n{content}")

    return pages, scraped, failed


def _search(topic: str):
    """Ask the search agent. If it returns no usable URLs, query the search tool directly."""
    agent = build_research_agent()
    result = agent.invoke(
        {"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]}
    )
    text = _text(result["messages"][-1].content)
    urls = extract_urls(text)

    if not urls:
        logger.warning("search agent returned no URLs, calling the search tool directly")
        text = _text(research.invoke({"query": topic}))
        urls = extract_urls(text)

    return text, urls


# ----------------------------------------------------------------------------
# Pipeline
# ----------------------------------------------------------------------------
def run_research_pipeline(topic: str, on_progress: Optional[ProgressFn] = None) -> dict:
    """Search -> read -> write -> review.

    on_progress(step_index, detail) is called when a step starts or advances,
    which lets a UI show what is happening.
    """

    def progress(step: int, detail: str = ""):
        if on_progress:
            on_progress(step, detail)

    topic = " ".join((topic or "").split())
    if len(topic) < MIN_TOPIC_CHARS:
        raise ResearchError("Please enter a topic to research.")

    state = {"topic": topic}

    # step 1 - search
    progress(STEP_SEARCH)
    state["search_results"], urls = _search(topic)
    state["urls"] = urls

    if not urls:
        raise ResearchError(
            "No sources were found for this topic. Try rewording it or making it more specific."
        )

    # step 2 - scrape the pages, then the reader agent extracts the key facts
    progress(STEP_READ, f"0 of {PAGES_NEEDED} pages")
    pages, scraped, failed = scrape_best_pages(
        urls,
        needed=PAGES_NEEDED,
        on_page=lambda done, total: progress(STEP_READ, f"{done} of {total} pages"),
    )
    state["pages"] = pages
    state["scraped_urls"] = scraped
    state["failed_urls"] = failed

    if pages:
        progress(STEP_READ, "extracting key facts")
        all_pages = "\n\n=========\n\n".join(pages)
        reader_result = build_reader_agent().invoke(
            {
                "messages": [
                    (
                        "user",
                        f"Topic: '{topic}'.\n"
                        "Below is the text of several web pages. For each page, return the "
                        "key facts and numbers and say which SOURCE URL they came from. "
                        "Do not invent anything.\n\n"
                        f"{all_pages}",
                    )
                ]
            }
        )
        state["scraped_content"] = _text(reader_result["messages"][-1].content)
    else:
        # No page could be opened: fall back to the search snippets
        logger.warning("no page could be scraped, using search results instead")
        state["scraped_content"] = state["search_results"]

    if len(state["scraped_content"].strip()) < MIN_CONTENT_CHARS:
        raise ResearchError(
            "Not enough material was collected to write a report. Try a different topic."
        )

    # step 3 - writer
    progress(STEP_WRITE)
    state["report"] = _text(
        writer_chain.invoke({"topic": topic, "research": state["scraped_content"]})
    )

    # step 4 - reviewer
    progress(STEP_REVIEW)
    state["feedback"] = _text(reviewer_chain.invoke({"report": state["report"]}))

    return state