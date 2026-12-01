"""Port Huh Cat (catmeme fighter huh_cat, scripts/skills/huh.gd) into the web game.

Inserts code immediately BEFORE the /*@NAME*/ (index.html, src/stage3d.js) and # @NAME (tools/build_cat_frames.py)
anchors; every anchor stays, so other ports can be applied after this one.

  python design/ports/huh/patch.py [repo root]
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]


def ins(s, anchor, code):
    assert s.count(anchor) == 1, (anchor, s.count(anchor))
    return s.replace(anchor, code + anchor)


# ===================================================================== index.html
ORIG = "huh:{hp:1000,speed:420*KS,R:72*1.15*KS},            // Huh Cat: fighters/huh_cat.tres\n  "

CONST = r"""// Huh Cat: scripts/skills/huh.gd (độ dài x KS). Bò và UFO chạy nhanh gấp tempo = 2,5 lần mọi thời gian ghi ở đây; Mèo Ngoài Hành Tinh chạy tốc độ thường.
const HUH={tempo:2.5,cd:1.5,cows:2,open:1,rise:.8,cowR:360*KS,hunt:1.85,carry:1.3,cowDmg:260,cowStun:.7,alt:220*KS,carryAlt:300*KS,
  ufoTime:4,beam:110*KS,lock:.5,huhDelay:.75,slow:.6,arrive:.875,lift:3,selfDmg:120,aim:.9,lw:70*KS,laserDmg:220,
  glitch:.35,behind:170*KS,zR:230*KS,zCharge:.6,zDmg:180,zLaunch:900*KS,fizzle:.6,room:900*.25*KS,vis:.45};
"""

STATE = ":k==='huh'?{k,cd:1,opened:false,casts:0,moves:0,alien:false,ev:null,holdT:0,roomAt:0}\n   "

RULES = r"""// ---- HUH CAT: GẶP NGƯỜI NGOÀI HÀNH TINH. Mở trận (giây 1) bằng UFO: tia sáng bám theo đối thủ, đứng trong ánh sáng đủ lâu là bị bắt cóc lên
// đĩa bay: sân thành phòng trong đĩa bay, Huh hoá Mèo Ngoài Hành Tinh (giữ máu) và luân phiên LASER / ZEEP GLORP tới hết trận. UFO bắt hụt thì bắt
// nhầm Huh (-120, không chết), rồi 2 con bò có cánh: vòng tím rất to dưới chỗ đối thủ đứng, hết giờ thì bò bổ nhào; ai còn trong vòng bị cắp lên
// rồi thả rơi (260). Sau 2 con bò lại là UFO. Bò và UFO không ngắm hụt (sure_hit), chỉ né được bằng cách chạy ra khỏi vòng hoặc đang Tàng hình.
// Bò, UFO, laser và zeep vẫn chạy khi Huh bị choáng (bản gốc tick_summons); chỉ việc gọi cái mới là dừng.
const huhSp=o=>o.alien?1:HUH.tempo,huhGuard=e=>e.ghost>0,huhEase=k=>1-Math.pow(1-clamp(k,0,1),3);            // huhGuard: has_contact_guard() của bản gốc ~ đang Tàng hình
function huhBegin(S,f,e,o,kind){const v={kind,t:0,ph:'',t0:0,tg:-1};o.ev=v;if(kind!=='ufo')S.ev.push({k:'huhturn',t:f});
  if(kind==='cow'){v.ph='rise';v.from=[f.x,f.y-40*KS];v.p=[...v.from];v.to=[e.x,e.y];v.alt=0;v.face=e.x>=f.x?1:-1;S.ev.push({k:'huhcow',t:f})}
  else if(kind==='ufo'){v.ph='arrive';v.p=[e.x,e.y];v.lock=0;v.fly=0;v.huh=false;S.ev.push({k:'huhufo',t:f})}
  else if(kind==='laser'){v.ph='aim';const d=Math.hypot(e.x-f.x,e.y-f.y)||1;v.dx=(e.x-f.x)/d;v.dy=(e.y-f.y)/d;o.holdT=HUH.aim/huhSp(o)+.25;S.ev.push({k:'huhcharge',t:f,alien:o.alien})}
  else{v.ph='glitch';o.holdT=(HUH.glitch+.1+HUH.zCharge)/huhSp(o)+.2;S.ev.push({k:'huhzeep',t:f})}}
function huhEnd(S,f,o){o.ev=null;o.cd=HUH.cd;if(f.hp>0&&f.stun<=0&&!o.alien)S.ev.push({k:'huhturn',t:f})}            // khách đi rồi: Huh quay đầu "huh?"
function huhTick(S,f,e,dt,o){if(e.hp<=0||o.ev)return;o.cd-=dt*huhSp(o);if(o.cd>0)return;
  if(!o.opened&&!o.alien){if(S.t<HUH.open)return;o.opened=true;return huhBegin(S,f,e,o,'ufo')}
  o.casts++;if(o.alien){o.moves++;huhBegin(S,f,e,o,o.moves%2===0?'zeep':'laser')}else if(o.casts>HUH.cows){o.casts=0;huhBegin(S,f,e,o,'ufo')}else huhBegin(S,f,e,o,'cow')}
function huhSum(S,f,e,dt){const o=f.o;if(f.stun<=0&&o.holdT>0)o.holdT-=dt;f.hold=o.holdT>0;if(S.over>=0||f.hp<=0||!o.ev)return;if(e.hp<=0)return huhEnd(S,f,o);
  const v=o.ev,d=dt*huhSp(o);v.t+=d;
  if(v.kind==='cow')huhCow(S,f,e,o,v,d);else if(v.kind==='ufo')huhUfo(S,f,e,o,v,d);else if(v.kind==='laser')huhLaser(S,f,e,o,v,d);else huhZeep(S,f,e,o,v)}
