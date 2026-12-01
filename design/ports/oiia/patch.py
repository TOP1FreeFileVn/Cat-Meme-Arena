"""Port OIIA Cat (../catmeme fighters/oiia_cat.tres + scripts/skills/oiia.gd) into the web game.

Inserts code immediately before the /*@...*/ anchors (anchors stay, so other ports can be applied after this one).
  python design/ports/oiia/patch.py [repo root]      (default: the repo this file is in)
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------- index.html
ORIG = "oiia:{hp:1000,speed:430*KS,R:100*1.15*KS},          // OIIA Cat: fighters/oiia_cat.tres\n  "

CONST = r"""// OIIA Cat: scripts/skills/oiia.gd (độ dài x KS; sát thương đi qua x1,2 như mọi đòn gốc). Lượt chọn chiêu: Lây xoay (có bản sao đủ 0,8 s
// tuổi và địch cách nó dưới 260) > Xoay gần (địch dưới 340) > Phân thân. Bản gốc: echo_limit 4, MISS_STUN tắt nên hụt không tự choáng.
const OIIA={cd:.355,first:.45,nearTrig:340*KS,nearR:230*KS,nearCharge:.7,nearActive:.32,nearDmg:132,cloneCharge:.45,n:3,cloneDist:500*KS,spread:.8,cloneRest:3,
  infTrig:260*KS,infR:230*KS,infCharge:.95,infActive:.38,infDmg:274,grace:.8,max:4,echoR:160*KS,rest:.533,recover:.1,box:(26*.5+90)*KS,fps:15,spinFps:4};
"""

STATE = ":k==='oiia'?{k,st:'idle',mv:0,cd:OIIA.first,pt:0,clock:0,ready:[0,0,0],ox:0,oy:0,hit:false,zones:[],pts:[],ech:[],eid:0,sel:-1,infV:0}\n   "

RULES = r"""// ---- OIIA CAT: chiêu tự chọn. XOAY GẦN: vòng đỏ 230 quanh mèo, gồng 0,7 s, trúng 132; xoay xong để lại một bản sao ở chỗ đứng.
// PHÂN THÂN (địch xa): xoay 0,45 s rồi bắn 3 bản sao hình quạt về phía địch (cách 500, lệch 0,8 rad), không gây sát thương, nghỉ 3 s.
// Bản sao đứng yên mãi (tối đa 4, bản cũ nhất bị thay); mỗi lần OIIA xoay, mọi bản sao đủ 0,8 s tuổi cùng xoay dưới vòng đỏ 160 và đều trúng được.
// LÂY XOAY: địch tới gần một bản sao thì OIIA xoay ở bản sao đó (vòng 230, gồng 0,95 s, trúng 274), chính OIIA xoay theo (vòng 230).
// Mỗi chiêu chỉ trúng một lần. Địch thấy vòng đỏ thì lách ra (Telegraph.escape của bản gốc).
const oiiaElig=(o,e)=>{for(let i=0;i<o.ech.length;i++){const q=o.ech[i];if(!q.sel&&q.age>=OIIA.grace&&Math.hypot(e.x-q.x,e.y-q.y)<OIIA.infTrig)return i}return-1};
function oiiaAdd(o,x,y,fx,fy){o.eid++;o.ech.push({id:o.eid,x,y,fx:fx??x,fy:fy??y,age:0,sel:false});while(o.ech.length>OIIA.max)o.ech.shift()}
function oiiaFree(o){for(const q of o.ech)if(q.id===o.sel)q.sel=false}
function oiiaCancel(f,o){o.zones=[];o.pts=[];oiiaFree(o);o.st='idle';o.pt=0;o.cd=OIIA.cd;o.sel=-1;o.infV=0;f.hold=false}
function oiiaEsc(S,e,o){if(e.angry>0||e.hp<=0)return;const m=e.R*.5,lo=e.R,hi=K.W-e.R;let sx=0,sy=0;
  for(const z of o.zones){if(Math.hypot(e.x-z.x,e.y-z.y)>=z.r+m)continue;const rr=z.r+m+6*KS;let bx=0,by=0,bd=1e18;
    const tryP=(px,py)=>{if(px<lo||px>hi||py<lo||py>hi||Math.hypot(px-z.x,py-z.y)<z.r+m)return;const d=(px-e.x)**2+(py-e.y)**2;if(d<bd){bd=d;bx=px-e.x;by=py-e.y}};
    const a0=Math.atan2(e.y-z.y,e.x-z.x);tryP(z.x+Math.cos(a0)*rr,z.y+Math.sin(a0)*rr);for(let i=0;i<64;i++){const a=i/64*TAU;tryP(z.x+Math.cos(a)*rr,z.y+Math.sin(a)*rr)}
    if(bd<1e18){const q=Math.hypot(bx,by)||1;sx+=bx/q;sy+=by/q}}
  const q=Math.hypot(sx,sy);if(q>0)e.esc=[sx/q,sy/q]}
