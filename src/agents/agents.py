import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from src.tools.tools import research, scrape_url

load_dotenv()

llm = ChatOpenAI(
    model="meta/muse-ember-1.1:free",
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)


# ---------- Agent 1: searches the web ----------
def build_research_agent():
    return create_agent(
        model=llm,
        tools=[research],
        system_prompt=(
            "You are a research assistant. Always call the research tool to search the "
            "web for the topic you are given. Return the most relevant results with "
            "their titles and full URLs. Never ask the user questions."
        ),
    )


# ---------- Agent 2: reads web pages ----------
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt=(
            "You are a reader assistant. You receive the text of web pages that were "
            "already scraped. Extract the key facts, numbers and ideas from each page "
            "and mention which SOURCE URL each one came from. Do not invent anything "
            "and do not comment on scraping errors."
        ),
    )


# ---------- Writer: turns the scraped data into a report ----------
writer_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert research analyst and report writer. Write a clear, "
            "well-structured report using ONLY the research notes provided. Use simple "
            "language and do not repeat the same point in different sections.\n\n"
            "Use this structure:\n"
            "# Title (specific to the topic)\n"
            "## Executive Summary (3-4 sentences with the main takeaways)\n"
            "## Key Findings (group the facts by THEME, not by source; after each "
            "important fact, cite its source in brackets using the site name or URL, "
            "for example [nature.com])\n"
            "## Analysis (explain what the numbers mean and compare the sources; where "
            "the data supports it, explain why figures differ, for example forecast vs "
            "actual data, or different dates and methods)\n"
            "## Risks and Limitations (conflicting data, missing data, weak sources)\n"
            "## What This Means (practical takeaways for the reader)\n"
            "## Conclusion (new insight, do not repeat the introduction)\n"
            "## Sources (list the URLs)\n\n"
            "Rules:\n"
            "- Do not invent facts that are not in the notes.\n"
            "- Never mention 'the reader', 'the data provided' or 'the notes' in the "
            "report; write it as a finished document on the topic.\n"
            "- If the notes are thin on some point, say so briefly under Risks and "
            "Limitations instead of padding the section.\n"
            "- Do not leave out important items without saying why.",
        ),
        (
            "human",
            "Topic: {topic}\n\nResearch notes:\n{research}\n\nWrite the report now.",
        ),
    ]
)

writer_chain = writer_prompt | llm | StrOutputParser()


# ---------- Reviewer: judges the report ----------
reviewer_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a strict but fair report reviewer. Read the report and answer "
            "in exactly this format:\n\n"
            "**Rating:** X/10\n\n"
            "**Areas to improve:**\n"
            "- point 1\n"
            "- point 2\n"
            "- point 3\n\n"
            "**One-line verdict:** one single sentence.",
        ),
        ("human", "Report to review:\n\n{report}"),
    ]
)

reviewer_chain = reviewer_prompt | llm | StrOutputParser()