"""Local server for the web game: static files + the "approve before online" API (prototype).

  python tools/serve.py            -> http://127.0.0.1:8778/   (this computer only)
  python tools/serve.py --lan      -> also reachable from phones on the same Wi-Fi (prints the address)

Static part: unlike `python -m http.server`, it sends the two headers that make the page "cross-origin isolated"
(Cross-Origin-Opener-Policy / Cross-Origin-Embedder-Policy). The cut-out model only runs on several CPU threads when the
page is isolated, which is several times faster. Browsers honour these headers on https and on localhost only, so a phone
on plain http over Wi-Fi still runs on one thread. The real host needs the same headers (file `_headers`).

API part (owner 2026-11-30: "muốn vác mèo đánh online phải duyệt"): a cat may fight online only after the owner
approved its photo, name and catchphrase. Fighting on the player's own device needs no approval and never calls this.

  POST /api/submit            {name, say, code, look, image(data:image/png;base64,...)} -> {id, key}   state = pending
  GET  /api/status?id=&key=   -> {state: pending|approved|rejected, reason}
  POST /api/update            {id, key, code, look}  stats / moves / look of an already approved cat (no review needed:
                              the look comes from a fixed catalogue and the game re-checks the power of every code)
  GET  /api/online            -> approved cats [{id, name, say, code, look}]
  GET  /api/img/<id>.png      -> photo of an approved cat (pending ones only with the admin token)
  GET  /admin?token=...       -> review page;  /api/admin/pending, /api/admin/decide, /api/admin/delete, /api/admin/reset_limits need the token

Storage: data/submissions/<id>.json + .png (data/ is git-ignored: these are players' photos). The admin token is in
data/admin_token.txt (made on first run, printed at start). This is a prototype for one computer: no accounts, a simple
per-address rate limit, nothing encrypted. The real version needs a proper host, storage and login for the reviewer.
"""
import base64
import hashlib
import json
import re
import secrets
import socket
import sys
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "submissions"
PORT = 8778
MAX_BODY = 700_000          # bytes of JSON
MAX_IMAGE = 450_000         # bytes of PNG
MAX_PENDING = 500
PER_HOUR = 6                # submissions per address per hour
RIMS = {"white", "gold", "ink", "neon", "rainbow"}          # keep in step with RIMS / AURAS / ACCS in index.html and PAWS in src/paws.js
AURAS = {"none", "spark", "fire", "toxic", "bolt", "ghost"}
ACCS = {"glasses", "bow", "band", "horns", "halo", "crown"}
PAWS = {"none", "white", "orange", "black", "grey", "mitten", "box", "dino", "lucky"}          # src/paws.js
REASONS = ["Không phải ảnh mèo", "Có người trong ảnh", "Nội dung không phù hợp", "Tên hoặc câu gáy không phù hợp", "Nhân vật có bản quyền", "Ảnh cắt chưa rõ"]
CODE = re.compile(r"^CAT-[0-9A-Z]{3}-[0-9A-Z]{4,5}$")            # 5: mã có nội tại dài thêm một ký tự
ID = re.compile(r"^[0-9a-f]{10}$")
recent = {}                 # address -> [timestamps]


def admin_token() -> str:
    f = ROOT / "data" / "admin_token.txt"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(secrets.token_hex(12), encoding="utf-8")
    return f.read_text(encoding="utf-8").strip()


def clean_look(look) -> dict:
    look = look if isinstance(look, dict) else {}
    acc = []
    for a in (look.get("acc") if isinstance(look.get("acc"), list) else [])[:2]:
        if isinstance(a, dict) and a.get("id") in ACCS:
            num = lambda k, lo, hi, d: max(lo, min(hi, float(a.get(k, d)))) if isinstance(a.get(k, d), (int, float)) else d
            acc.append({"id": a["id"], "dx": num("dx", -.7, .7, 0), "dy": num("dy", -.6, 1, 0), "s": num("s", .3, 3, 1), "r": num("r", -3.1416, 3.1416, 0), "f": a.get("f") is True})
    return {"rim": look.get("rim") if look.get("rim") in RIMS else "white", "aura": look.get("aura") if look.get("aura") in AURAS else "none",
            "paw": look.get("paw") if look.get("paw") in PAWS else "white", "acc": acc}


