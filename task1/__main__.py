"""Run: python -m task1 classify "..." or python -m task1 history."""
import argparse
import json
import sqlite3
import sys
from common.llm import ModelError
from common.gemini import GeminiClient
from task1.agent import MaintenanceAgent
from task1.database import ComplaintRepository


def main():
    parser = argparse.ArgumentParser(description="Intelligent maintenance complaint agent")
    parser.add_argument("--db", default="data/complaints.db", help="SQLite file path")
    sub = parser.add_subparsers(dest="command", required=True)
    classify = sub.add_parser("classify", help="Classify and persist a complaint")
    classify.add_argument("complaint")
    sub.add_parser("history", help="Display stored complaints")
    args = parser.parse_args()
    try:
        repo = ComplaintRepository(args.db)
        if args.command == "history":
            result = repo.list_all()
        else:
            result = MaintenanceAgent(GeminiClient(), repo).process(args.complaint)
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    except (ModelError, ValueError, OSError, sqlite3.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
