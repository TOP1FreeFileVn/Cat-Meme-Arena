// src/paws.js: hai tay của mèo tự làm. Là món Dáng vẻ (không đổi lực chiến) và là thứ diễn chiêu.
// Chỉ là hình: đọc trạng thái và sự kiện của trận, không ghi gì vào SIM và không dùng bộ số ngẫu nhiên của SIM.
// Hình ở assets/paw/ (tools/pack_paws.py). Danh mục này còn ở tools/serve.py và functions/api/[[path]].js: thêm món thì sửa cả ba.
export const PAWS = {
  none: { n: 'Không', p: 0 }, white: { n: 'Tay trắng', p: 0 }, orange: { n: 'Tay vàng', p: 0 }, black: { n: 'Tay đen', p: 0 }, grey: { n: 'Tay xám', p: 0 },
  mitten: { n: 'Găng len', p: 40 }, box: { n: 'Găng đấm bốc', p: 60 }, dino: { n: 'Vuốt khủng long', p: 90 }, lucky: { n: 'Tay thần tài', p: 120 },
};
export const pawSrc = id => `assets/paw/paw_${id}.png`;
const IMG = {};
export const pawImg = id => { if (!PAWS[id] || id === 'none') return null; if (!IMG[id]) { IMG[id] = new Image(); IMG[id].src = pawSrc(id); } return IMG[id]; };

const PI = Math.PI, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ease = u => u * u * (3 - 2 * u), out = u => 1 - (1 - u) ** 3;
const mix = (a, b, k) => ({ x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, r: a.r + turn(b.r - a.r) * k, s: a.s + (b.s - a.s) * k });
const turn = d => { d %= 2 * PI; return d > PI ? d - 2 * PI : d < -PI ? d + 2 * PI : d; };
const toward = (a, b) => { const dx = b.x - a.x, dy = b.y - a.y, q = Math.hypot(dx, dy) || 1; return { x: dx / q, y: dy / q }; };
// thời lượng mỗi dáng (giây). Dáng không có ở đây thì giữ theo trạng thái của trận (đang húc, đang vồ, đã thắng).
const DUR = { sharpen: .32, dizzy: .6, swipe: .34, jab: .22, throw: .46, drop: .4, roar: .7, guard: .42, hurt: .3, slam: .36, peek: .6, rage: .8, cheer: .8, nope: .38 };
const FAST = new Set(['swipe', 'jab', 'throw', 'slam', 'hurt', 'push']), KEEP = new Set(['slam', 'cheer']);
export const SIZE = .95;            // chiều cao tay theo bán kính mèo

