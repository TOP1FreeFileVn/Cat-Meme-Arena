// Phần hình bằng three.js (chủ dự án 2026-11-30: "giữ nguyên tất cả mèo lẫn kĩ năng, vfx làm lại bằng three js cho đẹp").
// Chỉ vẽ: không chứa luật trận đấu, không đổi kết quả. index.html đưa vị trí, trạng thái và sự kiện vào đây mỗi khung hình.
// Một canvas WebGL duy nhất, được chuyển giữa các khung trưng bày (màn chính, ý tưởng, thẻ mèo) và sân đấu.
// Toạ độ sân đấu nhận vào là toạ độ mô phỏng (0..360, y hướng xuống); bên trong đổi sang gốc giữa sân, y hướng lên.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const TAU = Math.PI * 2, rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const LIN = 'vec3 lin(vec3 c){return pow(c,vec3(2.2));}';
const VERT = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const quad = new THREE.PlaneGeometry(1, 1);
const flat = (frag, uniforms, extra = {}) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: LIN + frag, uniforms, transparent: true, depthTest: false, depthWrite: false, ...extra });
const ADD = { blending: THREE.AdditiveBlending };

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
  c=mix(c,vec3(1.35),uFlash);c+=uTint*t.a;
  c+=smoothstep(.09,0.,abs(vUv.x+vUv.y*.4-uShine))*.55*t.a;                                  // vệt bóng lướt qua sticker
  gl_FragColor=vec4(c,t.a*uAlpha);}`;
const BLOB = 'uniform float uAlpha;varying vec2 vUv;void main(){float r=length(vUv-.5)*2.;gl_FragColor=vec4(lin(vec3(.02,.08,.13)),smoothstep(1.,.25,r)*uAlpha);}';
const RING = `uniform vec3 uColor;uniform float uAlpha,uThick;varying vec2 vUv;
void main(){float r=length(vUv-.5)*2.;float a=smoothstep(uThick,0.,abs(r-(1.-uThick)));a+=.25*smoothstep(1.-uThick,0.,r)*smoothstep(0.,.9,r)*.4;gl_FragColor=vec4(uColor*a*uAlpha,1.);}`;
const SLASH = `uniform float uProg;uniform vec3 uColor;varying vec2 vUv;
void main(){float a=0.;for(int i=-1;i<=1;i++){float y=(vUv.y-.5)*5.-float(i)*1.15+sin(vUv.x*3.1416)*.55;
    float w=.20*sin(vUv.x*3.1416);a+=smoothstep(w,0.,abs(y))*step(vUv.x,uProg*1.4);}
  float fade=1.-smoothstep(.45,1.,uProg);gl_FragColor=vec4(mix(uColor,vec3(3.),a*.5)*a*fade,1.);}`;
const SHIELD = `uniform float uTime,uHit;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float r=length(p),ang=atan(p.y,p.x);
  float rim=smoothstep(.72,.97,r)*smoothstep(1.,.96,r);
  float hex=abs(sin(ang*6.+uTime*1.5))*abs(sin(r*14.-uTime*2.));float body=smoothstep(1.,.2,r)*.10*(.4+hex);
  vec3 col=lin(vec3(1.,.82,.36))*(1.+uHit*2.5);gl_FragColor=vec4(col*(rim*(.85+.35*sin(uTime*4.+ang*3.))+body)*(1.+uHit),1.);}`;
const RAYS = `uniform float uTime;varying vec2 vUv;
void main(){float x=(vUv.x-.5)*2.,y=vUv.y;float half_=mix(.92,.28,y);float cone=smoothstep(half_,half_*.35,abs(x));
  float beams=.75+.25*sin(x*26.+uTime*.7)*sin(x*11.-uTime*.4);float a=cone*beams*(.35+.65*y)*smoothstep(0.,.12,y);
  gl_FragColor=vec4(lin(vec3(1.,.95,.78))*a*.42,1.);}`;
const DISC = `uniform float uTime;uniform vec3 uColor;varying vec2 vUv;
void main(){float r=length(vUv-.5)*2.;float ring=smoothstep(.07,0.,abs(r-.86));float fill=smoothstep(1.,0.,r)*.22;
  float sweep=.6+.4*sin(atan(vUv.y-.5,vUv.x-.5)*2.+uTime*1.6);gl_FragColor=vec4(uColor*(ring*sweep*1.6+fill),1.);}`;
// vùng cảnh báo của chiêu: 0 = đường thẳng (dọc theo x), 1 = quạt (đỉnh ở giữa, hướng +x), 2 = vòng tròn. uProg: tiến độ gồng 0..1
const TELE = `uniform float uKind,uProg,uSpread,uTime,uLock,uLen;uniform vec3 uColor;varying vec2 vUv;
void main(){vec2 p=(vUv-.5)*2.;float inside,edge,along;
  if(uKind<.5){inside=1.;along=vUv.x;edge=max(smoothstep(.86,1.,abs(p.y)),smoothstep(.985,1.,vUv.x)*0.);}
  else{float r=length(p),a=atan(p.y,p.x);inside=step(r,1.);if(uKind<1.5)inside*=step(abs(a),uSpread*.5);along=r;
    edge=smoothstep(.93,1.,r);if(uKind<1.5)edge=max(edge,smoothstep(.035,0.,(uSpread*.5-abs(a))*r));}
  if(inside<.5)discard;
  float dash=step(.5,fract(along*uLen/26.-uTime*1.6));float fill=step(along,uProg);
  float pulse=.85+.15*sin(uTime*(10.+uProg*16.));
  float a=(.16+.20*uProg)+fill*(.22+.18*uProg)+edge*(.35+.55*dash)*pulse+uLock*.18;
  gl_FragColor=vec4(uColor*(1.+edge*.6+fill*.25),clamp(a,0.,.95));}`;
// laser của Mewing Cat: lõi trắng, viền tím chuyển vàng theo aura, nhiễu chạy dọc tia
const LASER = `uniform float uTime,uK,uPower,uLen;varying vec2 vUv;
float h(float n){return fract(sin(n)*43758.5);}float nz(float x){float i=floor(x),f=fract(x);return mix(h(i),h(i+1.),f*f*(3.-2.*f));}
void main(){float y=abs(vUv.y-.5)*2.,x=vUv.x*uLen;vec3 rim=mix(lin(vec3(.73,.65,1.)),lin(vec3(1.,.82,.37)),uK);
  float flick=.75+.25*nz(x*.08-uTime*40.)+.15*sin(x*.3-uTime*60.);
  float core=smoothstep(.22,0.,y),glow=pow(smoothstep(1.,.1,y),2.2)*flick;
  float start=smoothstep(0.,.04,vUv.x);vec3 c=rim*glow*.75+vec3(1.25,1.2,1.1)*core;
  gl_FragColor=vec4(c*uPower*start,1.);}`;
// lửa aura bốc quanh mèo (Mewing Cat): ngọn lửa từ chân lên, to và sáng dần theo aura
const AURA_FX = `uniform float uTime,uK;varying vec2 vUv;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec2 p=(vUv-.5)*2.;p.y+=.15;float r=length(p*vec2(1.,.82));
  float n=nz(vec2(p.x*3.,p.y*2.6-uTime*2.6))*.6+nz(vec2(p.x*6.,p.y*5.-uTime*4.2))*.4;
  float shape=smoothstep(.95,.45,r+n*.35-(p.y+1.)*.10)*smoothstep(.08,.35,r);
  float k=clamp(uK,0.,1.);vec3 col=mix(lin(vec3(.62,.45,1.)),lin(vec3(1.,.78,.3)),k);
  gl_FragColor=vec4(col*(1.3+n)*shape*(.25+.95*k),1.);}`;
/*@SHADERS*/
const POINTS_V = `attribute vec3 aColor;attribute float aSize,aAlpha;uniform float uScale;varying vec3 vC;varying float vA;
void main(){vC=aColor;vA=aAlpha;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;gl_PointSize=aSize*uScale;}`;
const POINTS_GLOW = 'varying vec3 vC;varying float vA;void main(){float d=length(gl_PointCoord-.5)*2.;float a=pow(smoothstep(1.,0.,d),1.6);gl_FragColor=vec4((vC+vec3(1.5)*smoothstep(.35,0.,d))*a*vA,1.);}';
const POINTS_SOFT = 'varying vec3 vC;varying float vA;void main(){float d=length(gl_PointCoord-.5)*2.;float a=smoothstep(1.,.55,d);float rim=smoothstep(.55,.9,d)*smoothstep(1.,.9,d);gl_FragColor=vec4(vC*(1.+rim*.6),a*vA*(.55+rim*.45));}';

class Particles {            // hạt: glow = cộng sáng (tia lửa, bụi sáng), soft = thường (bụi, bọt)
  constructor(max, glow) {
    this.max = max; this.list = [];
    const g = this.geo = new THREE.BufferGeometry();
    for (const [n, k] of [['position', 3], ['aColor', 3], ['aSize', 1], ['aAlpha', 1]]) g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(max * k), k).setUsage(THREE.DynamicDrawUsage));
    this.mat = new THREE.ShaderMaterial({ vertexShader: POINTS_V, fragmentShader: glow ? POINTS_GLOW : POINTS_SOFT, uniforms: { uScale: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false, blending: glow ? THREE.AdditiveBlending : THREE.NormalBlending });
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
    this.scene = new THREE.Scene(); this.t = 0; this.mode = null; this.tex = new WeakMap();
    this.camA = new THREE.OrthographicCamera(-190, 190, 190, -190, -100, 100);
    this.camS = new THREE.PerspectiveCamera(26, 2, 10, 4000);
    this.composer = new EffectComposer(r); this.pass = new RenderPass(this.scene, this.camA); this.composer.addPass(this.pass);
    this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .85, .55, 1.0); this.composer.addPass(this.bloom); this.composer.addPass(new OutputPass());
    this.gA = new THREE.Group(); this.gS = new THREE.Group(); this.gFx = new THREE.Group(); this.scene.add(this.gA, this.gS, this.gFx);
    const mesh = (mat, order, parent) => { const m = new THREE.Mesh(quad, mat); m.renderOrder = order; m.frustumCulled = false; parent.add(m); return m; };
    // ---- sân đấu ----
    this.court = mesh(flat(COURT, { uTime: { value: 0 } }, { transparent: false }), 0, this.gA); this.court.scale.set(380, 380, 1);
    this.cats = [0, 1].map(i => this._cat(this.gA, 20 + i));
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
    this.lasers = [...Array(4)].map(() => { const m = mesh(flat(LASER, { uTime: { value: 0 }, uK: { value: 0 }, uPower: { value: 0 }, uLen: { value: 100 } }, ADD), 31, this.gA); m.visible = false; return m; });
    this.auras = [0, 1].map(() => { const m = mesh(flat(AURA_FX, { uTime: { value: 0 }, uK: { value: 0 } }, ADD), 18, this.gA); m.visible = false; return m; });
    this.boltList = []; this.boltMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 1, 1), transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, vertexColors: true });
    const skelTex = v => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.translate(64, 70); g.scale(1.55, 1.55);
      const ink = '#140e12', bone = v === 'crack' ? '#d9c299' : '#ebdeba', red = v !== 'calm';
      g.fillStyle = ink; g.beginPath(); g.arc(0, -15, 20, 0, TAU); g.fill(); g.fillStyle = bone; g.beginPath(); g.arc(0, -16, 17, 0, TAU); g.fill(); g.fillRect(-11, -7, 22, 11);
      g.fillStyle = ink; g.beginPath(); g.arc(-7, -18, 5, 0, TAU); g.arc(7, -18, 5, 0, TAU); g.fill(); if (red) { g.fillStyle = '#d1384d'; g.beginPath(); g.arc(-7, -18, 2, 0, TAU); g.arc(7, -18, 2, 0, TAU); g.fill(); }
      g.strokeStyle = bone; g.lineCap = 'round'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 3); g.lineTo(0, 25); g.moveTo(-10, 9); g.lineTo(10, 9); g.moveTo(-10, 15); g.lineTo(10, 15);
      for (const sd of [-1, 1]) { g.moveTo(sd * 8, 6); g.lineTo(sd * 21, 16); g.moveTo(0, 24); g.lineTo(sd * 12, 37); } g.stroke();
      if (v === 'crack') { g.strokeStyle = ink; g.lineWidth = 2; g.beginPath(); g.moveTo(-4, -33); g.lineTo(-1, -25); g.lineTo(-6, -20); g.stroke(); g.save(); g.rotate(-.5); g.fillStyle = '#f2c79a'; g.fillRect(3, -36, 20, 7); g.restore(); }
      const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return tx; };
    this.skelTex = { calm: skelTex('calm'), rage: skelTex('rage'), crack: skelTex('crack') };
    this.skels = [...Array(10)].map(() => { const m = new THREE.Mesh(quad, new THREE.MeshBasicMaterial({ map: this.skelTex.calm, transparent: true, depthTest: false, depthWrite: false })); m.renderOrder = 19; m.frustumCulled = false; m.visible = false; this.gA.add(m);
      const sh = mesh(flat(BLOB, { uAlpha: { value: .3 } }), 10, this.gA); sh.visible = false; m.sh = sh; return m; });
    /*@CTOR*/
    // ---- khung trưng bày ----
    this.backdrop = mesh(flat(BACKDROP, { uTime: { value: 0 }, uAspect: { value: 2 } }, { transparent: false }), 0, this.gS);
    this.rays = mesh(flat(RAYS, { uTime: { value: 0 } }, ADD), 5, this.gS);
    this.disc = mesh(flat(DISC, { uTime: { value: 0 }, uColor: { value: new THREE.Color(1.6, 1.3, .5) } }, ADD), 6, this.gS);
    this.showCats = [...Array(3)].map((_, i) => this._cat(this.gS, 20 + i));
    this.vs = mesh(new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false }), 40, this.gS); this.vs.visible = false;
    // ---- hiệu ứng dùng chung ----
    this.soft = new Particles(260, false); this.glow = new Particles(700, true); this.soft.obj.renderOrder = 12; this.glow.obj.renderOrder = 34; this.gFx.add(this.soft.obj, this.glow.obj);
    this.rings = [...Array(14)].map(() => { const m = mesh(flat(RING, { uColor: { value: new THREE.Color() }, uAlpha: { value: 0 }, uThick: { value: .1 } }, ADD), 33, this.gFx); m.visible = false; return m; }); this.ringList = [];
    this.slashes = [...Array(4)].map(() => { const m = mesh(flat(SLASH, { uProg: { value: 0 }, uColor: { value: new THREE.Color(2.2, 1.4, 1.1) } }, ADD), 35, this.gFx); m.visible = false; return m; }); this.slashList = [];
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
      const w = c.h * st.w / st.h; cat.m.position.set(X(c.x), Y(c.y), 0); cat.m.rotation.z = -c.rot; cat.m.scale.set((c.flip ? -1 : 1) * w * (1 + c.q), c.h * (1 - c.q), 1);
      u.uFlash.value = Math.max(0, Math.min(1, c.flash * 9)); u.uAlpha.value = c.alpha * (c.ghost ? .42 : 1); u.uGhost.value = c.ghost ? 1 : 0;
      cat.sh.position.set(X(c.x), Y(c.y + c.h * .41), 0); cat.sh.scale.set(c.h * .72, c.h * .2, 1);
      const sh = this.shields[i]; sh.visible = c.shield && c.visible; if (sh.visible) { sh.position.set(X(c.x), Y(c.y), 0); sh.scale.setScalar(c.h * .98); sh.material.uniforms.uTime.value = this.t; sh.material.uniforms.uHit.value = Math.max(0, c.flash * 7); }
      const tr = o.trails[i]; this.ghosts[i].forEach((g, j) => { const p = tr[j]; g.m.visible = !!p && !!st; if (!p) return;
        g.m.position.set(X(p.x), Y(p.y), 0); g.m.scale.set((c.flip ? -1 : 1) * w, c.h, 1); const gu = g.m.material.uniforms; gu.uAlpha.value = .045 * (j + 1); gu.uGhost.value = c.ghost ? 1 : 0; gu.uTint.value.setRGB(c.ghost ? .1 : .5, c.ghost ? .25 : .32, c.ghost ? .6 : .1); });
    });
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
      m.material.opacity = q.a; m.scale.setScalar(q.s); m.rotation.z = -q.rot; m.position.set(X(q.x), Y(q.y) + (q.h || 0), 0);
      m.sh.position.set(X(q.x), Y(q.y) - q.s * .3, 0); m.sh.scale.set(q.s * .7 * (1 - (q.h || 0) / (q.s * 6)), q.s * .22, 1); m.sh.material.uniforms.uAlpha.value = .3 * q.a; });
    // sét: dải gấp khúc phát sáng, tự tắt sau ttl
    this.boltList = this.boltList.filter(b => { b.t += o.dt || .016; const k = 1 - b.t / b.ttl; if (k <= 0) { this.gA.remove(b.m); b.m.geometry.dispose(); return false; }
      b.m.material.opacity = k * (.6 + .4 * Math.sin(b.t * 110)); return true; });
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
    else if (kind === 'fire') for (let i = n(34); i--;) { const hot = Math.random() < .35; G.add({ x: x + rnd(-.34, .34) * h, y: y + rnd(-.5, -.05) * h, vx: rnd(-10, 10) * k, vy: rnd(55, 120) * k, ttl: rnd(.45, .85), size: rnd(11, 20) * k, r: hot ? 2.2 : 1.9, g: hot ? 1.3 : .55, b: hot ? .4 : .12, a: .8, drag: .6 }); }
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
    for (const [pts, ww] of lines) for (const [wk, ck] of [[ww * 3.2, .35], [ww, 1], [ww * .35, 2.2]]) for (let i = 0; i < pts.length - 1; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1], dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1, nx = -dy / L * wk / 2, ny = dx / L * wk / 2;
      pos.push(ax + nx, ay + ny, 0, ax - nx, ay - ny, 0, bx + nx, by + ny, 0, ax - nx, ay - ny, 0, bx - nx, by - ny, 0, bx + nx, by + ny, 0);
      const c = ck > 2 ? [2.2, 2.2, 2.4] : col.map(v => v * ck); for (let k = 0; k < 6; k++) colA.push(...c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(colA, 3));
    const m = new THREE.Mesh(g, this.boltMat.clone()); m.renderOrder = 37; m.frustumCulled = false; this.gA.add(m); this.boltList.push({ m, t: 0, ttl });
    for (let i = 0; i < 14; i++) this.glow.add({ x: X(x2) + rnd(-6, 6), y: Y(y2) + rnd(-6, 6), vx: rnd(-160, 160), vy: rnd(-60, 200), ttl: rnd(.2, .45), size: rnd(5, 11), r: col[0] * 1.4, g: col[1] * 1.4, b: col[2] * 1.4, drag: 3, grav: 200 });
  }
  /*@METHODS*/
  emit(k, o = {}) {            // o.x, o.y theo toạ độ mô phỏng
    const x = (o.x ?? 180) - 180, y = 180 - (o.y ?? 180), G = this.glow, S = this.soft;
    const burst = (n, sp, col, size, ttl, extra = {}) => { for (let i = 0; i < n; i++) { const a = rnd(TAU), v = sp * rnd(.35, 1); G.add({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, ttl: ttl * rnd(.6, 1), size: size * rnd(.6, 1.2), r: col[0], g: col[1], b: col[2], drag: 4, ...extra }); } };
    const ring = (r1, col, ttl, thick = .12, r0 = 6) => this.ringList.push({ x, y, r0, r1, ttl, t: 0, col, thick });
    if (k === 'hit') { const big = o.big, col = o.kind === 'dart' ? [2, 1.5, .5] : o.kind === 'roar' ? [1.6, 1.6, 1.8] : [2.2, .9, .5];
      burst(big ? 26 : 12, big ? 420 : 260, col, big ? 15 : 11, big ? .5 : .36); burst(big ? 8 : 4, 120, [2, 2, 1.8], 22, .22); ring(big ? 78 : 44, [col[0] * .9, col[1] * .9, col[2] * .9], big ? .36 : .26, big ? .14 : .1); if (big) this.kick = Math.max(this.kick, .035); }
    else if (k === 'bump') { ring(38, [1.4, 1.4, 1.5], .22, .1); burst(6, 180, [1.6, 1.5, 1.2], 9, .28); }
    else if (k === 'slash') { this.slashList.push({ x, y, a: o.a ?? 0, t: 0, ttl: .34 }); burst(8, 220, [2.2, 1.2, .9], 9, .3); }
    else if (k === 'roar') { ring(195, [1.5, 1.4, 1.1], .5, .09, 20); ring(170, [.9, 1.2, 1.6], .62, .05, 10); this.kick = Math.max(this.kick, .05);
      for (let i = 0; i < 28; i++) { const a = i / 28 * TAU + rnd(.1), v = rnd(330, 460); G.add({ x: x + Math.cos(a) * 30, y: y + Math.sin(a) * 30, vx: Math.cos(a) * v, vy: Math.sin(a) * v, ttl: rnd(.3, .5), size: rnd(8, 14), r: 1.5, g: 1.35, b: 1, drag: 2.2 }); } }
    else if (k === 'puff') { for (let i = 0; i < 7; i++) { const a = rnd(TAU), v = rnd(20, 70); S.add({ x: x + rnd(-6, 6), y: y + rnd(-4, 4), vx: Math.cos(a) * v, vy: Math.sin(a) * v * .6 + 14, ttl: rnd(.35, .6), size: rnd(12, 22), grow: 1.2, r: .9, g: .87, b: .78, a: .5, drag: 3 }); } }
    else if (k === 'ghost') { ring(64, [.5, .9, 1.8], .45, .1); burst(14, 150, [.5, .9, 2], 10, .5, { grav: -60 }); }
    else if (k === 'dash') { for (let i = 0; i < 12; i++) S.add({ x: x + rnd(-12, 12), y: y - 26 + rnd(-4, 4), vx: rnd(-60, 60), vy: rnd(10, 50), ttl: rnd(.3, .55), size: rnd(12, 20), grow: 1, r: .92, g: .88, b: .78, a: .5, drag: 3 }); burst(10, 240, [1.8, 1.5, .8], 9, .3); }
    else if (k === 'heal') { G.add({ x: x + rnd(-22, 22), y: y + rnd(-18, 10), vx: rnd(-8, 8), vy: rnd(28, 52), ttl: rnd(.7, 1.1), size: rnd(7, 12), r: .5, g: 1.9, b: .9 }); }
    else if (k === 'bubble') { S.add({ x: x + rnd(-24, 24), y: y + rnd(-10, 18), vx: rnd(-10, 10), vy: rnd(26, 46), ttl: rnd(.6, 1), size: rnd(8, 14), r: .35, g: 1.25, b: .3, a: .85 }); if (Math.random() < .4) G.add({ x: x + rnd(-20, 20), y: y + rnd(-10, 18), vx: 0, vy: 30, ttl: .5, size: 8, r: .4, g: 1.6, b: .3 }); }
    else if (k === 'ko') { ring(300, [2, 1.9, 1.7], .7, .07, 20); ring(210, [2.4, 1.1, .6], .55, .12, 10); burst(70, 620, [2.4, 1.3, .6], 16, .8); burst(30, 300, [2.2, 2.2, 2], 26, .45); this.kick = .09; }
    else if (k === 'confetti') { const cols = [[1, .79, .24], [1, .44, .35], [.37, .84, .63], [.96, .93, .82], [.56, .84, 1]];
      for (let i = 0; i < 100; i++) { const a = Math.PI / 2 + rnd(-1.15, 1.15), v = rnd(200, 520), c = cols[i % 5]; this.conf.push({ x: rnd(-40, 40), y: -170, vx: Math.cos(a) * v, vy: Math.sin(a) * v, rx: rnd(TAU), ry: rnd(TAU), rz: rnd(TAU), wx: rnd(-9, 9), wy: rnd(-9, 9), wz: rnd(-5, 5), c, ttl: rnd(1.7, 2.8) }); } }
    else if (k === 'sparkle') { burst(o.n ?? 34, o.speed ?? 300, o.col ?? [1.1, .9, .45], 8, .9, { grav: 90 }); ring(o.r ?? 150, [.9, .75, .35], .6, .06, 30); }
  }
  // ---- khung trưng bày: list = [{st,x,h,phase,flip}] theo đơn vị thế giới (khung cao 300) ----
  setShow(list, opts = {}) {
    this.show = list; this.showOpts = opts;
    this.showCats.forEach((c, i) => { const s = list[i]; this._set(c, s ? s.st : null); c.m.visible = c.sh.visible = !!(s && s.st); });
    if (opts.vs) { if (!this.vsTex) { this.vsTex = new THREE.CanvasTexture(opts.vs); this.vsTex.colorSpace = THREE.SRGBColorSpace; this.vs.material.map = this.vsTex; this.vs.material.needsUpdate = true; } this.vs.visible = true; this.vs.scale.set(opts.vs.width / opts.vs.height * 46, 46, 1); this.vs.position.set(0, 96, 5); } else this.vs.visible = false;
    this.rays.visible = this.disc.visible = !!opts.spot;
  }
  showFrame(tilt = 0, dt = .016) {
    const t = this.t, asp = this.w / this.h, cam = this.camS; cam.aspect = asp; cam.position.set(tilt * 70, 6, 300 / 2 / Math.tan(cam.fov * Math.PI / 360)); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix();
    const bw = 300 * asp * 1.25; this.backdrop.position.set(0, 0, -60); this.backdrop.scale.set(bw * 1.3, 300 * 1.3, 1); this.backdrop.material.uniforms.uTime.value = t; this.backdrop.material.uniforms.uAspect.value = asp;
    this.show.forEach((s, i) => { const c = this.showCats[i]; if (!s || !c.st) return; const st = c.st, b = Math.sin(t * 2.3 + (s.phase || 0)), w = s.h * st.w / st.h, base = -118;
      c.m.position.set(s.x, base + s.h / 2 + 6 + b * 3.5, 0); c.m.scale.set((s.flip ? -1 : 1) * w * (1 + b * .014), s.h * (1 - b * .014), 1);
      c.m.rotation.set(0, Math.sin(t * .9 + (s.phase || 0)) * .16 + tilt * .5, Math.sin(t * 1.15 + (s.phase || 0)) * .028);
      const u = c.m.material.uniforms; u.uShine.value = ((t * .45 + (s.phase || 0) * .2) % 2.6) - .5; u.uAlpha.value = 1; u.uFlash.value = Math.max(0, u.uFlash.value - .05); u.uGhost.value = 0;
      c.sh.position.set(s.x, base + 2, -1); c.sh.scale.set(w * .82 * (1 - b * .05), s.h * .13, 1); c.sh.material.uniforms.uAlpha.value = .42; });
    if (this.showOpts.spot) { const s = this.show[0], h = s ? s.h : 200; this.rays.position.set(0, 16, -20); this.rays.scale.set(h * 1.9, 320, 1); this.rays.material.uniforms.uTime.value = t;
      this.disc.position.set(0, -116, -2); this.disc.scale.set(h * 1.25, h * .3, 1); this.disc.material.uniforms.uTime.value = t;
      if (Math.random() < .35) this.glow.add({ x: rnd(-h * .55, h * .55), y: rnd(-110, 40), z: rnd(-10, 20), vx: rnd(-5, 5), vy: rnd(10, 26), ttl: rnd(1.4, 2.6), size: rnd(3, 7), r: 1.4, g: 1.25, b: .8, a: .7 });
      if (s && this.showOpts.aura) this.aura(this.showOpts.aura, 0, -112 + s.h / 2, s.h, dt); }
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
      m.position.set(r.x, r.y, 0); m.scale.setScalar(rad * 2); const mu = m.material.uniforms; mu.uColor.value.setRGB(r.col[0], r.col[1], r.col[2]); mu.uAlpha.value = (1 - u) * 1.4; mu.uThick.value = r.thick * (1 - u * .6); });
    this.slashList = this.slashList.filter(s => (s.t += dt) < s.ttl);
    this.slashes.forEach((m, i) => { const s = this.slashList[i]; m.visible = !!s; if (!s) return; m.position.set(s.x, s.y, 0); m.rotation.z = .9 - s.a; m.scale.set(96, 78, 1); m.material.uniforms.uProg.value = s.t / s.ttl; });
    let n = 0; for (const p of this.conf) { p.ttl -= dt; if (p.ttl <= 0) continue; p.vy -= 520 * dt; p.vx *= 1 - 1.2 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.rx += p.wx * dt; p.ry += p.wy * dt; p.rz += p.wz * dt;
      this._m.position.set(p.x, p.y, 0); this._m.rotation.set(p.rx, p.ry, p.rz); this._m.scale.setScalar(Math.min(1, p.ttl * 2.5)); this._m.updateMatrix(); this.confetti.setMatrixAt(n, this._m.matrix); this.confetti.setColorAt(n, new THREE.Color(p.c[0], p.c[1], p.c[2])); this.conf[n++] = p; }
    this.conf.length = n; this.confetti.count = n; this.confetti.instanceMatrix.needsUpdate = true; if (this.confetti.instanceColor) this.confetti.instanceColor.needsUpdate = true;
    this.composer.render(dt);
  }
}
