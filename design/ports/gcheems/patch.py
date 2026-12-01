"""Giga Cheems (fixed cat, ported from ../catmeme 2026-12-01): inserts code just before the /*@...*/ anchors.

  python design/ports/gcheems/patch.py [repo root]

Every anchor stays in place, so other ported cats can be applied before or after this one. Names start with gch.
Source: ../catmeme/fighters/giga_cheems.tres, scripts/skills/giga_cheems.gd (rules), scripts/giga_cheems_view.gd (picture and sound).
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]


def put(text, anchor, code):
    assert text.count(anchor) == 1, f"anchor {anchor!r} found {text.count(anchor)} times"
    assert code not in text, f"already applied: {code[:60]!r}"
    return text.replace(anchor, code + anchor)


# ---------------------------------------------------------------- index.html: rules (SIM) ----------------------------
ORIG = "gch:{hp:2200,speed:440*KS,R:85*1.15*KS},          // Giga Cheems: fighters/giga_cheems.tres\n  "

CONST = r"""// Giga Cheems: scripts/skills/giga_cheems.gd. Độ dài x KS, mọi đòn x1,2 (ORIG.dm); thân Giga dạng 4 nhận ít hơn 25% sát thương (armor).
const GCH={a:280,b:260,c:[70,80,190],d:460,e:300,whip:90,whipEvery:.9,gap:.25,cEvery:6,armor:.25,box:90*KS,
  cAt:[.45,.85,1.35],cWarn:.42,cBack:1.6,cW:[100,120,170].map(v=>v*KS),cKb:[.7,.7,1.6],cTurn:[.5,-.6,0],cSpan:300*KS,
  aMax:620*KS,aPlus:200*KS,aW:170*KS,aWarn:.5,aDash:.15,bLen:440*KS,bW:230*KS,bWarn:.45,dHalf:380*KS,dW:200*KS,dWarn:1.2,dEnd:2,
  eBack:190*KS,eW:200*KS,eWarn:.5,eFly:.6,eR:90*KS,near:{c0:200*KS,c1:650*KS,e:300*KS,a:360*KS},eChance:.45};
"""

STATE = ":k==='gch'?{k,clock:0,tier:1,mv:null,mt:0,cd:1,cdC:0,usedD:false,whip:0,tgs:[],out:false}\n   "

HURT = ("if(o.k==='gch'){const back=amt*GCH.armor,ev=S.ev[S.ev.length-1];t.hp+=back;if(ev&&ev.k==='hit'&&ev.t===t)ev.amt-=back;"
        "if(o.out&&t.hp<=0){o.out=false;t.R=ORIG.gch.R}}            // Giga Cheems: modify_damage = x0,75\n  ")

RULES = r"""// ---- GIGA CHEEMS (hợp thể Giga Cat + Samurai Cheems): mỗi thế hiện đường đỏ trước. A Nhất Thiểm (lướt chém, hất văng), B Trảm Ngang (vung
// hai tay, nứt sàn), C Tam Ảnh (tầng 2: biến mất, ba ảo ảnh lao chém xuyên qua chỗ đối thủ), D Đoạn Không (tầng 3, một lần: đen trắng, cạch,
// mọi vết cắt bung), E Bánh Xe Lửa (lộn qua đầu đối thủ, bổ xuống). Ngoài thế: chạm người là xoay quất kiếm (90).
// Biến mất (C): bản gốc ẩn hẳn con mèo (không thân, không va chạm). Ở đây bán kính tạm về 0 (không vẽ, không chạm) và không có đòn va chạm.
const gchSeg=(px,py,ax,ay,bx,by)=>{const sx=bx-ax,sy=by-ay,L2=sx*sx+sy*sy,t=L2>0?clamp(((px-ax)*sx+(py-ay)*sy)/L2,0,1):0;return Math.hypot(px-ax-sx*t,py-ay-sy*t)};
const gchLane=(e,ax,ay,bx,by,w)=>e.hp>0&&gchSeg(e.x,e.y,ax,ay,bx,by)<e.R*.6+w/2;            // _lane_hits
const gchBox=(x,y,m)=>[clamp(x,m,K.W-m),clamp(y,m,K.H-m)];                                       // Arena.court_clamp / ARENA.grow(-90)
const gchWarn=(o,ax,ay,bx,by,w,secs)=>o.tgs.push({ax,ay,bx,by,w,secs,t:0});
function gchKnock(e,dx,dy,p){const n=Math.hypot(dx,dy);if(p<=0||n<.01)return;dx/=n;dy/=n;let vx=e.vx,vy=e.vy;const q=Math.hypot(vx,vy);if(q>.01){vx/=q;vy/=q}else{vx=dx;vy=dy}
  const k=clamp(p*1.2,.35,.9);vx+=(dx-vx)*k;vy+=(dy-vy)*k;const m=Math.hypot(vx,vy)||1;e.vx=vx/m;e.vy=vy/m;e.kb=Math.max(e.kb,.4*Math.min(p,1.6))}   // Fighter.knock, theo cách Evil Larry đã chép
function gchHit(S,f,e,amt,dx,dy,p,kind,hk='sword'){const before=e.hp;hurt(S,e,amt*ORIG.dm,hk,f);
  if(e.hp<before){S.ev.push({k:'gchhit',t:f,x:e.x,y:e.y,kind});if(p>0&&e.hp>0)gchKnock(e,dx,dy,p)}
  if(e.hp<=0&&f.o.out){f.o.out=false;f.R=ORIG.gch.R}}
