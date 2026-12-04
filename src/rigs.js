// Mèo có khớp: Samurai Cheems và Giga Cheems (chủ dự án 2026-12-03: "con cheem có rút kiếm hay gì đó vài con nó chưa đủ").
// Chép phần nhìn của dự án gốc: ../catmeme/scripts/samurai_cheems_fx.gd và giga_cheems_view.gd (khớp, góc, thời điểm giữ nguyên số gốc).
// Mỗi khung hình vẽ lại con mèo từ các lớp hình gốc vào một canvas; canvas đó là "sticker sống" dùng chung cho three.js và bản 2D.
// Chỉ đọc trạng thái mô phỏng, không ghi ngược lại, nên không đổi kết quả trận đấu.
// Vệt chém là các tứ giác màu (toạ độ sân, 0..360) lấy bằng quads(): three.js vẽ bằng GL.quads, bản 2D tô bằng canvas.

const TAU = Math.PI * 2, KS = .4;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const ease = v => { v = clamp(v, 0, 1); return 1 - (1 - v) ** 3; };
const wrap = a => { a = (a + Math.PI) % TAU; if (a < 0) a += TAU; return a - Math.PI; };
const lerpAng = (a, b, t) => a + wrap(b - a) * t;
const hash = v => { const s = Math.sin(v * 12.9898) * 43758.5453; return s - Math.floor(s); };
// ma trận 2D [a,b,c,d,e,f] như canvas; T = Transform2D(xoay, cỡ, 0, vị trí) của Godot
const T = (r = 0, sx = 1, sy = 1, x = 0, y = 0) => [Math.cos(r) * sx, Math.sin(r) * sx, -Math.sin(r) * sy, Math.cos(r) * sy, x, y];
const mul = (m, n) => [m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]];
const at = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
const around = (c, a) => mul(mul(T(0, 1, 1, c[0], c[1]), T(a)), T(0, 1, 1, -c[0], -c[1]));

// ---------------------------------------------------------------- lớp hình + bóng viền (viền trắng, mép mực như sticker của game)
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
function halo(im, r, color) {
  const p = Math.ceil(r) + 1, t = canvas(im.width, im.height), tg = t.getContext('2d'); tg.drawImage(im, 0, 0); tg.globalCompositeOperation = 'source-atop'; tg.fillStyle = color; tg.fillRect(0, 0, t.width, t.height);
  const c = canvas(im.width + p * 2, im.height + p * 2), g = c.getContext('2d'); for (let a = 0; a < 20; a++) g.drawImage(t, p + Math.cos(a / 20 * TAU) * r, p + Math.sin(a / 20 * TAU) * r); return { c, p };
}
function box(im) {            // phần có hình của lớp (các lớp gốc phần lớn là trong suốt): chỉ giữ phần đó, vẽ nhẹ hơn nhiều
  const c = canvas(im.width, im.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data; let a = c.width, b = c.height, x = 0, y = 0;
  for (let j = 0; j < c.height; j++) for (let i = 0; i < c.width; i++) if (d[(j * c.width + i) * 4 + 3] > 8) { if (i < a) a = i; if (i > x) x = i; if (j < b) b = j; if (j > y) y = j; }
  return { x: a, y: b, w: Math.max(1, x - a + 1), h: Math.max(1, y - b + 1) };
}
async function loadLayers(dir, names, W, H, rim, thin = {}) {            // W,H: cỡ canvas gốc của lớp; rim: độ dày viền (px gốc)
  const L = {};
  await Promise.all(names.map(async n => { const full = new Image(); full.src = `assets/cats/${dir}/rig/${n}.webp`; await full.decode(); const k = full.width / W, r = (thin[n] || rim) * k, B = box(full), im = canvas(B.w, B.h); im.getContext('2d').drawImage(full, -B.x, -B.y);
    L[n] = { im, k, x: B.x / k, y: B.y / k, w: B.w / k, h: B.h / k, white: halo(im, r, '#fff'), ink: halo(im, r + Math.max(1.2, rim * .3 * k), '#14202b') }; }));
  return L;
}
// parts: [lớp, ma trận, gốc x, gốc y, độ đậm] hoặc hàm(g) vẽ thêm; gốc = điểm của lớp đặt vào gốc toạ độ ma trận
function paint(S, M0, parts) {
  const g = S.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, S.c.width, S.c.height); g.imageSmoothingQuality = 'high';
  for (const pass of ['ink', 'white', 'im']) for (const q of parts) {
    if (typeof q === 'function') { if (pass === 'im') { g.setTransform(1, 0, 0, 1, 0, 0); q(g, M0); } continue; }
    const [L, m, ox, oy, a = 1, bare] = q; if (!L || a <= .003 || (bare && pass !== 'im')) continue; g.globalAlpha = a; g.setTransform(...mul(M0, m));
    if (pass === 'im') g.drawImage(L.im, L.x - ox, L.y - oy, L.w, L.h); else { const h = L[pass]; g.drawImage(h.c, L.x - ox - h.p / L.k, L.y - oy - h.p / L.k, h.c.width / L.k, h.c.height / L.k); } }
  g.globalAlpha = 1; S.dirty = true; return S;
}
let slow = 0, ema = 16, lastT = 0;            // máy chậm (khung hình trung bình trên 24 ms): vẽ lại mèo có khớp thưa hơn và giữ vậy tới hết phiên
const due = (S, t, rest) => {
  const n = performance.now(), d = n - lastT; if (d > 4) { if (d < 200) ema += (d - ema) * .03; lastT = n; if (ema > 24 && slow < 2) { slow++; ema = 16; } }
  if (S.tp != null && t >= S.tp && t - S.tp < (rest ? .04 : .0155) * (1 + slow * 1.2)) return false; S.tp = t; return true; };
