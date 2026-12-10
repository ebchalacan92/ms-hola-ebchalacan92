"""GET /hola consulta a ms-chao. GET /live indica salud del proceso."""

import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, build_opener


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/live":
            self.respond(200, "ok")
        elif path == "/hola":
            try:
                with self.server.chao_client.open(
                    self.server.chao_url, timeout=3
                ) as response:
                    answer = response.read(4097)
                if len(answer) > 4096:
                    raise ValueError("Respuesta demasiado grande")
                self.respond(200, "hola -> " + answer.decode("utf-8").strip())
            except (URLError, OSError, ValueError):
                self.respond(502, "ms-chao no disponible")
        else:
            self.respond(404, "not found")

    def respond(self, status, text):
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def create_server():
    base_url = os.environ.get("CHAO_URL", "").strip().rstrip("/")
    parsed = urlsplit(base_url)
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.path
        or parsed.query
        or parsed.fragment
        or parsed.username
        or parsed.password
    ):
        raise ValueError("CHAO_URL debe ser una URL base: http://host:puerto")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.chao_url = base_url + "/chao"
    # La llamada interna no necesita los proxies del equipo o del clúster.
    server.chao_client = build_opener(ProxyHandler({}))
    return server


if __name__ == "__main__":
    server = create_server()
    print(f"ms-hola escuchando en puerto {server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
