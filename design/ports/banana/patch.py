"""Port Banana Cat (catmeme fighter banana_cat, scripts/skills/tears.gd + cry_wave.gd) into the web game.

  python design/ports/banana/patch.py [repo root]

Only inserts code in front of the /*@...*/ and # @... anchors (anchors stay), plus three insertions in front of unique
strings that have no anchor (the movement line, the damage shield line, the 2D floor layer); the matched text itself is kept,
so other ports patched before or after still find their own anchors. Every target must occur exactly once.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]


def before(s: str, anchor: str, code: str, name: str) -> str:
    n = s.count(anchor)
    assert n == 1, f"{name}: '{anchor[:60]}' occurs {n} times"
    assert code not in s, f"{name}: already patched"
    return s.replace(anchor, code + anchor)


def after(s: str, anchor: str, code: str, name: str) -> str:
    n = s.count(anchor)
    assert n == 1, f"{name}: '{anchor[:60]}' occurs {n} times"
    assert anchor + code not in s, f"{name}: already patched"
    return s.replace(anchor, anchor + code)


# ------------------------------------------------------------------ index.html
p = ROOT / "index.html"
s = p.read_text(encoding="utf-8")

s = before(s, "/*@ORIG*/", "ban:{hp:1000,speed:440*KS,R:72*1.15*KS},            // Banana Cat: fighters/banana_cat.tres\n  ", "ORIG")

s = before(s, "/*@CONST*/", r"""// Banana Cat: scripts/skills/tears.gd + cry_wave.gd (độ dài x KS; mọi sát thương x1,2 như các đòn gốc)
const BAN={drop:.35,life:4,r0:90*KS,rHit:.3*KS,rMax:110*KS,maxP:10,tick:10,tickEvery:.25,slow:.7,every:6,wind:.5,cd0:3,dmg:225,spd:950*KS,width:350*KS,half:90*KS,
  push:75*KS,waveLife:1.35,sadHp:.25,sadMiss:20,sadTears:.4,warn:.9,time:4.5,turn:.785,spread:.45,len:1300*KS,w:64*KS,bdmg:40,btick:.2,guard:.5,finale:2,bpush:45*KS,land:330*KS,edge:40*KS};
""", "CONST")

s = before(s, "/*@STATE*/", ":k==='ban'?{k,p:[],pr:BAN.r0,drop:0,tk:0,cd:BAN.cd0,wind:0,ax:1,ay:0,sad:0,bawl:'',bt:0,btk:0,beams:[],mult:1,waves:[],act:'',actT:-9}\n   ", "STATE")

s = before(s, "/*@HURT*/", "if(o.k==='ban'&&t.hp>0)banSad(S,t,o,amt*BAN.sadHp);            // Banana: nỗi buồn tăng 1 điểm mỗi 4 máu mất\n  ", "HURT")

s = before(s, "/*@RULES*/", r"""// ---- BANANA CAT: đi đâu để lại vũng nước mắt (0,35 s một vũng, sống 4 s, tối đa 10); đối thủ trong vũng chậm 30% và mất 10 máu mỗi 0,25 s.
// Cứ 6 s CRY FLOOD: gồng 0,5 s rồi tung một bức sóng (rộng 350, dài 180, 950 px/s, 225 máu, đẩy 75) về chỗ đối thủ sắp tới; vũng bị gom hết.
// NỖI BUỒN 0..100: +0,25 mỗi máu mất, +20 khi sóng trượt; buồn hơn thì vũng to hơn và rơi dày hơn. Đầy thì BAWLING: hai làn đỏ 0,9 s rồi
// hai tia nước mắt quét ngược chiều nhau 4,5 s (40 máu mỗi 0,2 s, đẩy dọc tia), lúc khóc chỉ nhận nửa sát thương; khóc xong tung ngay CRY FLOOD x2.
const banWet=(o,t)=>{for(const p of o.p)if(Math.hypot(t.x-p.x,t.y-p.y)<=p.r+t.R*.5)return true;return false};
const banEye=(f,i)=>[f.x+(i?.25:-.25)*f.R,f.y-.5*f.R];
function banEnd(f,o,i){const[x,y]=banEye(f,i),a=o.beams[i].a,ux=Math.cos(a),uy=Math.sin(a),L=rayLen(x,y,ux,uy,BAN.len,0,K.W);return[x+ux*L,y+uy*L]}
function banSad(S,f,o,v){if(o.bawl||S.over>=0||f.hp<=0)return;o.sad=clamp(o.sad+v,0,100);if(o.sad>=100)banBawl(S,f,o)}
function banBawl(S,f,o){const e=S.f[0]===f?S.f[1]:S.f[0],a=Math.atan2(e.y-f.y,e.x-f.x);o.wind=0;o.bawl='warn';o.bt=0;o.btk=0;
  o.beams=[{a:a-BAN.spread,dir:1},{a:a+BAN.spread,dir:-1}];f.hold=true;o.act='warn';o.actT=S.t;S.ev.push({k:'banbawl',t:f})}