const live = (px, units) => { const c = canvas(px, px); return { c, white: c, w: px, h: px, g: c.getContext('2d'), live: true, dirty: true, wh: units }; };

// ================================================================ SAMURAI CHEEMS
const SM = { W: 680, H: 647, hat: [230, 119], grip: [317, 366], paw: [292, 505], axis: .32420755, slide: 300, blade: 285, half: 470, res: .6 };
const cx = SM.W / 2, cy = SM.H / 2, GX = SM.grip[0] - cx, GY = SM.grip[1] - cy;
const clearAt = o => clamp(.385 / Math.max(.01, o.pn / 60), .3, .7);            // lúc mũi kiếm ra khỏi bao: 0,385 s sau khi bắt đầu gồng, khớp tiếng rút kiếm
function samWeapon(o, p, ang, face) {            // _weapon_pose: kiếm trượt dọc bao, bao mờ đi, rồi xoay vào nhát chém; thu chiêu thì ngược lại
  let slide = 0, sheath = 1, mix = 0, swing = -.65; const st = o.st;
  if (o.mv === 'D') { if (st === 'charge') { slide = smooth(0, .45, p) * (1 - smooth(.75, 1, p)); sheath = 1 - smooth(.47, .55, p) + smooth(.62, .72, p); } }
  else if (st === 'charge') { const c = clearAt(o); slide = smooth(0, c, p); sheath = 1 - smooth(c + .03, c + .17, p); mix = smooth(c + .07, 1, p); }
  else if (st === 'active') { slide = 1; sheath = 0; mix = 1; swing = lerp(-.65, .4, ease(p)); }
  else if (st === 'link') { slide = 1; sheath = 0; mix = 1; swing = .1; }
  else if (st === 'recover') { sheath = smooth(0, .25, p); slide = 1 - smooth(.3, 1, p); mix = 1 - smooth(0, .3, p); swing = .4; }
  const tx = Math.cos(ang) * face, ty = Math.sin(ang), rot = lerpAng(0, wrap(Math.atan2(ty, tx) + swing - SM.axis), mix), d = SM.slide * slide;
  return { slide, sheath: clamp(sheath, 0, 1), rot, x: GX + lerp(Math.cos(SM.axis + Math.PI) * d, tx * 48, mix), y: GY + lerp(Math.sin(SM.axis + Math.PI) * d, ty * 48 - 20, mix), dir: SM.axis + rot };
}
function samBody(o, p, ang, face, u, t) {            // _body_transform: thụt lùi lấy đà, lao người theo nhát chém, rồi về thế
  const st = o.st; let lean = 0; if (st === 'charge') lean = -.35 * ease(p); else if (st === 'active' || st === 'link') lean = 1; else if (st === 'recover') lean = 1 - ease(p / .35);
  const dx = Math.cos(ang), dy = Math.sin(ang), br = st === 'idle' ? Math.sin(t * 2.5) * .012 : 0, reach = Math.max(lean, 0);
  let oy = dy * 16 * KS * lean; if (st === 'recover' && !o.any) oy += Math.sin(p * Math.PI) * 5 * KS;
  return T(.17 * lean * (dx >= 0 ? 1 : -1), face * (1 - br) * (1 + .14 * reach) * u, (1 + br) * (1 - .07 * reach) * u, dx * 16 * KS * lean, oy);
}