function gchEnd(S,f,o,pause=GCH.gap){const k=o.mv&&o.mv.k;o.tgs=[];o.mv=null;o.cd=pause;f.hold=false;if(o.out){o.out=false;f.R=ORIG.gch.R}S.ev.push({k:'gchend',t:f,mv:k})}
function gchChoose(S,o,d){if(o.tier>=3&&!o.usedD)return'D';if(o.tier>=2&&o.cdC<=0&&d>GCH.near.c0&&d<GCH.near.c1)return'C';
  if(d>GCH.near.e&&S.r()<GCH.eChance)return'E';return d>GCH.near.a?'A':'B'}
function gchCast(S,f,e,o,kind){const d=Math.hypot(e.x-f.x,e.y-f.y),ang=d>0?Math.atan2(e.y-f.y,e.x-f.x):0,ux=Math.cos(ang),uy=Math.sin(ang),m={k:kind,ang,ux,uy,hit:false,done:false,hits:false,warn:0};o.mv=m;o.mt=0;
  if(kind==='A'){const L=Math.min(GCH.aMax,d+GCH.aPlus);m.fx=f.x;m.fy=f.y;[m.tx,m.ty]=gchBox(f.x+ux*L,f.y+uy*L,GCH.box);m.w=GCH.aW;m.warn=GCH.aWarn;gchWarn(o,m.fx,m.fy,m.tx,m.ty,m.w,m.warn)}
  else if(kind==='B'){m.fx=f.x;m.fy=f.y;m.tx=f.x+ux*GCH.bLen;m.ty=f.y+uy*GCH.bLen;m.w=GCH.bW;m.warn=GCH.bWarn;gchWarn(o,m.fx,m.fy,m.tx,m.ty,m.w,m.warn)}
  else if(kind==='C'){o.cdC=GCH.cEvery;m.beats=[0,1,2].map(i=>{const a=ang+GCH.cTurn[i]+Math.PI/2,s=i%2===0?1:-1,cx=Math.cos(a)*s*GCH.cSpan,cy=Math.sin(a)*s*GCH.cSpan;
      const[ax,ay]=gchBox(e.x-cx,e.y-cy,GCH.box),[bx,by]=gchBox(e.x+cx,e.y+cy,GCH.box);return{i,at:GCH.cAt[i],dmg:GCH.c[i],w:GCH.cW[i],ax,ay,bx,by,done:false,warned:false}});
    o.out=true;f.R=0}
  else if(kind==='D'){o.usedD=true;m.ax=e.x-ux*GCH.dHalf;m.ay=e.y-uy*GCH.dHalf;m.bx=e.x+ux*GCH.dHalf;m.by=e.y+uy*GCH.dHalf;m.w=GCH.dW;
    m.cuts=[0,1,2,3,4].map(i=>{const u=(i+.5)/5;return{x:m.ax+(m.bx-m.ax)*u,y:m.ay+(m.by-m.ay)*u,a:S.r()*Math.PI}});gchWarn(o,m.ax,m.ay,m.bx,m.by,m.w,GCH.dWarn)}
  else{m.fx=f.x;m.fy=f.y;[m.tx,m.ty]=gchBox(e.x+ux*GCH.eBack,e.y+uy*GCH.eBack,GCH.box);m.w=GCH.eW;m.warn=GCH.eWarn;m.side=ux>=0?1:-1;gchWarn(o,m.fx,m.fy,m.tx,m.ty,m.w,m.warn)}
  S.ev.push({k:'gchcast',t:f,mv:kind,ang})}
function gchA(S,f,e,o,m){if(o.mt<m.warn)return;if(o.tgs.length){o.tgs=[];S.ev.push({k:'gchswing',t:f,mv:'A',ax:m.fx,ay:m.fy,bx:m.tx,by:m.ty})}
  const k=clamp((o.mt-m.warn)/GCH.aDash,0,1),px=f.x,py=f.y;f.x=m.fx+(m.tx-m.fx)*k;f.y=m.fy+(m.ty-m.fy)*k;
  if(!m.hits&&gchLane(e,px,py,f.x,f.y,m.w)){m.hits=m.hit=true;gchHit(S,f,e,GCH.a,m.ux,m.uy,1.6,'A');if(e.hp<=0)return}
  if(o.mt>m.warn+GCH.aDash+(m.hit?.3:.4))gchEnd(S,f,o)}
function gchB(S,f,e,o,m){if(o.mt>=m.warn&&!m.done){m.done=true;o.tgs=[];const cx=f.x+m.ux*GCH.bLen*.45,cy=f.y+m.uy*GCH.bLen*.45,s=m.w*.55;
    S.ev.push({k:'gchswing',t:f,mv:'B',ax:cx+m.uy*s,ay:cy-m.ux*s,bx:cx-m.uy*s,by:cy+m.ux*s},{k:'gchcrack',t:f,x:f.x,y:f.y});
    if(gchLane(e,m.fx,m.fy,m.tx,m.ty,m.w)){gchHit(S,f,e,GCH.b,m.ux,m.uy,.8,'B');if(e.hp<=0)return}}
  if(o.mt>m.warn+.45)gchEnd(S,f,o)}
