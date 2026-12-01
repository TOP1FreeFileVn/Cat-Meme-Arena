"""Port of Ninja Cat (catmeme fighter ninja_dart_cat, viewer kit by @DigoMoon) into the web game.

  python design/ports/ninja/patch.py [repo root]

Inserts code immediately before the /*@...*/ and # @... anchors (anchors stay, so other ports can be applied after this one).
Source: ../catmeme/fighters/ninja_dart_cat.tres + scripts/skills/ninja_dart.gd. Every anchor must occur exactly once.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]


# ------------------------------------------------------------------ index.html
H = {}
H["/*@ORIG*/"] = """nin:{hp:1000,speed:440*KS,R:84*1.15*KS},            // Ninja Cat: fighters/ninja_dart_cat.tres /*@NIN-PORT*/
  """
H["/*@CONST*/"] = """// Ninja Cat (bộ chiêu người xem @DigoMoon): scripts/skills/ninja_dart.gd. Bản gốc chia mọi sát thương cho DAMAGE_MULT rồi deal_damage nhân lại,
// nên số trên màn hình đúng bằng số trong script (phi tiêu 80, trảm 130, độc 5 x 8 rồi 30): ở đây KHÔNG nhân thêm 1,2. Độ dài x KS.
const NIN={every:3,aim:.45,lane:92*KS,dsp:3000*KS,dart:80,hold:.16,dash:3000*KS,dmax:860*KS,reach:236*KS,arc:1.25,slash:130,rec:.3,open:.75,over:100,dcd:6,inv:1.6,amb:.7,
  ptime:5,ptot:40,pticks:8,eEvery:.75,eDmg:30,eTime:3,slow:.35,near:60*KS,touch:12*KS,subIn:70*KS,subM:40*KS,court:6};
"""
H["/*@STATE*/"] = """:k==='nin'?{k,st:'roam',t:0,ax:1,ay:0,cd:1,bomb:0,inv:0,open:0,left:0,darts:[],ps:0,pt:0,pd:0,sub:false}
   """
# Substitution (modify_damage): a single hit above 100 (as it lands) is not taken while roaming with smoke ready and not open/stunned.
# Invisibility uses f.ghost, so hurt() already turns every hit into a miss while hidden (bản gốc: _inv > 0 -> 0).
H["/*@HURT*/"] = """if(o.k==='nin'&&amt>NIN.over&&S.over<0){if(o.st==='roam'&&o.bomb<=0&&o.open<=0&&!(t.stun>0)){t.hp+=amt;const l=S.ev[S.ev.length-1];if(l&&l.k==='hit'&&l.t===t)S.ev.pop();ninSub(S,t,o);return}
    S.ev.push({k:'nindeny',t,smoke:o.st==='roam'&&o.open<=0})}            // Ninja: đòn trên 100 thì THẾ THÂN (đang ra đòn / hở sườn / hết khói thì ăn đòn)
  """
H["/*@RULES*/"] = """// ---- NINJA CAT: PHI TIÊU ĐỘC 3 s một lần (thủ thế 0,45 s, làn báo hướng khoá theo chỗ đối thủ đang đứng, né được), trúng 80 + làm chậm + độc;
// ném xong lao theo làn đó TRẢM một nhát 130, chém hụt thì hở sườn 0,75 s. THẾ THÂN: đòn trên 100 thì né hết, để lại khúc gỗ, hiện ra ở chỗ trống,
// tàng hình 1,6 s rồi ÁM KÍCH (phi tiêu kế ra sớm, tối đa 0,7 s); 6 s một lần, không dùng khi đang ra đòn. ĐỘC: 5 s đầu ngấm 40 (8 nhịp 5),
// sau đó PHÁT ĐỘC 30 mỗi 0,75 s trong 3 s; dính phi tiêu thứ hai khi đang độc thì phát độc ngay.
function ninDmg(S,f,e,amt,kind){const b=e.hp;hurt(S,e,amt,kind,f);return e.hp<b}
function ninReveal(S,f,o,amb){o.inv=0;f.ghost=0;S.ev.push({k:'ninreveal',t:f,amb})}
function ninErupt(S,o,e){o.ps=2;o.pt=0;o.pd=0;S.ev.push({k:'ninerupt',t:e})}
function ninTox(S,f,o,e,amt){hurt(S,e,amt,'venom',f);if(e.hp<=0)o.ps=0}            // độc chỉ trừ máu, không đẩy (bản gốc giữ nguyên hướng chạy của nạn nhân)
function ninHit(S,f,o,e,d){if(!ninDmg(S,f,e,NIN.dart,'dart'))return;S.ev.push({k:'nindart',t:f,x:d.x,y:d.y});if(e.hp<=0)return;            // bị chặn hay né thì không dính độc
  e.slow=Math.max(e.slow,NIN.slow);if(o.ps===0){o.ps=1;o.pt=0;o.pd=0;S.ev.push({k:'ninpoison',t:e})}else ninErupt(S,o,e)}