function banStop(f,o){o.bawl='';o.bt=0;o.beams=[];o.sad=0;f.hold=false;o.cd=Math.max(o.cd,1.5);o.act=''}
function banSum(S,f,e,dt){const o=f.o;if(S.over>=0||f.hp<=0)return;            // bản gốc tick_summons: vũng, sóng và nước mắt chạy cả khi bị choáng
  for(const p of o.p){p.life-=dt;p.age+=dt}o.p=o.p.filter(p=>p.life>0);o.tk=Math.max(0,o.tk-dt);
  if(o.wind<=0&&e.hp>0&&o.tk<=0&&banWet(o,e)){o.tk=BAN.tickEvery;hurt(S,e,BAN.tick*ORIG.dm,'tear',f);o.pr=Math.min(o.pr+BAN.rHit,BAN.rMax);S.ev.push({k:'bantear',x:e.x,y:e.y+e.R*.5})}
  e.banSlow=o.wind<=0&&banWet(o,e);            // movement_factor: chậm 30% khi đứng trong vũng (trừ lúc Banana đang gồng sóng)
  for(const w of o.waves){const ox=w.x,oy=w.y,l=Math.min(dt,Math.max(w.life,0));w.x+=w.ux*BAN.spd*l;w.y+=w.uy*BAN.spd*l;w.life-=dt;w.age+=dt;
    if(!w.hit&&e.hp>0){const inBox=(px,py,cx,cy)=>{const rx=px-cx,ry=py-cy;return Math.abs(rx*w.ux+ry*w.uy)<=BAN.half+e.R&&Math.abs(-rx*w.uy+ry*w.ux)<=w.width/2+e.R};
      let hit=false;for(let q=0;q<=4&&!hit;q++){const k=q/4;hit=inBox(w.px+(e.x-w.px)*k,w.py+(e.y-w.py)*k,ox+(w.x-ox)*k,oy+(w.y-oy)*k)}            // quét cả đoạn di chuyển, không lọt qua
      if(hit){w.hit=true;const before=e.hp;hurt(S,e,w.dmg*ORIG.dm,'wave',f);
        if(e.hp<before){S.ev.push({k:'banhit',t:f,x:e.x,y:e.y,fin:w.fin});if(e.hp>0){e.x=clamp(e.x+w.ux*BAN.push,e.R,K.W-e.R);e.y=clamp(e.y+w.uy*BAN.push,e.R,K.H-e.R);e.vx=w.ux;e.vy=w.uy;e.kb=.4}}}}
    w.px=e.x;w.py=e.y;const m=BAN.half+w.width/2;
    if(w.life<=0||w.x<-m||w.x>K.W+m||w.y<-m||w.y>K.H+m){w.dead=true;if(!w.hit){S.ev.push({k:'banmiss',t:f});banSad(S,f,o,BAN.sadMiss)}}}
  o.waves=o.waves.filter(w=>!w.dead)}
function banBegin(S,f,e,o){const fl=Math.hypot(e.x-f.x,e.y-f.y)/BAN.spd,sp=e.hold||e.stun>0||e.daze>0?0:e.speed,k=(BAN.wind+fl)*.65;            // ngắm chỗ đối thủ sắp tới
  let ax=clamp(e.x+e.vx*sp*k,e.R,K.W-e.R)-f.x,ay=clamp(e.y+e.vy*sp*k,e.R,K.H-e.R)-f.y;const q=Math.hypot(ax,ay);if(q>0){ax/=q;ay/=q}else{ax=1;ay=0}
  o.ax=ax;o.ay=ay;o.wind=BAN.wind;o.cd=Math.max(BAN.wind+K.dt,BAN.every);f.hold=true;o.act='wind';o.actT=S.t;S.ev.push({k:'bancharge',t:f})}