function oiiaSum(S,f,e,dt){const o=f.o;if(S.over>=0||f.hp<=0)return;o.clock+=dt;for(const q of o.ech)q.age+=dt;o.infV=Math.max(0,o.infV-dt);            // bản gốc tick_summons: chạy cả khi bị choáng
  if(o.st==='charge'&&o.zones.length)oiiaEsc(S,e,o)}
function oiiaBegin(S,f,e,o,mv){if(mv===2){const n=oiiaElig(o,e);if(n<0)return false;const q=o.ech[n];o.sel=q.id;q.sel=true;o.ox=q.x;o.oy=q.y}else{o.ox=f.x;o.oy=f.y;o.sel=-1}
  o.mv=mv;o.st='charge';o.pt=0;o.hit=false;o.zones=[];o.pts=[];
  if(mv!==1){const R=mv===2?OIIA.infR:OIIA.nearR;o.zones.push({x:o.ox,y:o.oy,r:R});if(mv===2)o.pts.push([f.x,f.y]);
    for(const q of o.ech)if(q.id!==o.sel&&q.age>=OIIA.grace)o.pts.push([q.x,q.y]);
    for(const[x,y]of o.pts)o.zones.push({x,y,r:x===f.x&&y===f.y?R:OIIA.echoR})}
  f.hold=true;S.ev.push({k:'oiiacast',t:f,mv});return true}
function oiiaRelease(S,f,e,o){o.st='active';o.pt=0;let caught=false;if(e.hp>0)for(const z of o.zones)if(Math.hypot(e.x-z.x,e.y-z.y)<z.r+e.R*.5){caught=true;break}
  o.zones=[];oiiaFree(o);S.ev.push({k:'oiiarelease',t:f,mv:o.mv,x:o.ox,y:o.oy,pts:o.pts.slice()});if(!caught||o.hit)return;
  o.hit=true;if(o.mv===2)o.infV=.4;hurt(S,e,(o.mv===2?OIIA.infDmg:OIIA.nearDmg)*ORIG.dm,'spin',f);S.ev.push({k:'oiiahit',t:f,x:e.x,y:e.y,mv:o.mv});
  if(e.hp>0){const q=Math.hypot(e.x-f.x,e.y-f.y)||1;e.kb=.4;e.vx+=((e.x-f.x)/q-e.vx)*.9;e.vy+=((e.y-f.y)/q-e.vy)*.9}}            // Arena.deal_damage: đòn lớn hất địch ra xa mèo
function oiiaSplit(S,f,e,o){const lo=OIIA.box,hi=K.W-OIIA.box,a0=e.x!==f.x||e.y!==f.y?Math.atan2(e.y-f.y,e.x-f.x):0;
  for(let i=0;i<OIIA.n;i++){const a=a0+(i-(OIIA.n-1)/2)*OIIA.spread;oiiaAdd(o,clamp(f.x+Math.cos(a)*OIIA.cloneDist,lo,hi),clamp(f.y+Math.sin(a)*OIIA.cloneDist,lo,hi),f.x,f.y)}
  S.ev.push({k:'oiiasplit',t:f});o.st='recover';o.pt=0}
