"""Command-line entry point: `python cli.py "your question"`."""
import sys

from agent import run_agent
from agent import config


def main() -> None:
    if not config.ANTHROPIC_API_KEY:
        sys.exit("Set ANTHROPIC_API_KEY in your .env first.")

    question = " ".join(sys.argv[1:]) or input("Ask the agent: ")
    result = run_agent(question)

    if result.steps:
        print("\n🛠  Tool calls:")
        for step in result.steps:
            print("  -", step)
    print("\n🤖", result.answer)


if __name__ == "__main__":
    main()