// ================================================================ GIGA CHEEMS
const GM = { W: 572, H: 700, S: [91, 312], E: [56, 415], Wr: [40, 523], G: [55, 598], rest: -2.75, kAxis: .316, kGrip: [267, 350], kGuard: [325, 370], kTip: [600, 459], kS: .933, sheathAng: .5, draw: 1.4, bladeLen: 270, half: 800, res: .42, spin: .32, resheath: .3 };
const gripPic = off => at(mul(mul(around(GM.S, .55 * off), around(GM.E, .3 * off)), around(GM.Wr, .15 * off)), ...GM.G);
const G0 = gripPic(0), SH_END = [G0[0] + Math.cos(GM.sheathAng) * GM.bladeLen * 1.05, G0[1] + Math.sin(GM.sheathAng) * GM.bladeLen * 1.05];
const RAMP = [[.341, .251, .29], [.737, .208, .157], [1, .408, .129], [1, .722, .243], [1, .957, .714]];
const ramp = u => { const x = clamp(u, 0, 1) * 4, i = Math.min(3, x | 0), k = x - i; return RAMP[i].map((v, n) => lerp(v, RAMP[i + 1][n], k)); };

export function makeRigs() {
  const R = { sam: null, gch: null }, V = [{}, {}], cuts = [], smears = [];
  const ok = k => !!R[k];
  loadLayers('samurai_cheems', ['body', 'hat', 'sheath', 'grip', 'blade', 'paw'], SM.W, SM.H, 18, { blade: 8, sheath: 10, grip: 10, paw: 12 }).then(L => R.sam = L).catch(e => console.warn('Không tải được các lớp hình Samurai Cheems', e));
  Promise.all([loadLayers('giga_cheems', ['body', 'arm_l_upper', 'arm_l_fore', 'arm_l_hand', 'arm_r_upper', 'arm_r_fore', 'arm_r_hand'], GM.W, GM.H, 18),
    loadLayers('samurai_cheems', ['sheath', 'grip', 'blade'], SM.W, SM.H, 10)]).then(([a, k]) => R.gch = { ...a, ...k }).catch(e => console.warn('Không tải được các lớp hình Giga Cheems', e));
  const reset = () => { V[0] = {}; V[1] = {}; cuts.length = smears.length = 0; };

  function sam(i, f, e, o, t) {
    const L = R.sam, v = V[i], u = f.R * 3 / SM.W; if (!v.s) v.s = live(Math.round(SM.half * 2 * SM.res), 0); v.s.wh = SM.half * 2 * u; if (!due(v.s, t, o.st === 'idle')) return v.s;
    const z = o.lanes && o.lanes[o.idx], ang = z ? z.ang : 0, p = clamp(o.pt / Math.max(1, o.pn), 0, 1), busy = o.st !== 'idle' && o.st !== 'recover';
    const dir = busy ? Math.cos(ang) : e.x - f.x; if (Math.abs(dir) > .01) v.face = dir > 0 ? -1 : 1; const face = v.face || 1;            // ảnh gốc nhìn sang trái
    const B = samBody(o, p, ang, face, u, t), w = samWeapon(o, p, ang, face), k = SM.res / u, M0 = [k, 0, 0, k, SM.half * SM.res, SM.half * SM.res];
    const K = mul(B, T(w.rot, 1, 1, w.x, w.y)), [gx, gy] = SM.grip, parts = [[L.body, B, cx, cy]], out = w.slide > .03 || w.sheath < .999;
    if (out) parts.push([L.blade, K, gx, gy]);            // lưỡi kiếm đủ dài; bao kiếm vẽ sau che phần còn nằm trong bao
    parts.push([L.sheath, B, cx, cy, w.sheath], [L.grip, K, gx, gy]);
    if (w.slide > .03) parts.push([L.paw, mul(B, T(0, 1, 1, w.x - Math.cos(w.dir) * 30, w.y - Math.sin(w.dir) * 30)), SM.paw[0], SM.paw[1]]);
    if (!o.flame) parts.push([L.hat, mul(B, T(o.st === 'charge' ? -.025 * ease(p) : 0, 1, 1, SM.hat[0] - cx, SM.hat[1] - cy)), SM.hat[0], SM.hat[1]]);
    if (w.sheath > .3 && w.slide > .02 && w.slide < .995) parts.push((g, M) => {            // tia ma sát nhỏ ở miệng bao lúc kiếm đang trượt
      const [mx, my] = at(mul(M, B), GX, GY); g.strokeStyle = '#ffa833'; g.lineWidth = 2; g.lineCap = 'round';
      for (let q = 0; q < 4; q++) { const a = hash(q * 13 + Math.floor(t * 30)) * TAU, r = (10 + 22 * hash(q * 7 + Math.floor(t * 30) * .37)) * SM.res; g.beginPath(); g.moveTo(mx + Math.cos(a) * 3, my + Math.sin(a) * 3); g.lineTo(mx + Math.cos(a) * r, my + Math.sin(a) * r); g.stroke(); } });
    return paint(v.s, M0, parts);
  }
  // nón rơi lúc hoá lửa (_drop_hat): bay lên, rơi xuống sàn, nảy nhẹ rồi mờ đi; vẽ trên lớp 2D (có ở cả hai bản)
  function dropHat(i, f, t) { const face = V[i].face || 1, u = f.R * 3 / SM.W; V[i].hat = { t0: t, u, face, x: f.x + (SM.hat[0] - cx) * u * face, y: f.y + (SM.hat[1] - cy) * u, floor: f.y + f.R * 1.1 }; }
  function drawHat(g, i, t) { const h = V[i].hat, L = R.sam; if (!h || !L) return; const a = t - h.t0; if (a > 1.65) { V[i].hat = null; return; }
    let y = h.y + (-170 * a + 325 * a * a) * KS, sq = 1; if (y > h.floor) { y = h.floor - Math.abs(Math.sin((a - .7) * 11)) * 9 * KS * Math.exp(-Math.max(0, a - .7) * 8); sq = .4; }
    g.save(); g.globalAlpha = clamp((1.65 - a) / .35, 0, 1); g.translate(h.x + h.face * 75 * KS * a, y); g.rotate(Math.min(a * 2.5, 1.35)); g.scale(h.u * h.face, h.u * sq);
    for (const l of [L.hat.ink, L.hat.white]) g.drawImage(l.c, L.hat.x - SM.hat[0] - l.p / L.hat.k, L.hat.y - SM.hat[1] - l.p / L.hat.k, l.c.width / L.hat.k, l.c.height / L.hat.k); g.drawImage(L.hat.im, L.hat.x - SM.hat[0], L.hat.y - SM.hat[1], L.hat.w, L.hat.h); g.restore(); }

  function gchState(i, f, e, o, t) {            // mọi thứ _draw_state / _swing_offset / _body_rot / _base cần
    const v = V[i], m = o.mv, mt = o.mt || 0, k = m && m.k; if (v.was && !m && v.was !== 'D') v.re = t; v.was = k || ''; const re = v.re == null ? 9 : t - v.re;
    if (!m) { const dx = e.x - f.x; if (Math.abs(dx) > 40 * KS) v.face = dx > 0 ? 1 : -1; } else if (v.mv !== m) v.face = e.x > f.x ? 1 : -1; v.mv = m; const face = v.face || -1, pic = a => face < 0 ? a : Math.PI - a;
    let sw = 0, s = 0, b = 0, a = 1, tm = -1; const spinT = .4 - (.9 - o.whip);            // vừa quất kiếm do chạm người: 0,4 s
    if (!m) { sw = .04 * Math.sin(t * 2.1); if (re < GM.resheath) { const r = re / GM.resheath; s = 1 - smooth(.4, 1, r); b = 1 - smooth(0, .4, r); a = smooth(.3, .45, r); } }
    else if (k === 'D') { s = smooth(0, .4, mt) * (1 - smooth(.85, 1.15, mt)); a = clamp(1 - smooth(.42, .55, mt) + smooth(.75, .85, mt), 0, 1); const q = mt - 1.2; if (q > -.08 && q < .3) sw = Math.sin(clamp((q + .08) / .38, 0, 1) * Math.PI) * -1.8; }
    else if (k === 'C') { s = b = 1; a = 0; }
    else { const p = mt / m.warn; s = smooth(0, .5, p); b = smooth(.5, .8, p); a = 1 - smooth(.55, .75, p);
      if (k !== 'E') { const span = k === 'B' ? 2.6 : 2.2, wind = wrap(pic(m.ang) - GM.rest) - span / 2, q = mt - m.warn; sw = q < -.16 ? 0 : q < 0 ? lerp(0, wind - .3, smooth(-.16, 0, q)) : q < .06 ? lerp(wind - .3, wind + span, smooth(0, .06, q)) : lerp(wind + span + .15, 0, smooth(.06, .34, q)); } }
    if (!m && spinT > 0) { s = b = 1; a = 0; tm = (.4 - spinT) / .4 * GM.spin; } else if (k === 'A' || k === 'B') tm = mt - m.warn; else if (k === 'D') tm = mt - 1.2;
    let lift = 0, rotB = 0; if (k === 'E' && mt >= m.warn) { const q = clamp((mt - m.warn) / .6, 0, 1); lift = Math.sin(Math.PI * q) * 170 * KS; rotB = q * TAU * m.side; }            // Bánh Xe Lửa: nhấc lên cao và lộn nhào
    const spinning = tm >= 0 && tm <= GM.spin; if (spinning) rotB += face * TAU * (1 - (1 - tm / GM.spin) ** 3);
    const off = lerp(GM.draw * (1 - (1 - s) ** 2), sw, b), g = gripPic(off), ang = lerpAng(Math.atan2(SH_END[1] - g[1], SH_END[0] - g[0]), GM.rest + off, b), bare = Math.max(clamp(Math.hypot(g[0] - G0[0], g[1] - G0[1]) / GM.bladeLen, 0, 1), b);
    const u = ORIG_R * 3 / GM.H; let lx = 0, ly = -lift, an = 0; if (m && 'ABE'.includes(k) && mt < m.warn) { an = smooth(0, 1, mt / m.warn); lx -= Math.cos(m.ang) * 24 * KS * an; ly -= Math.sin(m.ang) * 24 * KS * an; if (an > .7) { lx += Math.sin(t * 95) * 3 * KS; ly += Math.cos(t * 83) * 3 * KS; } }
    const base = mul(mul(T(0, 1, 1, lx, ly), T(rotB)), mul(T(0, u * -face * (1 + .07 * an), u * (1 - .07 * an)), T(0, 1, 1, -GM.W / 2, -GM.H / 2)));
    return { off, ang, bare, a, u, base, g, cutting: spinning || (k === 'E' && mt >= m.warn && !m.done), wheel: k === 'E', heavy: k === 'B' || k === 'E', lift };
  }
  const ORIG_R = 85 * 1.15 * KS;
  const kat = (base, g, ang) => mul(mul(mul(base, T(0, 1, 1, g[0], g[1])), T(ang - GM.kAxis, GM.kS, GM.kS)), T(0, 1, 1, -GM.kGrip[0], -GM.kGrip[1]));
  function gch(i, f, e, o, t) {
    const L = R.gch, v = V[i]; if (!v.s) v.s = live(Math.round(GM.half * 2 * GM.res), 0); if (f.R <= 0) { v.tr = null; return v.s; } if (!due(v.s, t, !o.mv && o.whip < .5 && (v.re == null || t - v.re > .4))) return v.s;
    const q = gchState(i, f, e, o, t), b = q.base; v.s.wh = GM.half * 2 * q.u;
    const up = mul(b, around(GM.S, .55 * q.off)), fo = mul(up, around(GM.E, .3 * q.off)), ha = mul(fo, around(GM.Wr, .15 * q.off)), K = kat(b, q.g, q.ang), k = GM.res / q.u, M0 = [k, 0, 0, k, GM.half * GM.res, GM.half * GM.res];
    const gu = at(K, ...GM.kGuard), tip = at(K, ...GM.kTip); v.blade = q.bare > .9 ? [f.x + gu[0], f.y + gu[1], f.x + tip[0], f.y + tip[1]] : null;
    const cx0 = f.x, cy0 = f.y - q.lift;            // vệt lửa theo đúng đường mũi kiếm đi qua; Bánh Xe Lửa thì khép thành vòng quanh mèo
    if (q.cutting && f.hp > 0 && f.R > 0) { (v.tr = v.tr || []).push(q.wheel ? { x: gu[0], y: gu[1] + q.lift, tx: tip[0], ty: tip[1] + q.lift, rel: 1 } : { x: f.x + gu[0], y: f.y + gu[1], tx: f.x + tip[0], ty: f.y + tip[1] }); if (v.tr.length > 90) v.tr.shift(); v.c = [cx0, cy0]; v.w = q.heavy ? 1.3 : 1; }
    else if (v.tr) { if (v.tr.length > 1) smears.push({ pts: v.tr.map(p => p.rel ? { x: p.x + v.c[0], y: p.y + v.c[1], tx: p.tx + v.c[0], ty: p.ty + v.c[1] } : p), w: v.w, t0: t, life: v.tr[0].rel ? .6 : .45 }); v.tr = null; }
    const parts = [[L.arm_r_upper, b, 0, 0], [L.arm_r_fore, b, 0, 0], [L.arm_r_hand, b, 0, 0], [L.arm_l_upper, up, 0, 0], [L.body, b, 0, 0], [L.arm_l_fore, fo, 0, 0]];
    parts.push((g, M) => {            // lưỡi kiếm luôn cháy: lưỡi lửa liếm lên trên, sau lớp thép
      const A = at(M, ...gu), B = at(M, ...tip), dx = B[0] - A[0], dy = B[1] - A[1];
      for (let n = 0; n < 13; n++) { const w = (n + .45) / 13; if (w > q.bare) break; const x = A[0] + dx * w, y = A[1] + dy * w, ph = t * 16 + n * 2.39, h = (12 + 8 * Math.sin(ph) + 5 * Math.sin(1.73 * ph + .8)) * (.68 + .5 * Math.sin(w * Math.PI)) * 1.15 * KS * k, bend = Math.cos(ph * .82) * 6 * KS * k;
        for (const [col, s] of [['#c94220', 1.15], ['#ff972d', .77], ['#ffe08a', .34]]) { g.fillStyle = col; g.beginPath(); g.moveTo(x - dx * .045, y - dy * .045); g.lineTo(x + bend * s, y - h * s); g.lineTo(x + dx * .045, y + dy * .045); g.fill(); } } });
    parts.push([L.blade, K, 0, 0]); if (q.a > .001) parts.push([L.sheath, kat(b, G0, GM.sheathAng), 0, 0, q.a]);
    parts.push([L.grip, K, 0, 0], [L.arm_l_hand, ha, 0, 0]); return paint(v.s, M0, parts);
  }

  // ---------------------------------------------------------------- vệt chém
  const cut = (z, o, t, finish) => cuts.push({ z: { ...z }, mv: o.mv, idx: o.idx, fire: o.cflame, t0: t, life: finish ? .54 : .36, finish, id: cuts.n = (cuts.n || 0) + 1 });
  function spines(c, t) {            // _slash_cuts: sống vệt chém, pháp tuyến và nửa bề dày (đuôi → đầu); Đoạn Không có thêm 5 vết mảnh
    const out = [], age = t - c.t0, z = c.z, str = c.mv === 'C' ? [.7, .8, 1][c.idx] : 1;
    for (let n = 0; n < (c.finish ? 6 : 1); n++) { const main = !n, life = main ? c.life : Math.min(c.life, .48); if (age >= life) continue;
      const am = age / life, fan = c.mv === 'B' && !c.finish, sweep = ease(age / (fan ? .07 : .05)), tail = sweep * .92 * ease((age - .03) / (life * .85));
      const th = (c.finish ? z.w * (main ? .52 : .187) : fan ? z.len * .26 : z.w * .56) * str * lerp(.6, 1, ease(age / .0333)) * lerp(1, 1.05, am), P = [], sd = c.id * 13 + n * 7;
      for (let s = 0; s <= 28; s++) { const k = s / 28, u = lerp(tail, sweep, k); let x, y, nx, ny;
        if (fan) { const a = z.ang - z.spread / 2 + z.spread * u; nx = Math.cos(a); ny = Math.sin(a); x = z.x + nx * z.len * .8; y = z.y + ny * z.len * .8; }
        else { const st = z.len * (main ? .015 : .035 + n * .025), sp = z.len * (main ? .97 : .92 - n * .045), yo = main ? 0 : (n % 3 - 1) * z.w * .2, cv = z.w * .14 * (n % 2 ? -1 : 1) * (main ? 1 : .45);
          const lx = st + sp * u, ly = yo + Math.sin(u * Math.PI) * cv, sx = sp, sy = Math.cos(u * Math.PI) * Math.PI * cv, q = Math.hypot(sx, sy), C = Math.cos(z.ang), S = Math.sin(z.ang), g = Math.sign(cv) || 1, ax = -sy / q * g, ay = sx / q * g;
          x = z.x + lx * C - ly * S; y = z.y + lx * S + ly * C; nx = ax * C - ay * S; ny = ax * S + ay * C; }
        P.push({ x, y, nx, ny, h: th / 2 * k ** .9 * Math.sqrt(clamp((1 - k) / .1, 0, 1)) * (.88 + .12 * Math.sin(u * 43 + sd) * Math.sin(u * 17 + 1.2)) }); }
      out.push({ P, am, sd, fire: c.fire, age }); }
    return out;
  }
  const band = (Q, c, w, col) => { for (let s = 0; s < 28; s++) { const a = c.P[s], b = c.P[s + 1], mid = 1 - Math.abs((s + .5) / 14 - 1);
    if (c.am > .53 && hash(s * 17 + c.sd) <= mid * (c.am - .53) / .47 * .94) continue;            // vệt chém rách dần từ giữa
    Q.push({ p: [a.x + a.nx * a.h * w, a.y + a.ny * a.h * w, b.x + b.nx * b.h * w, b.y + b.ny * b.h * w, b.x - b.nx * b.h * w, b.y - b.ny * b.h * w, a.x - a.nx * a.h * w, a.y - a.ny * a.h * w], c: col }); } };
  function ribbon(Q, pts, weight, fade, t) {            // _ribbon: dải lửa theo đường mũi kiếm, đuôi than hồng → đầu sáng, mép mực, lưỡi lửa phía ngoài
    const n = pts.length; if (n < 2 || fade <= 0) return; const E = pts.map((p, i) => { const u = i / (n - 1), dx = p.tx - p.x, dy = p.ty - p.y, L = Math.hypot(dx, dy) || 1; return { x: p.tx, y: p.ty, nx: dx / L, ny: dy / L, th: (.13 + .93 * u ** .62) * 34 * KS * weight * (.75 + .25 * fade), c: ramp(u) }; });
    for (const [col, w, off] of [[[.149, .09, .12, .9], 1.12, 0], [null, 1, 0], [[1, .82, .4, .7], .22, .19], [[1, .95, .78, .8], .066, .23]]) for (let i = 0; i < n - 1; i++) { const a = E[i], b = E[i + 1], A = a.th * (off + w / 2), a2 = a.th * (off - w / 2), B = b.th * (off + w / 2), b2 = b.th * (off - w / 2), c = col || [...a.c, .92];
      Q.push({ p: [a.x + a.nx * A, a.y + a.ny * A, b.x + b.nx * B, b.y + b.ny * B, b.x + b.nx * b2, b.y + b.ny * b2, a.x + a.nx * a2, a.y + a.ny * a2], c: [c[0], c[1], c[2], c[3] * fade] }); }
    for (let i = 2; i < n - 1; i += 3) { const a = E[i], b = E[i + 1], q = Math.hypot(a.x - b.x, a.y - b.y) || 1, tx = (a.x - b.x) / q, ty = (a.y - b.y) / q, h = a.th * (.65 + .3 * Math.sin(i + t * 24)), x = a.x + a.nx * a.th * .28, y = a.y + a.ny * a.th * .28, X = x + a.nx * h + tx * 8.8, Y = y + a.ny * h + ty * 8.8;
      Q.push({ p: [x - tx * 2.8, y - ty * 2.8, X, Y, X, Y, x + tx * 4, y + ty * 4], c: [1, i % 2 ? .475 : .68, i % 2 ? .16 : .22, .9 * fade] }); }
  }
  function quads(t) {
    const Q = []; for (let n = cuts.length; n--;) if (t - cuts[n].t0 > cuts[n].life) cuts.splice(n, 1); for (let n = smears.length; n--;) if (t - smears[n].t0 > smears[n].life) smears.splice(n, 1);
    for (const c of cuts) for (const s of spines(c, t)) { const f = (1 - s.am) ** .8, hot = 1 - ease(s.age / .05);
      band(Q, s, 1.3, [.018, .035, .065, .6 * f]); band(Q, s, 1, s.fire ? [.95, .3, .06, .88 * f] : [.27, .62, .85, .85 * f]); band(Q, s, .66, s.fire ? [1, .55, .1, .8 * f] : [.5, .85, 1, .75 * f]); band(Q, s, lerp(.18, .45, hot), s.fire ? [1, .88, .5, .9 * f] : [.84, .97, 1, .9 * f]); }
    for (const s of smears) ribbon(Q, s.pts, s.w, 1 - (t - s.t0) / s.life, t);
    for (const v of V) if (v.tr && v.tr.length > 1) ribbon(Q, v.tr.map(p => p.rel ? { x: p.x + v.c[0], y: p.y + v.c[1], tx: p.tx + v.c[0], ty: p.ty + v.c[1] } : p), v.w, 1, t);
    return Q;
  }
  function paintQuads(g, Q) { for (const q of Q) { const p = q.p; g.fillStyle = `rgba(${q.c[0] * 255 | 0},${q.c[1] * 255 | 0},${q.c[2] * 255 | 0},${q.c[3]})`; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[2], p[3]); g.lineTo(p[4], p[5]); g.lineTo(p[6], p[7]); g.fill(); } }
  return { ok, reset, sam, gch, cut, dropHat, drawHat, quads, paintQuads, blade: i => V[i].blade };
}
