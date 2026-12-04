"""Text contrast of every screen, measured on real pixels: python tools/contrast_test.py [folder for screenshots]

For each visible piece of text: hide all text, read the picture behind it, compare with the text colour (WCAG ratio, 20th percentile of the pixels so busy
backgrounds count). Outlined text is compared with its outline. Wanted: 4.5, or 3 for big text (24 px, or 18.7 px bold). Dimmed (opacity) text counts as drawn.
"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

import smoke_test as st

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
JS = r"""()=>{const out=[],vis=e=>{for(let p=e;p&&p.nodeType===1;p=p.parentElement){const s=getComputedStyle(p);if(s.display==='none'||s.visibility==='hidden')return 0}return 1};
 const op=e=>{let o=1;for(let p=e;p&&p.nodeType===1;p=p.parentElement)o*=+getComputedStyle(p).opacity;return o};
 const add=(e,r,t)=>{if(r.width<3||r.height<3||r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth)return;const x=Math.min(innerWidth-1,Math.max(0,r.left+r.width/2)),y=Math.min(innerHeight-1,Math.max(0,r.top+r.height/2));
  const h=document.elementFromPoint(x,y);if(h&&!e.contains(h)&&!h.contains(e))return;const s=getComputedStyle(e);
  out.push({t:t.trim().slice(0,40),x:r.left,y:r.top,w:r.width,h:r.height,c:s.color,sh:(s.textShadow.match(/rgba?\([^)]*\)/)||[''])[0],fs:parseFloat(s.fontSize),fw:+s.fontWeight,o:op(e),sel:(e.id?'#'+e.id:e.tagName.toLowerCase()+'.'+e.className)+' < '+(e.parentElement.id||e.parentElement.className)})};
 const w=document.createTreeWalker(document.querySelector('.app'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim()||!vis(n.parentElement)||/STYLE|SCRIPT/.test(n.parentElement.tagName))continue;const g=document.createRange();g.selectNodeContents(n);add(n.parentElement,g.getBoundingClientRect(),n.data)}
 return out}"""
HIDE = "*,*::before,*::after,::placeholder{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important;transition:none!important}"


def lum(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ np.array([.2126, .7152, .0722])


def rgb(s):
    v = [float(x) for x in s[s.index("(") + 1:-1].replace("/", ",").split(",")]
    return np.array(v[:3]), (v[3] if len(v) > 3 else 1)


def check(pg, name, bad):
    if OUT:
        pg.screenshot(path=str(OUT / f"ct_{name}.png"))
    items = pg.evaluate(JS)
    tag = pg.add_style_tag(content=HIDE)
    im = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    tag.evaluate("e=>e.remove()")
    seen = set()
    for i in items:
        x, y, x2, y2 = (int(max(0, v)) for v in (i["x"], i["y"], i["x"] + i["w"], i["y"] + i["h"]))
        px = im[y:y2 + 1, x:x2 + 1].reshape(-1, 3)
        if not len(px):
            continue
        col, a = rgb(i["c"])
        a *= i["o"]
        tl = lum(col * a + px * (1 - a))
        bl = lum(px)
        if i["sh"] and rgb(i["sh"])[1] > .5:            # outlined: the letter is read against its own outline
            bl = np.full(len(px), lum(rgb(i["sh"])[0] * i["o"] + px.mean(0) * (1 - i["o"])))
        r = float(np.percentile((np.maximum(tl, bl) + .05) / (np.minimum(tl, bl) + .05), 20))
        need = 3 if i["fs"] >= 24 or (i["fs"] >= 18.7 and i["fw"] >= 700) else 4.5
        if r < need and (name, i["sel"]) not in seen:
            seen.add((name, i["sel"]))
            bad.append(f"{name:9} {r:4.1f} (need {need})  {i['fs']:.0f}px  '{i['t']}'  {i['sel'][:70]}")
        if i["fs"] < 11 and (name, i["sel"]) not in seen:
            seen.add((name, i["sel"]))
            bad.append(f"{name:9} tiny text {i['fs']:.1f}px  '{i['t']}'  {i['sel'][:70]}")


def main():
    bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=st.CHROME, args=["--use-angle=d3d11", "--ignore-gpu-blocklist"])
        pg = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True).new_page()
        run = lambda c: pg.evaluate(f"window.CatCustom.run({c})")
        wait = pg.wait_for_timeout
        pg.goto("http://127.0.0.1:8778/?q=high&econ=strict")
        pg.wait_for_function("window.CatCustom&&window.CatCustom.presets")
        wait(3000)
        check(pg, "home", bad)
        for n in ("make", "cat", "shop"):
            pg.evaluate(f"CatCustom.nav('{n}')"); wait(700); check(pg, n, bad)
        pg.evaluate("scrollTo(0,9999)"); wait(300); check(pg, "shop2", bad)
        run("'open_daily'"); wait(700); check(pg, "daily", bad); pg.evaluate("document.getElementById('daily-modal').hidden=true")
        run("'open_sandbox'"); wait(900); check(pg, "sandbox", bad); pg.evaluate("scrollTo(0,9999)"); wait(300); check(pg, "sandbox2", bad)
        run("'ody_open'"); wait(900); check(pg, "odyssey", bad)
        run("'open_draw'"); wait(700); check(pg, "draw", bad)
        pg.evaluate("u=>{document.getElementById('cutnext').disabled=true;CatCustom.run('load_image',{url:u})}", st.test_photo())
        pg.wait_for_function("!document.getElementById('cutnext').disabled", timeout=120000); wait(500); check(pg, "cut", bad)
        pg.click("#cutnext"); pg.wait_for_function("CatCustom.run('get_state').screen==='card'", timeout=120000); wait(1500); check(pg, "power", bad)
        pg.evaluate("scrollTo(0,520)"); wait(300); check(pg, "power2", bad); pg.evaluate("scrollTo(0,0)")
        for t in ("look", "id", "anim"):
            pg.evaluate(f"document.querySelector('[data-tab={t}]').click()"); wait(500); check(pg, t, bad)
        for n in ("home", "cat", "online"):
            pg.evaluate(f"CatCustom.nav('{n}')"); wait(1200); check(pg, n + "+", bad)
        run("'fight',{id:'giga',seed:5}"); wait(3500); check(pg, "fight", bad)
        pg.wait_for_selector("#result.on", timeout=120000); wait(1000); check(pg, "result", bad)
        b.close()
    print("\n".join(bad) or "no weak text")
    print("RESULT:", "PASS" if not bad else f"{len(bad)} weak")


if __name__ == "__main__":
    main()