function gchC(S,f,e,o,m){for(const b of m.beats){if(!b.warned&&o.mt>b.at-GCH.cWarn){b.warned=true;gchWarn(o,b.ax,b.ay,b.bx,b.by,b.w,GCH.cWarn)}
    if(!b.done&&o.mt>=b.at){b.done=true;f.x=b.bx;f.y=b.by;S.ev.push({k:'gchghost',t:f,i:b.i,ax:b.ax,ay:b.ay,bx:b.bx,by:b.by,w:b.w});
      if(gchLane(e,b.ax,b.ay,b.bx,b.by,b.w)){const L=Math.hypot(b.bx-b.ax,b.by-b.ay)||1;gchHit(S,f,e,b.dmg,(b.bx-b.ax)/L,(b.by-b.ay)/L,GCH.cKb[b.i],'C'+b.i);if(e.hp<=0)return}}}
  if(o.mt>=GCH.cBack){S.ev.push({k:'gchback',t:f,x:f.x,y:f.y});gchEnd(S,f,o)}}
function gchD(S,f,e,o,m){if(o.mt>=GCH.dWarn&&!m.done){m.done=true;o.tgs=[];S.ev.push({k:'gchclick',t:f,cuts:m.cuts});
    if(gchLane(e,m.ax,m.ay,m.bx,m.by,m.w)){gchHit(S,f,e,GCH.d,0,0,0,'D');if(e.hp<=0)return}else S.ev.push({k:'gchmiss',t:f})}
  if(o.mt>GCH.dEnd)gchEnd(S,f,o,1)}
function gchE(S,f,e,o,m){if(o.mt<m.warn)return;if(o.tgs.length){o.tgs=[];S.ev.push({k:'gchleap',t:f,side:m.side})}
  const k=clamp((o.mt-m.warn)/GCH.eFly,0,1);f.x=m.fx+(m.tx-m.fx)*k;f.y=m.fy+(m.ty-m.fy)*k;
  if(k>.45&&k<.8&&!m.hits&&e.hp>0&&Math.hypot(e.x-f.x,e.y-f.y)<e.R+GCH.eR){m.hits=m.hit=true;gchHit(S,f,e,GCH.e,m.ux*.4,1,1,'E');if(e.hp<=0)return}
  if(k>=1&&!m.done){m.done=true;S.ev.push({k:'gchland',t:f,x:f.x,y:f.y})}
  if(k>=1&&o.mt>m.warn+GCH.eFly+(m.hit?.3:.45))gchEnd(S,f,o)}
function gchSum(S,f,e,dt){const o=f.o;if(S.over>=0||f.hp<=0)return;o.clock+=dt;o.whip=Math.max(0,o.whip-dt);o.cdC=Math.max(0,o.cdC-dt);   // tick_summons: chạy cả khi bị choáng
  const h=f.hp/f.maxhp,t=o.clock>=12||h<=.35?3:o.clock>=6||h<=.7?2:1;if(t>o.tier){o.tier=t;S.ev.push({k:'gchtier',t:f,lv:t})}
  for(const w of o.tgs)w.t+=dt;
  if(o.out){f.hit=Math.max(f.hit,.05);if(S.t>=K.maxT-1e-6){o.out=false;f.R=ORIG.gch.R}}            // biến mất: không có đòn va chạm; hết giờ thì hiện lại
  if(f.poison>0)f.hp+=f.pdps*dt*GCH.armor;                                                          // giáp cũng giảm độc
  if(!o.mv&&o.whip<=0&&e.hp>0){const d=Math.hypot(e.x-f.x,e.y-f.y);if(d<=f.R+e.R+.5){o.whip=GCH.whipEvery;S.ev.push({k:'gchwhip',t:f});gchHit(S,f,e,GCH.whip,(e.x-f.x)/(d||1),(e.y-f.y)/(d||1),1.4,'whip','whip')}}}   // on_bump
function gchTick(S,f,e,dt,o){if(!o.mv){f.hold=false;o.cd-=dt;if(o.cd<=0&&e.hp>0){gchCast(S,f,e,o,gchChoose(S,o,Math.hypot(e.x-f.x,e.y-f.y)));f.hold=true}return}
  o.mt+=dt;f.hold=true;const m=o.mv;if(m.k==='A')gchA(S,f,e,o,m);else if(m.k==='B')gchB(S,f,e,o,m);else if(m.k==='C')gchC(S,f,e,o,m);else if(m.k==='D')gchD(S,f,e,o,m);else gchE(S,f,e,o,m)}