// một dáng = vị trí hai tay quanh tâm mèo, đơn vị là bán kính mèo; r = góc xoay (0 = ngón chỉ lên), s = cỡ
function target(pose, j, u, p, T, nap) {
  const sx = j ? 1 : -1, d = p.d, lead = j === p.lead, bob = Math.sin(T * 3.2 + p.i * 1.7 + j * 2.1) * .04, face = Math.atan2(d.y, d.x), sd = d.x >= 0 ? 1 : -1;
  const rest = nap ? { x: sx * .42, y: .86 + bob * .5, r: -sx * 1.1, s: .95 } : { x: sx * .9, y: .58 + bob, r: sx * .3, s: 1 };
  switch (pose) {
    case 'swipe': case 'jab': {            // cào: giơ lên rồi quét một vòng cung qua chỗ đối thủ
      if (!lead) return { ...rest, y: rest.y + .08 };
      const v = u < .2 ? 0 : out(clamp((u - .2) / .45, 0, 1)), back = u > .72 ? ease((u - .72) / .28) : 0, a = face - sd * 1.35 * (1 - v) + sd * .45 * v;
      const rad = 1.05 + .45 * Math.sin(PI * v) + .15 * v; return mix({ x: Math.cos(a) * rad, y: Math.sin(a) * rad, r: a + PI / 2 + sd * .6 * (1 - v), s: 1.25 }, rest, back);
    }
    case 'throw': case 'drop': {            // ném: kéo tay ra sau rồi vung về phía trước
      if (!lead) return rest; const far = pose === 'drop' ? 1.15 : 1.5;
      const wind = { x: -d.x * .8, y: -d.y * .8 - .5, r: face + PI / 2 - sd * .9, s: 1.1 }, front = { x: d.x * far, y: d.y * far, r: face + PI / 2, s: 1.2 };
      if (u < .3) return mix(rest, wind, ease(u / .3)); if (u < .46) return mix(wind, front, out((u - .3) / .16)); if (u < .72) return front; return mix(front, rest, ease((u - .72) / .28));
    }
    case 'crouch': return { x: sx * .52, y: 1 + bob * .3, r: sx * 1.2, s: 1.06 };            // thu mình (Bật tường, Lột xác): hai tay chống đất
    case 'bumper': { const k = 1.14 + Math.sin(T * 9) * .04; return { x: d.x * .98 - d.y * sx * .36, y: d.y * .98 + d.x * sx * .36, r: face + PI / 2, s: k }; }            // Ép góc đã gồng xong: hai nắm tay chĩa về hướng chạy
    case 'sharpen': { const w = Math.sin(T * 44 + j * PI) * .16; return { x: sx * .16 + w, y: .3 - w * sx * .5, r: -sx * 1.0, s: 1.08 }; }            // Mài vuốt: xoa hai tay vào nhau
    case 'dizzy': return { x: sx * .6, y: -.72 + Math.sin(T * 12 + j) * .05, r: -sx * .45, s: 1 };            // đâm tường: ôm đầu
    case 'push': return { x: d.x * 1.18 - d.y * sx * .36, y: d.y * 1.18 + d.x * sx * .36, r: face + PI / 2, s: 1.12 };            // húc: hai tay chĩa về phía trước
    case 'up': return { x: sx * .74, y: -.98 + bob, r: sx * .18, s: 1.12 };            // vồ: giơ hai tay khi đang bay
    case 'slam': { const v = out(clamp(u / .3, 0, 1)); return mix({ x: sx * .74, y: -.98, r: sx * .18, s: 1.12 }, { x: sx * 1.08, y: .92, r: sx * 1.45, s: 1.3 - .3 * u }, v); }
    case 'roar': return { x: sx * (.6 + .05 * Math.sin(T * 46)), y: -.2, r: -sx * .6, s: 1.06 };            // gầm: chụm tay quanh miệng
    case 'guard': return { x: sx * .24, y: .1, r: -sx * .75, s: 1.08 };            // khiên / gai: bắt chéo tay đỡ
    case 'hurt': { const k = Math.sin(PI * u); return { x: sx * (.9 + .3 * k), y: .58 - .95 * k, r: sx * (.3 + .9 * k), s: 1 }; }
    case 'peek': return mix(rest, { x: sx * .3, y: -.3, r: -sx * .25, s: 1.05 }, u < .15 ? ease(u / .15) : u > .7 ? 1 - ease((u - .7) / .3) : 1);            // tàng hình: che mắt
    case 'rage': return { x: sx * .98 + Math.sin(T * 60 + j) * .04, y: .05 + Math.cos(T * 53 + j) * .04, r: sx * .5, s: 1.28 };
    case 'cheer': case 'win': return { x: sx * .82, y: -.92 + Math.sin(T * 7 + j * 1.6) * .1, r: sx * .25 + Math.sin(T * 9 + j) * .3, s: 1.1 };
    case 'nope': return lead ? { x: sx * 1.02, y: -.55, r: Math.sin(T * 34) * .45, s: 1.05 } : rest;            // né được: vẫy tay trêu
  }
  return rest;
}