function ninSum(S,f,e,dt){const o=f.o;if(o.sub){o.sub=false;f.sx=f.sy=0;f.kb=0}            // bản gốc tick_summons: chạy cả khi Ninja bị choáng
  if(S.over>=0||f.hp<=0)return;if(o.st!=='aim')o.cd-=dt;o.bomb=Math.max(0,o.bomb-dt);o.open=Math.max(0,o.open-dt);
  if(o.inv>0){o.inv-=dt;if(o.inv<=0)ninReveal(S,f,o,false);else f.ghost=Math.max(f.ghost,o.inv)}
  const lo=NIN.court,hi=K.W-NIN.court;
  for(const d of o.darts.slice()){for(let i=0;i<4;i++){d.x+=d.dx*NIN.dsp*dt/4;d.y+=d.dy*NIN.dsp*dt/4;
      if(e.hp>0&&Math.hypot(e.x-d.x,e.y-d.y)-e.R<NIN.touch){o.darts.splice(o.darts.indexOf(d),1);ninHit(S,f,o,e,d);break}
      if(d.x<lo||d.x>hi||d.y<lo||d.y>hi){o.darts.splice(o.darts.indexOf(d),1);S.ev.push({k:'ninwall',t:f,x:clamp(d.x,lo,hi),y:clamp(d.y,lo,hi),a:Math.atan2(d.dy,d.dx)});break}}}
  if(o.ps===0)return;if(e.hp<=0){o.ps=0;return}
  o.pt+=dt;const t=o.pt+1e-6;
  if(o.ps===1){const due=Math.min(NIN.pticks,Math.floor(t/(NIN.ptime/NIN.pticks)));while(o.pd<due&&o.ps===1){o.pd++;ninTox(S,f,o,e,NIN.ptot/NIN.pticks)}if(o.ps===1&&t>=NIN.ptime)ninErupt(S,o,e)}
  else{const due=Math.floor(t/NIN.eEvery);while(o.pd<due&&o.ps===2){o.pd++;ninTox(S,f,o,e,NIN.eDmg);if(o.ps===2)S.ev.push({k:'nintick',t:e})}if(o.ps===2&&t>=NIN.eTime){o.ps=0;S.ev.push({k:'ninpend',t:e})}}}
function ninSlash(S,f,o,e){o.st='slash';o.t=0;const dx=e.x-f.x,dy=e.y-f.y,q=Math.hypot(dx,dy);
  let hit=e.hp>0&&q<NIN.reach+e.R*.6&&Math.abs(Math.atan2(o.ax*dy-o.ay*dx,o.ax*dx+o.ay*dy))<NIN.arc;if(hit)hit=ninDmg(S,f,e,NIN.slash,'slash');
  S.ev.push({k:'ninslash',t:f,hit,x:e.x,y:e.y,a:Math.atan2(o.ay,o.ax)});
  if(hit){if(e.hp>0){e.kb=.4*1.2;e.vx=o.ax;e.vy=o.ay}}else{o.open=NIN.open;whiff(S,f)}}
function ninCancel(f,o){if(o.st!=='roam'){o.st='roam';o.cd=Math.max(o.cd,.6);f.hold=false}}
function ninSub(S,f,o){const e=S.f[0]===f?S.f[1]:S.f[0],fx=f.x,fy=f.y,lo=f.R+NIN.subIn,hi=K.W-f.R-NIN.subIn;let bx=fx,by=fy,bs=-1;            // chỗ trống: xa đối thủ, xa chỗ cũ
  for(let i=0;i<10;i++){const x=clamp(lo+S.r()*(hi-lo),f.R+NIN.subM,K.W-f.R-NIN.subM),y=clamp(lo+S.r()*(hi-lo),f.R+NIN.subM,K.H-f.R-NIN.subM),s=Math.min(Math.hypot(x-e.x,y-e.y),Math.hypot(x-fx,y-fy)*1.2);if(s>bs){bx=x;by=y;bs=s}}
  f.x=bx;f.y=by;const a=S.r()*TAU;f.vx=Math.cos(a);f.vy=Math.sin(a);f.sx=f.sy=0;f.kb=0;o.inv=NIN.inv;f.ghost=NIN.inv;o.bomb=NIN.dcd;o.cd=Math.min(o.cd,NIN.amb);o.sub=true;
  S.ev.push({k:'ninsub',t:f,fx,fy})}