"""

DISPATCH = "if(o.k==='gch')return gchTick(S,f,e,dt,o);\n  "
SUM = "if(f.o.k==='gch')gchSum(S,f,e,dt);"
STUN = "if(f.o.k==='gch'&&f.o.mv)gchEnd(S,f,f.o,.4);"
WORKER = ("const GCH=${JSON.stringify(GCH)},gchSeg=${gchSeg},gchLane=${gchLane},gchBox=${gchBox},gchWarn=${gchWarn};${gchKnock};${gchHit};${gchEnd};"
          "${gchChoose};${gchCast};${gchA};${gchB};${gchC};${gchD};${gchE};${gchSum};${gchTick};")
PRE = (" {id:'gch',name:'Giga Cheems',src:'assets/cats/giga_cheems/000.png',cfg:{orig:'gch',hp:0,dmg:0,spd:0,skills:[]},risk:'high',\n"
       "  blurb:'Hợp thể Giga Cat + Samurai Cheems: 2.200 máu, thân Giga dạng 4 nhận ít hơn 25% sát thương, kiếm cũ của Cheems luôn bốc lửa. "
       "Mỗi thế hiện đường đỏ trước: Nhất Thiểm (lướt chém 336, hất văng), Trảm Ngang (vung hai tay 312, nứt sàn), Bánh Xe Lửa (lộn qua đầu đối thủ bổ xuống 360). "
       "Tầng II: Tam Ảnh, biến mất hoá ba ảo ảnh lao chém xuyên qua đối thủ. Tầng III: Đoạn Không, màn đen trắng, cạch, mọi vết cắt bung (552). Chạm người là xoay quất kiếm (108).'},\n ")

# ---------------------------------------------------------------- index.html: picture and sound ---------------------
FRAMES = "loadFrames('gch','giga_cheems');"
STICKER = ("if(o.k==='gch'){const fc=V.gchFace||(V.gchFace=[-1,-1]);if(o.mv)fc[i]=Math.cos(o.mv.ang)>0?1:-1;const n=gchFrame(o);"
           "return fc[i]>0?gchMir(F)[n]:F.st[n]}            // tra kiếm / giơ kiếm (đường đỏ) / chém; quay mặt về phía thế đang chém\n  ")
SOUNDS = "gch_charge_a:'gch_charge_a.wav',"
EVENTS = r"""else if(e.k==='gchcast'){sfx(e.mv==='A'?'gch_charge_a':e.mv==='C'?'sam_charge_c':e.mv==='D'?'sam_charge_d':'sam_charge_b',-5);V.fx.push({k:'ring',x:f.x,y:f.y,t:0,ttl:.3,r:60,w:5,c:'255,190,100'});
    if(e.mv==='C'){V.trauma=Math.min(1,V.trauma+.25);GL&&(GL.emit('sparkle',{x:f.x,y:f.y,r:60,n:22,speed:300,col:[2.2,1,.35]}),GL.emit('puff',{x:f.x,y:f.y}))}}
  else if(e.k==='gchswing'){gchRel(-2);V.sq[i]=-.18;const B=e.mv==='B';gchAdd(S,i,{ax:e.ax,ay:e.ay,bx:e.bx,by:e.by,w:B?30:24,bow:B?-22:18,ttl:B?.5:.45});V.trauma=Math.min(1,V.trauma+(B?.35:.2));GL&&GL.emit('dash',{x:e.ax,y:e.ay})}
  else if(e.k==='gchcrack'){gchAdd(S,i,{crack:1,x:e.x,y:e.y,ttl:.8});V.fx.push({k:'puff',x:e.x,y:e.y+11,t:0,ttl:.45});GL&&GL.emit('puff',{x:e.x,y:e.y+11})}
  else if(e.k==='gchghost'){gchRel(-1);gchAdd(S,i,{ax:e.ax,ay:e.ay,bx:e.bx,by:e.by,w:24*[1,1.1,1.6][e.i],bow:e.i%2?-18:18,ttl:.55});gchAdd(S,i,{dash:1,ax:e.ax,ay:e.ay,bx:e.bx,by:e.by,ttl:.3});
    V.trauma=Math.min(1,V.trauma+.15+.1*e.i);GL&&GL.emit('dash',{x:e.ax,y:e.ay})}
  else if(e.k==='gchback'){V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.35,r:70,w:6,c:'255,215,140'});GL&&(GL.emit('sparkle',{x:e.x,y:e.y,r:70,n:26,speed:320,col:[2.2,1.1,.4]}),GL.emit('puff',{x:e.x,y:e.y}))}
  else if(e.k==='gchclick'){sfx('sam_sheath',0);V.white=.5;V.trauma=Math.min(1,V.trauma+.8);V.freeze=Math.max(V.freeze,.1);V.fx.push({k:'num',x:f.x,y:f.y-f.R-50,txt:'CẠCH',t:0,ttl:1.1,c:'#ffffff',s:1.6});
    for(const c of e.cuts){const dx=Math.cos(c.a)*26,dy=Math.sin(c.a)*26;gchAdd(S,i,{ax:c.x-dx,ay:c.y-dy,bx:c.x+dx,by:c.y+dy,w:14,bow:12,ttl:.6})}GL&&GL.emit('roar',{x:f.x,y:f.y})}
  else if(e.k==='gchhit'){const heavy=['D','E','C2','A'].includes(e.kind);if(heavy)sfx('sam_finish_hit',-1);else{V.gchC=((V.gchC||0)%3)+1;sfx('sam_contact_0'+V.gchC,-1)}
    V.trauma=Math.min(1,V.trauma+(heavy?.6:.35));V.freeze=Math.max(V.freeze,heavy?.1:.06);V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.3,r:heavy?90:60,w:7,c:'255,200,120'});GL&&GL.emit('hit',{x:e.x,y:e.y,big:true,kind:'sword'})}
  else if(e.k==='gchland'){V.fx.push({k:'ring',x:e.x,y:e.y+24,t:0,ttl:.35,r:70,w:6,c:'255,205,130'});V.trauma=Math.min(1,V.trauma+.35);
    for(const s of[1,-1])gchAdd(S,i,{ax:e.x-30,ay:e.y,bx:e.x+30,by:e.y,w:18,bow:30*s,ttl:.6});GL&&GL.emit('puff',{x:e.x,y:e.y+24})}
  else if(e.k==='gchwhip'||e.k==='gchleap'){gchRel(-2);V.spin[i]=.32;if(e.k==='gchwhip'){const r=f.R*1.25;for(const s of[1,-1])gchAdd(S,i,{ax:f.x-r,ay:f.y,bx:f.x+r,by:f.y,w:12,bow:r*s,ttl:.3})}}
  else if(e.k==='gchtier'){sfx('sam_tier_'+e.lv,-3);V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:e.lv===2?'TẦNG II':'TẦNG III',t:0,ttl:1.2,c:'#ffd9a0',s:1.4},{k:'ring',x:f.x,y:f.y,t:0,ttl:.4,r:f.R+46,w:6,c:'255,200,120'});GL&&GL.emit('sparkle',{x:f.x,y:f.y,r:f.R+60,col:[2,1,.4]})}
  else if(e.k==='gchmiss')sfx('sam_miss',-4);
  else if(e.k==='gchend'){if(e.mv!=='D')sfx('sam_sheath',-4)}            // tra kiếm vào bao (Đoạn Không đã cạch lúc bung vết cắt)
  """
FX = "if(o.k==='gch')gchFx(S,f,o,tele);\n    "
DRAWFN = r"""// Giga Cheems (phần nhìn, chỉ đọc trạng thái mô phỏng): vệt lửa của mỗi nhát chém (đuôi than hồng -> đỏ -> cam -> vàng -> đầu trắng, như
// giga_cheems_view.gd), vết cắt treo và màn đen trắng của Đoạn Không, ảo ảnh lao của Tam Ảnh, lửa bốc trên lưỡi kiếm, nứt sàn.
const gchFrame=o=>{const m=o.mv;return!m?0:m.k==='D'?(m.done?0:1):(o.tgs.length||o.mt<m.warn)?1:2};
function gchMir(F){return F.mir||(F.mir=F.st.map(s=>{const c=canvasOf(s.w,s.h),g=c.getContext('2d');g.translate(s.w,0);g.scale(-1,1);g.drawImage(s.c,0,0);return{c,white:c,w:s.w,h:s.h}}))}
function gchRel(db){V.gchR=((V.gchR||0)%3)+1;sfx('sam_release_fire_0'+V.gchR,db)}
function gchList(S,i){if(V.gchS!==S){V.gchS=S;V.gchL=[[],[]]}return V.gchL[i]=V.gchL[i].filter(c=>V.t-c.t0<c.ttl)}
function gchAdd(S,i,c){gchList(S,i).push({t0:V.t,seed:Math.random()*60,bow:0,ink:0,...c})}
function gchView(S,f,o,i){const L=gchList(S,i),m=o.mv,F=FR.gch,cuts=[],dashes=[];
  for(const c of L){const a=V.t-c.t0;if(c.crack)continue;
    if(c.dash){if(F&&a<.3){const u=Math.min(1,a/.13);dashes.push({x:c.ax+(c.bx-c.ax)*u,y:c.ay+(c.by-c.ay)*u,h:ORIG.gch.R*2.75,a:1-a/.3,st:(c.bx>c.ax?gchMir(F):F.st)[2]})}continue}
    cuts.push({...c,head:Math.min(1,a/.1),fade:1-clamp((a-c.ttl*.4)/(c.ttl*.6),0,1)})}
  if(m&&m.k==='D'&&!m.done)for(const c of m.cuts){const dx=Math.cos(c.a)*26,dy=Math.sin(c.a)*26;cuts.push({ax:c.x-dx,ay:c.y-dy,bx:c.x+dx,by:c.y+dy,w:4,bow:12,ink:1,head:clamp(o.mt/.5,0,1),fade:1,seed:c.a*9})}
  const bw=m&&m.k==='D'?(o.mt<GCH.dWarn?clamp((o.mt-.85)/.25,0,1):clamp(1-(o.mt-GCH.dWarn)/.5,0,1)):0;
  let ember=null;const n=gchFrame(o);
  if(n>0&&f.R>0&&f.hp>0&&F&&F.meta.blade){const b=F.meta.blade[n],[cw,ch]=F.meta.cell,h=f.R*2.75,w=h*cw/ch,mx=(V.gchFace||[-1,-1])[i]>0?u=>1-u:u=>u;
    ember=[f.x+(mx(b[0])-.5)*w,f.y+(b[1]-.5)*h,f.x+(mx(b[2])-.5)*w,f.y+(b[3]-.5)*h]}
  return{L,cuts,dashes,bw,ember}}
