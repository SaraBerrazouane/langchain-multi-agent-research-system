# LangChain Multi-Agent Research System

A web-based research assistant that turns a topic into a structured, source-backed report. Built with **Python and LangChain**, it combines web search, page extraction, LLM-assisted analysis, report generation, and a separate review stage.

The application provides a Streamlit interface for viewing research results, inspecting sources, and downloading reports in Markdown or PDF format. A command-line interface is also available.

## Features

- **Web research:** Search the web for relevant pages using Tavily.
- **Content extraction:** Retrieve and extract text from web pages using multiple extraction methods.
- **Research and reading agents:** Identify relevant information, summarize findings, and associate them with source URLs.
- **Structured report generation:** Produce reports containing findings, analysis, limitations, takeaways, and sources.
- **Report review:** Generate a separate evaluation with a rating, improvement suggestions, and an overall verdict.
- **Source visibility:** Display the sources used during the research process.
- **Report export:** Download generated reports as Markdown or PDF.
- **Two execution modes:** Run the application through Streamlit or the command line.

## Architecture

The system follows a sequential research pipeline. Each stage processes the output of the previous stage.

```mermaid
flowchart TD
    A["User enters research topic"] --> B["Research Agent"]
    B --> C["Tavily Web Search"]
    C --> D["Candidate URLs and Search Results"]
    D --> E["Web Page Extraction"]
    E --> F{"Page extraction successful?"}
    F -->|Yes| G["Extracted Page Content"]
    F -->|No| H["Search Snippet Fallback"]
    G --> I["Reader Agent"]
    H --> I
    I --> J["Key Facts and Source URLs"]
    J --> K["Writer Chain"]
    K --> L["Structured Research Report"]
    L --> M["Reviewer Chain"]
    M --> N["Rating, Feedback and Verdict"]
    N --> O["Streamlit Interface / CLI"]
    O --> P["Markdown or PDF Export"]
```

## How It Works

The research process consists of four main stages:

1. **Search:** A research agent uses Tavily to find relevant web pages and collect candidate URLs.
2. **Read:** The pipeline retrieves the pages and extracts their content. A reader agent identifies and summarizes relevant facts while preserving source URLs. Search snippets provide a fallback when page extraction fails.
3. **Write:** A writer chain uses the collected research to generate a structured report with findings, analysis, limitations, takeaways, and references.
4. **Review:** A separate reviewer chain evaluates the generated report and returns a rating, suggested improvements, and a short verdict. The review does not automatically modify or rewrite the original report.

The Streamlit application displays the pipeline's progress and results. The same research pipeline can also be executed through the command-line interface.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Application and pipeline implementation |
| LangChain | Agent tools, prompts, and model chains |
| OpenRouter | LLM API provider |
| Tavily | Web search and page extraction fallback |
| Streamlit | Web interface and progress display |
| Requests | HTTP requests and page retrieval |
| Trafilatura | Web content extraction |
| Beautiful Soup | HTML parsing |
| Readability | Main-content extraction |
| lxml | HTML/XML processing |
| python-dotenv | Environment variable management |
| ReportLab | PDF report generation |

**LLM configuration:** The application uses the OpenAI-compatible LangChain client with OpenRouter, configured to use `meta/muse-ember-1.1:free`.

## Project Structure

```text
.
├── app.py                  # Streamlit interface and report downloads
├── main.py                 # Command-line entry point
├── requirements.txt        # Project dependencies
└── src/
    ├── agents/
    │   └── agents.py       # Research and reader agents,
    │                      # writer and reviewer chains
    ├── pipelines/
    │   └── pipelines.py    # Research pipeline orchestration
    └── tools/
        └── tools.py        # Tavily search and web extraction
```

## Requirements

- Python 3.11 or newer
- An [OpenRouter](https://openrouter.ai/) API key
- A [Tavily](https://tavily.com/) API key
- Internet connection

## Installation

Clone the repository:

```bash
git clone https://github.com/SaraBerrazouane/langchain-multi-agent-research-system.git
cd langchain-multi-agent-research-system
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_openrouter_api_key
TAVILY_API_KEY=your_tavily_api_key
```

The `OPENAI_API_KEY` variable is used by the OpenAI-compatible LangChain client configured for OpenRouter.

Keep API keys private. Never commit your `.env` file to GitHub.

## Running the Application

### Streamlit Interface

Start the web application:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

Enter a research topic and follow the pipeline's progress to view the generated report, review, and sources. Reports can be downloaded as Markdown or PDF.

### Command-Line Interface

Alternatively, run:

```bash
python main.py
```

Enter a research topic when prompted. The CLI executes the research pipeline and prints the generated report and its review.

## License

This project is distributed under the [Apache License 2.0](LICENSE).

## Notes on Generated Research

The system uses LLMs to search, interpret, summarize, and organize web content. Generated reports may contain inaccurate information, incomplete references, or missing context. Always consult the original sources and verify important claims before relying on or sharing a report.