function oiiaTick(S,f,e,dt,o){if(e.hp<=0){if(o.st!=='idle')oiiaCancel(f,o);return}
  if(o.st==='idle'){f.hold=false;o.cd-=dt;if(o.cd>0)return;
    if(o.clock>=o.ready[2]&&oiiaElig(o,e)>=0)oiiaBegin(S,f,e,o,2);
    else if(Math.hypot(e.x-f.x,e.y-f.y)<OIIA.nearTrig&&o.clock>=o.ready[0])oiiaBegin(S,f,e,o,0);
    else if(o.clock>=o.ready[1])oiiaBegin(S,f,e,o,1);return}
  f.hold=true;o.pt+=dt;
  if(o.st==='charge'){if(o.mv===1){if(o.pt+1e-9>=OIIA.cloneCharge)oiiaSplit(S,f,e,o);return}
    if(o.pt>=(o.mv===2?OIIA.infCharge:OIIA.nearCharge))oiiaRelease(S,f,e,o);return}
  if(o.st==='active'){if(o.pt+1e-9>=(o.mv===2?OIIA.infActive:OIIA.nearActive)){o.pts=[];if(o.mv!==2)oiiaAdd(o,o.ox,o.oy);if(!o.hit){S.ev.push({k:'oiiamiss',t:f});whiff(S,f)}o.st='recover';o.pt=0}return}
  if(o.pt+1e-9>=OIIA.recover){o.ready[o.mv]=o.clock+(o.mv===1?OIIA.cloneRest:OIIA.rest*(o.mv===2?5/3:1));oiiaFree(o);o.st='idle';o.pt=0;o.cd=OIIA.cd;o.sel=-1;f.hold=false}}
"""

DISPATCH = "if(o.k==='oiia')return oiiaTick(S,f,e,dt,o);\n  "
SUM = "if(f.o.k==='oiia')oiiaSum(S,f,e,dt);"
STUN = "if(f.o.k==='oiia'&&f.o.st!=='idle')oiiaCancel(f,f.o);"
WORKER = "const OIIA=${JSON.stringify(OIIA)},oiiaElig=${oiiaElig};${oiiaAdd};${oiiaFree};${oiiaCancel};${oiiaEsc};${oiiaSum};${oiiaBegin};${oiiaRelease};${oiiaSplit};${oiiaTick};"

PRE = r"""{id:'oiia',name:'OIIA Cat',src:'assets/cats/oiia_cat/000.png',cfg:{orig:'oiia',hp:0,dmg:0,spd:0,skills:[]},risk:'medium',
  blurb:'Mèo OIIA xoay tít và phân thân. Địch gần: xoay quét vòng (báo đỏ, 158 máu). Địch xa: xoay lấy đà rồi bật ra 3 bản sao hình quạt về phía địch. Bản sao đứng yên mãi (tối đa 4); mỗi lần OIIA xoay, mọi bản sao cùng xoay dưới vòng đỏ riêng và đều đánh được. Địch lại gần một bản sao thì OIIA kích LÂY XOAY ở đó (329 máu). Mỗi chiêu chỉ trúng một lần.'},
 """

FRAMES = "loadFrames('oiia','oiia_cat');"
STICKER = "if(o.k==='oiia')return oiiaFrame(i,f,F);            // đứng yên: khung idle; gồng và xoay: chạy vòng 24 khung cast, nhanh dần tới x4\n  "

EVENTS = r"""else if(e.k==='oiiacast'){if(e.mv!==1)sfx('charge',-8);V.sq[i]=Math.max(V.sq[i],.1)}
  else if(e.k==='oiiasplit'){sfx('wall_tap',-8);V.fx.push({k:'ring',x:f.x,y:f.y,t:0,ttl:.3,r:(40+270)*KS,w:5,c:'140,232,255'});GL&&GL.oiiaRing(f.x,f.y,40*KS,(40+270)*KS,[.7,1.5,1.9],.3)}
  else if(e.k==='oiiarelease'){const c=e.mv===2?'191,153,255':'250,217,140',cl=e.mv===2?[1.3,1,1.9]:[1.9,1.5,.8];
    for(const[x,y]of[[e.x,e.y],...e.pts]){V.fx.push({k:'ring',x,y,t:0,ttl:.3,r:(35+300)*KS,w:5,c});GL&&GL.oiiaRing(x,y,35*KS,(35+300)*KS,cl,.3)}V.trauma=Math.min(1,V.trauma+.12)}
  else if(e.k==='oiiahit'){V.trauma=Math.min(1,V.trauma+(e.mv===2?.5:.3));if(e.mv===2)V.fx.push({k:'num',x:e.x,y:e.y-60,txt:'LÂY XOAY!',t:0,ttl:1,c:'#c9a8ff',s:1.3})}
  """

FX = r"""if(o.k==='oiia'){if(o.st==='charge'&&o.zones.length){const p=clamp(o.pt/(o.mv===2?OIIA.infCharge:OIIA.nearCharge),0,1);for(const z of o.zones)tele.push({kind:'circle',x:z.x,y:z.y,r:z.r,prog:p,col:[1.7,.35,.3]})}
      (tele.oiia||(tele.oiia=[])).push(oiiaLook(f,o,S.f[0]===f?S.f[1]:S.f[0]))}            // ảnh bản sao, vòng gạch, cung xoay: stage3d.oiiaDraw
    """

DRAWFN = r"""// OIIA Cat: phần nhìn chép cách vẽ của scripts/oiia_replay_fx.gd. oiiaLook đọc trạng thái mô phỏng (không ghi ngược) và trả về danh sách
// hình đơn giản; three.js (GL.oiiaDraw) và canvas 2D (oiiaPaint, bản ?gl=0) vẽ cùng danh sách đó.
const OIIA_C={gold:[250,217,140],cyan:[140,232,255],vio:[191,153,255],ink:[20,32,43],white:[255,255,255]};
const oiiaMix=(a,b,k)=>a.map((v,j)=>Math.round(v+(b[j]-v)*k));
function oiiaTint(st,col){const key='oiia'+col.join(',');if(st[key])return st[key];const c=canvasOf(st.c.width,st.c.height),g=c.getContext('2d');g.drawImage(st.c,0,0);
  g.globalCompositeOperation='multiply';g.fillStyle=`rgb(${col})`;g.fillRect(0,0,c.width,c.height);g.globalCompositeOperation='destination-in';g.drawImage(st.c,0,0);return st[key]={c,white:c,w:st.w,h:st.h}}