function ninTick(S,f,e,dt,o,ux,uy){if(e.hp<=0)return;
  if(o.st==='roam'){f.hold=false;if(o.cd>0)return;o.st='aim';o.t=0;o.ax=ux;o.ay=uy;if(!ux&&!uy)o.ax=1;f.hold=true;S.ev.push({k:'ninaim',t:f});return}
  if(o.st==='aim'){o.t+=dt;
    if(e.angry<=0){const rx=e.x-f.x,ry=e.y-f.y,lx=rx*o.ax+ry*o.ay,ly=-rx*o.ay+ry*o.ax,m=e.R*.8;if(lx>-m&&Math.abs(ly)<NIN.lane/2+m){const g=ly>=0?1:-1;e.esc=[-o.ay*g,o.ax*g]}}            // đối thủ thấy làn báo thì lách ra ngang
    if(o.t>=NIN.aim){o.st='throw';o.t=0;o.cd=NIN.every-NIN.aim;if(o.inv>0)ninReveal(S,f,o,true);
      o.darts.push({x:f.x+o.ax*f.R,y:f.y+o.ay*f.R,dx:o.ax,dy:o.ay});S.ev.push({k:'ninthrow',t:f})}return}
  if(o.st==='throw'){o.t+=dt;if(o.t>=NIN.hold){o.st='dash';o.left=NIN.dmax;S.ev.push({k:'nindash',t:f})}return}
  if(o.st==='dash'){const s=NIN.dash*dt,wx=f.x+o.ax*s,wy=f.y+o.ay*s,x=clamp(wx,f.R,K.W-f.R),y=clamp(wy,f.R,K.H-f.R);f.x=x;f.y=y;o.left-=s;
    if((e.hp>0&&Math.hypot(e.x-x,e.y-y)<f.R+e.R+NIN.near)||o.left<=0||x!==wx||y!==wy)ninSlash(S,f,o,e);return}
  if(o.st==='slash'){o.t+=dt;if(o.t>=.12){o.st='rec';o.t=0}return}
  if(o.st==='rec'){o.t+=dt;if(o.t>=NIN.rec){o.st='roam';f.hold=false;const a=Math.atan2(-o.ay,-o.ax)+S.r()*1.8-.9;f.vx=Math.cos(a);f.vy=Math.sin(a)}}}
