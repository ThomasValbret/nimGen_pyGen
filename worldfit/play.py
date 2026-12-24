"""Loopback HTTP host for the local household."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from secrets import token_urlsafe
import sqlite3

from .play_session import open_play
from .world_boundary import Refusal


PAGE = Path(__file__).with_name("ui") / "household.html"


class Handler(BaseHTTPRequestHandler):
    def send(self, body, status=200, content="application/json; charset=utf-8"):
        raw = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def local_host(self):
        port = self.server.server_port
        allowed = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if port == 80:
            allowed.update(("127.0.0.1", "localhost"))
        if self.headers.get("Host") in allowed:
            return True
        self.send({"reason": "Adresse de jeu inconnue."}, 421)
        return False

    def do_GET(self):
        if not self.local_host():
            return
        if self.path == "/":
            page = PAGE.read_text(encoding="utf-8").replace("__PLAY_TOKEN__", self.server.play_token)
            self.send(page.encode(), content="text/html; charset=utf-8")
        elif self.path == "/state":
            self.send(self.server.session.view())
        else:
            self.send({"reason": "Page inconnue."}, 404)

    def do_POST(self):
        if not self.local_host():
            return
        if self.path != "/step":
            self.send({"reason": "Page inconnue."}, 404)
            return
        if self.headers.get("X-Play-Token") != self.server.play_token:
            self.send({"reason": "Session inconnue."}, 403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2048:
                raise ValueError("invalid length")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or set(data) != {"revision", "kind", "value"}:
                raise ValueError("invalid submission")
        except (ValueError, UnicodeError):
            self.send({"reason": "Commande mal formée."}, 400)
            return
        try:
            result = self.server.session.apply(data["revision"], data["kind"], data["value"])
        except Refusal as error:
            self.send({"reason": error.code}, 409)
            return
        except (OSError, sqlite3.Error):
            self.send({"reason": "écriture_interrompue"}, 503)
            return
        self.send(result)

    def log_message(self, _format, *_args):
        pass


def launch(db, seed, port, resume):
    try:
        with open_play(db, seed, resume=resume) as session, HTTPServer(("127.0.0.1", port), Handler) as server:
            server.session = session
            server.play_token = token_urlsafe(24)
            print(f"http://127.0.0.1:{server.server_port}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        return
    except (OSError, ValueError, sqlite3.Error) as error:
        raise SystemExit(f"Impossible d’ouvrir la partie. {error}") from error