function banRelease(S,f,e,o){const fin=o.mult>1,d=f.R+30*KS;
  o.waves.push({x:f.x+o.ax*d,y:f.y+o.ay*d,ux:o.ax,uy:o.ay,dmg:BAN.dmg*o.mult,width:BAN.width*(fin?1.3:1),life:BAN.waveLife,age:0,px:e.x,py:e.y,hit:false,fin});
  o.mult=1;o.p=[];o.drop=BAN.drop;o.tk=0;o.wind=0;f.hold=false;o.act='rel';o.actT=S.t;S.ev.push({k:'banwave',t:f,fin,x:f.x+o.ax*d,y:f.y+o.ay*d})}
function banJets(S,f,e,dt,o){o.bt+=dt;f.hold=true;
  if(o.bawl==='warn'){if(e.angry<=0)for(let i=0;i<2;i++){const[x,y]=banEye(f,i),a=o.beams[i].a,ux=Math.cos(a),uy=Math.sin(a),rx=e.x-x,ry=e.y-y,sd=-rx*uy+ry*ux;            // đối thủ thấy làn đỏ thì lách ra
      if(rx*ux+ry*uy>-e.R&&Math.abs(sd)<(BAN.w+30*KS)/2+e.R){const g=sd>=0?1:-1;e.esc=[-uy*g,ux*g];break}}
    if(o.bt>=BAN.warn){o.bawl='bawl';o.bt=0;o.act='bawl';o.actT=S.t;S.ev.push({k:'banjet',t:f})}return}
  for(const b of o.beams)b.a+=b.dir*BAN.turn*dt;o.btk-=dt;
  if(o.btk<=0){o.btk=BAN.btick;
    for(let i=0;i<2;i++){if(o.bawl!=='bawl'||e.hp<=0)break;const[x,y]=banEye(f,i),[x2,y2]=banEnd(f,o,i),sx=x2-x,sy=y2-y,t=clamp(((e.x-x)*sx+(e.y-y)*sy)/(sx*sx+sy*sy||1),0,1);
      if(Math.hypot(e.x-x-sx*t,e.y-y-sy*t)<e.R*.6+BAN.w/2){hurt(S,e,BAN.bdmg*ORIG.dm,'jet',f);S.ev.push({k:'banjethit',t:f,x:e.x,y:e.y});
        if(e.hp>0){const a=o.beams[i].a;e.x=clamp(e.x+Math.cos(a)*BAN.bpush,e.R,K.W-e.R);e.y=clamp(e.y+Math.sin(a)*BAN.bpush,e.R,K.H-e.R)}}}
    if(o.bawl!=='bawl')return;
    const k=Math.floor(o.bt/BAN.btick)%2,[x,y]=banEye(f,k),a=o.beams[k].a;            // tia nước làm ướt chỗ nó rơi xuống
    o.p.push({x:clamp(x+Math.cos(a)*BAN.land,BAN.edge,K.W-BAN.edge),y:clamp(y+Math.sin(a)*BAN.land,BAN.edge,K.H-BAN.edge),r:o.pr*.8,life:BAN.life,age:0});while(o.p.length>BAN.maxP)o.p.shift()}
  if(o.bt>=BAN.time){banStop(f,o);o.mult=BAN.finale;o.cd=0;S.ev.push({k:'bansniff',t:f})}}
function banTick(S,f,e,dt,o){if(e.hp<=0)return;
  if(o.bawl)return banJets(S,f,e,dt,o);
  o.cd=Math.max(0,o.cd-dt);
  if(o.wind>0){o.wind=Math.max(0,o.wind-dt);f.hold=true;if(o.wind<=0)banRelease(S,f,e,o);return}
  if(o.cd<=0)return banBegin(S,f,e,o);
  o.drop-=dt;if(o.drop<=0){const s=o.sad/100;o.drop=Math.max(K.dt,BAN.drop*(1-.43*s));
    o.p.push({x:f.x,y:f.y,r:o.pr*(1+BAN.sadTears*s),life:BAN.life,age:0});while(o.p.length>BAN.maxP)o.p.shift();o.act='drop';o.actT=S.t}}