function oiiaFrame(i,f,F){const o=f.o;V.oiiaFr=V.oiiaFr||[0,0];if(!(o.st==='charge'||o.st==='active')||f.hp<=0)return F.st[0];
  const m=o.st==='charge'?1+(OIIA.spinFps-1)*clamp(o.pt/[OIIA.nearCharge,OIIA.cloneCharge,OIIA.infCharge][o.mv],0,1):OIIA.spinFps;
  V.oiiaFr[i]+=(V.dt||.016)*OIIA.fps*m;return F.st[1+Math.floor(V.oiiaFr[i])%24]}
function oiiaLook(f,o,e){const L={ph:[],ring:[],arc:[],bar:[],dot:[]},F=FR.oiia;if(!F||f.hp<=0)return L;const T=V.t,R=f.R,C=OIIA_C,ease=x=>1-(1-clamp(x,0,1))**2;
  const photo=(x,y,d,ph,col,a,rot=0)=>{const st=F.st[1+((Math.floor(ph*15)%24)+24)%24];L.ph.push({x,y,h:d*st.h/st.w,st:oiiaTint(st,col),a,rot})};
  const dash=(x,y,r,col,a,turn,w,sq=.38,seg=16)=>L.ring.push({x,y,r,col,a,turn,w:w*KS,sq,seg});
  const sweep=(x,y,hr,p,ang,rel,age)=>{let r=hr,cy=y,sq=1;if(!rel){r=hr*.44;cy=y+hr*.28;sq=.45}const fade=rel?clamp(1-age/.38,0,1):.5+.5*p,s=ang-.9+(rel?age*TAU/.38:0),en=s+(rel?2:.25+1.55*p);
    L.arc.push({x,y:cy,r,s,e:en,sq,col:C.ink,a:.65*fade,w:13*KS},{x,y:cy,r,s,e:en,sq,col:C.gold,a:.9*fade,w:7*KS},{x,y:cy,r:r-12*KS,s,e:en,sq,col:C.cyan,a:.75*fade,w:3*KS});
    L.dot.push({x:x+Math.cos(en)*r,y:cy+Math.sin(en)*r*sq,r:7*KS,col:C.gold,a:.95*fade})};
  const act=o.st==='charge'||o.st==='active',rel=o.st==='active',p=o.st==='charge'?clamp(o.pt/[OIIA.nearCharge,OIIA.cloneCharge,OIIA.infCharge][o.mv],0,1):1,
    spin=new Set(act?o.pts.map(([x,y])=>x+','+y):[]);
  o.ech.forEach((q,n)=>{if(q.sel)return;const moved=Math.hypot(q.x-q.fx,q.y-q.fy)>KS,d=R*2.6;
    if(q.age<.2&&moved){const t=ease(q.age/.2),lx=k=>q.fx+(q.x-q.fx)*k,ly=k=>q.fy+(q.y-q.fy)*k;            // bay ra khỏi mèo: bản sao, hai bóng mờ và vệt
      L.bar.push({x1:lx(t*.35),y1:ly(t*.35),x2:lx(t),y2:ly(t),w:10*KS,col:C.cyan,a:.55});
      photo(lx(t*.6),ly(t*.6),d*.85,T*2,C.cyan,.18);photo(lx(t*.8),ly(t*.8),d*.92,T*2,C.cyan,.32);photo(lx(t),ly(t),d,T*2,oiiaMix(C.cyan,C.white,.7),.7);return}
    if(q.age<.5&&moved){const k=(q.age-.2)/.3;dash(q.x,q.y+R*.8,R*(.6+1.2*k),oiiaMix(C.white,C.cyan,k),.9*(1-k),T*4,5,.4,12)}            // đáp xuống: vòng bụi
    const sp=spin.has(q.x+','+q.y),ph=n*.19+(sp?T*4:0);
    dash(q.x,q.y+d*.31,d*.38,C.cyan,.8,T*(sp?3:.65)+ph,3.5);photo(q.x,q.y,d,ph,oiiaMix(C.cyan,C.white,.7),sp?.62:.38,Math.sin(q.age*2+ph)*.015)});
  if(o.mv===1&&o.st==='charge'){const orb=R*(1.6-.9*p);for(let n=0;n<3;n++){const a=T*(4+10*p)+TAU*n/3;photo(f.x+Math.cos(a)*orb,f.y+Math.sin(a)*.55*orb,R*2.2,T*2+n*.2,oiiaMix(C.cyan,C.white,.5),.18+.32*p)}
    dash(f.x,f.y+R*.7,orb,C.cyan,.4+.5*p,T*6,4)}
  if(act)for(const[x,y]of o.pts)sweep(x,y,OIIA.echoR,p,o.clock*12,rel,o.pt);
  if(act&&o.mv===0)sweep(o.ox,o.oy,OIIA.nearR,p,o.clock*12,rel,o.pt);
  if(act&&o.mv===2){const r=OIIA.infR,fade=rel?clamp(1-o.pt/.38,0,1):1,fy=o.oy+r*.34;dash(o.ox,fy,r*.68,C.vio,.75*fade,-T*1.1,5,.4,20);dash(o.ox,fy,r*.61,C.cyan,.8*fade,T*1.25,3,.4,20);
    photo(o.ox,o.oy,r*1.35,T*1.75,oiiaMix(C.vio,C.white,.45),(.3+.16*p)*fade);L.arc.push({x:o.ox,y:fy,r:r*.42,s:-Math.PI/2,e:-Math.PI/2+TAU*Math.max(p,.001),sq:1,col:C.cyan,a:.85*fade,w:4*KS})}
  if(o.infV>0&&e&&e.hp>0){const fade=o.infV/.4,el=.4-o.infV;for(let n=0;n<3;n++){const a=-Math.PI/2+TAU*n/3+el*5;photo(e.x+Math.cos(a)*95*KS,e.y+Math.sin(a)*62*KS,R*1.45,T*2+n*.1,oiiaMix(C.cyan,C.vio,n/3),.42*fade)}}
  return L}
