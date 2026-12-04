"""Draws one picture with GPT Image through the local 9router proxy, in the project's art style (docs/ART_STYLE.md).

  python tools/gen_image.py <name> "<what to draw>" [--bg transparent|opaque] [--size 1024x1024]

Writes design/gen/<name>/source.png + prompt.txt + log.json. Never overwrites an existing run (pick a new name).
The style block is read from docs/ART_STYLE.md so every picture uses the same words.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:20128/v1/images/generations"


def style() -> str:
    text = (ROOT / "docs" / "ART_STYLE.md").read_text(encoding="utf-8")
    return re.search(r"```\n(STYLE:.*?)```", text, re.S).group(1).strip()


def token() -> str:
    """9router token: env NINEROUTER_API_KEY, else the one Codex uses (~/.codex/config.toml). Never printed or saved."""
    if os.environ.get("NINEROUTER_API_KEY"):
        return os.environ["NINEROUTER_API_KEY"]
    cfg = (Path.home() / ".codex" / "config.toml").read_text(encoding="utf-8")
    return re.search(r'experimental_bearer_token\s*=\s*"([^"]+)"', cfg).group(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("subject")
    ap.add_argument("--bg", default="transparent")
    ap.add_argument("--size", default="1024x1024")
    ap.add_argument("--model", default="cx/gpt-image-2.6-sunburst")  # same as the other projects' game-art-gen skill; fallback cx/gpt-6.2-sol-image
    ap.add_argument("--style-file", type=Path, help="use this style text instead of docs/ART_STYLE.md (for trying other styles)")
    a = ap.parse_args()
    out = ROOT / "design" / "gen" / a.name
    if out.exists():
        raise SystemExit(f"{out} exists; choose a new name")
    out.mkdir(parents=True)
    prompt = f"SUBJECT: {a.subject}\n\n{a.style_file.read_text(encoding='utf-8').strip() if a.style_file else style()}"
    (out / "prompt.txt").write_text(prompt, encoding="utf-8")
    payload = {"model": a.model, "n": 1, "size": a.size, "quality": "high", "output_format": "png", "prompt": prompt}
    if a.bg == "transparent":
        payload["background"] = "transparent"
    headers = {"Content-Type": "application/json"}
    headers["Authorization"] = "Bearer " + token()
    log = {"tool": "tools/gen_image.py via 9router", "route": a.model, "size": a.size, "background": a.bg,
           "date": time.strftime("%Y-%m-%d"), "status": "requesting"}
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, json.dumps(payload).encode(), headers=headers), timeout=400) as r:
            res = json.loads(r.read())
        log["returned_model"] = res.get("model", "not reported")
        item = res["data"][0]
        raw = base64.b64decode(item["b64_json"] if item.get("b64_json") else item["url"].split(",", 1)[1])
        if not raw.startswith(b"\x89PNG"):
            buf = io.BytesIO()            # Gemini answers with JPEG: keep one file type
            Image.open(io.BytesIO(raw)).save(buf, "PNG")
            raw = buf.getvalue()
        (out / "source.png").write_bytes(raw)
        log.update(status="generated", sha256=hashlib.sha256(raw).hexdigest())
        print("saved", out / "source.png")
    except urllib.error.HTTPError as e:
        log.update(status="failed", http_status=e.code, body=e.read()[:300].decode("utf-8", "replace"))
        print("HTTP", e.code, log["body"])
    except Exception as e:  # noqa: BLE001
        log.update(status="failed", error=f"{type(e).__name__}: {e}"[:300])
        print("failed", log["error"])
    finally:
        log["seconds"] = round(time.monotonic() - t0, 1)
        (out / "log.json").write_text(json.dumps(log, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
