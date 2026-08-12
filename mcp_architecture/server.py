import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .service import RagService


class MCPHandler(BaseHTTPRequestHandler):
    service = RagService(data_dir=Path(
        __file__).resolve().parent.parent / "data")

    def do_GET(self):
        if self.path == "/health":
            payload = json.dumps(self.service.health()).encode("utf-8")
            self._send_json(payload)
            return
        self._send_json(json.dumps(
            {"error": "Not found"}).encode("utf-8"), status=404)

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        message = json.loads(body)

        method = message.get("method", "")
        request_id = message.get("id", 1)

        if method == "ping":
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {"status": "ok", "message": "pong"},
            }
        elif method == "echo":
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {"echo": message.get("params", {})},
            }
        elif method == "rag":
            params = message.get("params") or {}
            question = params.get("question") or params.get("message", "")
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": self.service.query(question),
            }
        else:
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32601, "message": "Method not found"},
            }

        self._send_json(json.dumps(response).encode("utf-8"))

    def log_message(self, format, *args):
        return

    def _send_json(self, payload: bytes, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def run(host: str = "127.0.0.1", port: int = 8765) -> None:
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    server = HTTPServer((host, port), MCPHandler)
    print(f"Starting MCP RAG server on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down MCP RAG server")
        server.server_close()


if __name__ == "__main__":
    run()
