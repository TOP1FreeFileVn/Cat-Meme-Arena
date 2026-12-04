"""Run the Cloudflare version from a staging folder outside OneDrive.

  python tools/cf.py dev        -> local test on http://127.0.0.1:8790/ (local D1 / R2 stay in this repo's .wrangler/state)
  python tools/cf.py deploy     -> publish to https://catarena.pages.dev/

Why (2026-12-02): OneDrive turns synced files into cloud placeholders (reparse points). Node sees those as symbolic links, and wrangler's
function router silently skips them: functions/admin.js and functions/api/[[path]].js vanished from a deploy, so /admin and /api/online
served the game page. Copying everything wrangler reads into a folder outside OneDrive gives it ordinary files every time.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = Path(os.environ.get("CATARENA_STAGE") or Path(os.environ.get("LOCALAPPDATA", Path.home())) / "catarena-stage")   # one folder per command: dev keeps its files open
WRANGLER = ROOT / "node_modules" / "wrangler" / "bin" / "wrangler.js"


def stage(name: str, with_dev_vars: bool) -> Path:
    STAGE = BASE / name
    sys.path.insert(0, str(ROOT / "tools"))
    import build_site
    build_site.OUT = STAGE / "dist"
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    build_site.main()
    for d in ("functions", "cloudflare"):
        shutil.copytree(ROOT / d, STAGE / d)
    (STAGE / "tools").mkdir()
    shutil.copy2(ROOT / "tools" / "admin.html", STAGE / "tools" / "admin.html")          # bundled into functions/admin.js
    shutil.copy2(ROOT / "wrangler.toml", STAGE / "wrangler.toml")
    if with_dev_vars and (ROOT / ".dev.vars").exists():
        shutil.copy2(ROOT / ".dev.vars", STAGE / ".dev.vars")                            # local review token, never deployed
    n = sum(1 for _ in (STAGE / "functions").rglob("*.js"))
    print(f"staged in {STAGE}: {n} function files")
    return STAGE


def main() -> None:
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "dev":
        STAGE = stage("dev", True)
        cmd = ["node", str(WRANGLER), "pages", "dev", "--port", "8790", "--persist-to", str(ROOT / ".wrangler" / "state")]
    elif what == "deploy":
        STAGE = stage("deploy", False)
        if "--demo" in sys.argv:                                                         # showcase build: only the sandbox with a few cats (DEMO in index.html)
            page, mark = STAGE / "dist" / "index.html", "Q.get('demo')==='1'/*@DEMO*/"
            src = page.read_text(encoding="utf-8")
            if src.count(mark) != 1:
                sys.exit("demo marker not found in the staged index.html")
            page.write_text(src.replace(mark, "true"), encoding="utf-8", newline="\n")
            print("demo build: everything locked except the sandbox")
        cmd = ["node", str(WRANGLER), "pages", "deploy", "--branch", "main", "--commit-dirty=true"]
    else:
        sys.exit(__doc__)
    sys.exit(subprocess.call(cmd, cwd=STAGE))


if __name__ == "__main__":
    main()
