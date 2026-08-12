from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Sequence


@dataclass
class RagChunk:
    id: str
    source: str
    text: str
    score: float = 0.0


@dataclass
class RagIndex:
    chunks: List[RagChunk] = field(default_factory=list)
    persist_path: Path | None = None


def _read_text_files(paths: Sequence[Path]) -> List[tuple[str, str]]:
    documents: List[tuple[str, str]] = []
    for path in paths:
        if path.is_dir():
            for file_path in sorted(path.rglob("*")):
                if file_path.is_file() and file_path.suffix.lower() in {".txt", ".md", ".json"}:
                    documents.append(
                        (str(file_path), file_path.read_text(encoding="utf-8")))
        elif path.is_file():
            documents.append((str(path), path.read_text(encoding="utf-8")))
    return documents


def _chunk_text(text: str, chunk_size: int = 300) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    words = cleaned.split()
    return [" ".join(words[i: i + chunk_size]) for i in range(0, len(words), chunk_size)]


def build_document_index(document_paths: Sequence[Path | str], persist_path: Path | str | None = None) -> RagIndex:
    resolved_paths = [Path(p) for p in document_paths]
    documents = _read_text_files(resolved_paths)

    chunks: List[RagChunk] = []
    for source, text in documents:
        for chunk_text in _chunk_text(text):
            chunks.append(
                RagChunk(id=f"{len(chunks) + 1}", source=source, text=chunk_text))

    index = RagIndex(chunks=chunks, persist_path=Path(
        persist_path) if persist_path else None)
    if index.persist_path:
        index.persist_path.parent.mkdir(parents=True, exist_ok=True)
        index.persist_path.write_text(json.dumps(
            [chunk.__dict__ for chunk in index.chunks], indent=2), encoding="utf-8")
    return index


def load_index(path: Path | str) -> RagIndex:
    persisted = Path(path)
    payload = json.loads(persisted.read_text(encoding="utf-8"))
    chunks = [RagChunk(**item) for item in payload]
    return RagIndex(chunks=chunks, persist_path=persisted)


def _token_overlap(query: str, text: str) -> float:
    query_terms = set(re.findall(r"[a-zA-Z0-9]+", query.lower()))
    text_terms = set(re.findall(r"[a-zA-Z0-9]+", text.lower()))
    if not query_terms:
        return 0.0
    overlap = len(query_terms & text_terms)
    return overlap / max(1, len(query_terms))


def ask_question(question: str, index: RagIndex, top_k: int = 3) -> dict:
    scored = sorted(
        ((chunk, _token_overlap(question, chunk.text))
         for chunk in index.chunks),
        key=lambda item: item[1],
        reverse=True,
    )
    top_matches = [chunk for chunk, score in scored[:top_k] if score > 0.0]

    if not top_matches:
        answer = "I could not find enough relevant information in the indexed documents."
        sources = []
        score = 0.0
    else:
        answer = "Based on the indexed documents: " + \
            " ".join(chunk.text for chunk in top_matches)
        sources = [chunk.source for chunk in top_matches]
        score = max(score for _, score in scored[:top_k])

    return {"answer": answer, "sources": sources, "score": float(score)}