function huhCow(S,f,e,o,v,d){
  if(v.ph==='rise'){const k=huhEase(v.t/HUH.rise);v.alt=HUH.alt*k;v.p=[v.from[0]+(v.to[0]-v.from[0])*k,v.from[1]+(v.to[1]-v.from[1])*k];
    if(v.t>=HUH.rise){v.ph='hunt';v.tg=0;S.ev.push({k:'huhmoo',t:f,x:v.p[0],y:v.p[1]})}return}
  if(v.ph==='hunt'){v.tg+=d;if(v.tg>=HUH.hunt){v.ph='dive';v.t0=v.t}return}
  if(v.ph==='dive'){const k=clamp((v.t-v.t0)/.22,0,1);v.alt=HUH.alt*(1-huhEase(k));if(k<1)return;v.tg=-1;
    if(Math.hypot(e.x-v.p[0],e.y-v.p[1])<HUH.cowR+e.R*.3&&!huhGuard(e)){v.ph='carry';v.who=1;v.t0=v.t;e.stun=Math.max(e.stun,HUH.carry+.6);S.ev.push({k:'huhgotcha',t:f,x:e.x,y:e.y})}
    else{v.ph='crash';v.t0=v.t;S.ev.push({k:'huhcrash',t:f,x:v.p[0],y:v.p[1]})}return}
  if(v.ph==='carry'){const k=clamp((v.t-v.t0)/HUH.carry,0,1);v.alt=HUH.carryAlt*huhEase(k);e.x=v.p[0];e.y=v.p[1];if(k>=1){v.ph='drop';v.t0=v.t;v.dropAlt=v.alt;S.ev.push({k:'huhflap',t:f})}return}
  if(v.ph==='drop'){const k=clamp((v.t-v.t0)/.35,0,1);v.alt+=500*KS*d;e.x=v.p[0];e.y=v.p[1];if(k<1)return;v.who=0;
    S.ev.push({k:'huhdrop',t:f,x:e.x,y:e.y});hurt(S,e,HUH.cowDmg*ORIG.dm,'cow',f);if(e.hp>0)e.stun=HUH.cowStun;v.ph='leave';v.t0=v.t;v.hit=true;return}
  if(v.ph==='crash'){const k=v.t-v.t0;v.alt=Math.max(0,Math.sin(k*9)*40*KS*(1-k));if(k>=1){v.ph='leave';v.t0=v.t}return}
  v.alt+=700*KS*d;v.p[1]-=400*KS*d;if(v.t-v.t0>=.8)huhEnd(S,f,o)}
function huhUfo(S,f,e,o,v,d){
  if(v.ph==='arrive'){if(!v.huh&&v.t-v.t0>=HUH.huhDelay){v.huh=true;S.ev.push({k:'huhturn',t:f})}v.p=[e.x,e.y];v.fly+=d*(v.huh?HUH.slow:1);
    if(v.fly>=HUH.arrive){v.ph='hunt';v.t0=v.t}return}
  if(v.ph==='hunt'){v.p=[e.x,e.y];if(!huhGuard(e))v.lock+=d;else v.lock=Math.max(0,v.lock-d*2);            // sure_hit: tia luôn ở ngay trên đối thủ
    if(v.lock>=HUH.lock)huhTake(S,f,e,o,v,1);else if(v.t-v.t0>=HUH.ufoTime)huhTake(S,f,e,o,v,0);return}
  const k=clamp((v.t-v.t0)/HUH.lift,0,1),w=v.who?e:f;w.x=v.p[0];w.y=v.p[1];if(k<1)return;
  if(v.who)return huhRoom(S,f,e,o);
  const lost=Math.min(HUH.selfDmg,f.hp-1);if(lost>0)f.hp-=lost;S.ev.push({k:'huhself',t:f,amt:Math.max(0,lost)});huhEnd(S,f,o)}            // bắt nhầm Huh: trừ thẳng máu, không nhân 1,2, không bao giờ hạ gục
function huhTake(S,f,e,o,v,enemy){v.ph='lift';v.who=enemy;v.t0=v.t;const w=enemy?e:f;v.p=[w.x,w.y];w.stun=Math.max(w.stun,HUH.lift/huhSp(o)+.3);S.ev.push({k:'huhtake',t:f,enemy})}
function huhRoom(S,f,e,o){e.x=K.W/2;e.y=K.H/2+HUH.room;f.x=K.W/2;f.y=K.H/2-HUH.room;e.stun=.6;o.alien=true;o.casts=0;o.roomAt=S.t;S.ev.push({k:'huhroom',t:f});huhEnd(S,f,o)}
function huhLaser(S,f,e,o,v,d){
  if(v.ph==='aim'){if(v.t<HUH.aim*.65){const q=Math.hypot(e.x-f.x,e.y-f.y)||1;v.dx=(e.x-f.x)/q;v.dy=(e.y-f.y)/q}else if(v.tg<0){v.tg=0;S.ev.push({k:'huhlock',t:f})}            // khoá đường ở 65% thời gian ngắm
    if(v.tg>=0)v.tg+=d;if(v.t<HUH.aim)return;v.tg=-1;v.ph='fire';v.t0=v.t;
    const rx=e.x-f.x,ry=e.y-f.y;if(rx*v.dx+ry*v.dy>0&&Math.abs(rx*v.dy-ry*v.dx)<HUH.lw+e.R*.5){S.ev.push({k:'huhfire',t:f,hit:true,x:e.x,y:e.y});hurt(S,e,HUH.laserDmg*ORIG.dm,'laser',f);
      if(e.hp>0&&!huhGuard(e)){e.stun=Math.max(e.stun,.3);e.kb=.4;e.vx=v.dx;e.vy=v.dy}}
    else{S.ev.push({k:'huhfire',t:f,hit:false});if(e.hp>0)whiff(S,f)}return}
  if(v.t-v.t0>=.45)huhEnd(S,f,o)}
function huhZeep(S,f,e,o,v){
  if(v.ph==='glitch'){if(v.t>=HUH.glitch){v.ph='gone';v.from=[f.x,f.y];S.ev.push({k:'huhgone',t:f,x:f.x,y:f.y})}return}
  if(v.ph==='gone'){if(v.t<HUH.glitch+.1)return;let ax=e.x-f.x,ay=e.y-f.y;const q=Math.hypot(ax,ay);if(q>0){ax/=q;ay/=q}else{ax=1;ay=0}
    f.x=clamp(e.x+ax*HUH.behind,f.R,K.W-f.R);f.y=clamp(e.y+ay*HUH.behind,f.R,K.H-f.R);v.ph='charge';v.t0=v.t;S.ev.push({k:'huhblink',t:f,x:f.x,y:f.y});return}
  if(v.t-v.t0<HUH.zCharge)return;const q=Math.hypot(e.x-f.x,e.y-f.y),hit=q<HUH.zR+e.R*.5&&!huhGuard(e);S.ev.push({k:'huhglorp',t:f,hit,x:f.x,y:f.y});
  if(!hit){f.stun=Math.max(f.stun,HUH.fizzle);return huhEnd(S,f,o)}            // GLORP không trúng ai: tự choáng
  hurt(S,e,HUH.zDmg*ORIG.dm,'glorp',f);if(e.hp>0&&q>0){const px=(e.x-f.x)/q,py=(e.y-f.y)/q;launch(e,px,py,HUH.zLaunch,.8,3);e.kb=.4*1.2;e.vx=px;e.vy=py}huhEnd(S,f,o)}
