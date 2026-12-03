"""Copy only the files players need into dist/ for Cloudflare Pages (no tools, notes, design work, players' data or tests).

  python tools/build_site.py      -> dist/ (git-ignored), then: npx wrangler pages deploy  (or wrangler pages dev for a local test)
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
FILES = ["index.html", "privacy.html", "manifest.webmanifest", "sw.js", "_headers"]
DIRS = ["assets", "models", "src", "vendor"]
SKIP = {".py", ".md", ".tsv", ".psd", ".blend"}            # notes and sources stay in the repo, not on the site


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    n = size = 0
    for f in FILES:
        shutil.copy2(ROOT / f, OUT / f)
        n += 1
        size += (ROOT / f).stat().st_size
    for d in DIRS:
        for f in (ROOT / d).rglob("*"):
            if f.is_file() and f.suffix.lower() not in SKIP:
                t = OUT / f.relative_to(ROOT)
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, t)
                n += 1
                size += f.stat().st_size
                assert f.stat().st_size < 25 * 1024 * 1024, f"{f} is over the 25 MiB Pages limit"
    print(f"dist/: {n} files, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
