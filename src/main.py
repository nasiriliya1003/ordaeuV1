
"""
ORDAEU — CLI entry point.
Run: python src/main.py
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.orchestrator.loop import ORDAEUOrchestrator


def main():
    print("\n" + "="*60)
    print("  ORDAEU — Self-Improving Financial Assistant")
    print("="*60)
    print("  Commands: 'register', 'login', 'logout', 'quit'")
    print("="*60 + "\n")

    orc = ORDAEUOrchestrator()

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        response = orc.run(user_input)
        print(f"\nORDAEU: {response}\n")


if __name__ == "__main__":
    main()
