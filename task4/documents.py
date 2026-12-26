"""Load UTF-8 maintenance documents and split into overlapping word windows."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    id: str
    source: str
    text: str


def chunk_documents(directory, size=80, overlap=15):
    if not 0 <= overlap < size:
        raise ValueError("Require 0 <= overlap < chunk size.")
    chunks = []
    for path in sorted(Path(directory).glob("*.txt")):
        words = path.read_text(encoding="utf-8").split()
        for i, start in enumerate(range(0, len(words), size - overlap), 1):
            end = min(start + size, len(words))
            chunks.append(Chunk(f"{path.name}#{i}", path.name, " ".join(words[start:end])))
            if end == len(words):
                break
    if not chunks:
        raise ValueError("No nonempty .txt documents found.")
    return chunks