function gchFx(S,f,o,tele){const i=S.f.indexOf(f),v=gchView(S,f,o,i);
  for(const w of o.tgs)if(w.t<w.secs)tele.push({kind:'beam',x:w.ax,y:w.ay,ang:Math.atan2(w.by-w.ay,w.bx-w.ax),len:Math.hypot(w.bx-w.ax,w.by-w.ay),w:w.w,prog:clamp(w.t/w.secs,0,1),col:[2,.5,.25]});
  GL.gchSet(i,{cuts:v.cuts,bw:v.bw,ember:v.ember,dash:v.dashes[0]||null})}
function gchCurve(g,c){const dx=c.bx-c.ax,dy=c.by-c.ay,L=Math.hypot(dx,dy)||1,nx=-dy/L,ny=dx/L;g.beginPath();
  for(let k=0;k<=20;k++){const u=k/20*c.head,s=Math.sin(Math.PI*u);g.lineTo(c.ax+dx*u+nx*c.bow*s,c.ay+dy*u+ny*c.bow*s)}}
function gchDraw(g,f,o,gl,S){const i=S.f.indexOf(f),v=gchView(S,f,o,i);if(gl)return;            // three.js vẽ phần này trong stage3d.js
  for(const w of o.tgs)if(w.t<w.secs){const p=clamp(w.t/w.secs,0,1),z={kind:'beam',x:w.ax,y:w.ay,ang:Math.atan2(w.by-w.ay,w.bx-w.ax),len:Math.hypot(w.bx-w.ax,w.by-w.ay),w:w.w};g.save();
    samZone(g,z,1);g.fillStyle=`rgba(255,80,50,${.12+.16*p})`;g.fill();g.lineWidth=2.5;g.setLineDash([7,6]);g.strokeStyle='rgba(255,80,50,.9)';g.stroke();g.setLineDash([]);samZone(g,z,p);g.fillStyle=`rgba(255,80,50,${.16+.2*p})`;g.fill();g.restore()}
  for(const c of v.L)if(c.crack){const a=1-(V.t-c.t0)/c.ttl;g.save();g.strokeStyle=`rgba(40,25,20,${.8*a})`;g.lineWidth=2;g.beginPath();
    for(let k=0;k<5;k++){let x=c.x,y=c.y+11;const an=k*1.26+c.seed;g.moveTo(x,y);for(let s=0;s<3;s++){x+=Math.cos(an+Math.sin(s*7+c.seed)*.6)*9;y+=Math.sin(an+Math.sin(s*5+c.seed)*.6)*4;g.lineTo(x,y)}}g.stroke();g.restore()}
  for(const d of v.dashes)put(g,d.st,d.x,d.y,d.h,{a:d.a*.5});
  g.save();g.lineCap='round';g.lineJoin='round';
  for(const c of v.cuts){gchCurve(g,c);if(c.ink){g.strokeStyle=`rgba(18,10,14,${.85*c.fade})`;g.lineWidth=c.w;g.stroke();continue}
    g.strokeStyle=`rgba(188,53,40,${.55*c.fade})`;g.lineWidth=c.w;g.stroke();g.strokeStyle=`rgba(255,104,33,${.8*c.fade})`;g.lineWidth=c.w*.6;g.stroke();g.strokeStyle=`rgba(255,244,182,${c.fade})`;g.lineWidth=c.w*.22;g.stroke()}
  if(v.ember){const[x1,y1,x2,y2]=v.ember;g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.strokeStyle='rgba(255,120,30,.45)';g.lineWidth=6;g.stroke();g.strokeStyle='rgba(255,230,160,.9)';g.lineWidth=1.6;g.stroke();
    for(let k=0;k<3;k++){const u=Math.random();g.fillStyle=`rgba(255,${120+Math.random()*100|0},40,.8)`;g.beginPath();g.arc(x1+(x2-x1)*u+(Math.random()-.5)*4,y1+(y2-y1)*u-Math.random()*8,1.2+Math.random()*1.5,0,TAU);g.fill()}}
  g.restore();
  if(v.bw>.01){g.save();g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='saturation';g.fillStyle=`rgba(128,128,128,${v.bw})`;g.fillRect(0,0,796,796);
    g.globalCompositeOperation='source-over';g.fillStyle=`rgba(0,0,0,${.18*v.bw})`;g.fillRect(0,0,796,796);g.restore()}}