""", "RULES")

s = before(s, "/*@DISPATCH*/", "if(o.k==='ban')return banTick(S,f,e,dt,o);\n  ", "DISPATCH")
s = before(s, "/*@SUM*/", "if(f.o.k==='ban')banSum(S,f,e,dt);", "SUM")
s = before(s, "/*@STUN*/", "if(f.o.k==='ban'&&(f.o.wind>0||f.o.bawl)){f.o.wind=0;f.hold=false;if(f.o.bawl)banStop(f,f.o)}", "STUN")
s = before(s, "/*@WORKER*/", "const BAN=${JSON.stringify(BAN)},banWet=${banWet},banEye=${banEye};${banEnd};${banSad};${banBawl};${banStop};${banSum};${banBegin};${banRelease};${banJets};${banTick};", "WORKER")

# no anchor: the 30% slow inside a puddle (movement line) and the half damage while bawling (before the Shield move)
s = after(s, "*(f.slow>0?.5:1)", "*(f.banSlow?BAN.slow:1)", "movement")
s = before(s, "if(t.has('shield'))amt*=.7;", "if(t.o&&t.o.k==='ban'&&t.o.bawl)amt*=1-BAN.guard;            // Banana đang khóc: đòn chỉ còn một nửa\n  ", "guard")

s = before(s, "/*@PRE*/", r"""{id:'ban',name:'Banana Cat',src:'assets/cats/banana_cat/000.png',cfg:{orig:'ban',hp:0,dmg:0,spd:0,skills:[]},risk:'medium',
  blurb:'Mèo chuối khóc nhè: đi đâu để lại vũng nước mắt, đối thủ đứng trong vũng bị chậm 30% và mất máu dần. Cứ 6 giây CRY FLOOD: gom nước thành sóng lao vào địch (270 máu, đẩy lùi). NỖI BUỒN tăng khi bị đánh và khi sóng trượt; đầy thì BAWLING: hai tia nước mắt quét quanh sân 4,5 giây (báo trước bằng làn đỏ), khóc xong tung một CRY FLOOD gấp đôi.'},
 """, "PRE")

s = before(s, "/*@FRAMES*/", "loadFrames('ban','banana_cat');", "FRAMES")
s = before(s, "/*@STICKER*/", r"""if(o.k==='ban'){const t=(ST.sim?ST.sim.t:0)-o.actT;let n=0;            // khung 0..4 gồng, 5..14 khóc (fighters/banana_cat.tres), 15 khung/giây
    if(o.bawl==='bawl')n=5+Math.floor(t*15)%10;else if(o.bawl==='warn')n=Math.min(4,Math.floor(t/BAN.warn*5));else if(o.wind>0)n=Math.min(4,Math.floor((1-o.wind/BAN.wind)*5));
    else if(o.act==='drop'||o.act==='rel'){const D=o.act==='rel'?.35:.2;n=t<D?5+Math.min(9,Math.floor(t/D*10)):t-D<.24?4-Math.min(4,Math.floor((t-D)/.24*5)):0}
    return F.st[clamp(n,0,F.st.length-1)]}
  """, "STICKER")
s = before(s, "/*@SOUNDS*/", "cry_gather:'cry_gather.wav',cry_wave:'cry_wave.wav',cry_splash:'cry_splash.wav',", "SOUNDS")

s = before(s, "/*@EVENTS*/", r"""else if(e.k==='bancharge'){sfx('cry_gather',-5);V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:'CRY FLOOD!',t:0,ttl:1.1,c:'#73ccff',s:1.4})}
  else if(e.k==='banwave'){sfx('cry_wave',-5);V.sq[i]=-.2;V.trauma=Math.min(1,V.trauma+(e.fin?.5:.2));V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.35,r:60,w:6,c:'140,209,255'});GL&&GL.banSplash(e.x,e.y,1.5)}
  else if(e.k==='banhit'){sfx('cry_splash',-4);V.trauma=Math.min(1,V.trauma+(e.fin?.8:.45));V.freeze=Math.max(V.freeze,e.fin?.1:.06);V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.45,r:e.fin?110:84,w:8,c:'140,209,255'});GL&&GL.banSplash(e.x,e.y,e.fin?2.6:2)}
  else if(e.k==='banmiss')V.fx.push({k:'num',x:f.x,y:f.y-f.R*1.3-14,txt:'+20',t:0,ttl:1,c:'#8cbfff',s:1.1});
  else if(e.k==='banbawl'){sfx('cry_gather',-5);V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:'BAWLING',t:0,ttl:1.4,c:'#73ccff',s:1.6})}
  else if(e.k==='banjet'){sfx('cry_wave',-5);V.trauma=Math.min(1,V.trauma+.6)}
  else if(e.k==='banjethit'){V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.25,r:48,w:5,c:'180,225,255'});GL&&GL.banSplash(e.x,e.y,1.2)}
  else if(e.k==='bansniff')V.fx.push({k:'num',x:f.x,y:f.y-f.R-34,txt:'*sniff*',t:0,ttl:1.2,c:'#cce6ff',s:1.2});
  else if(e.k==='bantear'){if(GL)GL.banSplash(e.x,e.y,.6);else V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.22,r:28,w:3,c:'180,225,255'})}
  """, "EVENTS")

s = before(s, "/*@FX*/", r"""if(o.k==='ban'){if(o.bawl==='warn')for(let i=0;i<2;i++){const[x,y]=banEye(f,i),a=o.beams[i].a;tele.push({kind:'beam',x,y,ang:a,len:rayLen(x,y,Math.cos(a),Math.sin(a),BAN.len,0,K.W),w:BAN.w+30*KS,prog:clamp(o.bt/BAN.warn,0,1),col:[1.5,.25,.35]})}
      if(GL&&f.hp>0){const gp=1-o.wind/BAN.wind;GL.banWater({p:o.p,
        waves:o.waves.map(w=>({x:w.x,y:w.y,ang:Math.atan2(w.uy,w.ux),len:BAN.half*2.6,w:w.width,a:clamp(w.life/.25,0,1)})).concat(o.wind>0?[{x:f.x+o.ax*(f.R+55*KS),y:f.y+o.ay*(f.R+55*KS),ang:Math.atan2(o.ay,o.ax),len:BAN.half*2.6*(.3+.5*gp),w:BAN.width*(.2+.45*gp),a:.25+.65*gp}]:[]),
        jets:o.bawl==='bawl'?[0,1].map(i=>{const[x1,y1]=banEye(f,i),[x2,y2]=banEnd(f,o,i);return{x1,y1,x2,y2,w:BAN.w*1.55*(1+.15*Math.sin(V.t*40+i))}}):[]})}}
    """, "FX")

s = before(s, "/*@DRAWFN*/", r"""// Banana Cat: vũng nước (bản 2D vẽ dưới mèo), sóng, tia nước mắt, làn đỏ báo trước; thanh NỖI BUỒN và giọt nước mắt vẽ trên lớp chữ ở cả hai bản.
function banUnder(g,S){for(const f of S.f){const o=f.o;if(!o||o.k!=='ban'||f.hp<=0)continue;
  for(const p of o.p){const r=p.r*(.7+.3*clamp(p.age/.25,0,1));g.save();g.globalAlpha=clamp(p.life/.6,0,1)*clamp(p.age/.12,0,1);g.fillStyle='rgba(70,140,230,.42)';
    g.beginPath();g.ellipse(p.x,p.y,r,r*.8,0,0,TAU);g.fill();g.strokeStyle='rgba(215,240,255,.75)';g.lineWidth=2;g.stroke();g.restore()}}}