function oiiaPaint(g,f,o,gl,S){if(gl)return;const rgba=(c,a)=>`rgba(${c},${clamp(a,0,1)})`;
  if(o.st==='charge'&&o.zones.length){const p=clamp(o.pt/(o.mv===2?OIIA.infCharge:OIIA.nearCharge),0,1);for(const z of o.zones){g.save();g.beginPath();g.arc(z.x,z.y,z.r,0,TAU);
    g.fillStyle=`rgba(255,70,70,${.12+.16*p})`;g.fill();g.lineWidth=2.5;g.setLineDash([7,6]);g.strokeStyle='rgba(255,70,70,.9)';g.stroke();g.setLineDash([]);
    g.beginPath();g.arc(z.x,z.y,z.r*p,0,TAU);g.fillStyle=`rgba(255,70,70,${.18+.22*p})`;g.fill();g.restore()}}
  const L=oiiaLook(f,o,S.f[0]===f?S.f[1]:S.f[0]);g.save();g.lineCap='round';
  for(const b of L.bar){g.strokeStyle=rgba(b.col,b.a);g.lineWidth=b.w;g.beginPath();g.moveTo(b.x1,b.y1);g.lineTo(b.x2,b.y2);g.stroke()}
  for(const r of L.ring){g.save();g.translate(r.x,r.y);g.scale(1,r.sq);g.strokeStyle=rgba(r.col,r.a);g.lineWidth=r.w;g.lineCap='butt';for(let k=0;k<r.seg;k++){const s=r.turn+k*TAU/r.seg;g.beginPath();g.arc(0,0,r.r,s,s+TAU/r.seg*.53);g.stroke()}g.restore()}
  g.restore();for(const q of L.ph)put(g,q.st,q.x,q.y,q.h,{a:q.a,rot:q.rot});g.save();g.lineCap='round';
  for(const a of L.arc){g.save();g.translate(a.x,a.y);g.scale(1,a.sq);g.strokeStyle=rgba(a.col,a.a);g.lineWidth=a.w;g.beginPath();g.arc(0,0,a.r,a.s,a.e);g.stroke();g.restore()}
  for(const d of L.dot){g.fillStyle=rgba(d.col,d.a);g.beginPath();g.arc(d.x,d.y,d.r,0,TAU);g.fill()}g.restore()}