export function makePaws() {
  const P = [null, null];
  const set = (i, pose, o = {}) => { const p = P[i]; if (!p || (KEEP.has(p.pose) && p.t < p.dur && pose !== 'cheer')) return; p.pose = pose; p.t = 0; p.dur = o.dur || DUR[pose] || .4; if (o.d) p.d = o.d; if (o.lead != null) p.lead = o.lead; };
  const strike = (i, pose, d) => { const p = P[i]; if (!p || (p.pose === 'nope' && p.t < p.dur)) return; /* vừa né được thì vẫy trêu, không quét tay */ const chain = (p.pose === 'swipe' || p.pose === 'jab') && p.t < p.dur + .25; set(i, pose, { d, lead: chain ? 1 - p.lead : d.x >= 0 ? 1 : 0 }); };
  return {
    reset(ids) { ids.forEach((id, i) => { const img = pawImg(id); P[i] = img ? { i, id, img, pose: 'idle', t: 0, dur: 0, d: { x: i ? -1 : 1, y: 0 }, lead: i ? 0 : 1, cur: null } : null; }); },
    has: i => !!P[i],
    pose: i => P[i] ? P[i].shown || P[i].pose : null,            // dáng đang vẽ (bài thử dùng)
    // e: sự kiện của SIM; i: chỉ số của e.t (-1 nếu sự kiện không gắn với con nào)
    event(e, i, S) {
      if (i < 0 || !(P[0] || P[1])) return; const f = S.f[i], o = S.f[1 - i], j = 1 - i;
      if (e.k === 'hit') {
        if (e.kind === 'bump' || e.kind === 'claw') strike(j, 'swipe', toward(o, f));            // va chạm: bên đánh vung tay
        else if (e.kind === 'thorns') { set(j, 'guard'); set(i, 'hurt'); }
        else set(i, f.has('shield') && e.kind !== 'spike' ? 'guard' : 'hurt');
      } else if (e.k === 'cast') {
        if (e.s === 'dart' || e.s === 'yarn' || e.s === 'hairball') set(i, 'throw', { d: toward(f, o), lead: o.x >= f.x ? 1 : 0 });
        else if (e.s === 'mine') set(i, 'drop', { d: { x: 0, y: 1 }, lead: f.vx >= 0 ? 0 : 1 });
        else if (e.s === 'ghost') set(i, 'peek');
      } else if (e.k === 'combo') strike(i, 'jab', toward(f, o));
      else if (e.k === 'roar') set(i, 'roar');
      else if (e.k === 'land') set(i, 'slam');
      else if (e.k === 'revive') set(i, 'cheer');
      else if (e.k === 'rage') set(i, 'rage');
      else if (e.k === 'slam') set(i, 'hurt');
      else if (e.k === 'miss' && e.dodge) set(i, 'nope', { lead: o.x >= f.x ? 1 : 0 });
      else if (e.k === 'whetup') { if (P[i]) P[i].next = 'sharpen'; }            // mài sau khi quét tay xong
      else if (e.k === 'ricomiss') set(i, 'dizzy');
      else if (e.k === 'cornerbreak') set(i, 'hurt');
      else if (e.k === 'molt') set(i, 'cheer');
    },
    // o: {x, y, R, a, t, win, st, grow}; trả về hai hình cần vẽ [{img, x, y, h, rot, mir, a}] hoặc null
    frame(i, f, o, dt) {
      const p = P[i]; if (!p || !(p.img.naturalWidth > 0)) return null; p.t += dt;
      if (p.pose !== 'idle' && p.t >= p.dur) p.pose = 'idle';
      if (p.pose === 'idle' && p.next) { p.pose = p.next; p.next = null; p.t = 0; p.dur = DUR[p.pose] || .3; }
      let pose = p.pose, u = p.dur ? clamp(p.t / p.dur, 0, 1) : 0;
      if (o.win) pose = 'win';
      else if (o.st && (o.st.k !== 'bumper' || pose === 'idle')) { pose = o.st.k; if (o.st.d) p.d = o.st.d; else if (pose === 'bumper') { const q = Math.hypot(f.vx, f.vy) || 1; p.d = { x: f.vx / q, y: f.vy / q }; } }            // trạng thái nội tại (src/passive_fx.js)
      else if (pose !== 'slam' && f.pc) pose = 'up';
      else if (f.dash > 0 && pose !== 'hurt') { pose = 'push'; const q = Math.hypot(f.vx, f.vy); if (q > 1) p.d = { x: f.vx / q, y: f.vy / q }; }
      p.shown = pose; const k = 1 - Math.exp(-dt * (FAST.has(pose) ? 46 : 18)), nap = f.has('nap');
      const tg = [0, 1].map(j => target(pose, j, u, p, o.t, nap)); p.cur = p.cur ? p.cur.map((c, j) => mix(c, tg[j], k)) : tg;
      return p.cur.map((c, j) => ({ img: p.img, x: o.x + c.x * o.R, y: o.y + c.y * o.R, h: o.R * SIZE * c.s * (o.grow || 1), rot: c.r, mir: j === 0, a: o.a }));
    },
  };
}
// lớp 2D (máy không có WebGL)
export function drawPaws2D(g, list) {
  if (!list) return; for (const p of list) { if (p.a <= 0) continue; const w = p.h * p.img.naturalWidth / p.img.naturalHeight;
    g.save(); g.globalAlpha = p.a; g.translate(p.x, p.y); g.rotate(p.rot); if (p.mir) g.scale(-1, 1); g.drawImage(p.img, -w / 2, -p.h / 2, w, p.h); g.restore(); }
}
