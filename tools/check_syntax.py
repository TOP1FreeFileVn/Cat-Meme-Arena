"""Syntax check for every script of the game: the module script(s) inside index.html, src/*.js, functions/**/*.js, cloudflare/*.js.

  python tools/check_syntax.py

Uses `node --check` (parse only, nothing runs). A syntax error in src/stage3d.js once made the game fall back to 2D without any visible
error (2026-12-02); run this after every edit, before the browser tests.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
files = []
html = (ROOT / "index.html").read_text(encoding="utf-8")
tmp = Path(tempfile.mkdtemp())
for n, m in enumerate(re.finditer(r'<script type="module">(.*?)</script>', html, re.S)):
    f = tmp / f"index_module_{n}.mjs"
    f.write_text(m.group(1), encoding="utf-8")
    files.append((f"index.html module script {n}", f))
for pat in ("src/*.js", "functions/**/*.js", "cloudflare/*.js"):
    for p in sorted(ROOT.glob(pat)):
        f = tmp / (p.name.replace("[", "_").replace("]", "_") + f".{len(files)}.mjs")
        f.write_bytes(p.read_bytes())
        files.append((str(p.relative_to(ROOT)), f))
bad = 0
for name, f in files:
    r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
    if r.returncode:
        bad += 1
        print(f"SYNTAX ERROR in {name}:\n{(r.stderr or r.stdout).strip()[:800]}\n")
print(f"{len(files)} scripts checked, {bad} with errors")
sys.exit(1 if bad else 0)