function banWave2d(g,x,y,ang,len,wid,a){g.save();g.translate(x,y);g.rotate(ang);g.globalAlpha=a;
  g.beginPath();g.moveTo(-len/2,-wid/2);g.lineTo(len*.12,-wid/2);g.quadraticCurveTo(len*.75,0,len*.12,wid/2);g.lineTo(-len/2,wid/2);g.closePath();
  const gr=g.createLinearGradient(-len/2,0,len/2,0);gr.addColorStop(0,'rgba(40,110,210,0)');gr.addColorStop(.55,'rgba(70,150,240,.8)');gr.addColorStop(1,'rgba(230,246,255,.95)');g.fillStyle=gr;g.fill();g.restore()}
function banDraw(g,f,o,gl){
  if(!gl){if(o.bawl==='warn')for(let i=0;i<2;i++){const[x,y]=banEye(f,i),a=o.beams[i].a,p=clamp(o.bt/BAN.warn,0,1);g.save();samZone(g,{kind:'beam',x,y,ang:a,len:rayLen(x,y,Math.cos(a),Math.sin(a),BAN.len,0,K.W),w:BAN.w+30*KS},1);
      g.fillStyle=`rgba(255,70,70,${.12+.2*p})`;g.fill();g.lineWidth=2;g.setLineDash([7,6]);g.strokeStyle='rgba(255,70,70,.9)';g.stroke();g.restore()}
    if(o.wind>0){const p=1-o.wind/BAN.wind;banWave2d(g,f.x+o.ax*(f.R+55*KS),f.y+o.ay*(f.R+55*KS),Math.atan2(o.ay,o.ax),BAN.half*2.6*(.3+.5*p),BAN.width*(.2+.45*p),.25+.65*p)}
    for(const w of o.waves)banWave2d(g,w.x,w.y,Math.atan2(w.uy,w.ux),BAN.half*2.6,w.width,clamp(w.life/.25,0,1));
    if(o.bawl==='bawl')for(let i=0;i<2;i++){const[x,y]=banEye(f,i),[x2,y2]=banEnd(f,o,i),wob=1+.15*Math.sin(V.t*40+i);g.save();g.lineCap='round';
      for(const[c,w]of[['rgba(61,140,255,.35)',BAN.w*1.55*wob],['rgba(140,209,255,.9)',BAN.w*.9*wob],['rgba(242,252,255,.95)',BAN.w*.26]]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(x2,y2);g.stroke()}
      g.fillStyle='rgba(180,230,255,.6)';g.beginPath();g.arc(x2,y2,BAN.w*.6*wob,0,TAU);g.fill();g.restore()}}
  if(f.hp<=0)return;const s=o.bawl?1:o.sad/100,w=52,x=f.x-w/2,y=f.y+f.R*1.2+6;
  g.fillStyle='rgba(8,15,26,.8)';g.fillRect(x-2,y-2,w+4,9);if(s>0){g.fillStyle=`rgb(${Math.round(158-112*s)},${Math.round(217-107*s)},255)`;g.fillRect(x,y,w*s,5)}
  if(s>.8){g.strokeStyle=`rgba(204,237,255,${.5+.5*Math.sin(V.t*14)})`;g.lineWidth=1.5;g.strokeRect(x-1,y-1,w+2,7)}
  const dx=x+w+7,dy=y+2.5;g.fillStyle='#bfe6ff';g.beginPath();g.moveTo(dx,dy-4.5);g.lineTo(dx+3,dy+.5);g.lineTo(dx,dy+3.5);g.lineTo(dx-3,dy+.5);g.closePath();g.fill();
  const n=1+Math.floor(s*4);for(let i=0;i<2;i++){const[ex,ey]=banEye(f,i);for(let j=0;j<n;j++){const k=(V.t*1.6+j/n)%1;g.fillStyle=`rgba(153,217,255,${.85*(1-k)})`;g.beginPath();g.arc(ex+Math.sin(j*2.1)*2.4,ey+k*f.R*1.3,1.2+s,0,TAU);g.fill()}}}