"""
DRAW = "if(o&&o.k==='gch')gchDraw(g,f,o,gl,S);\n    "

# ---------------------------------------------------------------- src/stage3d.js ------------------------------------
SHADERS = r"""// Giga Cheems: vệt lửa của nhát chém. uv.x dọc theo nhát chém (0 = đuôi, uHead = đầu đang chạy), đường giữa cong theo sin; ngọn lửa liếm ra
// phía ngoài cung. uInk = 1: vết cắt rỗng màu mực treo trong màn đen trắng của Đoạn Không.
const FIRECUT = `uniform float uHead,uFade,uBow,uThick,uInk,uTime,uSeed;varying vec2 vUv;
float h1(float n){return fract(sin(n)*43758.5);}float n1(float x){float i=floor(x),f=fract(x);return mix(h1(i),h1(i+1.),f*f*(3.-2.*f));}
vec3 ramp(float u){vec3 a=vec3(.34,.25,.29),b=vec3(.74,.21,.16),c=vec3(1.,.41,.13),d=vec3(1.,.72,.24),e=vec3(1.,.96,.71);
  return u<.25?mix(a,b,u*4.):u<.5?mix(b,c,u*4.-1.):u<.75?mix(c,d,u*4.-2.):mix(d,e,u*4.-3.);}
void main(){float x=vUv.x;if(x>uHead)discard;float s=sin(3.14159*x),dy=vUv.y-(.5+uBow*s),th=uThick*(.2+.8*pow(max(s,0.),.5));
  float outer=dy*sign(uBow+1e-5),fl=n1(x*14.+uSeed-uTime*9.)*.8+n1(x*31.+uSeed*2.-uTime*14.)*.5,edge=th*(1.+(outer>0.?fl*1.6:fl*.2));
  float d=abs(dy)/max(edge,1e-4);if(d>1.)discard;float u=clamp(x/max(uHead,.001),0.,1.);
  if(uInk>.5){gl_FragColor=vec4(lin(vec3(.06,.04,.05)),smoothstep(1.,.6,d)*uFade*.85);return;}
  vec3 col=lin(ramp(u))*(1.3+u*1.2)+vec3(1.6,1.5,1.2)*smoothstep(.35,0.,d)*u;
  gl_FragColor=vec4(col,smoothstep(1.,.5,d)*uFade*(.3+.7*u));}`;
// màn đen trắng GIGACHAD của Đoạn Không (giga_cheems_view.gd BW_SHADER): một bước hậu kỳ, chỉ bật khi đang dùng
const GCH_BW = `uniform sampler2D tDiffuse;uniform float uAmt;varying vec2 vUv;
void main(){vec4 c=texture2D(tDiffuse,vUv);float l=dot(c.rgb,vec3(.299,.587,.114));vec3 g=vec3(l)*vec3(1.02,.98,.93);
  float v=1.-smoothstep(.35,.95,distance(vUv,vec2(.5)));gl_FragColor=vec4(mix(c.rgb,g*mix(.55,1.,v),uAmt),c.a);}`;
