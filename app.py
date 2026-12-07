"""Minimal JSON HTTP API for the job feed (standard library only)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
JOBS = load(BASE_DIR / "data" / "jobs.json")


class JobFeedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self.send_error(404, "Not found")
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        query = params.get("q", [None])[0]
        results = search(JOBS, city=city, role_contains=query, fresher_only=True)
        body = json.dumps({"count": len(results), "jobs": results}).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        # Keep normal API requests quiet; errors are still returned to clients.
        pass


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), JobFeedHandler)
    print("Job feed API running at http://localhost:8000")
    server.serve_forever()
