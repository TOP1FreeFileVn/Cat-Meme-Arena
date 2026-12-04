"""Smoke test of the web game in headless Chrome (Playwright). Run before saying a step is done.

  python -m http.server 8778 --bind 127.0.0.1          (in the project folder, another terminal)
  python tools/smoke_test.py [out_dir] [--mobile]

Checks: no failed requests, no request leaving the project, no page errors, preset cat -> card -> fight -> result,
photo -> cut-out -> workshop (stats, move slots, look, coins; power inside the allowed range) -> fight, share-code round trip,
and the online gate: a cat fights online only after the owner approved it (needs tools/serve.py, not a plain static server). Writes screenshots to out_dir
(default out/smoke). --mobile emulates a mid-range phone (4x CPU slowdown, touch) and prints the cut-out timings.
The test photos are built here from a project cat picture pasted on a drawn background, so no extra asset is needed.
"""
import base64
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (catarena smoke test)"            # Cloudflare blocks the default Python-urllib agent
BASE = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8778/")            # another port when several copies test at once
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"


def test_photo(hard: bool = False) -> str:
    """A project cat pasted on a soft two-tone background (normal photo) or on loud stripes (hard photo: the fast
    cut-out model keeps the whole picture, so the game must fall back to the slower one)."""
    bg = Image.new("RGB", (900, 1200), (60, 120, 90))
    d = ImageDraw.Draw(bg)
    if hard:
        for i in range(-1200, 900, 90):
            d.polygon([(i, 1200), (i + 45, 1200), (i + 1245, 0), (i + 1200, 0)], fill=(200, 170, 120))
    else:
        for y in range(1200):
            d.line([(0, y), (900, y)], fill=(70 + y // 20, 110 + y // 30, 120 - y // 40))
        d.rectangle([0, 950, 900, 1200], fill=(120, 96, 78))
    cat = Image.open(ROOT / "assets/cats/pop_cat/000.png").convert("RGBA")
    cat = cat.resize((int(cat.width * 1.3), int(cat.height * 1.3)))
    bg.paste(cat, ((900 - cat.width) // 2, (1200 - cat.height) // 2 + 60), cat)
    buf = io.BytesIO()
    bg.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mobile = "--mobile" in sys.argv
    out = Path(args[0]) if args else ROOT / "out" / "smoke"
    out.mkdir(parents=True, exist_ok=True)
    fails, errors, outside = [], [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True,
                              args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=mobile, is_mobile=mobile)
        pg = ctx.new_page()
        if mobile:
            ctx.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": 4})
        pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
        pg.on("console", lambda m: errors.append("3D stage failed, game fell back to 2D: " + m.text[:200]) if "WebGL" in m.text and "2D" in m.text else None)            # a syntax error in src/stage3d.js only shows as this warning
        pg.on("response", lambda r: fails.append(f"{r.status} {r.url}") if r.status >= 400 and not r.url.endswith("favicon.ico") else None)
        pg.on("request", lambda r: outside.append(r.url[:120]) if not r.url.startswith((BASE, "data:", "blob:")) else None)
        t0 = time.time()
        pg.goto(BASE, wait_until="load")
        pg.wait_for_timeout(600)
        print(f"page load {time.time() - t0:.1f} s")
        pg.wait_for_function("window.CatCustom && window.CatCustom.gl !== undefined", timeout=60000)
        if not pg.evaluate("!!window.CatCustom.gl"):
            errors.append("three.js stage is off (window.CatCustom.gl is null)")
        if "127.0.0.1" not in BASE and "localhost" not in BASE:            # live host: the 9 newer moves cost coins (src/progression.js); the test needs them all
            pg.evaluate("window.CatCustom.run('set_econ_mode',{strict:false})")
        pg.screenshot(path=str(out / "1_home.png"))

        # fixed cats: HP as in the original project, their own skills fire, and they cannot be edited
        pre = pg.evaluate("window.CatCustom.presets.map(p=>[p.id,p.maxhp])")
        fired = pg.evaluate("""() => { const {newSim, step} = window.CatCustom.sim, P = Object.fromEntries(window.CatCustom.presets.map(p => [p.id, p.cfg])), dummy = {hp: 60, dmg: 20, spd: 20, skills: ['dart']}, out = {};
          for (const id of ['pop', 'clap', 'sam', 'giga']) { const n = {}, dmg = {}; let lv = 1, R0 = 0, R1 = 0;
            for (let seed = 1; seed <= 6; seed++) { const S = newSim(P[id], dummy, seed); R0 = S.f[0].R; while (S.over < 0) { step(S); for (const e of S.ev) { n[e.k] = (n[e.k] || 0) + 1; if (e.k === 'hit' && e.t === S.f[1]) dmg[e.kind] = Math.min(dmg[e.kind] || 1e9, Math.round(e.amt)) } S.ev.length = 0; if (S.f[0].o.lv) lv = Math.max(lv, S.f[0].o.lv); R1 = Math.max(R1, S.f[0].R) } }
            out[id] = {n, lv, grew: R1 > R0, dmg} }
          return out }""")
        orig_bad = []
        want_hp = {"pop": 1000, "clap": 1000, "sam": 1000, "larry": 1100, "mew": 1200, "giga": 1200}            # more fixed cats may follow; these must stay exact
        if any(dict(pre).get(k) != v for k, v in want_hp.items()): orig_bad.append(f"HP {pre}")
        if not fired["pop"]["n"].get("popburst"): orig_bad.append("Pop Cat never burst a bubble")
        if not fired["clap"]["n"].get("clap") or not fired["clap"]["n"].get("mock"): orig_bad.append(f"Clap Cat: claps {fired['clap']['n'].get('clap')}, mocks {fired['clap']['n'].get('mock')}")
        if fired["giga"]["lv"] < 4 or not fired["giga"]["grew"] or not fired["giga"]["n"].get("whip"): orig_bad.append(f"Giga Cat: level {fired['giga']['lv']}, grew {fired['giga']['grew']}, whips {fired['giga']['n'].get('whip')}")
        sn = fired["sam"]["n"]
        if not (sn.get("samrelease") and sn.get("samhit") and sn.get("samtier")): orig_bad.append(f"Samurai Cheems: cuts {sn.get('samrelease')}, hits {sn.get('samhit')}, tiers {sn.get('samtier')}")
        if fired["clap"]["dmg"].get("clap") != 420: orig_bad.append(f"a clap should take 350 x 1.2 = 420 HP, took {fired['clap']['dmg'].get('clap')}")
        if fired["giga"]["dmg"].get("whip") != 72: orig_bad.append(f"a level-1 whip should take 60 x 1.2 = 72 HP, smallest was {fired['giga']['dmg'].get('whip')}")
        print("fixed cats:", pre, "| bubbles", fired["pop"]["n"].get("popburst"), "| claps", fired["clap"]["n"].get("clap"), "missed", fired["clap"]["n"].get("clapmiss"), "mocks", fired["clap"]["n"].get("mock"),
              "| Giga level", fired["giga"]["lv"], "whips", fired["giga"]["n"].get("whip"), "| Samurai cuts", sn.get("samrelease"), "hits", sn.get("samhit"))

        # preset -> card -> fight -> result
        pg.click("#bar [data-nav=cat]"); pg.click("#roster [data-cat=clap]")
        pg.wait_for_function("window.CatCustom.run('get_state').screen==='mine'", timeout=60000)   # fixed cats open on My cat
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(out / "2_card_preset.png"))
        locked = pg.evaluate("Promise.all([window.CatCustom.run('set_stat',{key:'hp',value:120}), window.CatCustom.run('set_move',{slot:'atk',skill:'dart'}), window.CatCustom.run('set_look',{rim:'gold'}), window.CatCustom.run('set_name',{name:'X'})])")
        if any(locked) or pg.evaluate("window.CatCustom.run('get_state').name") != "Black Cat Clapping": orig_bad.append(f"a fixed cat could be edited: {locked}")
        same = pg.evaluate("(async()=>{const C=window.CatCustom,c=C.presets[2].cfg;return [Math.round(await C.measuredA({...c,skills:[]})), Math.round(1000*Math.exp(Math.log((p=>p/(1-p))(Math.min(.98,Math.max(.02,C.poolWin(c)))))/6))]})()")
        if same[0] != same[1]: orig_bad.append(f"background workers simulate a fixed cat differently from the page: {same}")
        try:
            pg.wait_for_function(f"window.CatCustom.sounds==={len(json.loads((ROOT / "assets" / "sfx" / "copied.json").read_text(encoding="utf-8")))}", timeout=45000)   # decoding is slower while many pictures load
        except Exception:
            pass
        media = pg.evaluate("[window.CatCustom.frames, window.CatCustom.sounds]")
        if any(media[0].get(k) != v for k, v in {"pop": 7, "clap": 45, "sam": 4, "mew": 36}.items()) or not all(media[0].values()): orig_bad.append(f"animation sheets not loaded: {media[0]}")
        want_snd = len(json.loads((ROOT / "assets" / "sfx" / "copied.json").read_text(encoding="utf-8"))) + len(list((ROOT / "assets" / "sfx").glob("pas_*.ogg")))   # copied from catmeme + the passives' own (ElevenLabs)
        if media[1] != want_snd: orig_bad.append(f"sounds decoded: {media[1]} of {want_snd}")
        print("media: frames", media[0], "| sounds", media[1])
        pg.evaluate("window.CatCustom.run('fight',{id:'pop',seed:5})")
        pg.click("#speed")
        pg.click("#speed")
        pg.wait_for_function("document.getElementById('result').className.includes('on')", timeout=180000)
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(out / "3_result.png"))
        print("fight:", pg.inner_text("#rtitle"), "|", pg.inner_text("#rtext"))

        # photo -> cut -> idea -> card
        pg.evaluate("window.CatCustom.go('home')")
        t1 = time.time()
        pg.evaluate("url => { document.getElementById('cutnext').disabled = true; window.CatCustom.run('load_image', {url}) }", test_photo())
        pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
        cut_s = time.time() - t1
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / "4_cut.png"))
        t2 = time.time()
        pg.evaluate("window.CatCustom.run('cut_tap',{x:0.1,y:0.1}).then(()=>window.CatCustom.run('cut_undo'))")
        pg.wait_for_function("!document.getElementById('frame').classList.contains('busy')", timeout=120000)
        print(f"automatic cut-out {cut_s:.1f} s, first tap fix (loads the fix tool) + undo {time.time() - t2:.1f} s")
        share = pg.evaluate("window.CatCustom.run('get_state').kept")
        t3 = time.time()
        pg.click("#cutnext")
        pg.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=180000)
        enter_s = time.time() - t3
        pg.wait_for_timeout(700)
        pg.screenshot(path=str(out / "5_workshop_power.png"))
        t3 = time.time()
        pg.click("#traits [data-k]:nth-child(1)")
        pg.wait_for_function("window.CatCustom.run('get_state').name==='Mèo Ú'", timeout=180000)
        card_s = time.time() - t3
        st = pg.evaluate("window.CatCustom.run('get_state')")
        print(f"cut -> workshop {enter_s:.1f} s, quick style -> new stats {card_s:.1f} s | {st['name']} | power {st['power']} | code {st['code']}")

        # move slots: one move per slot, picking another replaces it, "empty" clears the slot, power stays in range
        pg.click("#moves [data-slot=atk][data-skill=dart]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('dart')", timeout=60000)
        pg.click("#moves [data-slot=def][data-skill=ghost]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('ghost')", timeout=60000)
        pg.wait_for_function("!document.getElementById('lc').classList.contains('measuring')", timeout=120000)
        mv1 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.click("#moves [data-slot=atk][data-skill=roar]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('roar')", timeout=60000)
        pg.click("#moves [data-slot=def][data-skill='']")
        pg.wait_for_function("!window.CatCustom.run('get_state').cfg.skills.includes('ghost')", timeout=60000)
        pg.wait_for_function("!document.getElementById('lc').classList.contains('measuring')", timeout=120000)
        mv2 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(out / "5b_workshop_moves.png"))
        moves_ok = (sorted(mv1["cfg"]["skills"]) == ["dart", "ghost"] and mv2["cfg"]["skills"] == ["roar"]
                    and 950 <= mv1["power"] <= 1050 and 950 <= mv2["power"] <= 1050)
        print(f"move slots: {mv1['cfg']['skills']} (power {mv1['power']}) -> {mv2['cfg']['skills']} (power {mv2['power']})")
        st = mv2

        # the 9 moves added 2026-12-01: each one acts in a match; a cat with new moves keeps its power and its share code carries them
        newmv = pg.evaluate("""() => { const {newSim, step} = window.CatCustom.sim, want = {yarn: 'hit:yarn', pounce: 'land', hairball: 'cast:hairball', mine: 'boom', combo: 'combo',
            thorns: 'hit:thorns', lives: 'revive', dodge: 'dodge', rage: 'rage'}, out = {};
          for (const [k, ev] of Object.entries(want)) { let n = 0; for (let q = 0; q < 4; q++) { const S = newSim({hp: 40, dmg: 40, spd: 40, skills: [k]}, {hp: 40, dmg: 40, spd: 40, skills: []}, 77 + q);
              while (S.over < 0) { step(S); for (const e of S.ev) { const key = e.dodge ? 'dodge' : e.k + (e.s ? ':' + e.s : '') + (e.kind ? ':' + e.kind : ''); if (key === ev) n++ } S.ev.length = 0 } }
            out[k] = n } return out }""")
        pg.click("#moves [data-slot=atk][data-skill=mine]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('mine')", timeout=60000)
        pg.click("#moves [data-slot=def][data-skill=lives]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('lives')", timeout=60000)
        pg.wait_for_function("!document.getElementById('lc').classList.contains('measuring')", timeout=120000)            # power is re-measured in the background after a change
        mv3 = pg.evaluate("(()=>{const s=window.CatCustom.run('get_state'),d=window.CatCustom.decode(s.code);return {s, back: d && d.skills.slice().sort()}})()")
        new_bad = [k for k, v in newmv.items() if v == 0]
        if not (950 <= mv3["s"]["power"] <= 1050): new_bad.append(f"power {mv3['s']['power']}")
        if mv3["back"] != ["lives", "mine"]: new_bad.append(f"share code gave {mv3['back']}")
        print("new moves:", newmv, "| mine+lives power", mv3["s"]["power"], "code", mv3["s"]["code"], "->", mv3["back"])
        pg.click("#moves [data-slot=atk][data-skill=roar]")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.includes('roar')", timeout=60000)
        pg.click("#moves [data-slot=def][data-skill='']")
        pg.wait_for_function("window.CatCustom.run('get_state').cfg.skills.length===1", timeout=60000)
        pg.wait_for_function("!document.getElementById('lc').classList.contains('measuring')", timeout=120000)            # power is re-measured in the background after a change
        st = pg.evaluate("window.CatCustom.run('get_state')")

        # look tab: free items apply, a locked item needs coins, buying takes coins
        pg.click("#tabs [data-tab=look]")
        pg.click("#rims [data-id=gold]")
        pg.click("#auras [data-id=fire]")
        pg.click("#accs [data-id=glasses]")
        pg.click("#rims [data-id=rainbow]")           # 150 coins, more than the wallet holds (100 + 5 for the lost test fight): must be refused
        look1 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.click("#rims [data-id=neon]")               # 60 coins: bought
        look2 = pg.evaluate("window.CatCustom.run('get_state')")
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(out / "6_workshop_look.png"))
        pg.click("#tabs [data-tab=id]")
        pg.fill("#say", "Tới công chuyện!")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / "6b_workshop_id.png"))
        look_ok = (look1["look"]["rim"] == "gold" and look1["look"]["aura"] == "fire" and [a["id"] for a in look1["look"]["acc"]] == ["glasses"]
                   and look1["coins"] == st["coins"] and look2["look"]["rim"] == "neon" and look2["coins"] == st["coins"] - 60 and look2["power"] == st["power"])
        print(f"look: {look2['look']['rim']} rim, {look2['look']['aura']} aura, {[a['id'] for a in look2['look']['acc']]}, coins {look1['coins']} -> {look2['coins']}, power {st['power']} -> {look2['power']}")
        pg.evaluate("window.CatCustom.run('fight',{id:'giga',seed:3})")
        pg.wait_for_timeout(2500)
        pg.screenshot(path=str(out / "6c_fight_custom.png"))
        pg.evaluate("window.CatCustom.go('card')")
        st = pg.evaluate("window.CatCustom.run('get_state')")
        ok_power = 950 <= st["power"] <= 1050
        ok_code = pg.evaluate("c => JSON.stringify(window.CatCustom.decode(c))", st["code"]) == json.dumps(st["cfg"], separators=(",", ":"))
        bad_code = pg.evaluate("window.CatCustom.decode('CAT-ZZZ-ZZZZ')") is None

        # the bar: every main function is one tap away; the shop sells and equips
        bar = {}
        pg.click("#bar [data-nav=shop]"); pg.wait_for_timeout(250)
        bar["shop"] = pg.evaluate("window.CatCustom.run('get_state').screen")
        c0 = pg.evaluate("window.CatCustom.run('get_state').coins")
        pg.click("#shop-aura [data-id=toxic]"); pg.wait_for_timeout(250)          # 40 coins
        after = pg.evaluate("window.CatCustom.run('get_state')")
        bar["bought"] = (c0 - after["coins"], after["look"]["aura"])
        pg.screenshot(path=str(out / "6f_shop.png"))
        pg.click("#bar [data-nav=online]"); pg.wait_for_timeout(250); bar["online"] = pg.evaluate("window.CatCustom.run('get_state').screen")
        pg.screenshot(path=str(out / "6g_online.png"))
        pg.click("#bar [data-nav=cat]"); pg.wait_for_timeout(400); bar["cat"] = pg.evaluate("window.CatCustom.run('get_state').screen")
        pg.screenshot(path=str(out / "6h_mine.png"))
        pg.click("#bar [data-nav=make]"); pg.wait_for_timeout(250); bar["make"] = pg.evaluate("window.CatCustom.run('get_state').screen")
        pg.evaluate("window.CatCustom.nav('fight')"); pg.wait_for_timeout(600); bar["fight"] = pg.evaluate("window.CatCustom.run('get_state').screen")
        pg.click("#arenaexit"); pg.wait_for_timeout(250); bar["home"] = pg.evaluate("window.CatCustom.run('get_state').screen")
        bar_want = {"shop": "shop", "bought": (40, "toxic"), "online": "online", "cat": "mine", "make": "card", "fight": "arena", "home": "home"}
        bar_bad = {k: (bar[k], v) for k, v in bar_want.items() if bar[k] != v}
        print("bar:", "all 7 checks ok" if not bar_bad else f"WRONG {bar_bad}")

        # online needs approval: not before the owner approves, yes after, and again not after the name changes
        onl = {}
        onl["server"] = pg.evaluate("fetch('api/online').then(r=>r.ok)")
        if onl["server"]:
            token = os.environ.get("CATARENA_ADMIN_TOKEN") or (ROOT / "data" / "admin_token.txt").read_text(encoding="utf-8").strip()   # Cloudflare test: token from .dev.vars
            def admin(path, body):
                req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "X-Admin-Token": token, "User-Agent": UA})
                return json.loads(urllib.request.urlopen(req).read())
            def http_status(path):
                try:
                    return urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": UA})).status
                except urllib.error.HTTPError as e:
                    return e.code
            admin("api/admin/reset_limits", {"go": True})
            pg.evaluate("window.CatCustom.go('card')")
            onl["before"] = pg.evaluate("window.CatCustom.run('online_fight')")
            onl["no_consent"] = pg.evaluate("window.CatCustom.run('online_submit',{})")
            pg.evaluate("window.CatCustom.run('online_submit',{agree:true})")
            mine = pg.evaluate("window.CatCustom.run('get_state').online")
            onl["pending"] = mine["state"]
            onl["pending_photo_public"] = http_status(f"api/img/{mine['id']}.png")
            onl["pending_fight"] = pg.evaluate("window.CatCustom.run('online_fight')")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(out / "6d_online_pending.png"))
            # a second player's cat, sent straight to the API and approved, to have someone to fight
            other = pg.evaluate("""async () => { const im = new Image(); im.src = 'assets/cats/giga_cat/000.png'; await im.decode(); const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * im.height / im.width);
              c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
              return (await fetch('api/submit', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({name: 'Mèo Hàng Xóm', say: 'Meo!', code: 'CAT-3MJ-24G1', agree: true, image: c.toDataURL('image/png'),
                look: {rim: 'gold', aura: 'spark', acc: [{id: 'crown', dx: 0, dy: 0, s: 1}, {id: 'hack', dx: 9, dy: 9, s: 99}]}})})).json() }""")
            admin("api/admin/decide", {"id": other["id"], "ok": True})
            admin("api/admin/decide", {"id": mine["id"], "ok": False, "reason": "Ảnh cắt chưa rõ"})
            onl["rejected"] = pg.evaluate("window.CatCustom.run('online_status')")
            admin("api/admin/decide", {"id": mine["id"], "ok": True})
            onl["approved"] = pg.evaluate("window.CatCustom.run('online_status')")
            onl["fight"] = pg.evaluate("window.CatCustom.run('online_fight',{seed:0})")
            pg.wait_for_timeout(2600)
            pg.screenshot(path=str(out / "6e_online_fight.png"))
            onl["opponent"] = pg.inner_text("#pb")
            pg.evaluate("window.CatCustom.go('card')")
            pg.evaluate("window.CatCustom.run('set_name',{name:'Tên Mới'})")
            onl["after_rename"] = pg.evaluate("window.CatCustom.run('get_state').online.state")
            onl["after_rename_fight"] = pg.evaluate("window.CatCustom.run('online_fight')")
            onl["bad_token"] = http_status("api/admin/pending?token=wrong")
            for sid in (mine["id"], other["id"]):
                admin("api/admin/delete", {"id": sid})
            want = {"server": True, "before": False, "no_consent": False, "pending": "pending", "pending_photo_public": 404, "pending_fight": False, "rejected": "rejected",
                    "approved": "approved", "fight": True, "opponent": "MÈO HÀNG XÓM", "after_rename": "changed", "after_rename_fight": False, "bad_token": 403}
            onl["opponent"] = onl["opponent"].upper()
            online_bad = {k: (onl.get(k), v) for k, v in want.items() if onl.get(k) != v}
            print("online gate:", "all 12 checks ok" if not online_bad else f"WRONG {online_bad}")
        else:
            online_bad = {}
            print("online gate: skipped, this server has no approval API")

        # hard photo: the fast model fails, the fallback must still find the cat
        pg.evaluate("window.CatCustom.go('home')")
        t4 = time.time()
        pg.evaluate("url => { document.getElementById('cutnext').disabled = true; window.CatCustom.run('load_image', {url}) }", test_photo(hard=True))
        pg.wait_for_function("document.getElementById('cutnext').disabled===false", timeout=600000)
        hard_share = pg.evaluate("window.CatCustom.run('get_state').kept")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / "7_cut_hard.png"))
        print(f"hard photo cut-out {time.time() - t4:.1f} s, keeps {hard_share:.0%} of the picture (normal photo kept {share:.0%})")

        # challenge link (?c=CODE): the home screen shows the challenge, one tap on a fixed cat starts that very fight
        link = pg.evaluate("window.CatCustom.run('challenge_link')")
        ccode = link.split("?c=")[1]
        pg2 = ctx.new_page()
        pg2.goto(BASE + "?c=" + ccode, wait_until="load")
        pg2.wait_for_function("!document.getElementById('chal').hidden", timeout=60000)
        pg2.screenshot(path=str(out / "8_challenge.png"))
        pg2.click("#bar [data-nav=make]"); pg2.wait_for_timeout(300)                 # no cat yet: the Make tab still opens its start screen
        make_screen = pg2.evaluate("window.CatCustom.run('get_state').screen")
        pg2.screenshot(path=str(out / "8b_make_start.png"))
        pg2.click("#bar [data-nav=home]"); pg2.wait_for_timeout(300)
        pg2.click("#chal [data-cat=clap]")
        pg2.wait_for_function("window.CatCustom.run('get_state').screen==='arena'", timeout=120000)
        chal = pg2.evaluate("(()=>{const s=window.CatCustom.run('get_state');return [s.screen, document.getElementById('pb').textContent, s.name]})()")
        chal_bad = chal[:2] != ["arena", ccode] or chal[2] != "Black Cat Clapping" or make_screen != "make"
        chal.append("make tab -> " + make_screen)
        print("challenge link:", link, "->", chal, "WRONG" if chal_bad else "ok")
        pg2.close()

        # drawing a cat (Atrament): pen strokes + a fill, then "done" must lead to the workshop with power in range
        pg3 = ctx.new_page()
        pg3.goto(BASE, wait_until="load")
        pg3.wait_for_function("window.CatCustom && window.CatCustom.presets")
        pg3.click("#bar [data-nav=make]"); pg3.click("#makedraw")
        pg3.wait_for_function("window.CatCustom.run('get_state').screen==='draw'", timeout=30000)
        pg3.wait_for_timeout(800)
        box = pg3.locator("#drawcv").bounding_box()
        P = lambda x, y: (box["x"] + box["width"] * x / 600, box["y"] + box["height"] * y / 600)
        def stroke(pts):
            pg3.mouse.move(*P(*pts[0])); pg3.mouse.down()
            for q in pts[1:]: pg3.mouse.move(*P(*q), steps=6)
            pg3.mouse.up()
        import math
        stroke([(300 + 125 * math.cos(a / 24 * math.tau), 250 + 105 * math.sin(a / 24 * math.tau)) for a in range(25)])      # head
        stroke([(205, 250), (190, 120), (265, 180)]); stroke([(395, 250), (410, 120), (335, 180)])                          # ears
        stroke([(180, 520), (200, 380), (400, 380), (420, 520), (180, 520)])                                                 # body
        pg3.evaluate("window.CatCustom.run('draw_tool',{mode:'fill',color:'#ff8a3c'})")
        pg3.mouse.click(*P(40, 40)); pg3.wait_for_timeout(1500)                                                              # fill the empty background: must be undone
        leak = pg3.evaluate("(()=>{const d=document.getElementById('drawcv').getContext('2d').getImageData(0,0,1,1).data;return d[3]})()")
        pg3.evaluate("window.CatCustom.run('draw_tool',{tool:'marker',color:'#e07a2f',size:20})")
        for yy in range(170, 340, 12): stroke([(205, yy), (395, yy)])                                                        # colour the head by hand
        pg3.evaluate("window.CatCustom.run('draw_tool',{mode:'draw',color:'#14202b',size:5})")
        pg3.evaluate("window.CatCustom.run('draw_tool',{mirror:true,size:10})")
        stroke([(90, 90), (110, 120), (130, 95)])                                                                             # a mark on the left: its mirror must appear by itself
        px = "(x,y)=>document.getElementById('drawcv').getContext('2d').getImageData(x-35,y-35,70,60).data.reduce((n,v,i)=>n+(i%4===3&&v>60),0)"   # an area: a slow machine drops mouse points, so the line moves a little
        mirrored = pg3.evaluate(f"({px})(600-110,112)")
        pg3.evaluate("window.CatCustom.run('draw_undo')"); undone = pg3.evaluate(f"({px})(600-110,112)")
        pg3.evaluate("window.CatCustom.run('draw_redo')"); redone = pg3.evaluate(f"({px})(600-110,112)")
        pg3.screenshot(path=str(out / "9_draw.png"))
        pg3.click("#drawdone")
        pg3.wait_for_function("window.CatCustom.run('get_state').screen==='card'", timeout=180000)
        pg3.wait_for_timeout(800)
        pg3.screenshot(path=str(out / "9b_drawn_workshop.png"))
        dr = pg3.evaluate("(()=>{const s=window.CatCustom.run('get_state');return [s.power, s.hasCat]})()")
        draw_bad = not (950 <= dr[0] <= 1050 and dr[1]) or leak != 0 or not (mirrored > 0 and redone > 0)
        dr.append(f"background fill undone: {leak == 0}, mirror {mirrored}, after undo {undone}, after redo {redone}")
        print("draw a cat:", dr, "WRONG" if draw_bad else "ok")
        pg3.close()
        b.close()
    problems = []
    if fails:
        problems.append(f"failed requests: {fails[:5]}")
    if errors:
        problems.append(f"page errors: {errors[:5]}")
    if outside:
        problems.append(f"requests outside the project: {sorted(set(outside))[:5]}")
    if not ok_power:
        problems.append(f"power {st['power']} outside 950..1050")
    if not ok_code:
        problems.append("share code does not decode back to the same cat")
    if not bad_code:
        problems.append("a garbage code was accepted")
    if orig_bad:
        problems.append(f"fixed cats: {orig_bad}")
    if draw_bad:
        problems.append(f"drawn cat: got {dr}")
    if chal_bad:
        problems.append(f"challenge link: got {chal}")
    if new_bad:
        problems.append(f"new moves: {new_bad}")
    if not moves_ok:
        problems.append(f"move slots: got {mv1['cfg']['skills']} power {mv1['power']}, then {mv2['cfg']['skills']} power {mv2['power']}")
    if bar_bad:
        problems.append(f"navigation bar (got, wanted): {bar_bad}")
    if online_bad:
        problems.append(f"online approval gate (got, wanted): {online_bad}")
    if not look_ok:
        problems.append(f"look / wallet check failed: before {look1['look']} coins {look1['coins']}, after {look2['look']} coins {look2['coins']}")
    for name, v in (("normal", share), ("hard", hard_share)):
        if not 0.08 <= v <= 0.6:
            problems.append(f"{name} photo: the cut keeps {v:.0%} of the picture (the cat is about 25%)")
    print("RESULT:", "PASS" if not problems else "FAIL")
    for x in problems:
        print("  -", x)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