"""

DISPATCH = "if(o.k==='huh')return huhTick(S,f,e,dt,o);\n  "
SUM = "if(f.o.k==='huh')huhSum(S,f,e,dt);"
WORKER = ("const HUH=${JSON.stringify(HUH)},huhSp=${huhSp},huhGuard=${huhGuard},huhEase=${huhEase};"
          "${huhBegin};${huhEnd};${huhTick};${huhSum};${huhCow};${huhUfo};${huhTake};${huhRoom};${huhLaser};${huhZeep};")

PRE = (" {id:'huh',name:'Huh Cat',src:'assets/cats/huh_cat/000.png',cfg:{orig:'huh',hp:0,dmg:0,spd:0,skills:[]},risk:'high',\n"
       "  blurb:'Gặp người ngoài hành tinh: mở trận bằng UFO, tia sáng bám theo đối thủ, đứng trong ánh sáng là bị bắt cóc lên đĩa bay. "
       "Trong đĩa bay Huh hoá Mèo Ngoài Hành Tinh (giữ nguyên máu), luân phiên LASER (ngắm rồi khoá đường, né được, 264 máu) và ZEEP GLORP "
       "(hiện ra sau lưng đối thủ, vòng nổ 216 máu, hụt thì tự choáng). UFO bắt hụt thì bắt nhầm Huh (-120 máu), rồi Huh gọi bò có cánh: "
       "vòng tím rất to, hết giờ bò bổ nhào, ai còn trong vòng bị cắp lên rồi thả rơi (312 máu).'},\n").replace(" {id:'huh'", "{id:'huh'", 1)
# the anchor line is " /*@PRE*/": the entry goes after that leading space and the anchor gets a fresh one
PRE = PRE + " "

FRAMES = "loadFrames('huh','huh_cat');loadFrames('huhalien','alien_cat');"
STICKER = "if(o.k==='huh')return huhSticker(i,f,o,F);\n  "
SOUNDS = ("huh_flap:'huh_flap.wav',huh_laser:'huh_laser.wav',huh_charge:'huh_charge.wav',huh_gnarp:'huh_gnarp.wav',huh_zeep:'huh_zeep.wav',"
          "huh_glorp:'huh_glorp.wav',huh_zeepglorp:'huh_zeepglorp.wav',huh_hum:'huh_hum.wav',huh_boing:'huh_boing.wav',huh_trombone:'huh_trombone.wav',huh_tick:'huh_tick.wav',")

EVENTS = r"""else if(e.k==='huhturn'){(V.huhT||(V.huhT=[null,null]))[i]=V.t}            // Huh quay đầu (khung 7..17); tiếng "huh?" của bản gốc chưa chép (chưa rõ nguồn)
  else if(e.k==='huhcow')sfx('huh_flap',-4);
  else if(e.k==='huhmoo')V.fx.push({k:'num',x:e.x,y:e.y-104*KS,txt:'MOO!',t:0,ttl:1,c:'#ffd6f5',s:1.3});
  else if(e.k==='huhgotcha'){sfx('impact_mid',-2);V.fx.push({k:'num',x:e.x,y:e.y-60,txt:'GOTCHA!',t:0,ttl:1,c:'#ffe66b',s:1.4});V.trauma=Math.min(1,V.trauma+.35);GL&&GL.emit('hit',{x:e.x,y:e.y,big:true,kind:'roar'})}
  else if(e.k==='huhcrash'){sfx('huh_boing',-2);V.fx.push({k:'num',x:e.x,y:e.y-68,txt:'MOO?',t:0,ttl:1,c:'#ffd6f5',s:1.3});V.trauma=Math.min(1,V.trauma+.3);GL&&GL.emit('puff',{x:e.x,y:e.y})}
  else if(e.k==='huhflap')sfx('huh_flap',-2);
  else if(e.k==='huhdrop'){sfx('impact_heavy',0);V.freeze=Math.max(V.freeze,.08);V.trauma=Math.min(1,V.trauma+.6);V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.4,r:90,w:8,c:'255,255,255'});if(GL){GL.emit('hit',{x:e.x,y:e.y,big:true,kind:'roar'});GL.emit('puff',{x:e.x,y:e.y})}}
  else if(e.k==='huhufo'){sfx('huh_laser',-6);sfx('huh_hum',-9);V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:'UFO!',t:0,ttl:1.2,c:'#8cffa0',s:1.5})}
  else if(e.k==='huhtake'){sfx('huh_laser',-2);if(e.enemy){const w=S.f[1-i];V.fx.push({k:'num',x:w.x,y:w.y-60,txt:'ABDUCTED!',t:0,ttl:1.3,c:'#8cffa0',s:1.4})}}
  else if(e.k==='huhself'){sfx('impact_heavy',0);sfx('huh_trombone',-4);V.trauma=Math.min(1,V.trauma+.6);V.flash[i]=.13;if(e.amt>0)V.fx.push({k:'num',x:f.x+44,y:f.y-f.R-25,txt:'-'+Math.round(e.amt),t:0,ttl:1.1,c:'#ff5a33',s:1.5});GL&&GL.emit('puff',{x:f.x,y:f.y})}
  else if(e.k==='huhroom'){sfx('huh_laser',0);sfx('huh_zeepglorp',0);V.white=.8;V.trauma=Math.min(1,V.trauma+.6);V.fx.push({k:'num',x:f.x,y:f.y-68,txt:'ZEEP GLORP!',t:0,ttl:1.4,c:'#8cffb3',s:1.5});GL&&GL.emit('sparkle',{x:f.x,y:f.y,r:f.R+70,col:[.6,2,.9]})}
  else if(e.k==='huhcharge'){sfx('huh_charge',-6);if(e.alien)sfx('huh_gnarp',-2)}
  else if(e.k==='huhlock')sfx('huh_tick',-2);
  else if(e.k==='huhfire'){sfx('huh_laser',0);V.trauma=Math.min(1,V.trauma+.35);if(e.hit&&GL)GL.emit('sparkle',{x:e.x,y:e.y,n:24,speed:280,r:60,col:[.6,2,.9]})}
  else if(e.k==='huhzeep'){sfx('huh_zeep',-1);V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:'ZEEP!',t:0,ttl:1,c:'#8cffb3',s:1.4})}
  else if(e.k==='huhgone'){GL&&GL.emit('sparkle',{x:e.x,y:e.y,n:26,speed:280,r:50,col:[.6,2,.9]})}
  else if(e.k==='huhblink'){sfx('huh_laser',-6);V.trauma=Math.min(1,V.trauma+.2);GL&&GL.emit('sparkle',{x:e.x,y:e.y,n:26,speed:320,r:80,col:[.6,2,.9]})}
  else if(e.k==='huhglorp'){sfx('boom',-2);sfx('huh_glorp',0);V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.45,r:HUH.zR+20,w:10,c:'140,255,180'});
    if(e.hit){V.trauma=Math.min(1,V.trauma+.75);V.freeze=Math.max(V.freeze,.1);V.white=Math.max(V.white,.3)}else V.trauma=Math.min(1,V.trauma+.25);
    if(GL){GL.emit('sparkle',{x:e.x,y:e.y,n:50,speed:520,r:HUH.zR+30,col:[.6,2,.9]});GL.emit('roar',{x:e.x,y:e.y})}}
  """

FX = "if(o.k==='huh')huhFx(S,f,o,tele);\n    "

DRAWFN = r"""// Huh Cat: phần nhìn (đọc trạng thái mô phỏng, không ghi ngược lại). three.js vẽ bò, UFO, tia kéo, phòng trong đĩa bay, laser (stage3d.js _huh);
// bản 2D (?gl=0) vẽ bằng canvas trong huhDraw. Bò và UFO là emoji 3D Fluent của Microsoft (MIT), chép từ dự án gốc.
const HUH_IMG={cow:new Image(),ufo:new Image()};HUH_IMG.cow.src='assets/cats/huh_cat/cow.png';HUH_IMG.ufo.src='assets/cats/huh_cat/ufo.png';
function huhSticker(i,f,o,F){const v=o.ev;
  if(o.alien){const A=FR.huhalien;if(!A)return F.st[0];const c=n=>A.st[clamp(Math.floor(n),0,A.st.length-1)];            // Mèo Ngoài Hành Tinh: gồng 0..4, ra đòn 5..9, thu 10..14
    if(v&&v.kind==='laser')return v.ph==='aim'?c(clamp(v.t/HUH.aim,0,1)*4.99):c(5+(v.t-v.t0)/.45*9.99);
    if(v&&v.kind==='zeep')return v.ph==='charge'?c(clamp((v.t-v.t0)/HUH.zCharge,0,1)*4.99):c(0);return A.st[0]}
  const T=V.huhT&&V.huhT[i]!=null?V.t-V.huhT[i]:9;return F.st[T>=0&&T<.7?clamp(7+Math.floor(T/.7*11),7,17):0]}            // quay đầu "huh?": khung 7..17
