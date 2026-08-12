from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .rag import RagIndex, ask_question, build_document_index, load_index


class RagService:
    def __init__(self, data_dir: str | Path | None = None, index_path: str | Path | None = None) -> None:
        self.data_dir = Path(data_dir or Path(
            __file__).resolve().parent.parent / "data")
        self.index_path = Path(index_path or self.data_dir / "index.json")
        self.index: RagIndex | None = None
        self._load_or_build_index()

    def _load_or_build_index(self) -> None:
        if self.index_path.exists():
            self.index = load_index(self.index_path)
            return
        self.index = build_document_index(
            [self.data_dir], persist_path=self.index_path)

    def query(self, question: str) -> dict[str, Any]:
        if self.index is None:
            raise RuntimeError("Index is not initialized")
        return ask_question(question, self.index)

    def health(self) -> dict[str, Any]:
        return {"status": "ok", "documents": len(self.index.chunks) if self.index else 0}
