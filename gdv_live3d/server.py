"""Read-only WebGL frontend. Home Assistant Ingress handles authentication."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from hashlib import sha256

HTML = Path(__file__).with_name("index.html").read_bytes()
ETAG = '"' + sha256(HTML).hexdigest() + '"'
SUPERVISOR = "172.30.32.2"

class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.respond(False)

    def do_GET(self):
        self.respond(True)

    def respond(self, body):
        if self.client_address[0] != SUPERVISOR:
            self.send_error(403)
            return
        path = urlsplit(self.path).path
        if path not in ("/", "/index.html"):
            self.send_error(404)
            return
        if self.headers.get("If-None-Match") == ETAG:
            self.send_response(304)
            self.send_header("ETag", ETAG)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(HTML)))
        self.send_header("Cache-Control", "private, no-cache")
        self.send_header("ETag", ETAG)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'")
        self.end_headers()
        if body:
            self.wfile.write(HTML)

    def log_message(self, fmt, *args):
        # Never record ingress paths or tokens.
        pass

if __name__ == "__main__":
    print("GDV Live 3D v5.1.0 ready on internal Ingress port 8099.")
    ThreadingHTTPServer(("0.0.0.0", 8099), Handler).serve_forever()
