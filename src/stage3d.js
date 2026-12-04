// Phần hình bằng three.js (chủ dự án 2026-11-30: "giữ nguyên tất cả mèo lẫn kĩ năng, vfx làm lại bằng three js cho đẹp").
// Chỉ vẽ: không chứa luật trận đấu, không đổi kết quả. index.html đưa vị trí, trạng thái và sự kiện vào đây mỗi khung hình.
// Một canvas WebGL duy nhất, được chuyển giữa các khung trưng bày (màn chính, ý tưởng, thẻ mèo) và sân đấu.
// Toạ độ sân đấu nhận vào là toạ độ mô phỏng (0..360, y hướng xuống); bên trong đổi sang gốc giữa sân, y hướng lên.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

const TAU = Math.PI * 2, rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const LIN = 'vec3 lin(vec3 c){return pow(c,vec3(2.2));}';
const VERT = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const quad = new THREE.PlaneGeometry(1, 1);
const flat = (frag, uniforms, extra = {}) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: LIN + frag, uniforms, transparent: true, depthTest: false, depthWrite: false, ...extra });
const ADD = { blending: THREE.AdditiveBlending };
// cộng sáng có alpha (rgb đã nhân alpha): Out = Src.rgb + Dst.rgb*(1-Src.a). Chồng nhiều lớp thì hội tụ thay vì cộng mãi thành trắng,
// và màu sân bị đẩy lùi nên cam / xanh vẫn rõ màu (Gemini 2026-12-02). Chỉ dùng cho shader có xuất alpha đúng.
const PADD = { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
// giữ sắc màu khi vượt 1: co cả ba kênh theo kênh lớn nhất (không kẹp từng kênh, vì kẹp từng kênh làm màu ngả trắng)
const HCAP = 'vec3 hcap(vec3 c,float m0){float m=max(c.r,max(c.g,c.b));return m>m0?c*(m0/m):c;}';

// ---- shader ----
const COURT = `uniform float uTime;varying vec2 vUv;
float rbox(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){vec2 p=(vUv-.5)*380.;float d=rbox(p,vec2(174.),14.);
  vec3 cream=lin(vec3(.965,.925,.82)),sea=lin(vec3(.09,.31,.43));
  vec3 col=mix(lin(vec3(.157,.435,.576)),lin(vec3(.247,.592,.76)),clamp(p.y/348.+.5,0.,1.));
  float c=sin(p.x*.045+uTime*.6)+sin((p.x+p.y)*.03-uTime*.45)+sin(p.y*.05+uTime*.33)+sin((p.x-p.y)*.021+uTime*.2);
  col+=lin(vec3(.35,.62,.72))*smoothstep(1.3,3.4,c)*.16;                                   // vệt sáng lăn tăn như đáy hồ
  float ring=abs(length(p-vec2(0.,-57.))-139.);col=mix(col,cream,smoothstep(2.2,.5,ring)*.17);
  col=mix(col,cream,smoothstep(1.8,.4,abs(p.y+57.))*.15);
  col*=1.-.38*smoothstep(70.,255.,length(p));
  col*=1.-.25*smoothstep(-14.,0.,d);                                                         // bóng đổ sát viền
  col=mix(col,cream*1.05,smoothstep(1.2,0.,abs(d+2.5)-2.));                                   // viền kem
  col=mix(col,sea,smoothstep(0.,1.2,d));gl_FragColor=vec4(col,1.);}`;
const BACKDROP = `uniform float uTime;uniform float uAspect;varying vec2 vUv;
void main(){vec2 p=vec2((vUv.x-.5)*uAspect,vUv.y-.5);
  vec3 col=mix(lin(vec3(.157,.435,.576)),lin(vec3(.247,.592,.76)),vUv.y);
  float c=sin(p.x*9.+uTime*.5)+sin((p.x+p.y)*6.-uTime*.4)+sin(p.y*11.+uTime*.3);col+=lin(vec3(.35,.62,.72))*smoothstep(1.2,2.8,c)*.12;
  vec3 cream=lin(vec3(.965,.925,.82));float fy=-.16;
  col=mix(col,cream,smoothstep(.006,.001,abs(p.y-fy))*.15);
  col=mix(col,cream,smoothstep(.008,.002,abs(length(vec2(p.x,(p.y-fy)*2.6))-.42))*.15);
  col*=1.-.5*smoothstep(.25,.95,length(p));gl_FragColor=vec4(col,1.);}`;
const CAT = `uniform sampler2D map;uniform float uFlash,uAlpha,uGhost,uShine;uniform vec3 uTint;varying vec2 vUv;
void main(){vec4 t=texture2D(map,vUv);vec3 c=t.rgb;
  float g=dot(c,vec3(.3,.6,.1));c=mix(c,mix(vec3(g),vec3(.5,.78,1.)*g*1.5,.65),uGhost);
  c=mix(c,vec3(.98,.96,.92),uFlash*.3);c=min(c+uTint*t.a,vec3(1.));            // không vệt bóng (quy tắc 'không bóng'), không vượt ngưỡng toả sáng
  gl_FragColor=vec4(c,t.a*uAlpha);}`;
const BLOB = 'uniform float uAlpha;varying vec2 vUv;void main(){float r=length(vUv-.5)*2.;gl_FragColor=vec4(lin(vec3(.02,.08,.13)),smoothstep(1.,.25,r)*uAlpha);}';
const RING = HCAP + `uniform vec3 uColor;uniform float uAlpha,uThick;varying vec2 vUv;
void main(){float r=length(vUv-.5)*2.;float a=smoothstep(uThick,0.,abs(r-(1.-uThick)));a+=.03*smoothstep(1.-uThick,0.,r)*smoothstep(0.,.9,r);
  vec3 c=hcap(uColor,1.35);float k=clamp(a*uAlpha,0.,1.);gl_FragColor=vec4(c*k,k*.075);}`;
const SLASH = `uniform float uProg;uniform vec3 uColor;varying vec2 vUv;
void main(){float a=0.;for(int i=-1;i<=1;i++){float y=(vUv.y-.5)*5.-float(i)*1.15+sin(vUv.x*3.1416)*.55;
    float w=.20*sin(vUv.x*3.1416);a+=smoothstep(w,0.,abs(y))*step(vUv.x,uProg*1.4);}
  float fade=1.-smoothstep(.45,1.,uProg);gl_FragColor=vec4(mix(uColor,uColor*1.25+.1,a*.35)*a*fade,clamp(a*fade*.09,0.,.15));}`;
const SHIELD = `uniform float uTime,uHit;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float r=length(p),ang=atan(p.y,p.x);
  float rim=smoothstep(.72,.97,r)*smoothstep(1.,.96,r);
  float hex=abs(sin(ang*6.+uTime*1.5))*abs(sin(r*14.-uTime*2.));float body=smoothstep(1.,.2,r)*.10*(.4+hex);
  vec3 col=lin(vec3(1.,.82,.36))*(1.+uHit*.8);gl_FragColor=vec4(col*(rim*(.85+.35*sin(uTime*4.+ang*3.))+body),1.);}`;
const RAYS = `uniform float uTime;varying vec2 vUv;
void main(){float x=(vUv.x-.5)*2.,y=vUv.y;float half_=mix(.92,.28,y);float cone=smoothstep(half_,half_*.35,abs(x));
  float beams=.75+.25*sin(x*26.+uTime*.7)*sin(x*11.-uTime*.4);float a=cone*beams*(.35+.65*y)*smoothstep(0.,.12,y);
  gl_FragColor=vec4(lin(vec3(1.,.95,.78))*a*.42,1.);}`;
const DISC = `uniform float uTime;uniform vec3 uColor;varying vec2 vUv;
void main(){float r=length(vUv-.5)*2.;float ring=smoothstep(.07,0.,abs(r-.86));float fill=smoothstep(1.,0.,r)*.22;
  float sweep=.6+.4*sin(atan(vUv.y-.5,vUv.x-.5)*2.+uTime*1.6);gl_FragColor=vec4(uColor*(ring*sweep*1.6+fill),1.);}`;
// vùng cảnh báo của chiêu: 0 = đường thẳng (dọc theo x), 1 = quạt (đỉnh ở giữa, hướng +x), 2 = vòng tròn. uProg: tiến độ gồng 0..1
const TELE = HCAP + `uniform float uKind,uProg,uSpread,uTime,uLock,uLen;uniform vec3 uColor;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float inside,edge,along;
  if(uKind<.5){inside=1.;along=vUv.x;edge=max(smoothstep(.86,1.,abs(p.y)),smoothstep(.985,1.,vUv.x)*0.);}
  else{float r=length(p),a=atan(p.y,p.x);inside=step(r,1.);if(uKind<1.5)inside*=step(abs(a),uSpread*.5);along=r;
    edge=smoothstep(.93,1.,r);if(uKind<1.5)edge=max(edge,smoothstep(.035,0.,(uSpread*.5-abs(a))*r));}
  if(inside<.5)discard;
  float dash=step(.5,fract(along*uLen/26.-uTime*1.6));float fill=step(along,uProg);
  float pulse=.85+.15*sin(uTime*(10.+uProg*16.));
  float a=(.16+.20*uProg)+fill*(.22+.18*uProg)+edge*(.35+.55*dash)*pulse+uLock*.18;
  gl_FragColor=vec4(hcap(uColor*(1.+edge*.6+fill*.25),1.15),clamp(a,0.,.95));}`;            // giữ sắc, không quá ngưỡng toả sáng
// laser của Mewing Cat: lõi trắng, viền tím chuyển vàng theo aura, nhiễu chạy dọc tia
const LASER = `uniform float uTime,uK,uPower,uLen;varying vec2 vUv;
float h(float n){return fract(sin(n)*43758.5);}float nz(float x){float i=floor(x),f=fract(x);return mix(h(i),h(i+1.),f*f*(3.-2.*f));}
void main(){float y=abs(vUv.y-.5)*2.,x=vUv.x*uLen;vec3 rim=mix(lin(vec3(.7,.52,1.)),lin(vec3(1.,.74,.22)),uK);
  float flick=.75+.25*nz(x*.08-uTime*40.)+.15*sin(x*.3-uTime*60.);
  float core=smoothstep(.12,0.,y),glow=pow(smoothstep(1.,.1,y),2.4)*flick;
  float start=smoothstep(0.,.04,vUv.x),p=min(uPower,1.25)*start;
  vec3 c=rim*glow*.75+mix(rim,vec3(1.,.96,.88),.5)*core*1.5;
  gl_FragColor=vec4(c*p,clamp((glow*.5+core*.7)*p,0.,.85)*.15);}`;
// lửa aura bốc quanh mèo (Mewing Cat): ngọn lửa từ chân lên, to và sáng dần theo aura
const AURA_FX = `uniform float uTime,uK;varying vec2 vUv;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec2 p=(vUv-.5)*2.;p.y+=.15;float r=length(p*vec2(1.,.82));
  float n=nz(vec2(p.x*3.,p.y*2.6-uTime*2.6))*.6+nz(vec2(p.x*6.,p.y*5.-uTime*4.2))*.4;
  float edge=smoothstep(1.,.7,abs(vUv.x*2.-1.))*smoothstep(1.,.7,abs(vUv.y*2.-1.));
  float shape=smoothstep(.95,.45,r+n*.35-(p.y+1.)*.10)*smoothstep(.28,.62,r)*edge;
  float k=clamp(uK,0.,1.);vec3 col=mix(lin(vec3(.62,.45,1.)),lin(vec3(1.,.72,.18)),k);
  float a=shape*(.18+.48*k);gl_FragColor=vec4(col*(.65+.45*n)*a,a*.55);}`;
// Ninja Cat: vệt chém hình lưỡi liềm quanh mèo (đỉnh ở giữa, hướng +x), mở dần rồi tắt
const NIN_CUT = `uniform float uProg,uHit,uArc;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float r=length(p),a=atan(p.y,p.x),open=uArc*(.35+.65*min(1.,uProg*3.));
  float ang=smoothstep(open,open-.3,abs(a)),band=smoothstep(.62,.82,r)*smoothstep(1.,.9,r),core=smoothstep(.05,0.,abs(r-.86));
  vec3 col=mix(lin(vec3(.86,.9,1.)),lin(vec3(.78,.66,1.)),uHit);float k=1.-uProg;
  gl_FragColor=vec4((col*band*.32+col*core*.55)*ang*k,1.);}`;
// OIIA Cat: 0 = vòng gạch, 1 = cung, 2 = vệt thẳng, 3 = chấm; vòng/cung: uRc bán kính giữa nét, uHw nửa bề dày (theo cạnh quad = 1)
const OIIA_FX = `uniform float uKind,uA0,uA1,uTurn,uSeg,uRc,uHw,uAlpha;uniform vec3 uColor;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float a;
  if(uKind>2.5)a=smoothstep(1.,.75,length(p));
  else if(uKind>1.5)a=smoothstep(1.,.55,abs(p.y));
  else{float r=length(p),ang=atan(p.y,p.x);a=smoothstep(uHw,uHw*.55,abs(r-uRc));
    if(uKind<.5)a*=step(fract((ang-uTurn)/6.2831853*uSeg),.53);else a*=step(mod(ang-uA0,6.2831853),uA1-uA0);}
  if(a<.01)discard;gl_FragColor=vec4(lin(uColor),a*uAlpha);}`;
// Banana Cat: vũng nước mắt (mép gợn, vòng sóng lan, viền bọt), bức sóng (đầu sóng cong có bọt, thân nhạt dần về sau), tia nước mắt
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
// Huh Cat: phòng trong đĩa bay (sàn thép tròn, khe ghép, nan, radar quét, cửa tia kéo ở giữa với lá chắn xoay, vòng đèn chạy quanh mép,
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
  gl_FragColor=vec4((g*glow*.7+vec3(.9,1.15,.95)*core)*uPower*dash*smoothstep(0.,.03,vUv.x),1.);}`;
// Giga Cheems: vệt lửa của nhát chém. uv.x dọc theo nhát chém (0 = đuôi, uHead = đầu đang chạy), đường giữa cong theo sin; ngọn lửa liếm ra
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
/*@SHADERS*/
const POINTS_V = `attribute vec3 aColor;attribute float aSize,aAlpha;uniform float uScale;varying vec3 vC;varying float vA;
void main(){vC=aColor;vA=aAlpha;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;gl_PointSize=aSize*uScale;}`;
const POINTS_GLOW = 'varying vec3 vC;varying float vA;void main(){float d=length(gl_PointCoord-.5)*2.;float a=pow(smoothstep(1.,0.,d),2.2);float m=max(vC.r,max(vC.g,vC.b));vec3 c=m>1.35?vC*(1.35/m):vC;c+=c*.4*smoothstep(.25,0.,d);gl_FragColor=vec4(c*a*vA*1.2,a*vA*.3*min(1.,m));}';
const POINTS_SOFT = 'varying vec3 vC;varying float vA;void main(){float d=length(gl_PointCoord-.5)*2.;float a=smoothstep(1.,.55,d);float rim=smoothstep(.55,.9,d)*smoothstep(1.,.9,d);gl_FragColor=vec4(vC*(1.+rim*.6),a*vA*(.55+rim*.45));}';

class Particles {            // hạt: glow = cộng sáng (tia lửa, bụi sáng), soft = thường (bụi, bọt)
  constructor(max, glow) {
    this.max = max; this.list = [];
    const g = this.geo = new THREE.BufferGeometry();
    for (const [n, k] of [['position', 3], ['aColor', 3], ['aSize', 1], ['aAlpha', 1]]) g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(max * k), k).setUsage(THREE.DynamicDrawUsage));
    this.mat = new THREE.ShaderMaterial({ vertexShader: POINTS_V, fragmentShader: glow ? POINTS_GLOW : POINTS_SOFT, uniforms: { uScale: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false, ...(glow ? PADD : { blending: THREE.NormalBlending }) });
    this.obj = new THREE.Points(g, this.mat); this.obj.frustumCulled = false;
  }
  add(p) { if (this.list.length >= this.max) this.list.shift(); this.list.push({ t: 0, drag: 0, grav: 0, grow: 0, z: 0, ...p }); }
  clear() { this.list.length = 0; }
  update(dt) {
    const L = this.list, P = this.geo.attributes.position.array, C = this.geo.attributes.aColor.array, S = this.geo.attributes.aSize.array, A = this.geo.attributes.aAlpha.array; let n = 0;
    for (let i = 0; i < L.length; i++) {
      const p = L[i]; p.t += dt; if (p.t >= p.ttl) continue;
      const k = Math.max(0, 1 - p.drag * dt); p.vx *= k; p.vy = p.vy * k - p.grav * dt; p.x += p.vx * dt; p.y += p.vy * dt;
      const u = p.t / p.ttl; P[n * 3] = p.x; P[n * 3 + 1] = p.y; P[n * 3 + 2] = p.z; C[n * 3] = p.r; C[n * 3 + 1] = p.g; C[n * 3 + 2] = p.b;
      S[n] = p.size * (1 + p.grow * u); A[n] = (p.a ?? 1) * (u < .1 ? u / .1 : 1 - (u - .1) / .9); L[n++] = p;
    }
    L.length = n; this.geo.setDrawRange(0, n); for (const k of ['position', 'aColor', 'aSize', 'aAlpha']) this.geo.attributes[k].needsUpdate = true;
  }
}

export class Stage3D {
  constructor(opts = {}) {
    this.lockQuality = !!opts.lockQuality; this.quality = 2; this.ema = .016; this.frames = 0;            // quality: 2 = nét + toả sáng, 1 = bớt nét, 0 = tắt toả sáng
    const cv = this.canvas = document.createElement('canvas'); cv.className = 'gl';
    const r = this.renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
    r.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); r.setClearColor(0x0b2a3d, 1);
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.05;            // nén phần sáng thành màu đậm thay vì cắt thành trắng (OutputPass áp dụng)
    this.scene = new THREE.Scene(); this.t = 0; this.mode = null; this.tex = new WeakMap();
    this.camA = new THREE.OrthographicCamera(-190, 190, 190, -190, -100, 100);
    this.camS = new THREE.PerspectiveCamera(26, 2, 10, 4000);
    this.composer = new EffectComposer(r); this.pass = new RenderPass(this.scene, this.camA); this.composer.addPass(this.pass);
    this.hdrCap = new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: VERT,            // chồng sáng tới đâu cũng chỉ còn kênh lớn nhất ~2.2, giữ nguyên sắc
      fragmentShader: 'uniform sampler2D tDiffuse;varying vec2 vUv;void main(){vec4 t=texture2D(tDiffuse,vUv);float m=max(t.r,max(t.g,t.b));if(m>1.){float e=m-1.;t.rgb*=(1.+e/(1.+e/1.2))/m;}gl_FragColor=t;}' });
    this.composer.addPass(this.hdrCap);
    this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .42, .25, 1.08); this.composer.addPass(this.bloom); this.composer.addPass(new OutputPass());
    this.gA = new THREE.Group(); this.gS = new THREE.Group(); this.gFx = new THREE.Group(); this.scene.add(this.gA, this.gS, this.gFx);
    const mesh = (mat, order, parent) => { const m = new THREE.Mesh(quad, mat); m.renderOrder = order; m.frustumCulled = false; parent.add(m); return m; };
    // ---- sân đấu ----
    this.court = mesh(flat(COURT, { uTime: { value: 0 } }, { transparent: false }), 0, this.gA); this.court.scale.set(380, 380, 1);
    this.cats = [0, 1].map(i => this._cat(this.gA, 20 + i));
    this.pawT = new Map(); this.pawM = [...Array(4)].map(() => this._paw(this.gA));            // tay mèo của mèo tự làm (src/paws.js): hình, vị trí do index.html tính
    this.ghosts = [0, 1].map(() => [...Array(6)].map(() => this._cat(this.gA, 15, true)));
    this.shields = [0, 1].map(() => { const m = mesh(flat(SHIELD, { uTime: { value: 0 }, uHit: { value: 0 } }, ADD), 30, this.gA); m.visible = false; return m; });
    const star = new THREE.Shape(); for (let q = 0; q < 8; q++) { const rr = q % 2 ? 4 : 12, a = q / 8 * TAU; q ? star.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : star.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); }
    const starGeo = new THREE.ShapeGeometry(star), starMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.1, 1.3), depthTest: false, depthWrite: false });
    this.darts = [...Array(8)].map(() => { const m = new THREE.Mesh(starGeo, starMat); m.renderOrder = 32; m.visible = false; this.gA.add(m); return m; });
    // cuộn len, búi lông (đạn tròn) và vũng dính, bẫy cá, dấu vồ (vẽ trên mặt sân, dưới mèo)
    const disc = new THREE.CircleGeometry(1, 40), edge = new THREE.RingGeometry(.8, 1, 40), bm = o => new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false, ...o });
    this.balls = [...Array(8)].map(() => { const m = new THREE.Mesh(disc, bm({})); m.renderOrder = 32; m.visible = false; this.gA.add(m); return m; });
    this.zoneM = [...Array(12)].map(() => { const g = new THREE.Group(); g.fill = new THREE.Mesh(disc, bm({})); g.edge = new THREE.Mesh(edge, bm({})); g.fill.renderOrder = 8; g.edge.renderOrder = 9;
      g.add(g.fill, g.edge); g.visible = false; this.gA.add(g); return g; });
    this.fishTex = new THREE.TextureLoader().load('assets/ui/sk_mine.png'); this.fishTex.colorSpace = THREE.SRGBColorSpace;            // bẫy cá vẽ bằng chính icon của chiêu
    // ---- hiệu ứng chiêu của mèo có sẵn (vùng cảnh báo, laser, aura, sét, bộ xương) ----
    this.teles = [...Array(6)].map(() => { const m = mesh(flat(TELE, { uKind: { value: 0 }, uProg: { value: 0 }, uSpread: { value: 3 }, uTime: { value: 0 }, uLock: { value: 0 }, uLen: { value: 100 }, uColor: { value: new THREE.Color() } }), 9, this.gA); m.visible = false; return m; });
    this.lasers = [...Array(4)].map(() => { const m = mesh(flat(LASER, { uTime: { value: 0 }, uK: { value: 0 }, uPower: { value: 0 }, uLen: { value: 100 } }, PADD), 31, this.gA); m.visible = false; return m; });
    this.auras = [0, 1].map(() => { const m = mesh(flat(AURA_FX, { uTime: { value: 0 }, uK: { value: 0 } }, PADD), 18, this.gA); m.visible = false; return m; });
    this.boltList = []; this.boltMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 1, 1), transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, vertexColors: true });
    // bộ xương của Larry (_draw_skeleton gốc): 6 nhịp vung tay chân cho mỗi dạng; bị ném thì la hét, cắm đầu thì mắt chéo
    const skelTex = (v, k) => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.translate(64, 62); g.scale(1.42, 1.42);
      const ink = '#140e12', scream = v === 'scream', dizzy = v === 'dizzy', bone = v === 'crack' ? '#d9c299' : '#ebdeba', fl = Math.sin(k / 6 * TAU) * (scream ? .9 : .35), dot = (x, y, r, col) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };
      dot(0, -15, 20, ink); dot(0, -16, 17, bone); g.fillRect(-11, -7, 22, 11); g.lineCap = 'round';
      if (scream) { dot(-7, -19, 5.5, ink); dot(7, -19, 5.5, ink); dot(0, -6, 6, ink); }
      else if (dizzy) { g.strokeStyle = ink; g.lineWidth = 2.5; for (const x of [-7, 7]) { g.beginPath(); g.moveTo(x - 4, -22); g.lineTo(x + 4, -14); g.moveTo(x + 4, -22); g.lineTo(x - 4, -14); g.stroke(); } }
      else for (const x of [-7, 7]) { dot(x, -18, 5, ink); if (v !== 'calm') dot(x, -18, 2, '#d1384d'); }
      const line = (col, w, ...p) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[2], p[3]); g.stroke(); };
      for (const [col, w] of [[ink, 4], [bone, 0]]) { line(col, 5 + w, 0, 3, 0, 25); for (const y of [9, 15]) line(col, 4 + w, -10, y, 10, y); for (const sd of [-1, 1]) { line(col, 5 + w, sd * 8, 6, sd * (19 + 6 * Math.abs(fl)), 20 - 16 * fl * sd); line(col, 5 + w, 0, 24, sd * 12, 37 + 6 * fl * sd); } }
      if (v === 'crack') { g.strokeStyle = ink; g.lineWidth = 2; g.beginPath(); g.moveTo(-4, -33); g.lineTo(-1, -25); g.lineTo(-6, -20); g.stroke(); g.save(); g.rotate(-.5); g.fillStyle = '#f2c79a'; g.fillRect(3, -36, 20, 7); g.restore(); }
      const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return tx; };
    this.skelTex = { dizzy: skelTex('dizzy', 0) }; for (const v of ['calm', 'rage', 'crack', 'scream']) for (let k = 0; k < 6; k++) this.skelTex[v + k] = skelTex(v, k);
    this.skels = [...Array(10)].map(() => { const m = new THREE.Mesh(quad, new THREE.MeshBasicMaterial({ map: this.skelTex.calm0, transparent: true, depthTest: false, depthWrite: false })); m.renderOrder = 19; m.frustumCulled = false; m.visible = false; this.gA.add(m);
      const sh = mesh(flat(BLOB, { uAlpha: { value: .3 } }), 10, this.gA); sh.visible = false; m.sh = sh; return m; });
    // OIIA Cat: ảnh bản sao (dưới mèo), nét vòng/cung/vệt, thêm 6 vùng cảnh báo (mỗi lần xoay có tới 5 vòng đỏ)
    this.oiiaPh = [...Array(20)].map(() => this._cat(this.gA, 16));
    this.oiiaFx = [...Array(48)].map(() => { const m = mesh(flat(OIIA_FX, { uKind: { value: 0 }, uA0: { value: 0 }, uA1: { value: 1 }, uTurn: { value: 0 }, uSeg: { value: 16 }, uRc: { value: .9 }, uHw: { value: .05 }, uAlpha: { value: 1 }, uColor: { value: new THREE.Color() } }), 17, this.gA); m.visible = false; return m; });
    for (let j = 0; j < 6; j++) { const m = mesh(flat(TELE, { uKind: { value: 0 }, uProg: { value: 0 }, uSpread: { value: 3 }, uTime: { value: 0 }, uLock: { value: 0 }, uLen: { value: 100 }, uColor: { value: new THREE.Color() } }), 9, this.gA); m.visible = false; this.teles.push(m); }
    // Banana Cat: vũng (dưới mèo), sóng, tia nước mắt; index.html gọi banWater() mỗi khung trước arena()
    this.banP = [...Array(24)].map(() => { const m = mesh(flat(BAN_PUDDLE, { uTime: { value: 0 }, uA: { value: 1 }, uSeed: { value: 0 } }), 7, this.gA); m.visible = false; return m; });
    this.banW = [...Array(4)].map(() => { const m = mesh(flat(BAN_WAVE, { uTime: { value: 0 }, uA: { value: 1 } }), 26, this.gA); m.visible = false; return m; });
    this.banJ = [...Array(4)].map(() => { const m = mesh(flat(BAN_JET, { uTime: { value: 0 }, uLen: { value: 100 } }), 31, this.gA); m.visible = false; return m; });
    this.banQ = [];
    // ---- Huh Cat: bò có cánh, đĩa bay, tia kéo, phòng trong đĩa bay, laser của Mèo Ngoài Hành Tinh ----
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
      this.huhPortal = [...Array(3)].map(() => { const m = mesh(flat(RING, { uColor: { value: new THREE.Color() }, uAlpha: { value: 0 }, uThick: { value: .08 } }, PADD), 11, this.gA); m.visible = false; return m; }); }
    // Giga Cheems: vệt lửa nhát chém, ảo ảnh lao (Tam Ảnh), màn đen trắng (Đoạn Không)
    this.gchCutM = [...Array(16)].map(() => { const m = mesh(flat(FIRECUT, { uHead: { value: 1 }, uFade: { value: 1 }, uBow: { value: 0 }, uThick: { value: .1 }, uInk: { value: 0 }, uTime: { value: 0 }, uSeed: { value: 0 } }), 36, this.gA); m.visible = false; return m; });
    this.gchGhost = [0, 1].map(() => this._cat(this.gA, 19, true)); this.gchData = [];
    this.gchBW = new GchBWPass(); this.composer.insertPass(this.gchBW, this.composer.passes.length - 1);
    // tứ giác màu (vệt chém của src/rigs.js): một lưới động, toạ độ mô phỏng
    { const n = this.qMax = 3000, g = this.qGeo = new THREE.BufferGeometry(); for (const [k, w] of [['position', 3], ['color', 4]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(n * 6 * w), w).setUsage(THREE.DynamicDrawUsage));
      this.qMesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.qMesh.renderOrder = 33; this.qMesh.frustumCulled = false; this.qMesh.visible = false; this.gA.add(this.qMesh); }
    /*@CTOR*/
    // ---- khung trưng bày ----
    this.backdrop = mesh(flat(BACKDROP, { uTime: { value: 0 }, uAspect: { value: 2 } }, { transparent: false }), 0, this.gS);
    this.sceneP = mesh(new THREE.MeshBasicMaterial({ depthTest: false, depthWrite: false }), 1, this.gS); this.sceneP.visible = false; this.sceneT = {}; this.base = -118;            // cảnh vẽ sẵn sau lưng mèo (assets/bg)
    this.rays = mesh(flat(RAYS, { uTime: { value: 0 } }, ADD), 5, this.gS);
    this.disc = mesh(flat(DISC, { uTime: { value: 0 }, uColor: { value: new THREE.Color(1.6, 1.3, .5) } }, ADD), 6, this.gS);
    this.showCats = [...Array(3)].map((_, i) => this._cat(this.gS, 20 + i)); this.showPaw = [0, 1].map(() => this._paw(this.gS));
    this.vs = mesh(new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false }), 40, this.gS); this.vs.visible = false;
    // ---- hiệu ứng dùng chung ----
    this.soft = new Particles(260, false); this.glow = new Particles(700, true); this.soft.obj.renderOrder = 12; this.glow.obj.renderOrder = 34; this.gFx.add(this.soft.obj, this.glow.obj);
    this.rings = [...Array(14)].map(() => { const m = mesh(flat(RING, { uColor: { value: new THREE.Color() }, uAlpha: { value: 0 }, uThick: { value: .1 } }, PADD), 14, this.gFx); m.visible = false; return m; }); this.ringList = [];
    this.slashes = [...Array(4)].map(() => { const m = mesh(flat(SLASH, { uProg: { value: 0 }, uColor: { value: new THREE.Color(2.2, 1.4, 1.1) } }, PADD), 35, this.gFx); m.visible = false; return m; }); this.slashList = [];
    this.confetti = new THREE.InstancedMesh(new THREE.PlaneGeometry(8, 4.5), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false }), 110);
    this.confetti.renderOrder = 36; this.confetti.frustumCulled = false; this.confetti.count = 0; this.gFx.add(this.confetti); this.conf = []; this._m = new THREE.Object3D();
    this.show = []; this.shake = { x: 0, y: 0 }; this.kick = 0; this.view = { x: 180, y: 180, h: 190 };
  }
  _cat(parent, order, ghost) {
    const mat = flat(CAT, { map: { value: null }, uFlash: { value: 0 }, uAlpha: { value: 1 }, uGhost: { value: 0 }, uShine: { value: -1 }, uTint: { value: new THREE.Color(0, 0, 0) } }, ghost ? ADD : { side: THREE.DoubleSide });
    const m = new THREE.Mesh(quad, mat); m.renderOrder = order; m.frustumCulled = false; m.visible = false; parent.add(m);
    const sh = new THREE.Mesh(quad, flat(BLOB, { uAlpha: { value: .32 } })); sh.renderOrder = 10; sh.frustumCulled = false; sh.visible = false; if (!ghost) parent.add(sh);
    return { m, sh, st: null };
  }
  _texture(st) { let t = this.tex.get(st.c); if (!t) { t = new THREE.CanvasTexture(st.c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; this.tex.set(st.c, t); } return t; }
  _paw(parent) { const m = new THREE.Mesh(quad, new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false })); m.renderOrder = 23; m.frustumCulled = false; m.visible = false; parent.add(m); return m; }
  _pawSet(m, img) { let t = this.pawT.get(img); if (!t) { t = new THREE.Texture(img); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; this.pawT.set(img, t); } if (m.material.map !== t) { m.material.map = t; m.material.needsUpdate = true; } }
  _set(cat, st) { cat.st = st; if (st) cat.m.material.uniforms.map.value = this._texture(st); }

  // ---- gắn canvas vào một khung ----
  mount(el, mode) {
    if (this.canvas.parentNode !== el) el.appendChild(this.canvas);
    const first = this.mode !== mode; this.mode = mode; this.gA.visible = mode === 'arena'; this.gS.visible = mode !== 'arena';
    if (first) { this.soft.clear(); this.glow.clear(); this.ringList.length = 0; this.slashList.length = 0; this.conf.length = 0; this.confetti.count = 0; this.shake.x = this.shake.y = 0; this.kick = 0; }
    this.resize();
  }
  resize() {
    const el = this.canvas.parentNode; if (!el) return; const w = Math.max(2, el.clientWidth), h = Math.max(2, el.clientHeight);
    if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.renderer.setSize(w, h, false); this.composer.setSize(w, h);
  }
  get worldH() { return this.mode === 'arena' ? 2 * this.view.h * (1 - this.kick) : 300; }
  // ---- sân đấu ----
  setFighters(stA, stB) { this._set(this.cats[0], stA); this._set(this.cats[1], stB); for (let i = 0; i < 2; i++) for (const g of this.ghosts[i]) this._set(g, i ? stB : stA); }
  arena(o) {            // o: {cats:[{x,y,h,q,rot,flip,alpha,flash,ghost,shield,visible,shadow}], trails:[[{x,y}]], shots:[{x,y,vx,vy}], shake:{x,y}}
    const X = x => x - 180, Y = y => 180 - y;
    o.cats.forEach((c, i) => {
      const cat = this.cats[i]; if (c.st && c.st !== cat.st) { this._set(cat, c.st); for (const g of this.ghosts[i]) this._set(g, c.st); }
      const st = cat.st, u = cat.m.material.uniforms; cat.m.visible = !!st && c.visible; cat.sh.visible = cat.m.visible && c.shadow; if (!st) return;
      if (st.live && st.dirty) { this._texture(st).needsUpdate = true; st.dirty = false; } const bh = c.bh || c.h;            // mèo có khớp (src/rigs.js): hình vẽ lại mỗi khung, canvas rộng hơn thân
      const w = c.h * st.w / st.h; cat.m.position.set(X(c.x), Y(c.y), 0); cat.m.rotation.z = -c.rot; cat.m.scale.set((c.flip ? -1 : 1) * w * (1 + c.q), c.h * (1 - c.q), 1);
      u.uFlash.value = Math.max(0, Math.min(1, c.flash * 9)); u.uAlpha.value = c.alpha * (c.ghost ? .42 : 1); u.uGhost.value = c.ghost ? 1 : 0;
      cat.sh.position.set(X(c.x), Y(c.y + bh * .41), 0); cat.sh.scale.set(bh * .72, bh * .2, 1);
      const sh = this.shields[i]; sh.visible = c.shield && c.visible; if (sh.visible) { sh.position.set(X(c.x), Y(c.y), 0); sh.scale.setScalar(bh * .98); sh.material.uniforms.uTime.value = this.t; sh.material.uniforms.uHit.value = Math.max(0, c.flash * 7); }
      const tr = o.trails[i]; this.ghosts[i].forEach((g, j) => { const p = tr[j]; g.m.visible = !!p && !!st; if (!p) return;
        g.m.position.set(X(p.x), Y(p.y), 0); g.m.scale.set((c.flip ? -1 : 1) * w, c.h, 1); const gu = g.m.material.uniforms; gu.uAlpha.value = .045 * (j + 1); gu.uGhost.value = c.ghost ? 1 : 0; gu.uTint.value.setRGB(c.ghost ? .1 : .5, c.ghost ? .25 : .32, c.ghost ? .6 : .1); });
    });
    const pw = o.paws || []; this.pawM.forEach((m, j) => { const p = pw[j]; m.visible = !!p && p.a > 0; if (!m.visible) return; this._pawSet(m, p.img); const w = p.h * p.img.naturalWidth / p.img.naturalHeight;
      m.position.set(X(p.x), Y(p.y), 0); m.rotation.z = -p.rot; m.scale.set((p.mir ? -1 : 1) * w, p.h, 1); m.material.opacity = p.a; });
    const bs = o.shots.filter(s => s.ty);
    this.balls.forEach((m, j) => { const s = bs[j]; m.visible = !!s; if (!s) return; const yarn = s.ty === 'yarn'; m.position.set(X(s.x), Y(s.y), 0); m.scale.setScalar(yarn ? 8 : 7);
      m.material.color.setRGB(...(yarn ? [2, .55, .45] : [.6, 1.5, .5])); if (Math.random() < .5) this.soft.add({ x: X(s.x), y: Y(s.y), vx: 0, vy: 6, ttl: .3, size: rnd(5, 9), r: yarn ? 1 : .5, g: yarn ? .45 : .9, b: .4, a: .5 }); });
    // vùng cảnh báo: {kind:'beam'|'fan'|'circle', x,y (gốc), ang (toạ độ mô phỏng), len, w, spread, r, prog, col:[r,g,b], lock}
    const tl = o.tele || [];
    this.teles.forEach((m, j) => { const z = tl[j]; m.visible = !!z; if (!z) return; const u = m.material.uniforms, a = -(z.ang || 0);
      u.uProg.value = z.prog ?? 0; u.uTime.value = this.t; u.uLock.value = z.lock ? 1 : 0; u.uColor.value.setRGB(...(z.col || [1.6, .35, .3]));
      if (z.kind === 'beam') { u.uKind.value = 0; u.uLen.value = z.len; m.scale.set(z.len, z.w, 1); m.rotation.z = a; m.position.set(X(z.x) + Math.cos(a) * z.len / 2, Y(z.y) + Math.sin(a) * z.len / 2, 0); }
      else if (z.kind === 'fan') { u.uKind.value = 1; u.uSpread.value = z.spread; u.uLen.value = z.len; m.scale.set(z.len * 2, z.len * 2, 1); m.rotation.z = a; m.position.set(X(z.x), Y(z.y), 0); }
      else { u.uKind.value = 2; u.uLen.value = z.r * 3; m.scale.set(z.r * 2, z.r * 2, 1); m.rotation.z = 0; m.position.set(X(z.x), Y(z.y), 0); } });
    // laser: {x1,y1,x2,y2,w,power,k}
    const ls = o.lasers || [];
    this.lasers.forEach((m, j) => { const b = ls[j]; m.visible = !!b && b.power > .01; if (!m.visible) return; const dx = b.x2 - b.x1, dy = b.y2 - b.y1, L = Math.hypot(dx, dy) || 1, a = -Math.atan2(dy, dx);
      m.scale.set(L, b.w, 1); m.rotation.z = a; m.position.set(X(b.x1) + Math.cos(a) * L / 2, Y(b.y1) + Math.sin(a) * L / 2, 0);
      const u = m.material.uniforms; u.uTime.value = this.t; u.uK.value = b.k; u.uPower.value = b.power; u.uLen.value = L;
      if (b.power > .3) for (let q = 0; q < 2; q++) this.glow.add({ x: X(b.x2) + rnd(-3, 3), y: Y(b.y2) + rnd(-3, 3), vx: -Math.cos(a) * rnd(60, 220) + rnd(-90, 90), vy: -Math.sin(a) * rnd(60, 220) + rnd(-90, 90), ttl: rnd(.18, .4), size: rnd(4, 9), r: 2, g: 1.1, b: .4, drag: 3, grav: 120 }); });
    // aura quanh mèo: cats[i].mew = 0..1
    o.cats.forEach((c, i) => { const m = this.auras[i]; m.visible = !!c && c.visible && (c.mew || 0) > .01; if (!m.visible) return;
      const s = c.h * (1.9 + .5 * c.mew); m.scale.set(s, s * 1.15, 1); m.position.set(X(c.x), Y(c.y) + c.h * .08, 0); m.material.uniforms.uK.value = c.mew; m.material.uniforms.uTime.value = this.t; });
    // bộ xương của Evil Larry: {x,y,rot,s,a,v:'calm'|'rage'|'crack',h}
    const sk = o.skels || [];
    this.skels.forEach((m, j) => { const q = sk[j]; m.visible = m.sh.visible = !!q; if (!q) return; if (m.material.map !== this.skelTex[q.v]) { m.material.map = this.skelTex[q.v]; m.material.needsUpdate = true; }
      m.material.opacity = q.a; m.scale.setScalar(q.s * 1.09); m.rotation.z = -q.rot; m.position.set(X(q.x), Y(q.y) + (q.h || 0), 0);
      m.sh.position.set(X(q.x), Y(q.y) - q.s * .3, 0); m.sh.scale.set(q.s * .7 * (1 - (q.h || 0) / (q.s * 6)), q.s * .22, 1); m.sh.material.uniforms.uAlpha.value = .3 * q.a; });
    // sét: dải gấp khúc phát sáng, tự tắt sau ttl
    this.boltList = this.boltList.filter(b => { b.t += o.dt || .016; const k = 1 - b.t / b.ttl; if (k <= 0) { this.gA.remove(b.m); b.m.geometry.dispose(); return false; }
      b.m.material.opacity = k * (.6 + .4 * Math.sin(b.t * 110)); return true; });
    if (o.tele && o.tele.nin) this.ninArena(o.tele.nin); else if (this.ninK) this.ninArena([]);
    this.oiiaDraw((o.tele && o.tele.oiia) || []);            // OIIA Cat
    { const q = this.banQ; this.banQ = []; const P = [], W = [], J = []; for (const d of q) { P.push(...d.p); W.push(...d.waves); J.push(...d.jets); }            // Banana Cat
      this.banP.forEach((m, j) => { const p = P[j]; m.visible = !!p; if (!p) return; const s = p.r * 2 * (.7 + .3 * Math.min(1, p.age / .25)); m.scale.set(s, s * .8, 1); m.position.set(X(p.x), Y(p.y), 0);
        const u = m.material.uniforms; u.uTime.value = this.t; u.uA.value = Math.min(1, p.life / .6) * Math.min(1, p.age / .12); u.uSeed.value = j * 1.7; });
      this.banW.forEach((m, j) => { const w = W[j]; m.visible = !!w; if (!w) return; const a = -w.ang, c = Math.cos(a), sn = Math.sin(a); m.scale.set(w.len, w.w, 1); m.rotation.z = a; m.position.set(X(w.x), Y(w.y), 0);
        const u = m.material.uniforms; u.uTime.value = this.t; u.uA.value = w.a;
        if (Math.random() < .8 * w.a) { const sd = rnd(-.45, .45) * w.w; this.soft.add({ x: X(w.x) + c * w.len * .38 - sn * sd, y: Y(w.y) + sn * w.len * .38 + c * sd, vx: c * rnd(60, 160), vy: sn * rnd(60, 160) + 30, ttl: rnd(.25, .5), size: rnd(6, 12), r: .5, g: .6, b: .62, a: .75, drag: 3 }); } });
      this.banJ.forEach((m, j) => { const b = J[j]; m.visible = !!b; if (!b) return; const dx = b.x2 - b.x1, dy = b.y2 - b.y1, L = Math.hypot(dx, dy) || 1, a = -Math.atan2(dy, dx);
        m.scale.set(L, b.w, 1); m.rotation.z = a; m.position.set(X(b.x1) + Math.cos(a) * L / 2, Y(b.y1) + Math.sin(a) * L / 2, 0); const u = m.material.uniforms; u.uTime.value = this.t; u.uLen.value = L;
        if (Math.random() < .6) this.soft.add({ x: X(b.x2) + rnd(-4, 4), y: Y(b.y2) + rnd(-4, 4), vx: -Math.cos(a) * rnd(30, 120) + rnd(-80, 80), vy: -Math.sin(a) * rnd(30, 120) + rnd(-20, 110), ttl: rnd(.25, .45), size: rnd(5, 10), r: .3, g: .55, b: .6, a: .7, drag: 2, grav: 260 }); }); }
    { const hf = this.huhFx || []; this.huhFx = []; this._huh(hf, o, X, Y); }            // Huh Cat (index.html huhFx đưa vào mỗi khung)
    { const cuts = []; let bw = 0;            // Giga Cheems (dữ liệu do index.html gửi bằng gchSet trong cùng khung hình)
      [0, 1].forEach(i => { const d = this.gchData[i], gm = this.gchGhost[i]; gm.m.visible = false; if (!d || d.t !== this.t) return; cuts.push(...d.cuts); bw = Math.max(bw, d.bw || 0);
        if (d.ember) { const [x1, y1, x2, y2] = d.ember; for (let q = 0; q < 3; q++) { const u = Math.random(); this.glow.add({ x: X(x1 + (x2 - x1) * u) + rnd(-2, 2), y: Y(y1 + (y2 - y1) * u) + rnd(-2, 2), vx: rnd(-12, 12), vy: rnd(25, 60), ttl: rnd(.2, .45), size: rnd(4, 8), r: 2.2, g: rnd(.6, 1.1), b: .25, drag: 1 }); } }
        if (d.dash && d.dash.st) { const g = d.dash; this._set(gm, g.st); gm.m.visible = true; gm.m.position.set(X(g.x), Y(g.y), 0); gm.m.scale.set(g.h * g.st.w / g.st.h, g.h, 1); gm.m.rotation.z = 0;
          const u = gm.m.material.uniforms; u.uAlpha.value = g.a * .55; u.uGhost.value = 0; u.uFlash.value = 0; u.uTint.value.setRGB(.9, .35, .05); } });
      this.gchCutM.forEach((m, j) => { const c = cuts[j]; m.visible = !!c; if (!c) return; const dx = c.bx - c.ax, dy = c.by - c.ay, L = Math.hypot(dx, dy) || 1, H = Math.abs(c.bow) * 2 + c.w * 3;
        m.position.set(X((c.ax + c.bx) / 2), Y((c.ay + c.by) / 2), 0); m.rotation.z = -Math.atan2(dy, dx); m.scale.set(L, H, 1); const u = m.material.uniforms;
        u.uHead.value = c.head; u.uFade.value = c.fade; u.uBow.value = -c.bow / H; u.uThick.value = c.w / 2 / H; u.uInk.value = c.ink ? 1 : 0; u.uTime.value = this.t; u.uSeed.value = c.seed || 0; });
      this.gchBW.amt = bw; this.gchBW.live = 1; if (bw > .001) this.gchBW.enabled = true; }
    /*@ARENA*/
    const zs = o.zones || [];
    this.zoneM.forEach((g, j) => { const z = zs[j]; g.visible = !!z; if (!z) return; g.position.set(X(z.x), Y(z.y), 0); const f = g.fill.material, e = g.edge.material;
      if (z.ty !== 'mine' && f.map) { f.map = null; f.needsUpdate = true; f._fish = false; }
      if (z.ty === 'goo') { g.scale.set(z.r, z.r * .8, 1); f.color.setRGB(.35, .95, .45); f.opacity = Math.min(1, z.life * 2) * .45; e.color.setRGB(.5, 1.5, .5); e.opacity = f.opacity; }
      else if (z.ty === 'mine') { const k = 1.7 * (z.arm <= 0 ? 1 + .08 * Math.sin(this.t * 10) : .85); g.scale.set(z.r * k, z.r * k, 1); f.map = this.fishTex; f.color.setRGB(1, 1, 1); f.opacity = z.arm > 0 ? .55 : 1; e.opacity = 0; f.needsUpdate = !f._fish; f._fish = true; }
      else { const k = 1 + .15 * Math.sin(this.t * 18); g.scale.set(z.r * k, z.r * k, 1); f.color.setRGB(1.6, .4, .3); f.opacity = .15; e.color.setRGB(2, .5, .35); e.opacity = .9; } });
    const ds = o.shots.filter(s => !s.ty);
    this.darts.forEach((m, j) => { const s = ds[j]; m.visible = !!s; if (!s) return; m.position.set(X(s.x), Y(s.y), 0); m.rotation.z = -this.t * 26;
      if (Math.random() < .9) this.glow.add({ x: X(s.x) + rnd(-3, 3), y: Y(s.y) + rnd(-3, 3), vx: -s.vx * .12, vy: s.vy * .12, ttl: .28, size: rnd(7, 13), r: 1.6, g: 1.2, b: .5, drag: 3 }); });
    this.shake = o.shake; this.view = o.cam || this.view; o.cats.forEach(c => { if (c && c.aura && c.visible && c.alpha >= 1) this.aura(c.aura, c.x - 180, 180 - c.y, c.h, o.dt || .016); });
  }
  aura(kind, x, y, h, dt) {            // hào quang quanh con mèo (đồ trang trí, không ảnh hưởng trận đấu); x, y theo toạ độ thế giới, h = chiều cao mèo
    if (!kind || kind === 'none') return; const G = this.glow, S = this.soft, k = h / 100, n = rate => { const c = Math.max(0, Math.min(40, rate * dt)), i = Math.floor(c); return i + (Math.random() < c - i ? 1 : 0); };   // không bao giờ âm: số âm làm vòng lặp chạy mãi
    if (kind === 'spark') for (let i = n(14); i--;) G.add({ x: x + rnd(-.45, .45) * h, y: y + rnd(-.5, .5) * h, vx: rnd(-5, 5) * k, vy: rnd(6, 20) * k, ttl: rnd(.5, 1), size: rnd(4, 8) * k, r: 1.7, g: 1.4, b: .6 });
    else if (kind === 'fire') for (let i = n(34); i--;) { const hot = Math.random() < .35; G.add({ x: x + rnd(-.34, .34) * h, y: y + rnd(-.5, -.05) * h, vx: rnd(-10, 10) * k, vy: rnd(55, 120) * k, ttl: rnd(.45, .85), size: rnd(11, 20) * k, r: hot ? 1.25 : 1.05, g: hot ? .7 : .32, b: hot ? .2 : .06, a: .8, drag: .6 }); }
    else if (kind === 'toxic') { for (let i = n(9); i--;) S.add({ x: x + rnd(-.42, .42) * h, y: y + rnd(-.5, .2) * h, vx: rnd(-8, 8) * k, vy: rnd(22, 46) * k, ttl: rnd(.7, 1.2), size: rnd(8, 15) * k, r: .35, g: 1.25, b: .3, a: .8 });
      for (let i = n(8); i--;) G.add({ x: x + rnd(-.4, .4) * h, y: y + rnd(-.5, .3) * h, vx: 0, vy: rnd(20, 40) * k, ttl: rnd(.4, .8), size: rnd(5, 9) * k, r: .4, g: 1.6, b: .3 }); }
    else if (kind === 'bolt') { for (let i = n(30); i--;) { const a = rnd(TAU); G.add({ x: x + Math.cos(a) * h * rnd(.34, .46), y: y + Math.sin(a) * h * rnd(.42, .56), vx: rnd(-40, 40) * k, vy: rnd(-40, 40) * k, ttl: rnd(.06, .16), size: rnd(6, 13) * k, r: .7, g: 1.6, b: 2.4 }); }
      if (Math.random() < dt * 5) { const a = rnd(TAU), b = a + rnd(.5, 1.3), x0 = x + Math.cos(a) * h * .42, y0 = y + Math.sin(a) * h * .5, x1 = x + Math.cos(b) * h * .42, y1 = y + Math.sin(b) * h * .5;
        for (let j = 0; j <= 9; j++) G.add({ x: x0 + (x1 - x0) * j / 9 + rnd(-5, 5) * k, y: y0 + (y1 - y0) * j / 9 + rnd(-5, 5) * k, vx: 0, vy: 0, ttl: rnd(.1, .2), size: rnd(8, 12) * k, r: 1.2, g: 2, b: 2.6 }); } }
    else if (kind === 'ghost') for (let i = n(9); i--;) G.add({ x: x + rnd(-.42, .42) * h, y: y + rnd(-.5, .25) * h, vx: rnd(-10, 10) * k, vy: rnd(16, 36) * k, ttl: rnd(1, 1.7), size: rnd(26, 46) * k, r: .25, g: .5, b: 1.5, a: .22 });
  }
  // sét từ (x1,y1) xuống (x2,y2) (toạ độ mô phỏng): đường gấp khúc chia đôi nhiều lần, vài nhánh rẽ; màu col
  bolt(x1, y1, x2, y2, w, col, ttl = .25) {
    const X = x => x - 180, Y = y => 180 - y, jag = (a, b, lv, rough) => { let pts = [a, b]; for (let l = 0; l < lv; l++) { const n = []; for (let i = 0; i < pts.length - 1; i++) { const p = pts[i], q = pts[i + 1], dx = q[0] - p[0], dy = q[1] - p[1];
          n.push(p, [(p[0] + q[0]) / 2 - dy * rnd(-rough, rough), (p[1] + q[1]) / 2 + dx * rnd(-rough, rough)]); } n.push(pts[pts.length - 1]); pts = n; } return pts; };
    const main = jag([X(x1), Y(y1)], [X(x2), Y(y2)], 6, .2), lines = [[main, w]];
    for (let f = 0; f < 2 + (Math.random() < .5); f++) { const s = main[Math.floor(rnd(main.length * .2, main.length * .75))], dx = main[main.length - 1][0] - main[0][0], dy = main[main.length - 1][1] - main[0][1], L = Math.hypot(dx, dy) || 1, a = Math.atan2(dy, dx) + (Math.random() < .5 ? 1 : -1) * rnd(.5, 1), len = rnd(36, 88);
      lines.push([jag(s, [s[0] + Math.cos(a) * len, s[1] + Math.sin(a) * len], 4, .22), w * .45]); }
    const pos = [], colA = [];
    for (const [pts, ww] of lines) for (const [wk, ck] of [[ww * 3.2, .2], [ww, .8], [ww * .35, 2.2]]) for (let i = 0; i < pts.length - 1; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1], dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1, nx = -dy / L * wk / 2, ny = dx / L * wk / 2;
      pos.push(ax + nx, ay + ny, 0, ax - nx, ay - ny, 0, bx + nx, by + ny, 0, ax - nx, ay - ny, 0, bx - nx, by - ny, 0, bx + nx, by + ny, 0);
      const c = ck > 2 ? [1.35, 1.3, 1.45] : col.map(v => v * ck); for (let k = 0; k < 6; k++) colA.push(...c); }            // lõi sét: sáng vừa đủ toả, không loá
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(colA, 3));
    const m = new THREE.Mesh(g, this.boltMat.clone()); m.renderOrder = 37; m.frustumCulled = false; this.gA.add(m); this.boltList.push({ m, t: 0, ttl });
    for (let i = 0; i < 14; i++) this.glow.add({ x: X(x2) + rnd(-6, 6), y: Y(y2) + rnd(-6, 6), vx: rnd(-160, 160), vy: rnd(-60, 200), ttl: rnd(.2, .45), size: rnd(5, 11), r: col[0] * 1.4, g: col[1] * 1.4, b: col[2] * 1.4, drag: 3, grav: 200 });
  }
  // ---- Ninja Cat: kunai (bay và cắm tường), khúc gỗ thế thân, vệt chém; tất cả vẽ bằng code ----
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
    for (let i = 0; i < 16; i++) { const a = rnd(TAU), v = rnd(30, 110); S.add({ x: X(x1) + rnd(-8, 8), y: Y(y1) + rnd(-6, 6), vx: Math.cos(a) * v, vy: Math.sin(a) * v * .7 + 10, ttl: rnd(.5, .85), size: rnd(22, 40), grow: 1.1, r: .62, g: .63, b: .72, a: .45, drag: 3 }); }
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
  // OIIA Cat: vẽ các danh sách do oiiaLook (index.html) tạo; toạ độ mô phỏng, màu 0..255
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
  banWater(d) { this.banQ.push(d); }            // Banana Cat: vũng, sóng, tia của một con trong khung này (arena() vẽ rồi xoá)
  banSplash(x, y, k = 1) { const X = x - 180, Y = 180 - y;            // nước bắn tung toé (toạ độ mô phỏng), k = độ to
    for (let i = 0; i < 10 * k; i++) { const a = rnd(TAU), v = rnd(60, 200) * k; this.soft.add({ x: X + rnd(-4, 4), y: Y + rnd(-4, 4), vx: Math.cos(a) * v, vy: Math.abs(Math.sin(a)) * v * .8 + 40, ttl: rnd(.3, .6), size: rnd(6, 12) * Math.sqrt(k), r: .3, g: .52, b: .6, a: .8, drag: 2.5, grav: 380 }); }
    this.ringList.push({ x: X, y: Y, r0: 6, r1: 30 * k, ttl: .3, t: 0, col: [.25, .5, .9], thick: .1 }); }
  // Huh Cat: h = {i, room, cow, ufo, lift, aim, fire, zeep, trail} do huhFx (index.html) tính từ trạng thái mô phỏng; toạ độ mô phỏng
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
      if (h.fire) { const f = h.fire; ray(this.huhRay[j], f.x1, f.y1, f.x2, f.y2, 150 * .4 * f.k, .8 * f.k, false);
        if (f.k > .3) for (let q = 0; q < 2; q++) this.glow.add({ x: X(f.x2) + rnd(-3, 3), y: Y(f.y2) + rnd(-3, 3), vx: rnd(-160, 160), vy: rnd(-160, 160), ttl: rnd(.2, .4), size: rnd(5, 10), r: .9, g: 2, b: 1.1, drag: 3 }); }
      if (h.zeep) { const c = this.cats[h.i];            // ZEEP: chớp xanh / tím rồi biến mất, hiện ra sau lưng đối thủ
        if (h.zeep === 'glitch') { const odd = Math.floor(this.t * 30) % 2; c.m.material.uniforms.uTint.value.setRGB(odd ? .5 : -.3, odd ? -.3 : .6, odd ? .5 : -.1); c.m.position.x += rnd(-6.4, 6.4); }
        else if (h.zeep === 'gone') { c.m.visible = false; c.sh.visible = false; } }
      if (h.trail) { const t = h.trail; for (let q = 0; q < 9; q++) { const u = q / 8; glow(t.x1 + (t.x2 - t.x1) * u, t.y1 + (t.y2 - t.y1) * u - 8, (14 + q * 3) * .4 * 1.6 * t.k, [.55, 1, .7], .5 * t.k); } } });
    this.huhRoom.visible = room > 0; if (room > 0) { const u = this.huhRoom.material.uniforms; u.uK.value = room; u.uTime.value = this.t; }
  }
  gchSet(i, d) { d.t = this.t; this.gchData[i] = d; }            // Giga Cheems: vệt chém, ảo ảnh, lửa trên kiếm, độ đen trắng của khung này
  quads(Q) {            // Q: [{p:[x,y × 4], c:[r,g,b,a] (sRGB 0..1)}]
    const n = Math.min(Q.length, this.qMax), A = this.qGeo.attributes, P = A.position.array, C = A.color.array; this.qMesh.visible = n > 0; if (!n) return; let i = 0, j = 0;
    for (let k = 0; k < n; k++) { const { p, c } = Q[k], r = c[0] ** 2.2, g = c[1] ** 2.2, b = c[2] ** 2.2; for (const v of [0, 1, 2, 0, 2, 3]) { P[i++] = p[v * 2] - 180; P[i++] = 180 - p[v * 2 + 1]; P[i++] = 0; C[j++] = r; C[j++] = g; C[j++] = b; C[j++] = c[3]; } }
    this.qGeo.setDrawRange(0, n * 6); for (const a of [A.position, A.color]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 6 * a.itemSize); a.needsUpdate = true; }
  }
  /*@METHODS*/
  emit(k, o = {}) {            // o.x, o.y theo toạ độ mô phỏng
    const x = (o.x ?? 180) - 180, y = 180 - (o.y ?? 180), G = this.glow, S = this.soft;
    const burst = (n, sp, col, size, ttl, extra = {}) => { for (let i = 0; i < n; i++) { const a = rnd(TAU), v = sp * rnd(.35, 1); G.add({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, ttl: ttl * rnd(.6, 1), size: size * rnd(.6, 1.2), r: col[0], g: col[1], b: col[2], drag: 4, ...extra }); } };
    const ring = (r1, col, ttl, thick = .12, r0 = 6) => this.ringList.push({ x, y, r0, r1, ttl, t: 0, col, thick });
    if (k === 'hit') { const big = o.big, col = o.kind === 'dart' ? [1.2, .85, .25] : o.kind === 'roar' ? [.95, .95, 1.1] : [1.3, .5, .22];
      burst(big ? 16 : 9, big ? 400 : 250, col, big ? 11 : 8, big ? .45 : .32); burst(big ? 4 : 2, 130, [col[0], col[1] * .9 + .2, col[2] * .8 + .15], 10, .18); ring(big ? 74 : 42, [col[0] * .75, col[1] * .75, col[2] * .75], big ? .34 : .24, big ? .1 : .08); if (big) this.kick = Math.max(this.kick, .035); }
    else if (k === 'bump') { ring(38, [1.05, .98, .88], .22, .08); burst(6, 180, [1.3, 1.1, .65], 8, .25); }
    else if (k === 'slash') { this.slashList.push({ x, y, a: o.a ?? 0, t: 0, ttl: .34 }); burst(8, 220, [2.2, 1.2, .9], 9, .3); }
    else if (k === 'roar') { ring(195, [.8, .75, .6], .5, .09, 20); ring(170, [.45, .6, .85], .62, .05, 10); this.kick = Math.max(this.kick, .05);
      for (let i = 0; i < 28; i++) { const a = i / 28 * TAU + rnd(.1), v = rnd(330, 460); G.add({ x: x + Math.cos(a) * 30, y: y + Math.sin(a) * 30, vx: Math.cos(a) * v, vy: Math.sin(a) * v, ttl: rnd(.3, .5), size: rnd(8, 14), r: 1.5, g: 1.35, b: 1, drag: 2.2 }); } }
    else if (k === 'puff') { for (let i = 0; i < 7; i++) { const a = rnd(TAU), v = rnd(20, 70); S.add({ x: x + rnd(-6, 6), y: y + rnd(-4, 4), vx: Math.cos(a) * v, vy: Math.sin(a) * v * .6 + 14, ttl: rnd(.35, .6), size: rnd(12, 22), grow: 1.2, r: .9, g: .87, b: .78, a: .5, drag: 3 }); } }
    else if (k === 'ghost') { ring(64, [.5, .9, 1.8], .45, .1); burst(14, 150, [.5, .9, 2], 10, .5, { grav: -60 }); }
    else if (k === 'dash') { for (let i = 0; i < 12; i++) S.add({ x: x + rnd(-12, 12), y: y - 26 + rnd(-4, 4), vx: rnd(-60, 60), vy: rnd(10, 50), ttl: rnd(.3, .55), size: rnd(12, 20), grow: 1, r: .92, g: .88, b: .78, a: .5, drag: 3 }); burst(10, 240, [1.8, 1.5, .8], 9, .3); }
    else if (k === 'heal') { G.add({ x: x + rnd(-22, 22), y: y + rnd(-18, 10), vx: rnd(-8, 8), vy: rnd(28, 52), ttl: rnd(.7, 1.1), size: rnd(7, 12), r: .5, g: 1.9, b: .9 }); }
    else if (k === 'bubble') { S.add({ x: x + rnd(-24, 24), y: y + rnd(-10, 18), vx: rnd(-10, 10), vy: rnd(26, 46), ttl: rnd(.6, 1), size: rnd(8, 14), r: .35, g: 1.25, b: .3, a: .85 }); if (Math.random() < .4) G.add({ x: x + rnd(-20, 20), y: y + rnd(-10, 18), vx: 0, vy: 30, ttl: .5, size: 8, r: .4, g: 1.6, b: .3 }); }
    else if (k === 'ko') { ring(185, [1.3, .58, .15], .55, .055, 16); ring(125, [1.35, .95, .38], .42, .07, 10); burst(36, 560, [1.4, .55, .12], 11, .7); burst(10, 260, [1.3, 1.05, .5], 11, .32); this.kick = .09; }
    else if (k === 'confetti') { const cols = [[1, .79, .24], [1, .44, .35], [.37, .84, .63], [.96, .93, .82], [.56, .84, 1]];
      for (let i = 0; i < 100; i++) { const a = Math.PI / 2 + rnd(-1.15, 1.15), v = rnd(200, 520), c = cols[i % 5]; this.conf.push({ x: rnd(-40, 40), y: -170, vx: Math.cos(a) * v, vy: Math.sin(a) * v, rx: rnd(TAU), ry: rnd(TAU), rz: rnd(TAU), wx: rnd(-9, 9), wy: rnd(-9, 9), wz: rnd(-5, 5), c, ttl: rnd(1.7, 2.8) }); } }
    else if (k === 'chips') { const c = o.grey ? [.7, .74, .8] : [1.2, .95, .4]; for (let i = 0; i < 6; i++) { const a = Math.PI / 2 + rnd(-1, 1), v = rnd(90, 190); G.add({ x: x + rnd(-10, 10), y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, ttl: rnd(.25, .42), size: rnd(5, 8), r: c[0], g: c[1], b: c[2], drag: 2, grav: 420 }); } }            // Mài vuốt: mạt đá
    else if (k === 'shock') { ring(o.r ?? 80, o.col ?? [1, .9, .6], .4, .09, 14); this.kick = Math.max(this.kick, .03); }
    else if (k === 'debris') { for (let i = 0; i < (o.n ?? 10); i++) { const a = rnd(TAU), v = rnd(60, 200); S.add({ x: x + rnd(-8, 8), y: y + rnd(-8, 8), vx: Math.cos(a) * v, vy: Math.sin(a) * v + 40, ttl: rnd(.4, .75), size: rnd(7, 15), grow: .4, r: .62, g: .5, b: .4, a: .8, drag: 3, grav: 300 }); } ring(46, [.85, .78, .66], .3, .08); this.kick = Math.max(this.kick, .04); }            // đập tường: vụn gạch
    else if (k === 'shed') { ring(o.r ?? 150, [.45, 1.05, .75], .45, .07, 20); for (let i = 0; i < 18; i++) { const a = i / 18 * TAU + rnd(.2), v = rnd(120, 260); S.add({ x: x + Math.cos(a) * 14, y: y + Math.sin(a) * 14, vx: Math.cos(a) * v, vy: Math.sin(a) * v, ttl: rnd(.45, .8), size: rnd(10, 18), grow: .8, r: .93, g: .9, b: .82, a: .6, drag: 3.5 }); } this.kick = Math.max(this.kick, .045); }            // Lột xác: lông bay
    else if (k === 'sparkle') { burst(o.n ?? 34, o.speed ?? 300, o.col ?? [1.1, .9, .45], 8, .9, { grav: 90 }); ring(o.r ?? 150, [.9, .75, .35], .6, .06, 30); }
  }
  // ---- khung trưng bày: list = [{st,x,h,phase,flip}] theo đơn vị thế giới (khung cao 300) ----
  setShow(list, opts = {}) {
    this.show = list; this.showOpts = opts;
    this.showCats.forEach((c, i) => { const s = list[i]; this._set(c, s ? s.st : null); c.m.visible = c.sh.visible = !!(s && s.st); });
    if (opts.vs) { if (!this.vsTex) { this.vsTex = new THREE.CanvasTexture(opts.vs); this.vsTex.colorSpace = THREE.SRGBColorSpace; this.vs.material.map = this.vsTex; this.vs.material.needsUpdate = true; } this.vs.visible = true; const vh = opts.vsH || 46; this.vs.scale.set(opts.vs.width / opts.vs.height * vh, vh, 1); this.vs.position.set(0, opts.vsY ?? 96, 5); } else this.vs.visible = false;
    const sc = opts.scene; this.sceneP.visible = false; this.rays.visible = this.disc.visible = !!opts.spot && !sc; this.base = -118;
    if (sc) { let t = this.sceneT[sc.src]; if (!t) { t = this.sceneT[sc.src] = new THREE.TextureLoader().load(sc.src); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; }
      if (this.sceneP.material.map !== t) { this.sceneP.material.map = t; this.sceneP.material.needsUpdate = true; } }
  }
  showFrame(tilt = 0, dt = .016) {
    const t = this.t, asp = this.w / this.h, cam = this.camS; cam.aspect = asp; cam.position.set(tilt * 70, 6, 300 / 2 / Math.tan(cam.fov * Math.PI / 360)); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix();
    const bw = 300 * asp * 1.25; this.backdrop.position.set(0, 0, -60); this.backdrop.scale.set(bw * 1.3, 300 * 1.3, 1); this.backdrop.material.uniforms.uTime.value = t; this.backdrop.material.uniforms.uAspect.value = asp;
    const sc = this.showOpts.scene, im = sc && this.sceneT[sc.src].image; this.sceneP.visible = !!im; this.backdrop.visible = !im;
    if (im) {            // phủ kín khung; điểm chân mèo trong ảnh (foot) nằm ở độ cao sc.at của khung
      const F = (cam.position.z + 60) / cam.position.z, H = 300 * F, ai = im.width / im.height, ph = Math.max(H, H * asp / ai) * 1.05, lim = (ph - H) / 2, off = ph * (.5 - sc.foot);
      const cy = Math.max(-lim, Math.min(lim, (150 - 300 * sc.at) * F - off)); this.sceneP.position.set(0, cy, -60); this.sceneP.scale.set(ph * ai, ph, 1); this.base = (cy + off) / F; }
    this.show.forEach((s, i) => { const c = this.showCats[i]; if (!s || !c.st) return; if (s.anim && s.anim.length) { const fr = s.anim[Math.floor(this.t * (s.fps || 8)) % s.anim.length]; if (fr && c.st !== fr) this._set(c, fr); } const st = c.st, b = Math.sin(t * 2.3 + (s.phase || 0)), w = s.h * st.w / st.h, base = this.base;
      c.m.position.set(s.x, base + s.h / 2 + 6 + b * 3.5, 0); c.m.scale.set((s.flip ? -1 : 1) * w * (1 + b * .014), s.h * (1 - b * .014), 1);
      c.m.rotation.set(0, Math.sin(t * .9 + (s.phase || 0)) * .16 + tilt * .5, Math.sin(t * 1.15 + (s.phase || 0)) * .028);
      const u = c.m.material.uniforms; u.uShine.value = ((t * .45 + (s.phase || 0) * .2) % 2.6) - .5; u.uAlpha.value = 1; u.uFlash.value = Math.max(0, u.uFlash.value - .05); u.uGhost.value = 0;
      c.sh.position.set(s.x, base + 2, -1); c.sh.scale.set(w * .82 * (1 - b * .05), s.h * .13, 1); c.sh.material.uniforms.uAlpha.value = .42; });
    { const s = this.show[0], c = this.showCats[0], img = this.showOpts.paw, ok = !!(img && img.naturalWidth > 0 && s && c.st);            // hai tay của mèo tự làm; tay phải lâu lâu giơ lên vẫy
      this.showPaw.forEach((m, j) => { m.visible = ok; if (!ok) return; this._pawSet(m, img); const R = s.h / 2.75, sx = j ? 1 : -1, b = Math.sin(t * 2.3 + (s.phase || 0)), wv = j && (t % 6) < 1.3 ? Math.sin(Math.PI * (t % 6) / 1.3) : 0, h = R * .95, w = h * img.naturalWidth / img.naturalHeight;
        m.position.set(s.x + sx * R * (.9 + .1 * wv), this.base + s.h / 2 + 6 + b * 3.5 - R * (.58 - 1.3 * wv), 2); m.rotation.z = -(sx * .3 + wv * Math.sin(t * 11) * .4); m.scale.set(sx * w, h, 1); m.material.opacity = 1; }); }
    if (this.showOpts.spot) { const s = this.show[0], h = s ? s.h : 200; this.rays.position.set(0, 16, -20); this.rays.scale.set(h * 1.9, 320, 1); this.rays.material.uniforms.uTime.value = t;
      this.disc.position.set(0, -116, -2); this.disc.scale.set(h * 1.25, h * .3, 1); this.disc.material.uniforms.uTime.value = t;
      if (!sc && Math.random() < .35) this.glow.add({ x: rnd(-h * .55, h * .55), y: rnd(-110, 40), z: rnd(-10, 20), vx: rnd(-5, 5), vy: rnd(10, 26), ttl: rnd(1.4, 2.6), size: rnd(3, 7), r: 1.4, g: 1.25, b: .8, a: .7 });
      if (s && this.showOpts.aura) this.aura(this.showOpts.aura, 0, this.base + 6 + s.h / 2, s.h, dt); }
  }
  flashShow() { for (const c of this.showCats) c.m.material.uniforms.uFlash.value = .45; }
  // ---- mỗi khung hình ----
  render(dt) {
    this.t += dt; this.resize(); const arena = this.mode === 'arena';
    this.ema += (dt - this.ema) * .05; if (!this.lockQuality && ++this.frames > 45 && this.ema > .042 && this.quality > 0) {            // máy yếu: tự hạ chất lượng để giữ mượt
      this.quality--; this.frames = 0; this.ema = .016; if (this.quality === 1) { this.renderer.setPixelRatio(1); this.composer.setPixelRatio(1); this.w = 0; this.resize(); } else this.bloom.enabled = false; }
    this.kick = Math.max(0, this.kick - dt * .35); this.court.material.uniforms.uTime.value = this.t;
    if (arena) { const v = this.view, z = v.h * (1 - this.kick), c = this.camA; c.left = -z; c.right = z; c.top = z; c.bottom = -z;            // khung nhìn do index.html tính (camera ngắm), dùng chung với lớp chữ 2D
      c.position.set(v.x - 180 - this.shake.x, 180 - v.y + this.shake.y, 10); c.updateProjectionMatrix(); }
    this.pass.camera = arena ? this.camA : this.camS;
    const scale = this.h * this.renderer.getPixelRatio() / this.worldH; this.glow.mat.uniforms.uScale.value = this.soft.mat.uniforms.uScale.value = scale;
    this.glow.update(dt); this.soft.update(dt);
    this.ringList = this.ringList.filter(r => (r.t += dt) < r.ttl);
    this.rings.forEach((m, i) => { const r = this.ringList[i]; m.visible = !!r; if (!r) return; const u = r.t / r.ttl, e = 1 - Math.pow(1 - u, 3), rad = r.r0 + (r.r1 - r.r0) * e;
      m.position.set(r.x, r.y, 0); m.scale.setScalar(rad * 2); const mu = m.material.uniforms; mu.uColor.value.setRGB(r.col[0], r.col[1], r.col[2]); mu.uAlpha.value = (1 - u) * .85; mu.uThick.value = r.thick * (1 - u * .6); });
    this.slashList = this.slashList.filter(s => (s.t += dt) < s.ttl);
    this.slashes.forEach((m, i) => { const s = this.slashList[i]; m.visible = !!s; if (!s) return; m.position.set(s.x, s.y, 0); m.rotation.z = .9 - s.a; m.scale.set(96, 78, 1); m.material.uniforms.uProg.value = s.t / s.ttl; });
    let n = 0; for (const p of this.conf) { p.ttl -= dt; if (p.ttl <= 0) continue; p.vy -= 520 * dt; p.vx *= 1 - 1.2 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.rx += p.wx * dt; p.ry += p.wy * dt; p.rz += p.wz * dt;
      this._m.position.set(p.x, p.y, 0); this._m.rotation.set(p.rx, p.ry, p.rz); this._m.scale.setScalar(Math.min(1, p.ttl * 2.5)); this._m.updateMatrix(); this.confetti.setMatrixAt(n, this._m.matrix); this.confetti.setColorAt(n, new THREE.Color(p.c[0], p.c[1], p.c[2])); this.conf[n++] = p; }
    this.conf.length = n; this.confetti.count = n; this.confetti.instanceMatrix.needsUpdate = true; if (this.confetti.instanceColor) this.confetti.instanceColor.needsUpdate = true;
    this.composer.render(dt);
  }
}
