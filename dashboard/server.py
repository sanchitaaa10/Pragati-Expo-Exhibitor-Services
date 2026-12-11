"""Lightweight Python HTTP server for the Pragati Expo HTML dashboard + live RAG API."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agentic_rag.classic_rag import ClassicRAG
from agentic_rag.pipeline import AgenticRAG

HTML_PATH = Path(__file__).resolve().parent / "index.html"
CLASSIC = ClassicRAG()
AGENTIC = AgenticRAG()


class DashboardHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            html = HTML_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        if self.path == "/api/ask":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            data = json.loads(raw or "{}")
            query = str(data.get("query", "")).strip()
            if not query:
                self._send_json({"error": "Please enter a question."}, status=400)
                return

            c_res = CLASSIC.answer(query)
            a_res = AGENTIC.answer(query)
            self._send_json(
                {
                    "classic": {
                        "answer": c_res.answer,
                        "cost_inr": c_res.cost_inr,
                        "latency_s": c_res.latency_s,
                    },
                    "agentic": {
                        "route": a_res.route,
                        "answer": a_res.answer,
                        "escalated": a_res.escalated,
                        "ticket_id": a_res.ticket_id,
                        "escalation_en": a_res.escalation_en,
                        "escalation_hi": a_res.escalation_hi,
                        "attempts": a_res.attempts,
                        "llm_calls": a_res.llm_calls,
                        "cost_inr": a_res.cost_inr,
                        "latency_s": a_res.latency_s,
                        "trace": a_res.trace,
                    },
                }
            )
        else:
            self.send_error(404, "Not Found")

    def log_message(self, format, *args):
        pass  # Keep terminal clean


def main(port: int = 8000):
    server = HTTPServer(("127.0.0.1", port), DashboardHandler)
    print(f"Pragati Expo Dashboard running at http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