"""
H["/*@DISPATCH*/"] = """if(o.k==='nin')return ninTick(S,f,e,dt,o,ux,uy);
  """
H["/*@SUM*/"] = "if(f.o.k==='nin')ninSum(S,f,e,dt);"
H["/*@STUN*/"] = "if(f.o.k==='nin')ninCancel(f,f.o);"
H["/*@WORKER*/"] = "const NIN=${JSON.stringify(NIN)};${ninDmg};${ninReveal};${ninErupt};${ninTox};${ninHit};${ninSum};${ninSlash};${ninCancel};${ninSub};${ninTick};"
H["/*@PRE*/"] = """{id:'ninja',name:'Ninja Cat',src:'assets/cats/ninja_cat/000.png',cfg:{orig:'nin',hp:0,dmg:0,spd:0,skills:[]},risk:'medium',
  blurb:'PHI TIÊU ĐỘC 3 giây một lần: thủ thế, làn báo hướng (né được) rồi phóng, trúng 80 và dính độc; ném xong lao theo làn đó TRẢM một nhát 130, chém hụt thì hở sườn. THẾ THÂN: đòn nào trên 100 thì né hết, để lại khúc gỗ và khói, hiện ra ở chỗ trống, tàng hình rồi ÁM KÍCH; đang ra đòn thì không né được. ĐỘC: 5 giây đầu ngấm 40, sau đó phát độc 30 mỗi 0,75 giây. Ý tưởng chiêu của khán giả @DigoMoon.'},
 """
H["/*@FRAMES*/"] = "loadFrames('nin','ninja_cat');"
# frames: sheet index = source frame 0..10 (idle 0, windup 0..4, attack 5..10, recovery 4..0 in the .tres)
H["/*@STICKER*/"] = """if(o.k==='nin'){const p=(a,b)=>clamp(a/b,0,.99),n=o.st==='aim'?Math.round(p(o.t,NIN.aim)*4/.99):o.st==='throw'?5+Math.floor(p(o.t,NIN.hold)*6):o.st==='dash'?5+Math.floor(p(NIN.dmax-o.left,NIN.dmax)*6)
    :o.st==='slash'?8+Math.floor(p(o.t,.12)*3):o.st==='rec'?4-Math.floor(p(o.t,.24)*5):0;return F.st[clamp(n,0,F.st.length-1)]}            // Ninja: thủ thế, phóng, lao, chém, thu tay
  """
NIN_SFX = ["aim", "throw_1", "throw_2", "dart_hit", "dart_wall", "dash", "swing", "slash_hit", "substitute", "reveal", "poison", "erupt", "erupt_tick"]
H["/*@SOUNDS*/"] = "".join(f"nin_{n}:'nin_{n}.wav'," for n in NIN_SFX)
H["/*@EVENTS*/"] = """else if(e.k==='ninaim')sfx('nin_aim',-7);
  else if(e.k==='ninthrow'){V.ninT=(V.ninT||0)+1;sfx(V.ninT%2?'nin_throw_1':'nin_throw_2',-5);V.sq[i]=-.15}
  else if(e.k==='nindash'){sfx('nin_dash',-6);V.fx.push({k:'puff',x:f.x,y:f.y+f.R*.8,t:0,ttl:.45});GL&&GL.emit('dash',{x:f.x,y:f.y})}
  else if(e.k==='ninslash'){sfx('nin_swing',-5);ninV(S,i).cuts.push({x:f.x,y:f.y,a:e.a,hit:e.hit,t:0,ttl:e.hit?.22:.18});
    if(e.hit){sfx('nin_slash_hit',-3);V.freeze=Math.max(V.freeze,.1);V.trauma=Math.min(1,V.trauma+.55);V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.33,r:90,w:7,c:'176,140,255'});if(GL){GL.emit('hit',{x:e.x,y:e.y,big:true,kind:'sword'});GL.emit('slash',{x:e.x,y:e.y,a:-e.a})}}
    else{V.fx.push({k:'num',x:f.x,y:f.y-f.R-34,txt:'HỤT!',t:0,ttl:.9,c:'#dde8ff',s:1.1},{k:'puff',x:f.x,y:f.y+f.R*.8,t:0,ttl:.45});GL&&GL.emit('puff',{x:f.x,y:f.y+f.R*.6})}}
  else if(e.k==='nindart'){sfx('nin_dart_hit',-4);V.fx.push({k:'ring',x:e.x,y:e.y,t:0,ttl:.3,r:40,w:5,c:'125,255,90'});GL&&GL.ninVenom&&GL.ninVenom(e.x,e.y,14)}
  else if(e.k==='ninwall'){sfx('nin_dart_wall',-8);ninV(S,i).walls.push({x:e.x,y:e.y,a:e.a,t:0,ttl:2.2});GL&&GL.emit('puff',{x:e.x,y:e.y})}
  else if(e.k==='ninpoison'){sfx('nin_poison',-8);V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:'TRÚNG ĐỘC',t:0,ttl:1.1,c:'#7dff5a',s:1.2})}
  else if(e.k==='ninerupt'){sfx('nin_erupt',-6);V.trauma=Math.min(1,V.trauma+.3);V.sq[i]=.2;V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:'ĐỘC PHÁT!',t:0,ttl:1.2,c:'#c8ff3a',s:1.4},{k:'ring',x:f.x,y:f.y,t:0,ttl:.43,r:62,w:7,c:'200,255,58'});GL&&GL.ninVenom&&GL.ninVenom(f.x,f.y,22,true)}
  else if(e.k==='nintick'){sfx('nin_erupt_tick',-9);V.fx.push({k:'ring',x:f.x,y:f.y,t:0,ttl:.25,r:f.R*1.1,w:4,c:'125,255,90'});GL&&GL.ninVenom&&GL.ninVenom(f.x,f.y,10)}
  else if(e.k==='ninpend'){GL&&GL.ninVenom&&GL.ninVenom(f.x,f.y,8)}
  else if(e.k==='ninsub'){sfx('nin_substitute',-4);ninV(S,i).logs.push({x:e.fx,y:e.fy,t:0,ttl:1.4,rot:(Math.random()-.5)*.5});V.trauma=Math.min(1,V.trauma+.35);V.freeze=Math.max(V.freeze,.1);
    V.fx.push({k:'num',x:e.fx,y:e.fy-f.R-50,txt:'THẾ THÂN!',t:0,ttl:1.2,c:'#b08cff',s:1.5},{k:'ring',x:e.fx,y:e.fy,t:0,ttl:.3,r:50,w:6,c:'230,232,245'});
    for(let q=0;q<4;q++)V.fx.push({k:'puff',x:e.fx+(Math.random()-.5)*36,y:e.fy+(Math.random()-.5)*24,t:-q*.05,ttl:.6});GL&&GL.ninSmoke&&GL.ninSmoke(e.fx,e.fy,f.x,f.y)}
  else if(e.k==='ninreveal'){sfx('nin_reveal',-8);if(e.amb)V.fx.push({k:'num',x:f.x,y:f.y-f.R-44,txt:'ÁM KÍCH!',t:0,ttl:1.1,c:'#b08cff',s:1.3});GL&&GL.ninSmoke&&GL.ninSmoke(f.x,f.y)}
  else if(e.k==='nindeny'){if(V.t-(V.ninDeny??-9)>.4){V.ninDeny=V.t;V.fx.push({k:'num',x:f.x,y:f.y-f.R-40,txt:e.smoke?'HẾT KHÓI!':'KHÔNG NÉ ĐƯỢC!',t:0,ttl:.9,c:'#ff6b6b',s:1})}}
  """
H["/*@FX*/"] = """if(o.k==='nin')ninFx(S,f,o,tele);
    """
H["/*@DRAWFN*/"] = """// Ninja Cat: phần nhìn (khúc gỗ, phi tiêu cắm tường, vệt chém) chỉ sống trong S.ninV, luật không bao giờ đọc. three.js nhận qua tele.nin.
const ninV=(S,i)=>{const v=S.ninV||(S.ninV=[0,1].map(()=>({logs:[],walls:[],cuts:[]})));return v[i]};
const ninLane=(f,o)=>({kind:'beam',x:f.x,y:f.y,ang:Math.atan2(o.ay,o.ax),len:rayLen(f.x,f.y,o.ax,o.ay,2400*KS,2,K.W-2),w:NIN.lane});
function ninFx(S,f,o,tele){const L=tele.nin||(tele.nin=[]),v=ninV(S,S.f.indexOf(f));
  if(o.st==='aim')tele.push({...ninLane(f,o),prog:clamp(o.t/NIN.aim,0,1),col:[.7,.42,1.5]});
  for(const w of v.walls)L.push({t:'kunai',x:w.x,y:w.y,a:w.a,al:clamp((w.ttl-w.t)*3,0,1)});
  for(const d of o.darts)L.push({t:'kunai',x:d.x,y:d.y,a:Math.atan2(d.dy,d.dx),al:1,fly:true});
  for(const g of v.logs)L.push({t:'log',x:g.x,y:g.y,rot:g.rot,al:clamp((g.ttl-g.t)*3,0,1),pop:clamp(g.t/.1,0,1)});
  for(const c of v.cuts)L.push({t:'cut',x:c.x,y:c.y,a:c.a,r:NIN.reach,p:c.t/c.ttl,hit:c.hit})}
