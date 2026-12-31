#!/usr/bin/env python3
"""Local MOS server: serves the EVTrans demo + MOS page and saves ratings to disk.

    python mos/server.py [--port 7880] [--host 0.0.0.0]

Open http://<this-machine>:7880/mos/ . Every finished session is written to
mos/results/ as
  * sessions/<timestamp>_<participant>.json   (full session, one file per rater)
  * ratings.csv                              (all ratings, one row per video)
Then:  python mos/analyze.py mos/results/ratings.csv
"""
from __future__ import annotations

import argparse
import csv
import functools
import json
import re
import threading
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MOS_DIR = Path(__file__).resolve().parent
SITE_ROOT = MOS_DIR.parent
RESULTS = MOS_DIR / "results"
COLUMNS = [
    "received_at", "study_id", "participant_id", "name", "native_vi", "experience", "device",
    "trial", "stimulus", "clip", "model", "lipsync", "natural", "identity", "overall",
    "plays", "time_ms", "comment", "started_at", "finished_at", "user_agent", "client_ip",
]
LOCK = threading.Lock()
MAX_BODY = 1_000_000


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):  # quieter: log only submissions and errors
        if self.command == "POST" or (args and str(args[1])[:1] in "45"):
            super().log_message(fmt, *args)

    def end_headers(self):
        # GitHub Pages posts here cross-origin through the tunnel; no cookies are used.
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        if self.path.split("?")[0].endswith((".js", ".html", "/")):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def _json(self, code: int, obj: dict):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0].startswith(("/mos/results", "/.git")):
            return self._json(403, {"ok": False, "error": "forbidden"})
        return super().do_GET()

    do_HEAD = do_GET

    def do_POST(self):
        if self.path.rstrip("/") != "/mos/api/submit":
            return self._json(404, {"ok": False, "error": "not found"})
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 < length <= MAX_BODY:
            return self._json(413, {"ok": False, "error": "bad size"})
        try:
            payload = json.loads(self.rfile.read(length))
            pid = str(payload["participant_id"])
            rows = payload["rows"]
            assert isinstance(rows, list) and rows
        except Exception as exc:  # noqa: BLE001
            return self._json(400, {"ok": False, "error": f"bad payload: {exc}"})

        now = datetime.now().isoformat(timespec="seconds")
        safe_pid = re.sub(r"[^A-Za-z0-9-]", "", pid)[:36] or "anon"
        ip = self.client_address[0]
        with LOCK:
            sess_dir = RESULTS / "sessions"
            sess_dir.mkdir(parents=True, exist_ok=True)
            if any(sess_dir.glob(f"*_{safe_pid}.json")):
                return self._json(200, {"ok": True, "duplicate": True})
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            payload["received_at"], payload["client_ip"] = now, ip
            (sess_dir / f"{stamp}_{safe_pid}.json").write_text(
                json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            csv_path = RESULTS / "ratings.csv"
            new = not csv_path.exists()
            with csv_path.open("a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
                w = csv.DictWriter(f, COLUMNS, extrasaction="ignore")
                if new:
                    w.writeheader()
                for r in rows:
                    w.writerow({**{c: "" for c in COLUMNS}, **r, "received_at": now, "client_ip": ip})
        self.log_message("saved %d ratings from %s", len(rows), safe_pid[:8])
        return self._json(200, {"ok": True, "rows": len(rows)})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=7880)
    args = ap.parse_args()
    handler = functools.partial(Handler, directory=str(SITE_ROOT))
    srv = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"MOS server: http://{args.host}:{args.port}/mos/  ->  results in {RESULTS}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