function huhSaucer(f,v){if(!V.huhSide||V.huhSide.v!==v)V.huhSide={v,s:v.p[0]>=f.x?1:-1};const s=V.huhSide.s;            // đĩa bay treo trên tia, né khỏi mặt Huh (bản gốc _saucer_at)
  let x=v.p[0]+Math.sin(V.t*3)*12*KS,y=v.p[1]-330*KS;if(Math.abs(y-(f.y-f.R*.8))<230*KS){const need=270*KS-Math.abs(x-f.x);if(need>0)x+=need*s}
  x=clamp(x,54,306);y=Math.max(y,34);
  if(v.ph==='arrive'){const k=huhEase(v.fly/HUH.arrive),sx=s>0?330:30,sy=14;return{x:sx+(x-sx)*k,y:sy+(y-sy)*k,bank:-s*.45*(1-k)}}return{x,y,bank:0}}
function huhFx(S,f,o,tele){if(!GL)return;const i=S.f.indexOf(f),v=o.ev,out={i,room:o.alien?clamp((S.t-o.roomAt)*2,0,1):0};
  if(v&&v.kind==='cow'){
    if(v.ph==='hunt'||v.ph==='dive')tele.push({kind:'circle',x:v.p[0],y:v.p[1],r:HUH.cowR,prog:v.ph==='dive'?1:clamp(v.tg/HUH.hunt,0,1),col:[1.2,.8,2],lock:v.ph==='dive'});
    out.cow={x:v.p[0],y:v.p[1],alt:v.alt,face:v.face,ph:v.ph,rise:v.ph==='rise'?huhEase(v.t/HUH.rise):-1,flap:Math.sin(V.t*(v.ph==='carry'?26:16))};
    if(v.ph==='carry')out.lift={i:1-i,dx:Math.sin(V.t*22)*10*KS,dy:-v.alt*HUH.vis,rot:0};
    else if(v.ph==='drop'){const k=clamp((v.t-v.t0)/.35,0,1);out.lift={i:1-i,dx:0,dy:-v.dropAlt*HUH.vis*(1-k*k),rot:0}}}
  if(v&&v.kind==='ufo'){const s=huhSaucer(f,v),lock=v.ph==='hunt'?clamp(v.lock/HUH.lock,0,1):1;
    if(v.ph==='hunt')tele.push({kind:'circle',x:v.p[0],y:v.p[1],r:HUH.beam,prog:lock,col:[.6,2,.75]});
    out.ufo={x:s.x,y:s.y,bank:s.bank,gx:v.p[0],gy:v.p[1],beam:v.ph!=='arrive',on:(.35+.65*lock)*(.93+.07*Math.sin(V.t*37))};
    if(v.ph==='lift'){const k=clamp((v.t-v.t0)/HUH.lift,0,1);
      if(v.who){const r=k*k*(3-2*k);out.lift={i:1-i,dx:(s.x-v.p[0])*r+Math.sin(V.t*3)*14*KS*k,dy:-330*KS*r,rot:Math.sin(V.t*2.4)*.22*k}}
      else out.lift={i,dx:Math.sin(V.t*20)*14*KS*Math.sin(k*Math.PI),dy:-220*KS*Math.sin(clamp(k/.8,0,1)*Math.PI/2)*(1-Math.pow(clamp((k-.8)/.2,0,1),2)),rot:0};
      out.ufo.lit=out.lift}}
  if(v&&v.kind==='laser'){const ex=f.x,ey=f.y-f.R*.25,L=rayLen(ex,ey,v.dx,v.dy,2000,6,354);
    if(v.ph==='aim'){const k=clamp(v.t/HUH.aim,0,1);out.aim={x1:ex+v.dx*16*KS,y1:ey+v.dy*16*KS,x2:ex+v.dx*L,y2:ey+v.dy*L,k,locked:v.tg>=0,ex,ey,R:f.R};
      if(v.tg>=0)tele.push({kind:'beam',x:f.x,y:f.y,ang:Math.atan2(v.dy,v.dx),len:rayLen(f.x,f.y,v.dx,v.dy,2000,6,354),w:HUH.lw*2,prog:clamp(v.tg/(HUH.aim*.35),0,1),col:[.6,2,.8],lock:true})}
    else out.fire={x1:ex,y1:ey,x2:ex+v.dx*L,y2:ey+v.dy*L,k:1-clamp((v.t-v.t0)/.45,0,1)}}
  if(v&&v.kind==='zeep'){out.zeep=v.ph;if(v.ph==='charge'){tele.push({kind:'circle',x:f.x,y:f.y,r:HUH.zR,prog:clamp((v.t-v.t0)/HUH.zCharge,0,1),col:[.6,2,.9]});
    const k=1-clamp((v.t-v.t0)/.3,0,1);if(k>0)out.trail={x1:v.from[0],y1:v.from[1],x2:f.x,y2:f.y,k}}}
  (GL.huhFx||(GL.huhFx=[])).push(out)}
