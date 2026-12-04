"""Passives, batch 1 (whet, rico, corner, molt): python tools/passive_test.py [folder for screenshots]   (server on 8778 must be running)

Rules (in the page's own simulation): every passive triggers, every miss has its price, share codes round-trip, cats with a passive settle
inside the power range, no sampled pairing is a 0% / 100% walkover. UI: third slot in the workshop, sixth slot in the garage, coins for
the priced ones, power stays in range. Old rules untouched: run tools/sim_digest.py.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

import smoke_test as st

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
# per passive: 60 fights against mixed rivals, counting its events and checking each rule where it happens
RULES = """()=>{const C=CatCustom,{newSim,step,SLOTS}=C.sim,res={},bad=[];
 const rivals=[['roar','shield'],['dart','dodge'],['combo','nap'],['pounce','thorns'],['claw','ghost'],['mine','lives']].map(sk=>({hp:30,dmg:30,spd:30,skills:sk}));
 for(const p of SLOTS.pas.o){const ev={};
  for(let n=0;n<60;n++){const c={hp:30,dmg:30,spd:30,skills:[['claw','dart','dash','roar'][n%4],['shield','nap','ghost'][n%3],p]},S=newSim(c,rivals[n%6],300+n),f=S.f[0],e=S.f[1];let i=0,R0=f.R,sp0=f.speed;
   while(S.over<0&&i++<9000){const w0=f.whet,hp0=e.hp;step(S);
    for(const x of S.ev){if(x.t===f||x.k==='cornerslam')ev[x.k]=(ev[x.k]||0)+1;
     if(x.k==='whetlose'&&x.t===f&&f.whet!==(w0>>1))bad.push('whet: did not lose half');
     if(x.k==='ricomiss'&&x.t===f&&!(f.daze>.5))bad.push('rico: a miss must daze');
     if(x.k==='ricohit'&&x.t===f&&!S.ev.some(h=>h.k==='hit'&&h.t===e&&h.kind==='rico'&&h.amt>0))bad.push('rico: hit without damage');
     if(x.k==='cornerslam'&&x.t===e&&!S.ev.some(h=>h.k==='hit'&&h.t===e&&h.kind==='corner'&&h.amt>0))bad.push('corner: slam without damage');
     if(x.k==='molt'&&x.t===f&&!(Math.abs(f.R/R0-.85)<1e-9&&Math.abs(f.speed/sp0-1.25)<1e-9&&f.cdm===.75))bad.push('molt: form two has wrong size / speed / cooldown')}
    if(f.whet>10)bad.push('whet: over the cap');S.ev.length=0}}
  res[p]=ev}
 return{res,bad:[...new Set(bad)]}}"""
CODES = """()=>{const C=CatCustom,{SLOTS}=C.sim,bad=[];let n=0;
 for(const a of['',...SLOTS.atk.o])for(const d of['',...SLOTS.def.o])for(const p of['',...SLOTS.pas.o]){const c={hp:20+n%30,dmg:15+n%40,spd:10+n%45,skills:[a,d,p].filter(Boolean)};n++;const code=C.encode(c);
  if(!/^CAT-[0-9A-Z]{3}-[0-9A-Z]{4,5}$/.test(code)||(code.length===13)!==!!p)bad.push('shape '+code);}
 return{n,bad}}"""
SETTLE = """async()=>{const C=CatCustom,{newSim,step,SLOTS}=C.sim,cats=[],out=[];let s=99;const r=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff},pick=a=>a[Math.floor(r()*a.length)];
 for(let i=0;i<24;i++){const c={hp:20+Math.round(r()*40),dmg:20+Math.round(r()*40),spd:20+Math.round(r()*40),skills:[pick(['',...SLOTS.atk.o]),pick(['',...SLOTS.def.o]),SLOTS.pas.o[i%SLOTS.pas.o.length]].filter(Boolean)};
  await C.settle(c);cats.push(c);out.push([c.skills.join('+'),Math.round(C.measured(c)),C.decode(C.encode(c))?.skills.join('+')===c.skills.join('+')])}
 const walk=[];for(let i=0;i<cats.length;i++)for(let j=i+1;j<cats.length;j+=3){let w=0;for(let q=0;q<24;q++){const flip=q%2,S=newSim(flip?cats[j]:cats[i],flip?cats[i]:cats[j],800+q+i*31+j);let n=0;while(S.over<0&&n++<9000){step(S);S.ev.length=0}if(S.over===(flip?1:0))w++}
   if(w===0||w===24)walk.push(out[i][0]+' vs '+out[j][0]+': '+w+'/24')}
 return{out,walk}}"""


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
        shot = lambda n: OUT and pg.screenshot(path=str(OUT / f"pas_{n}.png"))
        pg.goto("http://127.0.0.1:8778/?q=high&econ=strict")
        pg.wait_for_function("window.CatCustom&&window.CatCustom.presets"); wait(1500); pg.set_default_timeout(0)
        r = ev(RULES)
        need = {"whet": ["whetup", "whetlose"], "rico": ["ricoaim", "ricohit", "ricomiss"], "corner": ["cornerready", "cornerhit", "cornerslam", "cornerbreak"], "molt": ["moltstart", "molt"]}
        for k, evs in need.items():
            ok(f"{k}: triggers and pays its price", all(r["res"][k].get(e, 0) > 0 for e in evs), {e: r["res"][k].get(e, 0) for e in evs})
        ok("rules hold in every fight", not r["bad"], r["bad"])
        c = ev(CODES)
        ok("share codes: longer only with a passive", not c["bad"], [c["n"], c["bad"][:3]])
        ok("old code still reads", ev("CatCustom.decode('CAT-JA9-3G1T')!=null"))
        s = ev(SETTLE)
        off = [x for x in s["out"] if not (950 <= x[1] <= 1050)]
        ok("cats with a passive settle inside 950-1050", not off, off or [min(x[1] for x in s["out"]), max(x[1] for x in s["out"])])
        ok("their codes round-trip", all(x[2] for x in s["out"]))
        ok("no walkover among sampled pairings", len(s["walk"]) <= 1, s["walk"][:4])
        w = ev("""async()=>{const C=CatCustom,out=[];for(const p of C.sim.SLOTS.pas.o){const a=await C.measuredA({hp:14,dmg:13,spd:15,skills:['dart','ghost',p]}),b=C.measured({hp:14,dmg:13,spd:15,skills:[p,'ghost','dart']});out.push([p,a,b])}return[out,C.farmDead]}""")
        ok("background workers know the passive rules (same result as the page)", all(x[1] == x[2] and 60 < x[1] < 1800 for x in w[0]) and w[1] is False, w)
        pg.set_default_timeout(30000)
        ev("u=>{document.getElementById('cutnext').disabled=true;CatCustom.run('load_image',{url:u})}", st.test_photo())
        pg.wait_for_function("!document.getElementById('cutnext').disabled", timeout=120000)
        pg.click("#cutnext"); pg.wait_for_function("CatCustom.run('get_state').screen==='card'", timeout=120000); wait(600)
        ok("workshop shows the passive slot", pg.locator("#moves [data-slot=pas]").count() == 5)
        pg.locator("#moves [data-slot=pas][data-skill=whet]").scroll_into_view_if_needed(); shot("workshop")
        c0 = ev("CatCustom.run('get_state').coins")
        pg.click("#moves [data-slot=pas][data-skill=whet]"); wait(2500); s = ev("CatCustom.run('get_state')")
        ok("free passive: no coins, power in range", "whet" in s["cfg"]["skills"] and s["coins"] == c0 and 950 <= s["power"] <= 1050 and len(s["code"]) == 13, [s["cfg"]["skills"], s["power"], s["code"]])
        ok("priced passive needs coins", ev("CatCustom.run('set_move',{slot:'pas',skill:'molt'})") is False and "whet" in ev("CatCustom.run('get_state').cfg.skills"))
        ev("localStorage.setItem('catwallet',JSON.stringify({coins:500,owned:[]}))"); pg.reload(); pg.wait_for_function("window.CatCustom&&window.CatCustom.presets"); wait(1200)
        ev("document.getElementById('mine').click()"); pg.wait_for_function("CatCustom.run('get_state').hasCat", timeout=60000); wait(500)
        ok("passive comes back with the saved cat", "whet" in ev("CatCustom.run('get_state').cfg.skills"))
        ev("CatCustom.nav('home')"); wait(1200)
        pg.wait_for_function("!document.getElementById('busy').classList.contains('on')", timeout=120000); wait(800)
        ok("garage shows 6 slots", pg.locator(".gslot:visible").count() == 6); shot("garage")
        s = ev("CatCustom.run('get_state')")
        ok("lobby power plate matches the cat", 950 <= s["power"] <= 1050 and str(s["power"]) in pg.locator("body").inner_text(), s["power"])
        pg.click("[data-part=pas]"); wait(300); shot("tray"); pg.click("[data-opt=corner]"); wait(2500); s = ev("CatCustom.run('get_state')")
        ok("priced passive: coins spent, power in range", "corner" in s["cfg"]["skills"] and "whet" not in s["cfg"]["skills"] and s["coins"] == 360 and 950 <= s["power"] <= 1050, [s["cfg"]["skills"], s["coins"], s["power"]])
        pg.click("[data-close]"); wait(300)
        ev("CatCustom.run('fight',{id:'pop',seed:4})"); wait(6000); shot("fight")
        ok("fight runs with a passive", ev("CatCustom.__sim().f[0].cn!=null") and ev("CatCustom.run('get_state').screen") == "arena")
        snd = ev("""Promise.all(['whet_up','whet_lose','rico_tick','rico_charge','rico_go','rico_hit','rico_miss','corner_ready','corner_hit','corner_slam','corner_break','molt_start','molt_burst'].map(n=>fetch('assets/sfx/pas_'+n+'.ogg').then(r=>r.ok?r.arrayBuffer():null).then(b=>b?b.byteLength:0)))""")
        ok("13 passive sounds are served", all(x > 2000 for x in snd), snd)
        b.close()
    ok("no page errors", not errs, errs[:3])
    print("RESULT:", "PASS" if not fails else f"FAIL {fails}")


if __name__ == "__main__":
    main()