""", "DRAWFN")
s = before(s, "/*@DRAW*/", "if(o&&o.k==='ban')banDraw(g,f,o,gl);\n    ", "DRAW")
# 2D fallback only: puddles go on the floor, under the cats (no anchor there; inserted in front of the pounce marker line)
s = before(s, "  for(const f of S.f)if(f.pc&&f.pc.ph===0){g.save();", "  banUnder(g,S);\n", "floor2d")
p.write_text(s, encoding="utf-8")

# ------------------------------------------------------------------ src/stage3d.js
p = ROOT / "src" / "stage3d.js"
t = p.read_text(encoding="utf-8")
t = before(t, "/*@SHADERS*/", r"""// Banana Cat: vũng nước mắt (mép gợn, vòng sóng lan, viền bọt), bức sóng (đầu sóng cong có bọt, thân nhạt dần về sau), tia nước mắt
const BAN_PUDDLE = `uniform float uTime,uA,uSeed;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float r=length(p),a=atan(p.y,p.x);
  float edge=.9+.05*sin(a*5.+uSeed+uTime*1.3)+.03*sin(a*9.-uTime*2.+uSeed*2.);if(r>edge)discard;
  float rip=.5+.5*sin(r*20.-uTime*4.+uSeed);vec3 c=mix(lin(vec3(.16,.42,.9)),lin(vec3(.3,.62,1.)),r/edge*.5+rip*.18);
  float rim=smoothstep(edge-.12,edge-.04,r);c=mix(c,lin(vec3(.85,.95,1.)),rim*.85);
  gl_FragColor=vec4(c,(.55+.35*rim)*uA*smoothstep(edge,edge-.04,r));}`;