function huhDraw(g,f,o,gl){if(gl)return;const v=o.ev,S=ST.sim;
  if(o.alien&&S){const k=clamp((S.t-o.roomAt)*2,0,1);g.save();g.globalAlpha=k;            // 2D: không phủ được sàn dưới mèo, chỉ vẽ viền phòng và vòng đèn
    g.strokeStyle=`rgba(140,255,180,${.45+.25*Math.sin(V.t*3)})`;g.lineWidth=3;g.beginPath();g.roundRect(12,12,336,336,10);g.stroke();
    g.strokeStyle='rgba(74,87,112,.8)';g.lineWidth=6;g.beginPath();g.arc(180,180,160,0,TAU);g.stroke();
    for(let q=0;q<36;q++){const a=q/36*TAU,on=(q+Math.floor(V.t*14))%6<2;g.fillStyle=on?'#e6fff0':'#2c5a40';g.beginPath();g.arc(180+Math.cos(a)*160,180+Math.sin(a)*160,on?3:2,0,TAU);g.fill()}g.restore()}
  if(!v)return;g.save();
  if(v.kind==='cow'){if(v.ph==='hunt'||v.ph==='dive'){const p=v.ph==='dive'?1:clamp(v.tg/HUH.hunt,0,1);g.beginPath();g.arc(v.p[0],v.p[1],HUH.cowR,0,TAU);g.fillStyle=`rgba(191,140,255,${.1+.18*p})`;g.fill();
      g.lineWidth=3;g.setLineDash([8,7]);g.strokeStyle='rgba(191,140,255,.95)';g.stroke();g.setLineDash([])}
    if(v.ph==='rise'){const k=huhEase(v.t/HUH.rise);for(let q=0;q<3;q++){g.strokeStyle=`rgba(${191-q*25},128,255,${.8-q*.2})`;g.lineWidth=4-q;g.beginPath();g.ellipse(v.p[0],v.p[1]-12,(150*k+q*18)*KS,(150*k+q*18)*KS*.4,0,0,TAU);g.stroke()}}
    const sz=72*(1+v.alt/(1400*KS)),bx=v.p[0],by=v.p[1]-v.alt*HUH.vis-30,fl=Math.sin(V.t*(v.ph==='carry'?26:16));
    if(v.ph==='carry'||v.ph==='drop'){const e=S.f[1-S.f.indexOf(f)];g.strokeStyle='rgba(255,255,255,.6)';g.lineWidth=2;g.setLineDash([4,4]);g.beginPath();g.moveTo(bx,by);g.lineTo(e.x,e.y);g.stroke();g.setLineDash([])}
    for(const sd of[-1,1]){g.save();g.translate(bx+sd*sz*.12,by-sz*.12);g.rotate(sd*(-.5+fl*.6));g.scale(sd,1);g.fillStyle='#fffaff';g.strokeStyle='#9a82c8';g.lineWidth=1.5;g.beginPath();g.moveTo(0,0);
      g.quadraticCurveTo(.35*sz,-.45*sz,.75*sz,-.3*sz);g.quadraticCurveTo(.55*sz,-.1*sz,.6*sz,.02*sz);g.quadraticCurveTo(.35*sz,-.02*sz,0,.08*sz);g.closePath();g.fill();g.stroke();g.restore()}
    if(HUH_IMG.cow.complete&&HUH_IMG.cow.naturalWidth){g.save();g.translate(bx,by);g.rotate(v.ph==='crash'?Math.sin(V.t*20)*.2:0);g.scale(v.face,1);g.drawImage(HUH_IMG.cow,-sz/2,-sz/2,sz,sz);g.restore()}
    if(v.ph==='crash')for(let q=0;q<3;q++){const a=V.t*7+q*2.1;g.fillStyle='#fff27f';g.beginPath();g.arc(bx+Math.cos(a)*36,by-sz*.45+Math.sin(a)*7,3.6,0,TAU);g.fill()}}
  if(v.kind==='ufo'){const s=huhSaucer(f,v),lock=v.ph==='hunt'?clamp(v.lock/HUH.lock,0,1):1,on=.35+.65*lock;
    if(v.ph!=='arrive'){const mx=s.x,my=s.y+12,gx=v.p[0],gy=v.p[1],bw=HUH.beam*1.15,gr=g.createLinearGradient(mx,my,gx,gy);
      gr.addColorStop(0,`rgba(140,255,175,${.45*on})`);gr.addColorStop(1,`rgba(140,255,175,${.1*on})`);g.fillStyle=gr;g.beginPath();g.moveTo(mx-17.6,my);g.lineTo(mx+17.6,my);g.lineTo(gx+bw,gy);g.lineTo(gx-bw,gy);g.closePath();g.fill();
      g.fillStyle=`rgba(140,255,175,${.25*on})`;g.beginPath();g.ellipse(gx,gy,bw*1.1,bw*.4,0,0,TAU);g.fill();
      if(v.ph==='hunt'){g.lineWidth=2.5;g.setLineDash([7,6]);g.strokeStyle='rgba(140,255,175,.95)';g.beginPath();g.arc(gx,gy,HUH.beam,0,TAU);g.stroke();g.setLineDash([])}}
    const im=HUH_IMG.ufo;if(im.complete&&im.naturalWidth){g.save();g.translate(s.x,s.y);g.rotate(Math.sin(V.t*2)*.08+s.bank);g.drawImage(im,0,0,im.naturalWidth,im.naturalHeight*.68,-46,-46,92,62.6);g.restore()}}
  if(v.kind==='laser'){const ex=f.x,ey=f.y-f.R*.25,L=rayLen(ex,ey,v.dx,v.dy,2000,6,354),x2=ex+v.dx*L,y2=ey+v.dy*L;g.lineCap='round';
    if(v.ph==='aim'){const k=clamp(v.t/HUH.aim,0,1),lk=v.tg>=0;
      if(lk){g.save();g.translate(f.x,f.y);g.rotate(Math.atan2(v.dy,v.dx));g.fillStyle='rgba(140,255,180,.18)';g.fillRect(0,-HUH.lw,rayLen(f.x,f.y,v.dx,v.dy,2000,6,354),HUH.lw*2);g.restore()}
      g.strokeStyle=lk?`rgba(220,255,230,${.75+.25*Math.sin(V.t*60)})`:`rgba(140,255,180,${.25+.6*k})`;g.lineWidth=(6+10*k)*KS;g.setLineDash([10.4,7.2]);g.beginPath();g.moveTo(ex+v.dx*16*KS,ey+v.dy*16*KS);g.lineTo(x2,y2);g.stroke();g.setLineDash([]);
      for(const sd of[-1,1]){g.fillStyle='rgba(205,255,225,.8)';g.beginPath();g.arc(ex+sd*f.R*.35,ey,(8+16*k)*KS,0,TAU);g.fill()}}
    else{const k=1-clamp((v.t-v.t0)/.45,0,1);for(const[w,c]of[[60,'rgba(140,255,180,.25)'],[28,'rgba(140,255,180,.7)'],[9.6,'#f2fff6']]){g.strokeStyle=c;g.lineWidth=w*k;g.beginPath();g.moveTo(ex,ey);g.lineTo(x2,y2);g.stroke()}}}
  if(v.kind==='zeep'&&v.ph==='charge'){const p=clamp((v.t-v.t0)/HUH.zCharge,0,1);g.beginPath();g.arc(f.x,f.y,HUH.zR,0,TAU);g.fillStyle=`rgba(140,255,180,${.1+.2*p})`;g.fill();
    g.lineWidth=3;g.setLineDash([8,7]);g.strokeStyle='rgba(140,255,180,.95)';g.stroke();g.setLineDash([]);g.beginPath();g.arc(f.x,f.y,HUH.zR*p,0,TAU);g.fillStyle=`rgba(140,255,180,${.15+.2*p})`;g.fill();
    const k=1-clamp((v.t-v.t0)/.3,0,1);if(k>0)for(let q=0;q<9;q++){const u=q/8;g.fillStyle=`rgba(140,255,180,${.35*k})`;g.beginPath();g.arc(v.from[0]+(f.x-v.from[0])*u,v.from[1]+(f.y-v.from[1])*u-8,(14+q*3)*KS*k,0,TAU);g.fill()}}
  g.restore()}