def load(sid: str):
    f = DATA / f"{sid}.json"
    return json.loads(f.read_text(encoding="utf-8")) if ID.match(sid or "") and f.exists() else None


def store(rec: dict) -> None:
    (DATA / f"{rec['id']}.json").write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")


def all_records():
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted(DATA.glob("*.json"))]


class Server(ThreadingHTTPServer):
    request_queue_size = 256          # the default (5) refused connections while a page loaded ~200 files at once: random missing sounds,
    daemon_threads = True             # 'network error' and a failed three.js import in tests (2026-12-03)


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript", ".js": "text/javascript",
                      ".wasm": "application/wasm", ".onnx": "application/octet-stream", ".webmanifest": "application/manifest+json"}

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Content-Type-Options", "nosniff")          # a file is only ever treated as the type the server says (an uploaded PNG never runs as script)
        self.send_header("X-Frame-Options", "DENY")                     # no other site can frame the game or the review page (click-jacking)
        self.send_header("Referrer-Policy", "no-referrer")              # the review token in /admin?token= never leaks in a Referer header
        path = self.path.split("?")[0]
        big = path.endswith((".wasm", ".onnx", ".ttf", ".min.js", ".mjs")) or path.startswith("/vendor/three/")
        self.send_header("Cache-Control", "public, max-age=86400" if big else "no-store" if path.startswith(("/api/", "/admin")) else "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass

    # ---- helpers ----
    def reply(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 < n <= MAX_BODY:
            return None
        try:
            d = json.loads(self.rfile.read(n).decode("utf-8"))
            return d if isinstance(d, dict) else None
        except (ValueError, UnicodeDecodeError):
            return None

    def is_admin(self, q=None) -> bool:
        t = self.headers.get("X-Admin-Token") or (q or {}).get("token", [""])[0]
        return bool(t) and secrets.compare_digest(t, admin_token())

    # ---- routes ----
    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        p = u.path
        if p.startswith(("/data", "/.git", "/out", "/design/refs")) or p.endswith((".py", ".md", ".tsv")):    # players' photos, git, test output, other people's reference art, source and notes
            return self.send_error(404)
        if p == "/admin":
            if not self.is_admin(q):
                return self.send_error(403, "token needed")
            self.path = "/tools/admin.html"
            return super().do_GET()
        if p == "/api/status":
            r = load(q.get("id", [""])[0])
            if not r or not secrets.compare_digest(q.get("key", [""])[0], r["key"]):
                return self.reply({"error": "not found"}, 404)
            return self.reply({"state": r["state"], "reason": r.get("reason", "")})
        if p == "/api/auth/me":            # accounts only exist on the Cloudflare version (functions/api/auth); the game hides its button
            return self.reply({"off": True})
        if p == "/api/online":
            return self.reply([{k: r[k] for k in ("id", "name", "say", "code", "look")} for r in all_records() if r["state"] == "approved"])
        if p == "/api/admin/pending":
            if not self.is_admin(q):
                return self.reply({"error": "forbidden"}, 403)
            recs = all_records()
            return self.reply({"reasons": REASONS, "counts": {s: sum(r["state"] == s for r in recs) for s in ("pending", "approved", "rejected")},
                               "items": [{k: r.get(k) for k in ("id", "name", "say", "code", "look", "state", "reason", "time", "drawn")} | {"reports": " · ".join(r.get("reports", {}).values())} for r in recs if r["state"] == q.get("state", ["pending"])[0]]})
        m = re.match(r"^/api/img/([0-9a-f]{10})\.png$", p)
        if m:
            r = load(m.group(1))
            if not r or (r["state"] != "approved" and not self.is_admin(q)):
                return self.send_error(404)
            data = (DATA / f"{r['id']}.png").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        if p.startswith("/api/"):
            return self.reply({"error": "unknown"}, 404)
        return super().do_GET()

    def do_POST(self):
        p = urlparse(self.path).path
        d = self.body()
        if d is None:
            return self.reply({"error": "bad request"}, 400)
        if p == "/api/submit":
            now, ip = time.time(), self.client_address[0]
            recent[ip] = [t for t in recent.get(ip, []) if now - t < 3600]
            if len(recent[ip]) >= PER_HOUR:
                return self.reply({"error": "Gửi quá nhiều lần. Thử lại sau một giờ."}, 429)
            if sum(r["state"] == "pending" for r in all_records()) >= MAX_PENDING:
                return self.reply({"error": "Hàng chờ duyệt đang đầy. Thử lại sau."}, 503)
            name, say, code, img = str(d.get("name", "")).strip()[:24], str(d.get("say", "")).strip()[:40], str(d.get("code", "")), str(d.get("image", ""))
            if not name or not CODE.match(code) or not img.startswith("data:image/png;base64,") or d.get("agree") is not True:
                return self.reply({"error": "Thiếu tên, mã, ảnh hoặc chưa đồng ý điều kiện."}, 400)
            try:
                png = base64.b64decode(img.split(",", 1)[1], validate=True)
            except ValueError:
                return self.reply({"error": "Ảnh hỏng."}, 400)
            if not png.startswith(b"\x89PNG\r\n\x1a\n") or len(png) > MAX_IMAGE:
                return self.reply({"error": "Ảnh phải là PNG và nhỏ hơn 450 KB."}, 400)
            rec = {"id": secrets.token_hex(5), "key": secrets.token_hex(8), "state": "pending", "reason": "", "name": name, "say": say, "code": code,
                   "look": clean_look(d.get("look")), "time": int(now), "drawn": d.get("drawn") is True}
            (DATA / f"{rec['id']}.png").write_bytes(png)
            store(rec)
            recent[ip].append(now)
            return self.reply({"id": rec["id"], "key": rec["key"], "state": "pending"})
        if p == "/api/report":            # same rule as functions/api: one report per address, 3 send the cat back to review
            r = load(str(d.get("id", "")))
            if not r or r["state"] != "approved":
                return self.reply({"error": "not found"}, 404)
            r.setdefault("reports", {}).setdefault(hashlib.sha256((r["id"] + self.client_address[0]).encode()).hexdigest(), str(d.get("reason", ""))[:60])
            if len(r["reports"]) >= 3:
                r["state"] = "pending"
            store(r)
            return self.reply({"ok": True})
        if p == "/api/update":
            r = load(str(d.get("id", "")))
            if not r or not secrets.compare_digest(str(d.get("key", "")), r["key"]):
                return self.reply({"error": "not found"}, 404)
            if not CODE.match(str(d.get("code", ""))):
                return self.reply({"error": "bad code"}, 400)
            r["code"], r["look"] = d["code"], clean_look(d.get("look"))
            store(r)
            return self.reply({"state": r["state"]})
        if p == "/api/admin/reset_limits":          # for the smoke test, which submits several times an hour from one address
            if not self.is_admin():
                return self.reply({"error": "forbidden"}, 403)
            recent.clear()
            return self.reply({"ok": True})
        if p in ("/api/admin/decide", "/api/admin/delete"):
            if not self.is_admin():
                return self.reply({"error": "forbidden"}, 403)
            r = load(str(d.get("id", "")))
            if not r:
                return self.reply({"error": "not found"}, 404)
            if p.endswith("delete"):
                for ext in ("json", "png"):
                    (DATA / f"{r['id']}.{ext}").unlink(missing_ok=True)
                return self.reply({"deleted": r["id"]})
            r.pop("reports", None)
            r["state"] = "approved" if d.get("ok") is True else "rejected"
            r["reason"] = "" if d.get("ok") is True else str(d.get("reason", ""))[:80]
            store(r)
            return self.reply({"state": r["state"]})
        return self.reply({"error": "unknown"}, 404)


def main():
    lan = "--lan" in sys.argv
    global PORT
    if "--port" in sys.argv:
        PORT = int(sys.argv[sys.argv.index("--port") + 1])
    DATA.mkdir(parents=True, exist_ok=True)
    srv = Server(("0.0.0.0" if lan else "127.0.0.1", PORT), partial(Handler, directory=str(ROOT)))
    print(f"game:   http://127.0.0.1:{PORT}/")
    print(f"review: http://127.0.0.1:{PORT}/admin?token={admin_token()}")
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
