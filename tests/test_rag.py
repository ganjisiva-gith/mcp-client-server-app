import tempfile
import unittest
from pathlib import Path

from mcp_architecture.rag import RagIndex, ask_question, build_document_index


class RagPipelineTests(unittest.TestCase):
    def test_ingest_and_answer(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            docs_dir = Path(tmpdir) / "docs"
            docs_dir.mkdir(parents=True, exist_ok=True)
            (docs_dir / "deployment.txt").write_text(
                "The production deployment strategy uses blue-green releases with automated rollback.",
                encoding="utf-8",
            )
            (docs_dir / "ops.md").write_text(
                "Production monitoring relies on health checks, alerts, and observability dashboards.",
                encoding="utf-8",
            )

            index_path = Path(tmpdir) / "index.json"
            index = build_document_index([docs_dir], persist_path=index_path)

            self.assertIsInstance(index, RagIndex)
            self.assertGreater(len(index.chunks), 0)

            result = ask_question(
                "How is deployment handled in production?", index)

            self.assertIn("deployment", result["answer"].lower())
            self.assertGreaterEqual(len(result["sources"]), 1)
            self.assertGreaterEqual(result["score"], 0.0)


if __name__ == "__main__":
    unittest.main()
