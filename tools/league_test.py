"""Garage + league (src/league.js): python tools/league_test.py [folder for screenshots]   (server on 8778 must be running)"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

import smoke_test as st

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
# every rival against every pair of free moves: {mean win rate, best pair's win rate}
ODDS = """()=>{const C=CatCustom,{newSim,step,SLOTS}=C.sim,free=k=>!C.prog.skillPrice(k),mine=[];
 for(const a of SLOTS.atk.o.filter(free))for(const d of SLOTS.def.o.filter(free)){const c={hp:34,dmg:33,spd:33,skills:[a,d]};C.normalize(c);mine.push(c)}
 return Array.from({length:35},(_,w)=>{const r=C.league.rival(w).cfg,p=mine.map(m=>{let n=0;for(let s=0;s<10;s++){const S=newSim(m,r,s*97+w);let i=0;while(S.over==null||S.over<0){step(S);if(++i>60000)break}n+=S.over===0}return n*10});
  return[Math.round(p.reduce((x,y)=>x+y,0)/p.length),Math.max(...p)]})}"""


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
        state = lambda: ev("CatCustom.league.state")
        shot = lambda n: OUT and pg.screenshot(path=str(OUT / f"lg_{n}.png"))
        pg.goto("http://127.0.0.1:8778/?q=high&econ=strict")
        pg.wait_for_function("window.CatCustom&&window.CatCustom.presets"); wait(2500)
        ok("no cat: garage hidden, league refuses", ev("document.getElementById('lgbar').hidden") and ev("CatCustom.run('league_fight').then(r=>r===false)"))
        ev("u=>{document.getElementById('cutnext').disabled=true;CatCustom.run('load_image',{url:u})}", st.test_photo())
        pg.wait_for_function("!document.getElementById('cutnext').disabled", timeout=120000)
        pg.click("#cutnext"); pg.wait_for_function("CatCustom.run('get_state').screen==='card'", timeout=120000)
        ev("CatCustom.nav('home')"); wait(1500); shot("home")
        ok("garage shows 6 slots", pg.locator(".gslot:visible").count() == 6)
        pg.click("[data-part=atk]"); wait(300); shot("parts")
        pg.click("[data-opt=dart]"); wait(2500)
        s = ev("CatCustom.run('get_state')")
        ok("change the attack in the lobby", "dart" in s["cfg"]["skills"] and 950 <= s["power"] <= 1050, [s["cfg"]["skills"], s["power"]])
        pg.click("[data-close]"); pg.click("[data-part=acc]"); pg.click("[data-opt=bow]"); wait(500)
        ok("put on gear in the lobby", ev("CatCustom.run('get_state').look.acc.length") == 1); shot("acc")
        pg.click("[data-close]"); wait(300)
        ok("new cat starts with free paws", ev("CatCustom.run('get_state').look.paw") == "white")
        c0 = ev("CatCustom.run('get_state').coins"); pg.click("[data-part=paw]"); pg.click("[data-opt=orange]"); wait(400)
        ok("free paw skin costs nothing", ev("CatCustom.run('get_state')")["look"]["paw"] == "orange" and ev("CatCustom.run('get_state').coins") == c0)
        pw0 = ev("CatCustom.run('get_state').power"); pg.click("[data-opt=mitten]"); wait(400); s = ev("CatCustom.run('get_state')")
        ok("paid paw skin: coins spent, power unchanged", s["look"]["paw"] == "mitten" and s["coins"] == c0 - 40 and s["power"] == pw0, [s["coins"], c0, s["power"], pw0]); shot("paw")
        pg.click("[data-close]"); wait(600); pg.click("#lgbar"); wait(400); shot("ladder"); pg.click("[data-close]")
        before = ev("CatCustom.run('get_state').coins")
        pg.click("#lobbyplay"); wait(3500); shot("fight")
        ok("both cats fight with paws", ev("CatCustom.paws.has(0)&&CatCustom.paws.has(1)"))
        ok("one tap starts the fight, no opponent list", ev("CatCustom.run('get_state').screen") == "arena" and not pg.locator("#opps").is_visible())
        won = 0
        for i in range(14):                          # real fights through the buttons until both a win and a loss were seen
            pg.wait_for_selector("#result.on", timeout=150000)
            s = state()
            w = "win" in pg.get_attribute("#result", "class")
            if i == 0:
                shot("result"); ok("coins paid", ev("CatCustom.run('get_state').coins") > before, pg.inner_text("#rtext"))
            if s["won"] != won + w:
                ok("ladder step", False, [i, w, s])
            won = s["won"]
            if won and not s["streak"]:
                break
            pg.click("#again"); wait(800)
        ok("a win moves up one step, a loss keeps the place", won > 0, state())
        ev("localStorage.setItem('catleague_v1',JSON.stringify({won:6,streak:0,best:1}))"); pg.reload()
        pg.wait_for_function("window.CatCustom&&window.CatCustom.presets"); wait(1500)
        ok("progress is kept after a reload", state()["won"] == 6)
        ok("paw skin is saved", ev("JSON.parse(localStorage.getItem('catcustom')).look.paw") == "mitten")
        odds = ev(ODDS)
        mean = [o[0] for o in odds]
        ok("every rival can be beaten with free moves", min(o[1] for o in odds) >= 50, [o[1] for o in odds])
        ok("first league is easier than the last", sum(mean[:7]) > sum(mean[-7:]) and min(mean) >= 20, mean)
        ev("document.getElementById('mine').click()"); pg.wait_for_function("CatCustom.run('get_state').hasCat", timeout=60000); wait(500)
        ok("paw skin comes back with the cat", ev("CatCustom.run('get_state').look.paw") == "mitten")
        ev("CatCustom.run('use_preset',{id:'pop'})"); wait(2500); ev("CatCustom.nav('home')"); wait(600)
        ok("fixed cat: no garage, normal fight", ev("document.getElementById('lgbar').hidden"))
        pg.click("#lobbyplay"); wait(1200)
        ok("fixed cat still picks opponents", pg.locator("#opps").is_visible())
        ev("CatCustom.run('fight',{id:'clap',seed:2})"); wait(900)
        ok("fixed cats have no paws", ev("!CatCustom.paws.has(0)&&!CatCustom.paws.has(1)"))
        b.close()
    ok("no page errors", not errs, errs[:3])
    print("RESULT:", "PASS" if not fails else f"FAIL {fails}")


if __name__ == "__main__":
    main()