"""

DRAW = "if(o&&o.k==='oiia')oiiaPaint(g,f,o,gl,S);\n    "

p = ROOT / "index.html"
s = p.read_text(encoding="utf-8")
assert "oiiaTick" not in s, "index.html already has OIIA Cat"
for anchor, code in (("/*@ORIG*/", ORIG), ("/*@CONST*/", CONST), ("/*@STATE*/", STATE), ("/*@RULES*/", RULES), ("/*@DISPATCH*/", DISPATCH),
                     ("/*@SUM*/", SUM), ("/*@STUN*/", STUN), ("/*@WORKER*/", WORKER), ("/*@PRE*/", PRE), ("/*@FRAMES*/", FRAMES),
                     ("/*@STICKER*/", STICKER), ("/*@EVENTS*/", EVENTS), ("/*@FX*/", FX), ("/*@DRAWFN*/", DRAWFN), ("/*@DRAW*/", DRAW)):
    assert s.count(anchor) == 1, anchor
    s = s.replace(anchor, code + anchor)
p.write_text(s, encoding="utf-8")

# ---------------------------------------------------------------- src/stage3d.js
SHADERS = r"""// OIIA Cat: 0 = vòng gạch, 1 = cung, 2 = vệt thẳng, 3 = chấm; vòng/cung: uRc bán kính giữa nét, uHw nửa bề dày (theo cạnh quad = 1)
const OIIA_FX = `uniform float uKind,uA0,uA1,uTurn,uSeg,uRc,uHw,uAlpha;uniform vec3 uColor;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float a;
  if(uKind>2.5)a=smoothstep(1.,.75,length(p));
  else if(uKind>1.5)a=smoothstep(1.,.55,abs(p.y));
  else{float r=length(p),ang=atan(p.y,p.x);a=smoothstep(uHw,uHw*.55,abs(r-uRc));
    if(uKind<.5)a*=step(fract((ang-uTurn)/6.2831853*uSeg),.53);else a*=step(mod(ang-uA0,6.2831853),uA1-uA0);}
  if(a<.01)discard;gl_FragColor=vec4(lin(uColor),a*uAlpha);}`;