class GchBWPass {
  constructor() { this.enabled = false; this.needsSwap = true; this.clear = false; this.renderToScreen = false; this.amt = 0; this.live = 0;
    this.mat = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, uAmt: { value: 0 } }, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: GCH_BW, depthTest: false, depthWrite: false });
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.scene = new THREE.Scene(); const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat); q.frustumCulled = false; this.scene.add(q); }
  setSize() {}
  dispose() { this.mat.dispose(); }
  render(r, write, read) { const a = this.live-- > 0 ? this.amt : 0; if (a <= .001) this.enabled = false; this.mat.uniforms.tDiffuse.value = read.texture; this.mat.uniforms.uAmt.value = a;
    r.setRenderTarget(this.renderToScreen ? null : write); r.render(this.scene, this.cam); }
}
"""
CTOR = r"""// Giga Cheems: vệt lửa nhát chém, ảo ảnh lao (Tam Ảnh), màn đen trắng (Đoạn Không)
    this.gchCutM = [...Array(16)].map(() => { const m = mesh(flat(FIRECUT, { uHead: { value: 1 }, uFade: { value: 1 }, uBow: { value: 0 }, uThick: { value: .1 }, uInk: { value: 0 }, uTime: { value: 0 }, uSeed: { value: 0 } }), 36, this.gA); m.visible = false; return m; });
    this.gchGhost = [0, 1].map(() => this._cat(this.gA, 19, true)); this.gchData = [];
    this.gchBW = new GchBWPass(); this.composer.insertPass(this.gchBW, this.composer.passes.length - 1);
    """
ARENA = r"""{ const cuts = []; let bw = 0;            // Giga Cheems (dữ liệu do index.html gửi bằng gchSet trong cùng khung hình)
      [0, 1].forEach(i => { const d = this.gchData[i], gm = this.gchGhost[i]; gm.m.visible = false; if (!d || d.t !== this.t) return; cuts.push(...d.cuts); bw = Math.max(bw, d.bw || 0);
        if (d.ember) { const [x1, y1, x2, y2] = d.ember; for (let q = 0; q < 3; q++) { const u = Math.random(); this.glow.add({ x: X(x1 + (x2 - x1) * u) + rnd(-2, 2), y: Y(y1 + (y2 - y1) * u) + rnd(-2, 2), vx: rnd(-12, 12), vy: rnd(25, 60), ttl: rnd(.2, .45), size: rnd(4, 8), r: 2.2, g: rnd(.6, 1.1), b: .25, drag: 1 }); } }
        if (d.dash && d.dash.st) { const g = d.dash; this._set(gm, g.st); gm.m.visible = true; gm.m.position.set(X(g.x), Y(g.y), 0); gm.m.scale.set(g.h * g.st.w / g.st.h, g.h, 1); gm.m.rotation.z = 0;
          const u = gm.m.material.uniforms; u.uAlpha.value = g.a * .55; u.uGhost.value = 0; u.uFlash.value = 0; u.uTint.value.setRGB(.9, .35, .05); } });
      this.gchCutM.forEach((m, j) => { const c = cuts[j]; m.visible = !!c; if (!c) return; const dx = c.bx - c.ax, dy = c.by - c.ay, L = Math.hypot(dx, dy) || 1, H = Math.abs(c.bow) * 2 + c.w * 3;
        m.position.set(X((c.ax + c.bx) / 2), Y((c.ay + c.by) / 2), 0); m.rotation.z = -Math.atan2(dy, dx); m.scale.set(L, H, 1); const u = m.material.uniforms;
        u.uHead.value = c.head; u.uFade.value = c.fade; u.uBow.value = -c.bow / H; u.uThick.value = c.w / 2 / H; u.uInk.value = c.ink ? 1 : 0; u.uTime.value = this.t; u.uSeed.value = c.seed || 0; });
      this.gchBW.amt = bw; this.gchBW.live = 1; if (bw > .001) this.gchBW.enabled = true; }
    """
METHODS = "gchSet(i, d) { d.t = this.t; this.gchData[i] = d; }            // Giga Cheems: vệt chém, ảo ảnh, lửa trên kiếm, độ đen trắng của khung này\n  "

# ---------------------------------------------------------------- tools/build_cat_frames.py ---------------------------
BUILD_SOUNDS = r'''SOUNDS["gch_charge_a"] = "sfx/samurai_cheems/charge_a.wav"            # Giga Cheems: thế A rút kiếm (các tiếng khác dùng chung sam_*)


def gch_frames() -> None:
    """Giga Cheems (2026-12-01). The original draws a cut-out rig (assets/cats/giga_cheems/rig + Samurai Cheems' katana layers,
    scripts/giga_cheems_view.gd). The web game uses three pictures composed from the same layers and joints:
    0 katana sheathed at the hip (rest), 1 sword arm raised with the burning blade up (red-lane warning), 2 blade out forward (the cut).
    Joints, grip offsets and angles are the constants of giga_cheems_view.gd; the arm turns about the shoulder as one piece."""
    rig = SRC / "assets" / "cats" / "giga_cheems" / "rig"
    lay = SRC / "assets" / "cats" / "samurai_cheems" / "layers"
    padx, padb = 300, 60                       # room for the blade on either side (the picture is mirrored to face right)
    cw, chh = 572 + 2 * padx, 700 + padb
    S_J, G_J = (91, 312), (55, 598)            # shoulder and grip of the sword arm, px of the 572x700 picture
    KG, KGU, KTIP, KSC, KAX = (267, 350), (325, 370), (600, 459), 0.933, 0.316   # katana layer: grip, guard, tip, scale, own axis

    def aff(im, ang, s, piv, at):           # rotate im by ang (y down) and scale s about piv, piv lands on `at` of the canvas
        c, sn = math.cos(ang), math.sin(ang)
        data = (c / s, sn / s, piv[0] - (c * at[0] + sn * at[1]) / s, -sn / s, c / s, piv[1] - (-sn * at[0] + c * at[1]) / s)
        return im.convert("RGBA").transform((cw, chh), Image.AFFINE, data, Image.BICUBIC)

    def rot(p, ang, piv):
        c, sn = math.cos(ang), math.sin(ang)
        return (piv[0] + c * (p[0] - piv[0]) - sn * (p[1] - piv[1]), piv[1] + sn * (p[0] - piv[0]) + c * (p[1] - piv[1]))

    def katana(names):
        im = Image.new("RGBA", (680, 647), (0, 0, 0, 0))
        for n in names:
            im.alpha_composite(Image.open(lay / f"{n}.png").convert("RGBA"))
        return im

    poses = [("sheath", 0.0, 0.5, ("sheath", "grip")), ("raised", 0.6, -1.95, ("blade", "grip")), ("cut", 0.3, -2.75, ("blade", "grip"))]
    frames, blade = [], []
    S0 = (S_J[0] + padx, S_J[1])
    for name, arm, sword, parts in poses:
        im = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        for n in ("body", "arm_r_upper", "arm_r_fore", "arm_r_hand"):
            im.alpha_composite(aff(Image.open(rig / f"{n}.png"), 0.0, 1.0, (0, 0), (padx, 0)))
        for n in ("arm_l_upper", "arm_l_fore"):
            im.alpha_composite(aff(Image.open(rig / f"{n}.png"), arm, 1.0, S_J, S0))
        g = rot((G_J[0] + padx, G_J[1]), arm, S0)
        im.alpha_composite(aff(katana(parts), sword - KAX, KSC, KG, g))
        im.alpha_composite(aff(Image.open(rig / "arm_l_hand.png"), arm, 1.0, S_J, S0))     # the fist closes over the grip
        k = sword - KAX
        gu = (g[0] + KSC * (math.cos(k) * (KGU[0] - KG[0]) - math.sin(k) * (KGU[1] - KG[1])), g[1] + KSC * (math.sin(k) * (KGU[0] - KG[0]) + math.cos(k) * (KGU[1] - KG[1])))
        tp = (g[0] + KSC * (math.cos(k) * (KTIP[0] - KG[0]) - math.sin(k) * (KTIP[1] - KG[1])), g[1] + KSC * (math.sin(k) * (KTIP[0] - KG[0]) + math.cos(k) * (KTIP[1] - KG[1])))
        frames.append(sticker(im))
        sc = H / chh
        pad = (frames[-1].size[1] - H) / 2
        fw, fh = frames[-1].size
        blade.append([round((pad + p * sc) / d, 4) for p, d in ((gu[0], fw), (gu[1], fh), (tp[0], fw), (tp[1], fh))])
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (fw * 2, fh * 2), (0, 0, 0, 0))
    for n, f in enumerate(frames):
        sheet.paste(f, ((n % 2) * fw, (n // 2) * fh))
    out = ROOT / "assets" / "cats" / "giga_cheems"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "frames.webp", "WEBP", quality=92, method=6)
    (out / "frames.json").write_text(json.dumps({"cell": [fw, fh], "cols": 2, "count": 3, "idle": 0, "names": [p[0] for p in poses],
                                                 "blade": blade, "source": ["../catmeme/assets/cats/giga_cheems/rig/*.png",
                                                 "../catmeme/assets/cats/samurai_cheems/layers/{sheath,blade,grip}.png"]}, indent=1), encoding="utf-8")
    shutil.copyfile(SRC / "assets" / "cats" / "giga_cheems" / "idle" / "000.png", out / "000.png")
    print(f"giga_cheems: 3 frames, cell {fw}x{fh}")


'''
BUILD_COPIES = "gch_frames()            # Giga Cheems: three composed pictures + the roster picture\n    "


def main():
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    for anchor, code in (("/*@ORIG*/", ORIG), ("/*@CONST*/", CONST), ("/*@STATE*/", STATE), ("/*@HURT*/", HURT), ("/*@RULES*/", RULES),
                         ("/*@DISPATCH*/", DISPATCH), ("/*@SUM*/", SUM), ("/*@STUN*/", STUN), ("/*@WORKER*/", WORKER), ("/*@PRE*/", PRE),
                         ("/*@FRAMES*/", FRAMES), ("/*@STICKER*/", STICKER), ("/*@SOUNDS*/", SOUNDS), ("/*@EVENTS*/", EVENTS), ("/*@FX*/", FX),
                         ("/*@DRAWFN*/", DRAWFN), ("/*@DRAW*/", DRAW)):
        s = put(s, anchor, code)
    p.write_text(s, encoding="utf-8")
    p = ROOT / "src" / "stage3d.js"
    s = p.read_text(encoding="utf-8")
    for anchor, code in (("/*@SHADERS*/", SHADERS), ("/*@CTOR*/", CTOR), ("/*@ARENA*/", ARENA), ("/*@METHODS*/", METHODS)):
        s = put(s, anchor, code)
    p.write_text(s, encoding="utf-8")
    p = ROOT / "tools" / "build_cat_frames.py"
    s = p.read_text(encoding="utf-8")
    s = put(s, "# @SOUNDS", BUILD_SOUNDS)
    s = put(s, "# @COPIES", BUILD_COPIES)
    p.write_text(s, encoding="utf-8")
    print("Giga Cheems applied to", ROOT)


if __name__ == "__main__":
    main()
