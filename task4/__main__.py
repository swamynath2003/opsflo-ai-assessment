"""Run: python -m task4 "How should motor issues be recorded?"."""
import argparse
import json
from pathlib import Path
import sys
from common.gemini import GeminiClient
from task4.assistant import RAGAssistant
from task4.documents import chunk_documents
from task4.vector_store import ChromaStore


def main():
    parser = argparse.ArgumentParser(description="Retrieval-based maintenance assistant")
    parser.add_argument("question")
    parser.add_argument("--docs", default=str(Path(__file__).parent / "knowledge_base"))
    parser.add_argument("--index", default="data/chroma")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--min-similarity", type=float, default=0.30)
    args = parser.parse_args()
    try:
        if args.top_k < 1 or not -1 <= args.min_similarity <= 1:
            raise ValueError("Invalid retrieval configuration.")
        model = GeminiClient()
        chunks = chunk_documents(args.docs)
        store = ChromaStore(args.index, chunks, model)
        result = RAGAssistant(model, store, args.top_k, args.min_similarity).ask(args.question)
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
