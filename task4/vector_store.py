"""Persistent Chroma vector index using normalized external embeddings."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from task4.documents import Chunk


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    distance: float  # squared L2 distance for unit vectors


class ChromaStore:
    def __init__(self, directory, chunks, model, client=None):
        if client is None:
            try:
                import chromadb
            except ImportError as exc:
                raise RuntimeError("Install ChromaDB with python -m pip install -r requirements.txt") from exc
            client = chromadb.PersistentClient(path=str(Path(directory)))
        self.model = model
        # Content-address the collection to prevent stale chunks or mixed models.
        fingerprint = json.dumps([model.embedding_model, [(c.id, c.text) for c in chunks]],
                                 ensure_ascii=False)
        name = "maintenance-" + hashlib.sha256(fingerprint.encode()).hexdigest()[:20]
        # Default Chroma metric is squared L2; our API client normalizes vectors.
        self.collection = client.get_or_create_collection(name=name, embedding_function=None)
        if self.collection.count() != len(chunks):
            for start in range(0, len(chunks), 64):
                batch = chunks[start:start + 64]
                self.collection.upsert(
                    ids=[c.id for c in batch],
                    documents=[c.text for c in batch],
                    metadatas=[{"source": c.source} for c in batch],
                    embeddings=model.embed([c.text for c in batch]),
                )

    def retrieve(self, query, top_k):
        count = self.collection.count()
        if not count:
            return []
        result = self.collection.query(
            query_embeddings=self.model.embed(
    [query],
    task_type="RETRIEVAL_QUERY"
),
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"],
        )
        return [
            Hit(Chunk(id_, meta["source"], document), float(distance))
            for id_, meta, document, distance in zip(
                result["ids"][0], result["metadatas"][0],
                result["documents"][0], result["distances"][0], strict=True)
        ]