"""

DRAW = "if(o&&o.k==='huh')huhDraw(g,f,o,gl);\n    "

# ===================================================================== src/stage3d.js
SHADERS = r"""// Huh Cat: phòng trong đĩa bay (sàn thép tròn, khe ghép, nan, radar quét, cửa tia kéo ở giữa với lá chắn xoay, vòng đèn chạy quanh mép,
// viền xanh quanh sân). Bản gốc vẽ bằng _draw_room trong scripts/skills/huh.gd; ở đây là một shader, bỏ bàn điều khiển và cửa sổ.
const HUH_ROOM = `uniform float uTime,uK;varying vec2 vUv;
float rbox(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){vec2 p=(vUv-.5)*380.;p.y=-p.y;float d=rbox(p,vec2(174.),14.);if(d>0.)discard;
  float r=length(p),a=atan(p.y,p.x),rim=162.,u=rim/468.;vec3 g=lin(vec3(.55,1.,.7));
  vec3 col=lin(vec3(.05,.07,.11));col=mix(col,lin(vec3(.15,.19,.29)),smoothstep(rim+26.,rim,r)*.8);
  float deck=step(r,rim);col=mix(col,mix(lin(vec3(.29,.35,.45)),lin(vec3(.11,.13,.2)),clamp(length(p+vec2(10.,-15.))/rim,0.,1.)),deck);
  float seam=0.;for(int i=0;i<4;i++){float rr=(i==0?118.:i==1?205.:i==2?295.:385.)*u;seam=max(seam,smoothstep(1.8,.4,abs(r-rr)));}
  float n=r<205.*u?8.:r<295.*u?12.:r<385.*u?16.:24.;float sp=smoothstep(1.4,.3,abs(fract(a/6.2832*n+.5)-.5)*6.2832/n*r)*step(118.*u,r);
  col=mix(col,lin(vec3(.02,.035,.06)),max(seam,sp)*.85*deck);
  float sw=mod(uTime*1.3-a,6.2832);col+=g*.22*exp(-sw*2.2)*deck*step(112.*u,r);
  float hat=112.*u,open=.55+.15*sin(uTime*1.7),pulse=.5+.5*sin(uTime*4.);
  if(r<hat){col=mix(lin(vec3(.78,1.,.86))*(.75+.2*pulse)*1.3,lin(vec3(.08,.24,.16)),r/hat);
    float bl=fract((a-uTime*.4)/6.2832*8.);if(r>hat*open*(1.-.35*bl))col=mix(lin(vec3(.2,.24,.33)),lin(vec3(.23,.28,.37)),step(.5,fract((a-uTime*.4)/6.2832*4.)));}
  col=mix(col,lin(vec3(.35,.4,.5)),smoothstep(7.,5.,abs(r-hat)));
  col=mix(col,lin(vec3(.29,.34,.44)),smoothstep(13.,11.,abs(r-rim)));col=mix(col,lin(vec3(.78,.84,.94))*.5,smoothstep(2.,.5,abs(r-rim+11.)));
  float li=a/6.2832*36.,id=floor(li+.5),on=step(mod(id+floor(uTime*14.),6.),1.5),dl=length(vec2((li-id)*6.2832*rim/36.,r-rim));
  col=mix(col,mix(lin(vec3(.17,.35,.25)),lin(vec3(.9,1.,.94))*1.4,on),smoothstep(5.,3.,dl));col+=g*on*smoothstep(16.,0.,dl)*.35;
  col=mix(col,lin(vec3(.23,.27,.35)),smoothstep(-11.,-9.,d));col+=g*smoothstep(2.5,0.,abs(d+13.))*(.45+.25*sin(uTime*3.));
  gl_FragColor=vec4(col,uK);}`;
// tia kéo của UFO: hình thang sáng ở miệng đĩa, nhạt dần xuống đất, vòng sáng chạy ngược lên. vUv.y: 0 = mặt đất, 1 = miệng đĩa
const HUH_BEAM = `uniform float uTime,uOn,uTop;varying vec2 vUv;
void main(){float x=abs(vUv.x-.5)*2.,y=vUv.y,hw=mix(1.,uTop,y);if(x>hw)discard;float c=smoothstep(hw,hw*.55,x)*.6+smoothstep(hw*.6,hw*.15,x)*.4;
  float ring=smoothstep(.035,0.,abs(fract(y*1.6-uTime*.9)-.5)-.0)*.6;vec3 g=vec3(.55,1.,.68);
  gl_FragColor=vec4(g*c*(mix(.3,1.,y)+ring*.5)*uOn*.85,1.);}`;
// đốm sáng tròn cộng màu (miệng đĩa, vũng sáng dưới đất, mắt laser, vệt ZEEP)
const HUH_GLOW = 'uniform float uA;uniform vec3 uColor;varying vec2 vUv;void main(){float r=length(vUv-.5)*2.;gl_FragColor=vec4(uColor*pow(smoothstep(1.,0.,r),1.5)*uA,1.);}';
// laser của Mèo Ngoài Hành Tinh: lõi trắng, viền xanh GLORP; uDash = 1 là đường ngắm đứt nét
const HUH_LASER = `uniform float uTime,uPower,uLen,uDash;varying vec2 vUv;
void main(){float y=abs(vUv.y-.5)*2.,x=vUv.x*uLen;float core=smoothstep(.3,0.,y),glow=pow(smoothstep(1.,.05,y),2.);
  float dash=uDash>.5?step(.42,fract(x/17.6-uTime*2.)):1.;vec3 g=vec3(.55,1.,.7);
  gl_FragColor=vec4((g*glow*.9+vec3(1.2,1.45,1.25)*core)*uPower*dash*smoothstep(0.,.03,vUv.x),1.);}`;
