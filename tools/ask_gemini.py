"""Ask a model through the local 9router proxy, with pictures: python tools/ask_gemini.py <model> <question file> [image ...]

Same route as ../catraid/tools/gemini_img.py. The bearer token is read from ~/.codex/config.toml at run time and never printed or saved.
Default model for visual reviews: ag/gemini-4-neon-xhigh (owner 2026-12-02: "phối hợp với gemini neon high").
"""
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
cfg = open(os.path.expanduser("~/.codex/config.toml"), encoding="utf-8").read()
tok = re.search(r'experimental_bearer_token\s*=\s*"([^"]+)"', cfg).group(1)
content = [{"type": "text", "text": open(sys.argv[2], encoding="utf-8").read()}]
for p in sys.argv[3:]:
    mt = "image/png" if p.lower().endswith(".png") else "image/jpeg"
    content.append({"type": "image_url", "image_url": {"url": "data:%s;base64,%s" % (mt, base64.b64encode(open(p, "rb").read()).decode())}})
body = {"model": sys.argv[1], "stream": False, "messages": [{"role": "user", "content": content}]}
if os.environ.get("GEMINI_MAXTOK"):
    body["max_tokens"] = int(os.environ["GEMINI_MAXTOK"])
req = urllib.request.Request("http://127.0.0.1:20128/v1/chat/completions", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json", "Authorization": "Bearer " + tok})
try:
    r = json.loads(urllib.request.urlopen(req, timeout=1500).read().decode())
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode()[:600])
    sys.exit(1)
print(r["choices"][0]["message"]["content"])
