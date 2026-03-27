"""Main entry point."""

from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def main():
    print("Hello from", PROJECT_ROOT.name)
    # TODO: Start building here


if __name__ == "__main__":
    main()
