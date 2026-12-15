import sys

# Prevents the Windows "UnicodeEncodeError" when printing special characters
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.pipelines.pipelines import run_research_pipeline

if __name__ == "__main__":
    topic = input("\n Enter a research topic: ")

    state = run_research_pipeline(topic)

    print("\n" + "=" * 50)
    print("FINAL REPORT")
    print("=" * 50)
    print(state["report"])

    print("\n" + "=" * 50)
    print("FINAL REVIEW")
    print("=" * 50)
    print(state["feedback"])