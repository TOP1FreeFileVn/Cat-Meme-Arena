// src/passive_fx.js: hình, chữ và tiếng của bốn nội tại đợt 1 (Mài vuốt, Bật tường, Ép góc, Lột xác; docs/SKILL_SYSTEM.md).
// Chỉ là hình: đọc trạng thái và sự kiện của trận, không ghi gì vào SIM. Luật nằm ở pasTick / pasSlam / pasContact trong index.html.
// Vạch đếm, đường ngắm, vết nứt, vỏ lột vẽ trên lớp 2D nên có ở cả bản three.js lẫn bản không có WebGL. Hạt bụi / vòng sóng: bản three.js dùng
// GL.emit (src/stage3d.js), bản 2D dùng V.fx sẵn có. Không quầng sáng: báo hiệu bằng dáng, vạch và nét mực (chủ dự án nhắc 3 lần về chói).
const TAU = Math.PI * 2, INK = '#14202b', GOLD = '#ffc93c', CREAM = '#f6ecd2', RED = '#ff6f59', SKY = '#8fd6ff', EMPTY = '#3a2a2a';
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), out = u => 1 - (1 - u) ** 3, back = u => { const c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
// chữ nổi trên sân: [tiếng Việt, tiếng Anh]
const TXT = { sharp: ['SẮC BÉN!', 'RAZOR SHARP!'], dull: ['CÙN!', 'DULLED!'], rico: ['BẬT TƯỜNG!', 'WALL SHOT!'], miss: ['ĐÂM TƯỜNG!', 'BONK!'], corner: ['ÉP GÓC!', 'CORNERED!'], broke: ['VỠ THẾ!', 'BROKEN!'], molt: ['LỘT XÁC!', 'MOLT!'] };
export const PASSIVE_SOUNDS = Object.fromEntries(['whet_up', 'whet_lose', 'rico_tick', 'rico_charge', 'rico_go', 'rico_hit', 'rico_miss', 'corner_ready', 'corner_hit', 'corner_slam', 'corner_break', 'molt_start', 'molt_burst'].map(n => ['pas_' + n, 'pas_' + n + '.ogg']));

export function makePassiveFx({ V, K, PAS, sfx, label, getGL, lang }) {
  let st = null;
  const T = k => TXT[k][lang() === 'en' ? 1 : 0], gl = () => getGL(), num = (f, txt, c, s = 1.25, dy = 44, m = clamp(String(txt).length * 7.4 * s, 62, 150)) => V.fx.push({ k: 'num', x: clamp(f.x, m, K.W - m), y: Math.max(40, f.y - f.R - dy), txt, t: 0, ttl: 1.1, c, s });            // giữ chữ trong sân khi mèo sát tường
  const ring = (x, y, r, c, ttl = .4, w = 6) => V.fx.push({ k: 'ring', x, y, t: 0, ttl, r, w, c }), shake = (a, fr = 0) => { V.trauma = Math.min(1, V.trauma + a); if (fr) V.freeze = Math.max(V.freeze, fr); };
  const reset = () => { st = [0, 1].map(() => ({ pop: -9, lose: -9, tick: -9, ready: -9, dizzy: 0, sq: 0 })); st.cracks = []; st.shells = []; };
  reset();
  // điểm chạm tường gần nhất của một con mèo (để vẽ vết nứt)
  const wallOf = (f, S) => { const lx = f.R + (S.sq || 0), d = [[f.x - lx, -1, 0], [K.W - lx - f.x, 1, 0], [f.y - f.R, 0, -1], [K.H - f.R - f.y, 0, 1]].sort((a, b) => a[0] - b[0])[0]; return { x: f.x + d[1] * f.R, y: f.y + d[2] * f.R, nx: -d[1], ny: -d[2] }; };
  const jag = (g, x0, y0, a, len, seed) => { g.beginPath(); g.moveTo(x0, y0); let x = x0, y = y0; for (let n = 1; n <= 4; n++) { const b = a + Math.sin(seed * 7.3 + n * 2.1) * .55, l = len / 4; x += Math.cos(b) * l; y += Math.sin(b) * l; g.lineTo(x, y); } g.stroke(); };

  return {
    reset,
    // e: sự kiện của SIM; i: chỉ số của e.t
    event(e, i, S) {
      const f = e.t, G = gl(), s = st[i]; if (!f || i < 0) return;
      switch (e.k) {
        case 'whetup': s.pop = V.t; sfx('pas_whet_up', -9 + e.n * .4, .08); G && G.emit('chips', { x: f.x, y: f.y + f.R * .5 });
          if (e.n === PAS.whetMax) { num(f, T('sharp'), GOLD, 1.3); ring(f.x, f.y, f.R + 34, '255,201,60'); G && G.emit('shock', { x: f.x, y: f.y, r: f.R + 40, col: [1.2, .95, .35] }); } break;
        case 'whetlose': s.lose = V.t; sfx('pas_whet_lose', -5, .1); num(f, T('dull'), '#c9d3dc', 1.1); G && G.emit('chips', { x: f.x, y: f.y - f.R * .2, grey: true }); break;
        case 'ricotick': s.tick = V.t; if (e.n >= 2) sfx('pas_rico_tick', -12 + e.n * 2, .05); break;
        case 'ricoaim': sfx('pas_rico_charge', -5); s.sq = PAS.ricoWind; break;
        case 'ricogo': sfx('pas_rico_go', -3); V.sq[i] = -.28; G && G.emit('dash', { x: f.x, y: f.y }); V.fx.push({ k: 'puff', x: f.x, y: f.y + f.R * .8, t: 0, ttl: .45 }); break;
        case 'ricohit': sfx('pas_rico_hit', -1); num(f, T('rico'), GOLD, 1.4); shake(.6, .04); ring(e.x, e.y, 84, '255,201,60', .38, 8); V.fx.push({ k: 'spark', x: e.x, y: e.y, t: 0, ttl: .3, n: 12, r: 56, a0: 0 });
          G && G.emit('hit', { x: e.x, y: e.y, big: true, kind: 'rico' }); G && G.emit('shock', { x: e.x, y: e.y, r: 90, col: [1.25, .9, .3] }); break;
        case 'ricomiss': { sfx('pas_rico_miss', -2); s.dizzy = PAS.ricoStun; V.sq[i] = .34; num(f, T('miss'), '#dde8ff', 1.2); shake(.35); const w = wallOf(f, S); st.cracks.push({ ...w, t: 0, ttl: 1.2, s: .7, seed: f.x + f.y });
          V.fx.push({ k: 'puff', x: w.x, y: w.y, t: 0, ttl: .5 }); G && G.emit('debris', { x: w.x, y: w.y, n: 6 }); break; }
        case 'ricostop': s.sq = 0; break;
        case 'cornerready': s.ready = V.t; sfx('pas_corner_ready', -8); break;
        case 'cornerhit': sfx('pas_corner_hit', 0); num(f, T('corner'), RED, 1.4); shake(.6, .04); ring(e.x, e.y, 80, '255,111,89', .36, 8); G && G.emit('shock', { x: e.x, y: e.y, r: 84, col: [1.25, .5, .35] }); break;
        case 'cornerslam': { sfx('pas_corner_slam', e.spike ? 1 : -2); shake(e.spike ? .7 : .5, .04); V.sq[i] = .4; const w = wallOf(f, S); st.cracks.push({ ...w, t: 0, ttl: 1.8, s: e.spike ? 1.35 : 1, seed: f.x * 3 + f.y });
          V.fx.push({ k: 'puff', x: w.x, y: w.y, t: 0, ttl: .5 }, { k: 'spark', x: w.x, y: w.y, t: 0, ttl: .28, n: 9, r: 44, a0: 1 }); G && G.emit('debris', { x: w.x, y: w.y, n: e.spike ? 16 : 10 }); break; }
        case 'cornerbreak': sfx('pas_corner_break', -6); num(f, T('broke'), '#c9d3dc', 1.1); V.sq[i] = .25; break;
        case 'moltstart': sfx('pas_molt_start', -3); s.sq = PAS.moltWind; s.mx = f.x; s.my = f.y; s.mR = f.R; break;
        case 'molt': { sfx('pas_molt_burst', 0); shake(.55, .04); V.sq[i] = -.3; V.fx.push({ k: 'banner', txt: T('molt'), t: 0, ttl: 1, c: '#5fd6a0' }); ring(f.x, f.y, PAS.moltRange, '95,214,160', .45, 7);
          st.shells.push({ i, x: f.x, y: f.y, h: (s.mR || f.R / PAS.moltR) * 2.75, t: 0, ttl: .95 }); G && G.emit('shed', { x: f.x, y: f.y, r: PAS.moltRange }); break; }
      }
    },
    // mỗi khung, trước khi vẽ mèo: giữ dáng co người khi đang thu mình (Bật tường, Lột xác); trả về độ rung ngang
    frame(i, f, dt) {
      const s = st[i]; if (s.dizzy > 0) s.dizzy -= dt;
      const wind = (f.rc && f.rc.ph === 0) || f.ml > 0; if (wind) V.sq[i] = Math.max(V.sq[i], .2);
      return f.ml > 0 ? Math.sin(V.t * 70) * 2.2 * (1 - f.ml / PAS.moltWind) : 0;
    },
    // dáng tay cho src/paws.js
    pawState: f => f.rc ? (f.rc.ph ? { k: 'push', d: { x: f.rc.ax, y: f.rc.ay } } : { k: 'crouch' }) : f.ml > 0 ? { k: 'crouch' } : f.cn >= PAS.cornerT ? { k: 'bumper' } : null,
    trail: f => !!(f.rc && f.rc.ph === 1) || (f.cw > 0 && !!(f.sx || f.sy)),
    // vết nứt tường và vỏ lột: vẽ một lần mỗi khung, trước các con mèo. stOf(i) = sticker của mèo i
    world(g, dt, stOf) {
      for (const c of st.cracks) { c.t += dt; const u = c.t / c.ttl, grow = out(clamp(c.t / .12, 0, 1)), a0 = Math.atan2(c.ny, c.nx); g.save(); g.globalAlpha = clamp((1 - u) * 2.5, 0, 1); g.lineCap = g.lineJoin = 'round';
        for (const [w, col] of [[5, INK], [2, CREAM]]) { g.lineWidth = w; g.strokeStyle = col; for (let n = 0; n < 5; n++) jag(g, c.x, c.y, a0 + (n - 2) * .64, (24 + Math.abs(n - 2) * 15) * c.s * grow, c.seed + n); }            // toả rộng dọc tường để không bị con mèo che hết
        g.restore(); }
      st.cracks = st.cracks.filter(c => c.t < c.ttl);
      for (const sh of st.shells) { sh.t += dt; const u = sh.t / sh.ttl, s = stOf(sh.i); if (!s || !s.c) continue; const k = sh.h / s.h, w = s.w * k, o = out(u);
        for (const side of [-1, 1]) { g.save(); g.globalAlpha = .75 * (1 - u); g.translate(sh.x + side * o * 26, sh.y + o * 10); g.rotate(side * o * .5); try { g.filter = 'grayscale(1) brightness(.72)'; } catch (e) { }
          g.beginPath(); g.rect(side < 0 ? -w / 2 : 0, -sh.h / 2, w / 2, sh.h); g.clip(); g.drawImage(s.c, -w / 2, -sh.h / 2, w, sh.h); g.restore(); } }
      st.shells = st.shells.filter(x => x.t < x.ttl);
    },
    // phần gắn theo một con mèo: đường ngắm, vệt tốc độ, vết nứt trên thân, sao choáng, vạch đếm dưới thanh máu. o: {x, y, R, bx, by, w}
    draw(g, i, f, S, o) {
      const s = st[i], t = V.t; g.save(); g.lineCap = g.lineJoin = 'round';
      if (f.rc && f.rc.ph === 0 && (f.rc.ax || f.rc.ay)) {            // Bật tường: đường ngắm. Nét đứt = còn bám theo đối thủ; nét liền đỏ = đã khoá hướng
        const p = f.rc, lock = p.t <= PAS.ricoLock, lx = f.R + (S.sq || 0), tx = p.ax > 0 ? (K.W - lx - o.x) / p.ax : p.ax < 0 ? (lx - o.x) / p.ax : 1e9, ty = p.ay > 0 ? (K.H - f.R - o.y) / p.ay : p.ay < 0 ? (f.R - o.y) / p.ay : 1e9, L = Math.max(0, Math.min(tx, ty));
        const x1 = o.x + p.ax * L, y1 = o.y + p.ay * L; g.setLineDash(lock ? [] : [10, 8]); g.lineDashOffset = -t * 60;
        for (const [w, col] of [[lock ? 9 : 7, INK], [lock ? 5 : 3, lock ? RED : CREAM]]) { g.lineWidth = w; g.strokeStyle = col; g.globalAlpha = lock ? .9 : .7; g.beginPath(); g.moveTo(o.x + p.ax * f.R, o.y + p.ay * f.R); g.lineTo(x1, y1); g.stroke(); }
        g.setLineDash([]); g.globalAlpha = lock ? .9 : .6; g.lineWidth = 3; g.strokeStyle = INK; g.fillStyle = lock ? RED : CREAM; g.beginPath(); g.arc(x1, y1, f.R * .5, 0, TAU); g.globalAlpha *= .45; g.fill(); g.globalAlpha = lock ? .9 : .6; g.stroke(); g.globalAlpha = 1;
      }
      if (f.cn >= PAS.cornerT && !f.hold) {            // Ép góc đã gồng xong: ba vệt gió sau lưng
        const n = Math.hypot(f.vx, f.vy) || 1, ax = f.vx / n, ay = f.vy / n; g.strokeStyle = CREAM; g.lineWidth = 3.5;
        for (let j = -1; j <= 1; j++) { const ph = (t * 3 + j * .37 + 9) % 1, r0 = f.R * (1.05 + ph * .5), len = 13 + (j ? 0 : 7); g.globalAlpha = .75 * (1 - ph); g.beginPath(); g.moveTo(o.x - ax * r0 - ay * j * 15, o.y - ay * r0 + ax * j * 15); g.lineTo(o.x - ax * (r0 + len) - ay * j * 15, o.y - ay * (r0 + len) + ax * j * 15); g.stroke(); }
        g.globalAlpha = 1;
      }
      if (f.ml > 0) {            // Lột xác: vết nứt lan trên thân
        const u = 1 - f.ml / PAS.moltWind; for (const [w, col] of [[5, INK], [2, CREAM]]) { g.lineWidth = w; g.strokeStyle = col; for (let n = 0; n < 3; n++) jag(g, o.x + (n - 1) * f.R * .45, o.y - f.R * .8, Math.PI / 2 + (n - 1) * .25, f.R * 1.7 * u, n * 5 + i); }
      }
      if (s.dizzy > 0) for (let n = 0; n < 3; n++) { const a = t * 7 + n * TAU / 3, x = o.x + Math.cos(a) * f.R * .7, y = o.y - f.R * 1.05 + Math.sin(a) * 6; g.fillStyle = GOLD; g.strokeStyle = INK; g.lineWidth = 2; g.beginPath(); for (let q = 0; q < 8; q++) { const r = q % 2 ? 2.4 : 6, b = q / 8 * TAU + t * 3; g.lineTo(x + Math.cos(b) * r, y + Math.sin(b) * r); } g.closePath(); g.fill(); g.stroke(); }
      // vạch đếm dưới thanh máu
      const cx = o.bx + o.w / 2, py = o.by + 18; g.lineWidth = 2; g.strokeStyle = INK;
      if (f.whet != null) {            // Mài vuốt: 5 móng, mỗi móng = 2 nấc
        const lost = t - s.lose < .35;
        for (let n = 0; n < 5; n++) { const fill = clamp(f.whet / 2 - n, 0, 1), newest = Math.ceil(f.whet / 2) - 1 === n, k = newest && t - s.pop < .22 ? back((t - s.pop) / .22) * 1.25 : 1, x = cx + (n - 2) * 11, y = py + (lost ? Math.sin(t * 60 + n) * 1.5 : 0);
          g.beginPath(); g.moveTo(x - 4 * k, y + 4 * k); g.quadraticCurveTo(x - 1 * k, y - 2 * k, x + 3 * k, y - 6 * k); g.quadraticCurveTo(x + 4 * k, y, x + 3.5 * k, y + 4 * k); g.closePath(); g.fillStyle = lost ? '#8a949c' : fill >= 1 ? GOLD : fill > 0 ? '#b98f3a' : EMPTY; g.fill(); g.stroke(); }
      } else if (f.rw != null) {            // Bật tường: 3 chấm, mỗi lần nảy tường sáng một chấm; chạm đối thủ thì tắt hết
        const on = f.rc ? PAS.ricoN : f.rw;
        for (let n = 0; n < PAS.ricoN; n++) { const k = n === on - 1 && t - s.tick < .2 ? back((t - s.tick) / .2) * 1.3 : 1; g.beginPath(); g.arc(cx + (n - 1) * 12, py, 4.2 * k, 0, TAU); g.fillStyle = n < on ? (f.rc ? GOLD : SKY) : EMPTY; g.fill(); g.stroke(); }
      } else if (f.cn != null) {            // Ép góc: thanh gồng; đầy thì đổi màu và nảy một nhịp
        const p = clamp(f.cn / PAS.cornerT, 0, 1), full = p >= 1, k = full && t - s.ready < .25 ? back((t - s.ready) / .25) * 1.2 : 1, w = 34 * k, h = 6 * k;
        g.fillStyle = EMPTY; g.beginPath(); g.roundRect(cx - w / 2, py - h / 2, w, h, 3); g.fill(); g.fillStyle = full ? RED : '#c9a06a'; g.beginPath(); g.roundRect(cx - w / 2, py - h / 2, w * p, h, 3); g.fill(); g.beginPath(); g.roundRect(cx - w / 2, py - h / 2, w, h, 3); g.stroke();
      } else if (f.molted === 0) {            // Lột xác chưa dùng: nấc 50% trên thanh máu
        const x = o.bx + o.w * PAS.moltAt; g.fillStyle = '#5fd6a0'; g.beginPath(); g.moveTo(x, o.by + 9); g.lineTo(x - 4.5, o.by + 17); g.lineTo(x + 4.5, o.by + 17); g.closePath(); g.fill(); g.stroke();
      }
      g.restore();
    },
  };
}
