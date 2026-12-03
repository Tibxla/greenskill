"""Serveur HTTP du contrat GreenSkill, limité à la boucle locale."""

import json
import re
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread
from urllib.parse import parse_qs, urlsplit


def item(number):
    return {"id": number, "valeur": 2 * number}


class Handler(BaseHTTPRequestHandler):
    def parse_request(self):
        if not super().parse_request():
            return False
        with self.server.lock:
            self.server.requests += 1
        return True

    def do_GET(self):
        url = urlsplit(self.path)
        one = re.fullmatch(r"/item/(-?[0-9]+)", url.path)
        query = parse_qs(url.query, keep_blank_values=True)
        result = {"ok": True, "path": self.path}
        if one:
            result = item(int(one[1]))
        elif url.path == "/items" and "ids" in query:
            ids = query["ids"][0]
            if not ids:
                result = []
            elif re.fullmatch(r"-?[0-9]+(?:,-?[0-9]+)*", ids):
                result = [item(int(value)) for value in ids.split(",")]
        body = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


@contextmanager
def local_server():
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.requests = 0
        server.lock = Lock()
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()