function ninKunai(g,x,y,a,al,fly){g.save();g.translate(x,y);g.rotate(a);g.globalAlpha=al;
  if(fly){g.strokeStyle='rgba(176,140,255,.5)';g.lineWidth=3;g.lineCap='round';g.beginPath();g.moveTo(-10,0);g.lineTo(-34,0);g.stroke()}
  g.fillStyle='#dfe7ff';g.strokeStyle='#14202b';g.lineWidth=1.6;g.beginPath();g.moveTo(10,0);g.lineTo(0,-3.6);g.lineTo(-3,0);g.lineTo(0,3.6);g.closePath();g.fill();g.stroke();
  g.fillStyle='#6b47ab';g.fillRect(-9,-1.5,6,3);g.strokeRect(-9,-1.5,6,3);g.beginPath();g.arc(-11.5,0,2.3,0,TAU);g.stroke();g.restore()}
function ninLog(g,x,y,rot,al,s){g.save();g.translate(x,y);g.rotate(rot);g.scale(s,s);g.globalAlpha=al;g.fillStyle='#b57a45';g.strokeStyle='#14202b';g.lineWidth=2.5;
  g.beginPath();g.roundRect(-34,-13,58,26,9);g.fill();g.stroke();g.fillStyle='#e2b57e';g.beginPath();g.ellipse(24,0,8,13,0,0,TAU);g.fill();g.stroke();
  g.strokeStyle='#8a5a2e';g.lineWidth=1.5;g.beginPath();g.ellipse(24,0,4,7,0,0,TAU);g.stroke();g.beginPath();g.moveTo(-24,-5);g.lineTo(4,-5);g.moveTo(-16,5);g.lineTo(12,5);g.stroke();g.restore()}
