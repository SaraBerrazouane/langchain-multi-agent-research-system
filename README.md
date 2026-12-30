# Multi-Agent Research System

**Enter a topic and get a report with sources, plus a critical review of it.**

![Finished report with PDF and Markdown export](report.png)
*Finished report with PDF and Markdown export*

## How it works

```mermaid
flowchart LR
    A[Topic] --> B[Search agent] --> C[Reader agent] --> D[Writer chain] --> E[Reviewer chain] --> F[Report + score]
```

1. **Search agent** finds pages with Tavily.
2. **Reader agent** extracts key facts from up to 5 pages and keeps their URLs.
3. **Writer chain** writes a structured report from those facts.
4. **Reviewer chain** gives a score out of 10 and points to improve.

## Screenshots

![Live progress through each step](progress.png)
*Live progress through each step*

![Reviewer score and feedback](review.png)
*Reviewer score and feedback*

## Built to handle failures

- A page cannot be read: it is retried with Tavily, then skipped.
- The search agent returns no links: the search tool is called directly.
- No page can be read: search snippets are used.
- Too little material: the user gets a clear error instead of a weak report.

## Tech stack

Python · LangChain · Groq (`openai/gpt-oss-120b`) · Tavily · Trafilatura · Beautiful Soup · Streamlit · ReportLab

## Run it

```bash
git clone https://github.com/SaraBerrazouane/multi-agent-research-system.git
cd multi-agent-research-system
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file:

```env
GROQ_API_KEY=your_key
TAVILY_API_KEY=your_key
```

```bash
streamlit run app.py     # web app, with Markdown and PDF export
python main.py           # command line
```

AI-generated reports can contain mistakes. Check important facts in the sources.

## License

[Apache 2.0](LICENSE)
