# Multi-Agent Research System

Turn a topic into a structured, source-backed research report. The app searches
the web, reads relevant pages, drafts a report, and generates a separate review.
Use the Streamlit interface to view the report, review, and sources, or download
the report as Markdown or PDF.

## Features

- Web search with Tavily
- Page extraction with fallback options for pages that are difficult to read
- LLM-assisted research, writing, and report review
- Markdown and PDF report downloads
- Optional command-line entry point

## Requirements

- Python 3.11 or newer
- An [OpenRouter](https://openrouter.ai/) API key
- A [Tavily](https://tavily.com/) API key

## Installation

Clone the repository and move into its directory:

```bash
git clone https://github.com/SaraBerrazouane/multi-agent-research-system.git
cd multi-agent-research-system
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root and add your API keys:

```dotenv
OPENAI_API_KEY=your_openrouter_api_key
TAVILY_API_KEY=your_tavily_api_key
```

`OPENAI_API_KEY` is used by the OpenAI-compatible LangChain client configured
for OpenRouter. Keep your keys private; do not commit `.env` to the repository.

## Run

Start the web app:

```bash
streamlit run app.py
```

Streamlit will print a local URL to open in your browser. Alternatively, run
the command-line version:

```bash
python main.py
```

Enter a topic when prompted. The CLI prints the generated report and its review.

## How it works

The research pipeline runs these stages in sequence:

1. **Search** — a research agent uses Tavily to find relevant pages and URLs.
2. **Read** — the pipeline fetches candidate pages and extracts their text.
   A reader agent summarizes key facts and associates them with source URLs.
   If pages cannot be read, search snippets are used as a fallback.
3. **Write** — an LLM turns the collected research into a structured report
   with findings, analysis, limitations, takeaways, and sources.
4. **Review** — a reviewer chain provides a rating, improvement points, and a
   short verdict. This is a separate review, not an automatic rewrite.

The Streamlit app calls the pipeline and displays its progress and results. The
same pipeline can also be called from the command-line entry point.

## Technologies

- **Python** — application and pipeline implementation
- **Streamlit** — web interface and progress display
- **LangChain** — agent tools and prompt/model chains
- **OpenRouter** — OpenAI-compatible LLM API; configured with
  `meta/muse-ember-1.1:free`
- **Tavily** — web search and fallback page extraction
- **Requests, Trafilatura, Beautiful Soup, Readability, and lxml** — page
  retrieval and text extraction
- **python-dotenv** — local environment-variable loading
- **ReportLab** — PDF generation

## Project structure

```text
.
├── app.py                  # Streamlit UI and PDF/Markdown downloads
├── main.py                 # Command-line entry point
├── requirements.txt        # Python dependencies
└── src/
    ├── agents/
    │   └── agents.py       # Research/reader agents and writer/reviewer chains
    ├── pipelines/
    │   └── pipelines.py    # Search → read → write → review orchestration
    └── tools/
        └── tools.py        # Tavily search and web-page extraction tools
```


## License

This project is distributed under the [Apache License 2.0](LICENSE).

## Note on generated research

LLM-generated reports can contain errors or omit context. Check cited sources
and verify important claims before relying on or sharing a report.
