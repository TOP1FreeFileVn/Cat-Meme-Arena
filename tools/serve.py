"""Local server for the web game.

  python tools/serve.py            -> http://127.0.0.1:8778/   (this computer only)
  python tools/serve.py --lan      -> also reachable from phones on the same Wi-Fi (prints the address)

Unlike `python -m http.server`, it sends the two headers that make the page "cross-origin isolated"
(Cross-Origin-Opener-Policy / Cross-Origin-Embedder-Policy). The cut-out model only runs on several CPU threads when the
page is isolated, which is several times faster. Browsers honour these headers on https and on localhost only, so a phone
on plain http over Wi-Fi still runs on one thread: that is the slowest case, the deployed https site will be faster.
The same headers must be set on the real host (file `_headers` in the project root for Cloudflare Pages / Netlify).
"""
import socket
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 8778


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript", ".js": "text/javascript",
                      ".wasm": "application/wasm", ".onnx": "application/octet-stream"}

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        big = self.path.split("?")[0].endswith((".wasm", ".onnx", ".ttf", ".min.js", ".mjs"))
        self.send_header("Cache-Control", "public, max-age=86400" if big else "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


def main():
    lan = "--lan" in sys.argv
    srv = ThreadingHTTPServer(("0.0.0.0" if lan else "127.0.0.1", PORT), partial(Handler, directory=str(ROOT)))
    print(f"http://127.0.0.1:{PORT}/")
    if lan:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1))
            print(f"phone on the same Wi-Fi: http://{s.getsockname()[0]}:{PORT}/")
        finally:
            s.close()
    sys.stdout.flush()
    srv.serve_forever()


if __name__ == "__main__":
    main()