"""

CTOR = r"""    // ---- Huh Cat: bò có cánh, đĩa bay, tia kéo, phòng trong đĩa bay, laser của Mèo Ngoài Hành Tinh ----
    { const ld = p => { const t = new THREE.TextureLoader().load(p); t.colorSpace = THREE.SRGBColorSpace; return t; };
      const cowT = ld('assets/cats/huh_cat/cow.png'), ufoT = ld('assets/cats/huh_cat/ufo.png'); ufoT.repeat.set(1, .68); ufoT.offset.set(0, .32);            // UFO: chỉ phần thân (68% trên), tia sáng vẽ riêng
      const wc = document.createElement('canvas'); wc.width = wc.height = 256; const wg = wc.getContext('2d'), s = 290, ox = 12, oy = 150, P = (x, y) => [ox + x * s, oy + y * s];
      wg.beginPath(); wg.moveTo(...P(0, 0)); wg.quadraticCurveTo(...P(.35, -.45), ...P(.75, -.3)); wg.quadraticCurveTo(...P(.55, -.1), ...P(.6, .02)); wg.quadraticCurveTo(...P(.35, -.02), ...P(0, .08)); wg.closePath();
      wg.fillStyle = '#fffaff'; wg.fill(); wg.lineWidth = 6; wg.strokeStyle = 'rgba(214,194,255,.9)'; wg.stroke(); wg.strokeStyle = 'rgba(153,122,204,.6)'; wg.lineWidth = 4;
      for (let q = 1; q < 4; q++) { wg.beginPath(); wg.moveTo(...P(.08 * q, 0)); wg.lineTo(...P(.22 + .13 * q, -.22 + q * .02)); wg.stroke(); }
      const wingT = new THREE.CanvasTexture(wc); wingT.colorSpace = THREE.SRGBColorSpace;
      const wingG = new THREE.PlaneGeometry(256 / s, 256 / s); wingG.translate((128 - ox) / s, (oy - 128) / s, 0);            // gốc cánh ở toạ độ (0,0) của nhóm
      const bm = (map, order) => { const m = new THREE.Mesh(quad, new THREE.MeshBasicMaterial({ map, transparent: true, depthTest: false, depthWrite: false })); m.renderOrder = order; m.frustumCulled = false; m.visible = false; this.gA.add(m); return m; };
      this.huhCow = [0, 1].map(() => ({ body: bm(cowT, 39), wings: [0, 1].map(() => { const g = new THREE.Group(), m = new THREE.Mesh(wingG, new THREE.MeshBasicMaterial({ map: wingT, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
        m.renderOrder = 38; m.frustumCulled = false; g.add(m); g.visible = false; this.gA.add(g); return g; }) }));
      this.huhUfo = [0, 1].map(() => bm(ufoT, 40));
      this.huhRoom = mesh(flat(HUH_ROOM, { uTime: { value: 0 }, uK: { value: 0 } }), 1, this.gA); this.huhRoom.scale.set(380, 380, 1); this.huhRoom.visible = false;
      this.huhBeam = [0, 1].map(() => { const m = mesh(flat(HUH_BEAM, { uTime: { value: 0 }, uOn: { value: 0 }, uTop: { value: .35 } }, ADD), 25, this.gA); m.visible = false; return m; });
      this.huhGlow = [...Array(24)].map(() => { const m = mesh(flat(HUH_GLOW, { uA: { value: 0 }, uColor: { value: new THREE.Color() } }, ADD), 26, this.gA); m.visible = false; return m; });
      this.huhRay = [0, 1].map(() => { const m = mesh(flat(HUH_LASER, { uTime: { value: 0 }, uPower: { value: 0 }, uLen: { value: 100 }, uDash: { value: 0 } }, ADD), 31, this.gA); m.visible = false; return m; });
      this.huhPortal = [...Array(3)].map(() => { const m = mesh(flat(RING, { uColor: { value: new THREE.Color() }, uAlpha: { value: 0 }, uThick: { value: .08 } }, ADD), 11, this.gA); m.visible = false; return m; }); }
"""

ARENA = r"""    { const hf = this.huhFx || []; this.huhFx = []; this._huh(hf, o, X, Y); }            // Huh Cat (index.html huhFx đưa vào mỗi khung)
"""

METHODS = r"""  // Huh Cat: h = {i, room, cow, ufo, lift, aim, fire, zeep, trail} do huhFx (index.html) tính từ trạng thái mô phỏng; toạ độ mô phỏng
  _huh(hf, o, X, Y) {
    for (const c of this.cats) c.m.material.uniforms.uTint.value.setRGB(0, 0, 0);
    for (const m of [...this.huhUfo, ...this.huhBeam, ...this.huhGlow, ...this.huhRay, ...this.huhPortal]) m.visible = false;
    for (const c of this.huhCow) { c.body.visible = false; for (const w of c.wings) w.visible = false; }
    let gi = 0, room = 0; const glow = (x, y, r, col, a, sy = 1) => { const m = this.huhGlow[gi++]; if (!m || r <= 0) return; m.visible = true; m.position.set(X(x), Y(y), 0); m.scale.set(r * 2, r * 2 * sy, 1);
      m.material.uniforms.uColor.value.setRGB(col[0], col[1], col[2]); m.material.uniforms.uA.value = a; };
    const ray = (m, x1, y1, x2, y2, w, power, dash) => { const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, a = -Math.atan2(dy, dx); m.visible = power > .01; m.scale.set(L, w, 1); m.rotation.z = a;
      m.position.set(X(x1) + Math.cos(a) * L / 2, Y(y1) + Math.sin(a) * L / 2, 0); const u = m.material.uniforms; u.uTime.value = this.t; u.uPower.value = power; u.uLen.value = L; u.uDash.value = dash ? 1 : 0; };
    hf.slice(0, 2).forEach((h, j) => { room = Math.max(room, h.room);
      if (h.lift) { const c = this.cats[h.lift.i]; c.m.position.x += h.lift.dx; c.m.position.y -= h.lift.dy; c.m.rotation.z -= h.lift.rot; }            // con mèo bị cắp / bị hút lên (bóng vẫn ở dưới đất)
      if (h.cow) { const w = h.cow, cw = this.huhCow[j], sz = 72 * (1 + w.alt / 560), bx = X(w.x), by = Y(w.y - w.alt * .45 - 30);
        cw.body.visible = true; cw.body.position.set(bx, by, 0); cw.body.scale.set(w.face * sz, sz, 1); cw.body.rotation.z = w.ph === 'crash' ? -Math.sin(this.t * 20) * .2 : 0;
        cw.wings.forEach((g, k) => { const sd = k ? 1 : -1; g.visible = true; g.position.set(bx + sd * sz * .12, by + sz * .12, 0); g.scale.set(sd * sz, sz, 1); g.rotation.z = -sd * (-.5 + w.flap * .6); });
        if (w.rise >= 0) this.huhPortal.forEach((m, q) => { const r = (150 * w.rise + q * 18) * .4; m.visible = true; m.position.set(X(w.x), Y(w.y - 12), 0); m.scale.set(r * 2, r * .8, 1);
          m.material.uniforms.uColor.value.setRGB(1.3 - q * .2, .8, 2); m.material.uniforms.uAlpha.value = .9 - q * .25; });
        if (w.ph === 'crash' && Math.random() < .5) { const a = this.t * 7 + rnd(TAU); this.glow.add({ x: bx + Math.cos(a) * 36, y: by + sz * .45 + Math.sin(a) * 7, vx: 0, vy: 0, ttl: .25, size: 7, r: 2, g: 1.9, b: .9 }); } }
      if (h.ufo) { const u = h.ufo, m = this.huhUfo[j]; m.visible = true; m.position.set(X(u.x), Y(u.y - 14.7), 0); m.scale.set(92, 62.6, 1); m.rotation.z = -(Math.sin(this.t * 2) * .08 + u.bank);
        if (u.beam) { const mx = u.x, my = u.y + 12, b = this.huhBeam[j], dx = X(mx) - X(u.gx), dy = Y(my) - Y(u.gy), L = Math.hypot(dx, dy) || 1, bw = 110 * .4 * 1.15;
          b.visible = true; b.position.set((X(mx) + X(u.gx)) / 2, (Y(my) + Y(u.gy)) / 2, 0); b.rotation.z = Math.atan2(dy, dx) - Math.PI / 2; b.scale.set(bw * 2, L, 1);
          const bu = b.material.uniforms; bu.uTime.value = this.t; bu.uOn.value = u.on; bu.uTop.value = 17.6 / bw;
          glow(u.gx, u.gy, bw * 1.3, [.55, 1, .68], .55 * u.on, .36); glow(mx, my, 28, [.85, 1.3, .95], .7 * u.on);
          if (u.lit) glow(u.gx + u.lit.dx, u.gy + u.lit.dy - 16, 60, [.55, 1, .68], .4 * u.on);
          if (Math.random() < .9) { const x0 = X(u.gx) + rnd(-bw * .8, bw * .8); this.glow.add({ x: x0, y: Y(u.gy), vx: (X(mx) - x0) / 1.1, vy: (Y(my) - Y(u.gy)) / 1.1, ttl: 1.05, size: rnd(3, 6), r: .9, g: 1.7, b: 1.05, a: .8 }); } } }
      if (h.aim) { const a = h.aim; ray(this.huhRay[j], a.x1, a.y1, a.x2, a.y2, (6 + 10 * a.k) * .4 * 1.8, a.locked ? .8 + .25 * Math.sin(this.t * 60) : .3 + .6 * a.k, true);
        for (const sd of [-1, 1]) glow(a.ex + sd * a.R * .35, a.ey, (8 + 16 * a.k) * .4 * 1.6, [.8, 1.6, 1], .9); }
      if (h.fire) { const f = h.fire; ray(this.huhRay[j], f.x1, f.y1, f.x2, f.y2, 150 * .4 * f.k, 1.2 * f.k, false);
        if (f.k > .3) for (let q = 0; q < 2; q++) this.glow.add({ x: X(f.x2) + rnd(-3, 3), y: Y(f.y2) + rnd(-3, 3), vx: rnd(-160, 160), vy: rnd(-160, 160), ttl: rnd(.2, .4), size: rnd(5, 10), r: .9, g: 2, b: 1.1, drag: 3 }); }
      if (h.zeep) { const c = this.cats[h.i];            // ZEEP: chớp xanh / tím rồi biến mất, hiện ra sau lưng đối thủ
        if (h.zeep === 'glitch') { const odd = Math.floor(this.t * 30) % 2; c.m.material.uniforms.uTint.value.setRGB(odd ? .5 : -.3, odd ? -.3 : .6, odd ? .5 : -.1); c.m.position.x += rnd(-6.4, 6.4); }
        else if (h.zeep === 'gone') { c.m.visible = false; c.sh.visible = false; } }
      if (h.trail) { const t = h.trail; for (let q = 0; q < 9; q++) { const u = q / 8; glow(t.x1 + (t.x2 - t.x1) * u, t.y1 + (t.y2 - t.y1) * u - 8, (14 + q * 3) * .4 * 1.6 * t.k, [.55, 1, .7], .5 * t.k); } } });
    this.huhRoom.visible = room > 0; if (room > 0) { const u = this.huhRoom.material.uniforms; u.uK.value = room; u.uTime.value = this.t; }
  }
"""

# ===================================================================== tools/build_cat_frames.py
CATS = ('        "huh_cat": [(".", list(range(0, 18)))],            # Huh Cat (2026-12-01): idle 0, quay đầu "huh?" 7..17 (windup/attack/recovery của .tres)\n'
        '        "alien_cat": [(".", list(range(0, 15)))],          # Mèo Ngoài Hành Tinh của Huh: 0..4 gồng, 5..9 ra đòn, 10..14 thu\n')
SOUNDS_PY = ('SOUNDS.update({"huh_flap": "sfx/kimono_flap.wav", "huh_laser": "sfx/laser.wav", "huh_charge": "sfx/void_charge.wav", "huh_gnarp": "sfx/alien_gnarp.wav",\n'
             '               "huh_zeep": "sfx/alien_zeep.wav", "huh_glorp": "sfx/alien_glorp.wav", "huh_zeepglorp": "sfx/alien_zeep_glorp.wav", "huh_hum": "sfx/alien_ufo_hum.wav",\n'
             '               "huh_boing": "sfx/boing.wav", "huh_trombone": "sfx/sad_trombone.wav", "huh_tick": "sfx/tick.wav"})            # Huh Cat (2026-12-01): tiếng "huh?" (assets/cats/huh_cat.ogg) KHÔNG chép: chưa rõ nguồn\n')
COPIES = ('    for _n in ("cow", "ufo"):            # Huh Cat: bò và đĩa bay (Fluent Emoji 3D của Microsoft, MIT), ảnh đứng yên của Huh\n'
          '        shutil.copyfile(SRC / "assets" / "huh_items" / f"{_n}.png", ROOT / "assets" / "cats" / "huh_cat" / f"{_n}.png")\n'
          '    shutil.copyfile(SRC / "assets" / "cats" / "huh_cat" / "000.png", ROOT / "assets" / "cats" / "huh_cat" / "000.png")\n')


def main():
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    assert "huhTick" not in s, "Huh Cat is already in index.html"
    for a, c in (("/*@ORIG*/", ORIG), ("/*@CONST*/", CONST), ("/*@STATE*/", STATE), ("/*@RULES*/", RULES), ("/*@DISPATCH*/", DISPATCH), ("/*@SUM*/", SUM),
                 ("/*@WORKER*/", WORKER), ("/*@PRE*/", PRE), ("/*@FRAMES*/", FRAMES), ("/*@STICKER*/", STICKER), ("/*@SOUNDS*/", SOUNDS),
                 ("/*@EVENTS*/", EVENTS), ("/*@FX*/", FX), ("/*@DRAWFN*/", DRAWFN), ("/*@DRAW*/", DRAW)):
        s = ins(s, a, c)
    p.write_text(s, encoding="utf-8")
    p = ROOT / "src" / "stage3d.js"
    t = p.read_text(encoding="utf-8")
    assert "_huh(" not in t
    for a, c in (("/*@SHADERS*/", SHADERS), ("    /*@CTOR*/", CTOR), ("    /*@ARENA*/", ARENA), ("  /*@METHODS*/", METHODS)):
        t = ins(t, a, c)
    p.write_text(t, encoding="utf-8")
    p = ROOT / "tools" / "build_cat_frames.py"
    u = p.read_text(encoding="utf-8")
    assert "huh_cat" not in u
    for a, c in (("        # @CATS", CATS), ("# @SOUNDS", SOUNDS_PY), ("    # @COPIES", COPIES)):
        u = ins(u, a, c)
    p.write_text(u, encoding="utf-8")
    print("Huh Cat patched into", ROOT)


if __name__ == "__main__":
    main()
