"""Fingerprint of the fight simulation for cats WITHOUT a passive: 204 fights (custom cats with the 17 moves, fixed cats), each reduced to
winner, duration and both HP values, plus 12 measured powers.

  python tools/sim_digest.py            compare with tools/sim_digest.json (taken 2026-12-04, before the passives were added)
  python tools/sim_digest.py --write    store the current results as the new reference (only after a deliberate rule change)

The passives were added on top of unchanged rules, so this must stay identical: owner 2026-11-30 "giữ nguyên tất cả mèo lẫn kĩ năng".
Server on 8778 must be running.
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

import smoke_test as st

REF = Path(__file__).resolve().parent / "sim_digest.json"
JS = """()=>{const C=CatCustom,{newSim,step}=C.sim,SK17=['claw','dart','dash','roar','nap','ghost','poison','shield','yarn','pounce','hairball','mine','combo','thorns','lives','dodge','rage'];
 let s=777;const r=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 const cats=[];for(let i=0;i<160;i++){const n=Math.floor(r()*3),sk=[];while(sk.length<n){const k=SK17[Math.floor(r()*17)];if(!sk.includes(k))sk.push(k)}cats.push({hp:10+Math.round(r()*60),dmg:10+Math.round(r()*60),spd:10+Math.round(r()*60),skills:sk})}
 const fixed=C.presets.map(p=>p.cfg),out=[];
 const run=(a,b,seed)=>{const S=newSim(a,b,seed);let n=0;while(S.over<0&&n++<9000){step(S);S.ev.length=0}return[S.over,+S.t.toFixed(4),+S.f[0].hp.toFixed(4),+S.f[1].hp.toFixed(4)]};
 for(let i=0;i<160;i++)out.push(run(cats[i],cats[(i*7+3)%160],100+i));
 for(let i=0;i<fixed.length;i++)for(let j=0;j<3;j++)out.push(run(cats[i*5+j],fixed[i],900+i*3+j));
 for(let i=0;i<fixed.length;i++)out.push(run(fixed[i],fixed[(i+1)%fixed.length],2000+i));
 return{out,meas:cats.slice(0,12).map(c=>C.measured(c))}}"""


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=st.CHROME)
        pg = b.new_page(); pg.goto("http://127.0.0.1:8778/?gl=0"); pg.wait_for_function("window.CatCustom&&window.CatCustom.presets"); pg.set_default_timeout(0)
        d = pg.evaluate(JS); b.close()
    if "--write" in sys.argv:
        REF.write_text(json.dumps(d), encoding="utf-8"); print("wrote", len(d["out"]), "fights"); return 0
    ref = json.loads(REF.read_text(encoding="utf-8"))
    diff = [i for i, (x, y) in enumerate(zip(ref["out"], d["out"])) if x != y]
    ok = not diff and len(ref["out"]) == len(d["out"]) and ref["meas"] == d["meas"]
    print(f"{len(d['out'])} fights, {len(diff)} differ{' ' + str(diff[:6]) if diff else ''}; measured power same: {ref['meas'] == d['meas']}")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
