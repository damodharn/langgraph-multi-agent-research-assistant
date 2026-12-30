import argparse
from datetime import datetime
from pathlib import Path

from config import create_clients
from graph import build_graph


def main():
    parser = argparse.ArgumentParser(description="Research a topic and save a Markdown report.")
    parser.add_argument("topic", nargs="?", help="Research topic in quotes")
    args = parser.parse_args()
    topic = (args.topic or input("Research topic: ")).strip()
    if not topic:
        parser.error("Please enter a topic.")
    try:
        app = build_graph(*create_clients())
        state = app.invoke({"topic": topic, "retry_count": 0})
    except (ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    folder = Path("reports")
    folder.mkdir(exist_ok=True)
    path = folder / datetime.now().strftime("research-%Y%m%d-%H%M%S-%f.md")
    path.write_text(state["final_report"], encoding="utf-8")
    print("Topic:", topic)
    print("Questions:", len(state["research_questions"]))
    print("Findings:", len(state["research_findings"]))
    print("Sufficient:", state["is_sufficient"])
    print("Retries:", state["retry_count"])
    print("Report:", path)


if __name__ == "__main__":
    main()
