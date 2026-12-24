"""Loopback-only experimental P07 browser playtest."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import sys

PAGE = Path(__file__).resolve().parents[1] / "ui" / "prototype.html"


def modules(v2, p08):
    sys.path[:0] = [str(Path(v2).resolve() / "scripts"), str(Path(p08).resolve())]
    from session import Session
    return Session


class Handler(BaseHTTPRequestHandler):
    def send(self, body, status=200, content="application/json; charset=utf-8"):
        raw = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/":
            page = PAGE.read_text().replace("__TOKEN__", self.server.play_token)
            self.send(page.encode(), content="text/html; charset=utf-8")
        elif self.path == "/state":
            self.send(self.server.session.view())
        else:
            self.send({"reason": "Page inconnue"}, 404)

    def do_POST(self):
        if self.headers.get("X-P07-Token") != self.server.play_token:
            self.send({"reason": "Session inconnue"}, 403)
            return
        before = self.server.session.view()
        capture = self.server.capture
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2048:
                raise ValueError("Format indisponible.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Format indisponible.")
            if self.path == "/observe":
                if capture:
                    capture.record(data, before)
                self.send({"recording": bool(capture)})
                return
            if self.path != "/step":
                self.send({"reason": "Page inconnue"}, 404)
                return
            kind, value = data["kind"], data["value"]
            if kind in ("act", "reserve"):
                name = value if kind == "act" else value[0]
                allowed = before["menu"] if kind == "act" else before["proposals"]
                if name not in allowed:
                    raise ValueError("Option indisponible.")
            elif kind not in ("advance", "interrupt") or type(value) is not int:
                raise ValueError("Option indisponible.")
            fact = self.server.session.apply(data["revision"], kind, value)
        except (ValueError, KeyError, TypeError, IndexError) as error:
            if capture and self.path == "/step" and isinstance(locals().get("data"), dict):
                capture.action("refused", data, before)
            self.send({"reason": str(error)}, 400)
            return
        if capture:
            capture.action("committed", data, before, fact)
        self.send({"fact": fact, "state": self.server.session.view()})

    def log_message(self, _format, *_args):
        pass


def serve(session, capture=None, port=0):
    server = HTTPServer(("127.0.0.1", port), Handler)
    server.session = session
    server.capture = capture
    server.play_token = secrets.token_urlsafe(24)
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "v2", "p08", "db"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--case", choices=("ordinaire", "garde"), default="ordinaire")
    parser.add_argument("--seed", default="p07-browser-reprise")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--human-log", type=Path)
    parser.add_argument("--pseudonyme")
    parser.add_argument("--condition", default="standard")
    args = parser.parse_args()
    Session = modules(args.v2, args.p08)
    session = Session(args.base, args.db, args.seed, args.case, resume=args.resume)
    capture = None
    try:
        if args.human_log:
            from telemetry import Capture
            capture = Capture(args.human_log, args.pseudonyme, args.condition, session.profile)
        with serve(session, capture, args.port) as server:
            print(f"http://127.0.0.1:{server.server_port}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if capture:
            capture.file.close()
        session.store.close()


if __name__ == "__main__":
    main()
