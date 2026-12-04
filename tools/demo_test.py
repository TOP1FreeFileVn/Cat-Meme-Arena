"""Showcase build (?demo=1, or `python tools/cf.py deploy --demo`): only the sandbox with DEMO_CATS, every other screen and command is locked.

  python tools/demo_test.py [folder for screenshots] [base url]      (default http://127.0.0.1:8778/)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright

import smoke_test as st

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
BASE = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8778/"
CATS = ["giga", "sam", "clap", "pop"]
LOCKED = ["use_preset", "fight", "set_move", "set_look", "load_image", "open_draw", "online_fight", "online_submit", "league_fight", "accept_challenge", "sandbox_buffs", "sandbox_link"]


def main():
    fails, errs = [], []

    def ok(name, c, info=""):
        print(("ok   " if c else "FAIL ") + name, info)
        if not c:
            fails.append(name)

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=st.CHROME, args=["--use-angle=d3d11", "--ignore-gpu-blocklist"])
        pg = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True).new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        ev, wait = pg.evaluate, pg.wait_for_timeout
        shot = lambda n: OUT and pg.screenshot(path=str(OUT / f"demo_{n}.png"))
        pg.goto(BASE + ("&" if "?" in BASE else "?") + ("" if "--live" in sys.argv else "demo=1&") + "q=high&c=CAT-JA9-3G1T")
        pg.wait_for_function("window.CatCustom&&window.CatCustom.presets", timeout=180000); wait(2500)
        ok("opens on the sandbox, nothing else on screen", ev("CatCustom.run('get_state').screen") == "sandbox" and ev("[...document.querySelectorAll('.screen.on')].map(s=>s.id)") == ["scr-sandbox"])
        picks = ev("[...document.querySelectorAll('[data-sb-pick]')].map(b=>b.dataset.sbPick)")
        ok("only the showcase cats can be picked", picks == CATS, picks)
        hidden = ev("['bar','sb-back','sb-share','sb-modsbox','sb-code','sb-codebtn','hudcoins'].filter(i=>{const e=document.getElementById(i);return e&&getComputedStyle(e).display!=='none'})")
        ok("no door to other screens is shown", not hidden, hidden); shot(1)
        nav = [ev(f"(CatCustom.nav('{n}'),CatCustom.run('get_state').screen)") for n in ["home", "make", "cat", "fight", "online", "shop"]]
        ok("navigation always lands on the sandbox", set(nav) == {"sandbox"}, nav)
        blocked = ev("n=>n.map(k=>[k,CatCustom.run(k,{id:'mew',code:'CAT-JA9-3G1T',cards:['x'],url:'assets/cats/pop_cat/000.png'})])", LOCKED)
        ok("other commands are refused", all(v is False for _, v in blocked), [k for k, v in blocked if v is not False])
        ok("a cat outside the list, or a cat code, is refused", ev("CatCustom.run('sandbox_pick',{side:'left',id:'mew'})") is False and ev("CatCustom.run('sandbox_pick',{side:'left',code:'CAT-JA9-3G1T'})") is False)
        ok("a showcase cat is accepted", ev("CatCustom.run('sandbox_pick',{side:'left',id:'clap'})") is True)
        s = ev("CatCustom.run('sandbox_sim10',{})")
        ok("10-fight simulation runs", s and s["n"] == 10, s); wait(300); shot(2)
        c0 = ev("CatCustom.run('get_state').coins")
        pg.click("#sb-fight"); wait(4000); shot(3)
        ok("the fight runs", ev("CatCustom.run('get_state').screen") == "arena" and ev("CatCustom.__sim().f.map(f=>f.o&&f.o.k)") == ["clap", "giga"])
        ev("document.getElementById('speed').click();document.getElementById('speed').click()")
        pg.wait_for_function("CatCustom.__sim().over>=0", timeout=180000); wait(2500); shot(4)
        ok("no coins paid", ev("CatCustom.run('get_state').coins") == c0)
        pg.click("#result [data-go=home]"); wait(600)
        ok("leaving the fight returns to the sandbox", ev("CatCustom.run('get_state').screen") == "sandbox")
        b.close()
    ok("no page errors", not errs, errs[:3])
    print("RESULT:", "PASS" if not fails else f"FAIL {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