"""

CTOR = r"""// OIIA Cat: ảnh bản sao (dưới mèo), nét vòng/cung/vệt, thêm 6 vùng cảnh báo (mỗi lần xoay có tới 5 vòng đỏ)
    this.oiiaPh = [...Array(20)].map(() => this._cat(this.gA, 16));
    this.oiiaFx = [...Array(48)].map(() => { const m = mesh(flat(OIIA_FX, { uKind: { value: 0 }, uA0: { value: 0 }, uA1: { value: 1 }, uTurn: { value: 0 }, uSeg: { value: 16 }, uRc: { value: .9 }, uHw: { value: .05 }, uAlpha: { value: 1 }, uColor: { value: new THREE.Color() } }), 17, this.gA); m.visible = false; return m; });
    for (let j = 0; j < 6; j++) { const m = mesh(flat(TELE, { uKind: { value: 0 }, uProg: { value: 0 }, uSpread: { value: 3 }, uTime: { value: 0 }, uLock: { value: 0 }, uLen: { value: 100 }, uColor: { value: new THREE.Color() } }), 9, this.gA); m.visible = false; this.teles.push(m); }
    """

ARENA = "this.oiiaDraw((o.tele && o.tele.oiia) || []);            // OIIA Cat\n    "

METHODS = r"""// OIIA Cat: vẽ các danh sách do oiiaLook (index.html) tạo; toạ độ mô phỏng, màu 0..255
  oiiaDraw(looks) {
    const X = x => x - 180, Y = y => 180 - y, ph = [], fx = [];
    for (const L of looks) { ph.push(...L.ph); for (const r of L.ring) fx.push({ k: 0, ...r }); for (const a of L.arc) fx.push({ k: 1, ...a }); for (const b of L.bar) fx.push({ k: 2, ...b }); for (const d of L.dot) fx.push({ k: 3, ...d }); }
    this.oiiaPh.forEach((c, j) => { const q = ph[j]; c.m.visible = !!q; c.sh.visible = false; if (!q) return; if (c.st !== q.st) this._set(c, q.st);
      const u = c.m.material.uniforms; c.m.position.set(X(q.x), Y(q.y), 0); c.m.rotation.z = -q.rot; c.m.scale.set(q.h * q.st.w / q.st.h, q.h, 1); u.uAlpha.value = q.a; u.uFlash.value = 0; u.uGhost.value = 0; });
    this.oiiaFx.forEach((m, j) => { const q = fx[j]; m.visible = !!q; if (!q) return; const u = m.material.uniforms; u.uKind.value = q.k; u.uAlpha.value = q.a; u.uColor.value.setRGB(q.col[0] / 255, q.col[1] / 255, q.col[2] / 255); m.rotation.z = 0;
      if (q.k === 2) { const dx = q.x2 - q.x1, dy = q.y2 - q.y1, L = Math.hypot(dx, dy) || .01; m.scale.set(L, q.w, 1); m.rotation.z = -Math.atan2(dy, dx); m.position.set(X((q.x1 + q.x2) / 2), Y((q.y1 + q.y2) / 2), 0); return; }
      if (q.k === 3) { m.scale.set(q.r * 2, q.r * 2, 1); m.position.set(X(q.x), Y(q.y), 0); return; }
      const out = q.r + q.w / 2; m.scale.set(out * 2, out * 2 * q.sq, 1); m.position.set(X(q.x), Y(q.y), 0); u.uRc.value = q.r / out; u.uHw.value = q.w / 2 / out;
      if (q.k === 0) { u.uTurn.value = -q.turn; u.uSeg.value = q.seg; } else { u.uA0.value = -q.e; u.uA1.value = -q.s; } });
  }
  oiiaRing(x, y, r0, r1, col, ttl) { this.ringList.push({ x: x - 180, y: 180 - y, r0, r1, ttl, t: 0, col, thick: .08 }); }
  """

p = ROOT / "src" / "stage3d.js"
t = p.read_text(encoding="utf-8")
assert "oiiaDraw" not in t
for anchor, code in (("/*@SHADERS*/", SHADERS), ("/*@CTOR*/", CTOR), ("/*@ARENA*/", ARENA), ("/*@METHODS*/", METHODS)):
    assert t.count(anchor) == 1, anchor
    t = t.replace(anchor, code + anchor)
p.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- tools/build_cat_frames.py
p = ROOT / "tools" / "build_cat_frames.py"
u = p.read_text(encoding="utf-8")
assert "oiia_cat" not in u
for anchor, code in (("# @CATS", '"oiia_cat": [("idle", [0]), ("cast", list(range(30, 54)))],            # OIIA Cat: attack_frames 0..23 = cast/030..053 (sorted file order)\n        '),
                     ("# @COPIES", 'shutil.copyfile(SRC / "assets" / "cats" / "oiia_cat" / "idle" / "000.png", ROOT / "assets" / "cats" / "oiia_cat" / "000.png")            # OIIA Cat\n    ')):
    assert u.count(anchor) == 1, anchor
    u = u.replace(anchor, code + anchor)
p.write_text(u, encoding="utf-8")
print("OIIA Cat patched into", ROOT)