function ninDraw(g,S,f,o,gl){const i=S.f.indexOf(f),v=ninV(S,i),dt=V.dt||.016,e=S.f[1-i];
  for(const k of['logs','walls','cuts']){for(const it of v[k])it.t+=dt;v[k]=v[k].filter(it=>it.t<it.ttl)}
  if(gl){if(o.ps>0&&e.hp>0&&Math.random()<dt*(o.ps===2?16:8))GL.emit('bubble',{x:e.x,y:e.y});if(o.st==='dash'&&GL.ninStreak)GL.ninStreak(f.x,f.y,o.ax,o.ay);return}
  if(o.st==='aim'){const z=ninLane(f,o),p=clamp(o.t/NIN.aim,0,1);g.save();samZone(g,z,1);g.fillStyle=`rgba(176,140,255,${.12+.16*p})`;g.fill();g.lineWidth=2.5;g.setLineDash([7,6]);
    g.strokeStyle='rgba(176,140,255,.95)';g.stroke();g.setLineDash([]);samZone(g,z,p);g.fillStyle=`rgba(176,140,255,${.18+.2*p})`;g.fill();g.restore()}
  for(const l of v.logs)ninLog(g,l.x,l.y,l.rot,clamp((l.ttl-l.t)*3,0,1),.6+.4*clamp(l.t/.1,0,1));
  for(const w of v.walls)ninKunai(g,w.x,w.y,w.a,clamp((w.ttl-w.t)*3,0,1),false);
  for(const d of o.darts)ninKunai(g,d.x,d.y,Math.atan2(d.dy,d.dx),1,true);
  for(const c of v.cuts){const p=c.t/c.ttl,op=NIN.arc*(.35+.65*Math.min(1,p*3));g.save();g.translate(c.x,c.y);g.rotate(c.a);g.globalAlpha=1-p;g.lineCap='round';
    g.strokeStyle='#14202b';g.lineWidth=10*(1-p)+2;g.beginPath();g.arc(0,0,NIN.reach*(.8+.2*p),-op,op);g.stroke();g.strokeStyle=c.hit?'#e4d8ff':'#eef3ff';g.lineWidth=6*(1-p)+1;g.stroke();g.restore()}
  if(o.ps>0&&e.hp>0)for(let j=0;j<4;j++){const u=(V.t*1.5+j*.25)%1;g.fillStyle=`rgba(${o.ps===2?'200,255,58':'125,255,90'},${.9*(1-u)})`;g.strokeStyle='rgba(20,60,30,.6)';g.lineWidth=1.5;
    g.beginPath();g.arc(e.x-22+j*15+Math.sin(V.t*5+j)*3,e.y-e.R*.4-u*34,5-u*2,0,TAU);g.fill();g.stroke()}}
"""
H["/*@DRAW*/"] = """if(o&&o.k==='nin')ninDraw(g,S,f,o,gl);
    """

# ------------------------------------------------------------------ src/stage3d.js
J = {}
J["/*@SHADERS*/"] = """// Ninja Cat: vệt chém hình lưỡi liềm quanh mèo (đỉnh ở giữa, hướng +x), mở dần rồi tắt
const NIN_CUT = `uniform float uProg,uHit,uArc;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float r=length(p),a=atan(p.y,p.x),open=uArc*(.35+.65*min(1.,uProg*3.));
  float ang=smoothstep(open,open-.3,abs(a)),band=smoothstep(.62,.82,r)*smoothstep(1.,.9,r),core=smoothstep(.05,0.,abs(r-.86));
  vec3 col=mix(lin(vec3(.86,.9,1.)),lin(vec3(.78,.66,1.)),uHit);float k=1.-uProg;
  gl_FragColor=vec4((col*band*.32+col*core*.55)*ang*k,1.);}`;