const BAN_WAVE = `uniform float uTime,uA;varying vec2 vUv;
float h(float n){return fract(sin(n)*43758.5);}float nz(float x){float i=floor(x),f=fract(x);return mix(h(i),h(i+1.),f*f*(3.-2.*f));}
void main(){float y=(vUv.y-.5)*2.,ay=abs(y),x=vUv.x;float front=.93-.38*ay*ay+.035*sin(y*9.+uTime*12.);if(x>front)discard;
  float side=smoothstep(1.,.82,ay),body=smoothstep(0.,.6,x),foam=smoothstep(front-.24,front-.03,x)*(.55+.45*nz(y*14.+uTime*20.));
  float streak=.5+.5*sin(y*28.+x*7.-uTime*24.);vec3 c=mix(lin(vec3(.15,.4,.82)),lin(vec3(.45,.77,1.)),x*.8+streak*.12);
  c=mix(c,lin(vec3(.93,.97,1.)),foam);gl_FragColor=vec4(c,(.3+.62*body)*side*uA);}`;
const BAN_JET = `uniform float uTime,uLen;varying vec2 vUv;
void main(){float y=abs(vUv.y-.5)*2.,x=vUv.x*uLen;float wob=.12*sin(x*.12-uTime*30.)+.08*sin(x*.31+uTime*21.);
  float body=smoothstep(1.,.72,y+wob),core=smoothstep(.42,0.,y+wob*.5),streak=.5+.5*sin(x*.25-uTime*45.+y*3.);
  vec3 c=mix(lin(vec3(.24,.55,1.)),lin(vec3(.62,.86,1.)),streak*.5+.3);c=mix(c,lin(vec3(.95,.99,1.)),core*.85);
  gl_FragColor=vec4(c,body*(.78+.2*streak)*smoothstep(0.,.03,vUv.x));}`;
""", "SHADERS")
t = before(t, "    /*@CTOR*/", r"""    // Banana Cat: vũng (dưới mèo), sóng, tia nước mắt; index.html gọi banWater() mỗi khung trước arena()
    this.banP = [...Array(24)].map(() => { const m = mesh(flat(BAN_PUDDLE, { uTime: { value: 0 }, uA: { value: 1 }, uSeed: { value: 0 } }), 7, this.gA); m.visible = false; return m; });
    this.banW = [...Array(4)].map(() => { const m = mesh(flat(BAN_WAVE, { uTime: { value: 0 }, uA: { value: 1 } }), 26, this.gA); m.visible = false; return m; });
    this.banJ = [...Array(4)].map(() => { const m = mesh(flat(BAN_JET, { uTime: { value: 0 }, uLen: { value: 100 } }), 31, this.gA); m.visible = false; return m; });
    this.banQ = [];