"""
J["/*@ARENA*/"] = """if (o.tele && o.tele.nin) this.ninArena(o.tele.nin); else if (this.ninK) this.ninArena([]);
    """
J["/*@METHODS*/"] = """// ---- Ninja Cat: kunai (bay và cắm tường), khúc gỗ thế thân, vệt chém; tất cả vẽ bằng code ----
  ninInit() {
    const tex = draw => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); draw(g); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
    const kunai = tex(g => { g.translate(64, 64); g.lineJoin = 'round'; g.fillStyle = '#dfe7ff'; g.strokeStyle = '#14202b'; g.lineWidth = 5;
      g.beginPath(); g.moveTo(56, 0); g.lineTo(12, -17); g.lineTo(-2, 0); g.lineTo(12, 17); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#6b47ab'; g.fillRect(-36, -7, 34, 14); g.strokeRect(-36, -7, 34, 14); g.beginPath(); g.arc(-46, 0, 10, 0, TAU); g.stroke(); });
    const log = tex(g => { g.translate(64, 64); g.lineWidth = 5; g.strokeStyle = '#14202b'; g.fillStyle = '#b57a45'; g.beginPath(); g.roundRect(-58, -22, 98, 44, 15); g.fill(); g.stroke();
      g.fillStyle = '#e2b57e'; g.beginPath(); g.ellipse(40, 0, 14, 22, 0, 0, TAU); g.fill(); g.stroke(); g.strokeStyle = '#8a5a2e'; g.lineWidth = 3;
      g.beginPath(); g.ellipse(40, 0, 7, 12, 0, 0, TAU); g.stroke(); g.beginPath(); g.moveTo(-42, -8); g.lineTo(8, -8); g.moveTo(-30, 8); g.lineTo(20, 8); g.stroke(); });
    const sprite = (map, order) => { const m = new THREE.Mesh(quad, new THREE.MeshBasicMaterial({ map, transparent: true, depthTest: false, depthWrite: false })); m.renderOrder = order; m.frustumCulled = false; m.visible = false; this.gA.add(m); return m; };
    this.ninK = [...Array(10)].map(() => sprite(kunai, 21)); this.ninL = [...Array(3)].map(() => sprite(log, 18));
    this.ninC = [...Array(2)].map(() => { const m = new THREE.Mesh(quad, flat(NIN_CUT, { uProg: { value: 0 }, uHit: { value: 0 }, uArc: { value: 1.25 } }, ADD)); m.renderOrder = 34; m.frustumCulled = false; m.visible = false; this.gA.add(m); return m; });
  }
  ninArena(list) {            // list: {t:'kunai'|'log'|'cut', ...} theo toạ độ mô phỏng
    if (!this.ninK) this.ninInit(); const X = x => x - 180, Y = y => 180 - y, ks = list.filter(q => q.t === 'kunai'), ls = list.filter(q => q.t === 'log'), cs = list.filter(q => q.t === 'cut');
    this.ninK.forEach((m, j) => { const q = ks[j]; m.visible = !!q; if (!q) return; m.position.set(X(q.x), Y(q.y), 0); m.rotation.z = -q.a; m.scale.setScalar(24); m.material.opacity = q.al;
      if (q.fly) for (let n = 0; n < 2; n++) this.glow.add({ x: X(q.x) - Math.cos(q.a) * rnd(4, 16), y: Y(q.y) + Math.sin(q.a) * rnd(4, 16), vx: rnd(-20, 20), vy: rnd(-20, 20), ttl: rnd(.12, .24), size: rnd(6, 10), r: .9, g: .65, b: 2, drag: 4 }); });
    this.ninL.forEach((m, j) => { const q = ls[j]; m.visible = !!q; if (!q) return; m.position.set(X(q.x), Y(q.y), 0); m.rotation.z = -q.rot; m.scale.setScalar(64 * (.6 + .4 * q.pop)); m.material.opacity = q.al; });
    this.ninC.forEach((m, j) => { const q = cs[j]; m.visible = !!q; if (!q) return; const u = m.material.uniforms; m.position.set(X(q.x), Y(q.y), 0); m.rotation.z = -q.a;
      m.scale.setScalar(q.r * 2 * (.85 + .15 * q.p)); u.uProg.value = q.p; u.uHit.value = q.hit ? 1 : 0; });
  }
  ninSmoke(x1, y1, x2, y2) {            // bom khói (thế thân, hiện hình); x2,y2: chỗ mèo hiện ra thì thêm một dải khói mỏng nối hai chỗ
    const X = x => x - 180, Y = y => 180 - y, S = this.soft;
    for (let i = 0; i < 16; i++) { const a = rnd(TAU), v = rnd(30, 110); S.add({ x: X(x1) + rnd(-8, 8), y: Y(y1) + rnd(-6, 6), vx: Math.cos(a) * v, vy: Math.sin(a) * v * .7 + 10, ttl: rnd(.5, .85), size: rnd(22, 40), grow: 1.1, r: .92, g: .93, b: .98, a: .7, drag: 3 }); }
    for (let i = 0; i < 5; i++) { const a = rnd(TAU), v = rnd(60, 150); S.add({ x: X(x1), y: Y(y1), vx: Math.cos(a) * v, vy: Math.sin(a) * v, ttl: rnd(.5, .75), size: rnd(7, 11), r: .5, g: 1.1, b: .35, a: .9, drag: 2.5, grav: 60 }); }
    if (x2 !== undefined) for (let i = 0; i < 10; i++) { const k = i / 9; S.add({ x: X(x1 + (x2 - x1) * k) + rnd(-4, 4), y: Y(y1 + (y2 - y1) * k) + rnd(-4, 4), vx: 0, vy: 8, ttl: rnd(.2, .32), size: rnd(10, 16), r: .85, g: .85, b: .95, a: .45 }); }
  }
  ninVenom(x, y, n, big) {            // độc: giọt xanh văng ra, phát độc thì thêm vòng
    const X = x - 180, Y = 180 - y, G = this.glow, S = this.soft;
    for (let i = 0; i < n; i++) { const a = rnd(TAU), v = rnd(60, big ? 260 : 170); S.add({ x: X, y: Y, vx: Math.cos(a) * v, vy: Math.sin(a) * v + 40, ttl: rnd(.35, .6), size: rnd(6, 11), r: .35, g: 1.25, b: .3, a: .9, drag: 3, grav: 220 }); }
    for (let i = 0; i < n / 2; i++) G.add({ x: X + rnd(-14, 14), y: Y + rnd(-10, 10), vx: rnd(-30, 30), vy: rnd(20, 70), ttl: rnd(.3, .55), size: rnd(6, 10), r: .5, g: 1.6, b: .3 });
    if (big) this.ringList.push({ x: X, y: Y, r0: 10, r1: 70, ttl: .43, t: 0, col: [.7, 1.7, .3], thick: .12 });
  }
  ninStreak(x, y, ax, ay) {            // vệt lao (mỗi khung khi đang lao)
    const X = x - 180, Y = 180 - y; for (let i = 0; i < 3; i++) this.soft.add({ x: X - ax * rnd(10, 30) + rnd(-6, 6), y: Y + ay * rnd(10, 30) + rnd(-6, 6), vx: -ax * 40, vy: ay * 40, ttl: rnd(.18, .3), size: rnd(12, 20), r: .75, g: .62, b: 1.1, a: .45, drag: 4 });
  }
  """

# ------------------------------------------------------------------ tools/build_cat_frames.py
B = {}
B["# @SOUNDS"] = '''SOUNDS.update({"nin_" + _n: f"sfx/ninja_dart/{_n}.wav" for _n in (
    "aim", "throw_1", "throw_2", "dart_hit", "dart_wall", "dash", "swing", "slash_hit", "substitute", "reveal", "poison", "erupt", "erupt_tick")})
# Ninja Cat (2026-12-01): only the CC0 recordings of sfx/ninja_dart/CREDITS.md. NOT copied: smoke_poof, poison_seep, poison_end (ElevenLabs,
# commercial right not checked) and assets/voices/ninja_cat.ogg (no source record).


def ninja_sheet() -> None:
    """Ninja Cat: frames 0..10 of ../catmeme/assets/cats/ninja_cat with the project's own headband (assets/ninja_dart/headband.png)
    placed like Fighter._head_top + hat_offset (0, 0.13), hat_width 0.62, pivot at the band's centre (fighters/ninja_dart_cat.tres)."""
    src = SRC / "assets" / "cats" / "ninja_cat"
    band = Image.open(SRC / "assets" / "ninja_dart" / "headband.png").convert("RGBA")
    frames, pics = [], []
    for n in range(11):
        im = Image.open(src / f"{n:03d}.png").convert("RGBA")
        a = im.getchannel("A")
        x0, y0, x1, y1 = a.getbbox()
        px, rows = a.load(), max(1, int((y1 - y0) * 0.3))
        xs = [x for y in range(y0, y0 + rows) for x in range(x0, x1, 2) if px[x, y] > 127]
        cx = sum(xs) / len(xs) if xs else (x0 + x1) / 2
        bw = round(0.62 * im.width)
        bh = round(bw * band.height / band.width)
        b = band.resize((bw, bh), Image.LANCZOS)
        im.alpha_composite(b, (round(cx - bw / 2), round(y0 + 0.13 * im.height - bh / 2)))
        pics.append(im)
        frames.append(sticker(im))
    cw, ch = frames[0].size
    cols = math.ceil(math.sqrt(len(frames)))
    sheet = Image.new("RGBA", (cols * cw, math.ceil(len(frames) / cols) * ch), (0, 0, 0, 0))
    for n, f in enumerate(frames):
        sheet.paste(f, ((n % cols) * cw, (n // cols) * ch))
    out = ROOT / "assets" / "cats" / "ninja_cat"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "frames.webp", "WEBP", quality=92, method=6)
    pics[0].save(out / "000.png")
    (out / "frames.json").write_text(json.dumps({"cell": [cw, ch], "cols": cols, "count": len(frames), "idle": 0,
                                                 "source": [f"../catmeme/assets/cats/ninja_cat/{n:03d}.png + ../catmeme/assets/ninja_dart/headband.png" for n in range(11)]},
                                                indent=1), encoding="utf-8")
    print(f"ninja_cat: {len(frames)} frames with headband, cell {cw}x{ch}, {(out / 'frames.webp').stat().st_size // 1024} KB")


'''
B["# @COPIES"] = """ninja_sheet()
    """


def apply(path: Path, table: dict) -> None:
    s = path.read_text(encoding="utf-8")
    assert "/*@NIN-PORT*/" not in s and "def ninja_sheet" not in s and "ninArena(" not in s, f"{path} already has the Ninja Cat port"
    for anchor, code in table.items():
        assert s.count(anchor) == 1, (path.name, anchor, s.count(anchor))
        s = s.replace(anchor, code + anchor)
    path.write_text(s, encoding="utf-8")
    print("patched", path.relative_to(ROOT))


apply(ROOT / "index.html", H)
apply(ROOT / "src" / "stage3d.js", J)
apply(ROOT / "tools" / "build_cat_frames.py", B)