""", "CTOR")
t = before(t, "    /*@ARENA*/", r"""    { const q = this.banQ; this.banQ = []; const P = [], W = [], J = []; for (const d of q) { P.push(...d.p); W.push(...d.waves); J.push(...d.jets); }            // Banana Cat
      this.banP.forEach((m, j) => { const p = P[j]; m.visible = !!p; if (!p) return; const s = p.r * 2 * (.7 + .3 * Math.min(1, p.age / .25)); m.scale.set(s, s * .8, 1); m.position.set(X(p.x), Y(p.y), 0);
        const u = m.material.uniforms; u.uTime.value = this.t; u.uA.value = Math.min(1, p.life / .6) * Math.min(1, p.age / .12); u.uSeed.value = j * 1.7; });
      this.banW.forEach((m, j) => { const w = W[j]; m.visible = !!w; if (!w) return; const a = -w.ang, c = Math.cos(a), sn = Math.sin(a); m.scale.set(w.len, w.w, 1); m.rotation.z = a; m.position.set(X(w.x), Y(w.y), 0);
        const u = m.material.uniforms; u.uTime.value = this.t; u.uA.value = w.a;
        if (Math.random() < .8 * w.a) { const sd = rnd(-.45, .45) * w.w; this.soft.add({ x: X(w.x) + c * w.len * .38 - sn * sd, y: Y(w.y) + sn * w.len * .38 + c * sd, vx: c * rnd(60, 160), vy: sn * rnd(60, 160) + 30, ttl: rnd(.25, .5), size: rnd(6, 12), r: .5, g: .6, b: .62, a: .75, drag: 3 }); } });
      this.banJ.forEach((m, j) => { const b = J[j]; m.visible = !!b; if (!b) return; const dx = b.x2 - b.x1, dy = b.y2 - b.y1, L = Math.hypot(dx, dy) || 1, a = -Math.atan2(dy, dx);
        m.scale.set(L, b.w, 1); m.rotation.z = a; m.position.set(X(b.x1) + Math.cos(a) * L / 2, Y(b.y1) + Math.sin(a) * L / 2, 0); const u = m.material.uniforms; u.uTime.value = this.t; u.uLen.value = L;
        if (Math.random() < .6) this.soft.add({ x: X(b.x2) + rnd(-4, 4), y: Y(b.y2) + rnd(-4, 4), vx: -Math.cos(a) * rnd(30, 120) + rnd(-80, 80), vy: -Math.sin(a) * rnd(30, 120) + rnd(-20, 110), ttl: rnd(.25, .45), size: rnd(5, 10), r: .3, g: .55, b: .6, a: .7, drag: 2, grav: 260 }); }); }
""", "ARENA")
t = before(t, "  /*@METHODS*/", r"""  banWater(d) { this.banQ.push(d); }            // Banana Cat: vũng, sóng, tia của một con trong khung này (arena() vẽ rồi xoá)
  banSplash(x, y, k = 1) { const X = x - 180, Y = 180 - y;            // nước bắn tung toé (toạ độ mô phỏng), k = độ to
    for (let i = 0; i < 10 * k; i++) { const a = rnd(TAU), v = rnd(60, 200) * k; this.soft.add({ x: X + rnd(-4, 4), y: Y + rnd(-4, 4), vx: Math.cos(a) * v, vy: Math.abs(Math.sin(a)) * v * .8 + 40, ttl: rnd(.3, .6), size: rnd(6, 12) * Math.sqrt(k), r: .3, g: .52, b: .6, a: .8, drag: 2.5, grav: 380 }); }
    this.ringList.push({ x: X, y: Y, r0: 6, r1: 30 * k, ttl: .3, t: 0, col: [.25, .5, .9], thick: .1 }); }
""", "METHODS")
p.write_text(t, encoding="utf-8")

# ------------------------------------------------------------------ tools/build_cat_frames.py
p = ROOT / "tools" / "build_cat_frames.py"
u = p.read_text(encoding="utf-8")
u = before(u, "        # @CATS", '        "banana_cat": [(".", list(range(0, 15)))],            # Banana Cat: frames 0..14 (windup 0..4, crying 5..14)\n', "CATS")
u = before(u, "# @SOUNDS", 'SOUNDS.update({"cry_gather": "sfx/cry_gather.wav", "cry_wave": "sfx/cry_wave.wav", "cry_splash": "sfx/cry_splash.wav"})            # Banana Cat: CC0 water (rubberduck); its crying voice is NOT copied: unknown source\n', "SOUNDS")
u = before(u, "    # @COPIES", '    shutil.copyfile(SRC / "assets" / "cats" / "banana_cat" / "000.png", ROOT / "assets" / "cats" / "banana_cat" / "000.png")            # Banana Cat roster picture\n', "COPIES")
p.write_text(u, encoding="utf-8")
print("Banana Cat patched into", ROOT)
