// Hoạt ảnh của mèo tự làm (chủ dự án 2026-12-02: "phần tạo mèo có thể chia cái dạng anm và người chơi có thể up gif hoặc các ảnh cho anm đó,
// workflow phải tiện nhất"). Bốn trạng thái; mỗi ô nhận một GIF hoặc nhiều ảnh, tự tách khung, tự xoá nền, tự căn, tự lấy tốc độ.
// Chỉ là phần hình: không đổi luật hay lực chiến. Lưu trong IndexedDB của trình duyệt (localStorage không đủ chỗ); chưa gửi lên tài khoản
// hay lên online: người khác vẫn chỉ thấy ảnh chính đã được duyệt.

export const STATES = [
  { id: 'idle', n: 'Đứng yên', d: 'Lặp lại khi đứng hay chạy' },
  { id: 'attack', n: 'Tấn công', d: 'Khi ra chiêu hoặc đánh trúng' },
  { id: 'hurt', n: 'Bị đánh', d: 'Khi trúng đòn' },
  { id: 'win', n: 'Chiến thắng', d: 'Lặp lại khi thắng trận' },
];
export const MAX_FRAMES = 36, FRAME_H = 300;
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

// ---------------------------------------------------------------- GIF (tự viết, không thư viện ngoài)
export function decodeGif(buf) {
  const b = new Uint8Array(buf); let p = 0;
  const u16 = () => { const v = b[p] | (b[p + 1] << 8); p += 2; return v; };
  if (String.fromCharCode(...b.slice(0, 3)) !== 'GIF') throw new Error('not a gif');
  p = 6; const W = u16(), H = u16(), pk = b[p++]; p += 2;
  let gct = null; if (pk & 0x80) { const n = 2 << (pk & 7); gct = b.slice(p, p + n * 3); p += n * 3; }
  const out = [], delays = [], c = cv(W, H), g = c.getContext('2d', { willReadFrequently: true });
  let img = g.createImageData(W, H), gce = { disp: 0, delay: 10, tr: -1 }, prevSave = null, prevRect = null, prevDisp = 0;
  const subs = () => { const parts = []; let n = 0; while ((n = b[p++])) { parts.push(b.subarray(p, p + n)); p += n; } return parts; };
  while (p < b.length) {
    const t = b[p++];
    if (t === 0x3B) break;
    if (t === 0x21) {
      const lab = b[p++];
      if (lab === 0xF9) { p++; const q = b[p++]; gce = { disp: (q >> 2) & 7, delay: b[p] | (b[p + 1] << 8), tr: (q & 1) ? b[p + 2] : -1 }; p += 3; p++; }
      else subs();
      continue;
    }
    if (t !== 0x2C) break;
    const x0 = u16(), y0 = u16(), w = u16(), h = u16(), q = b[p++];
    let ct = gct; if (q & 0x80) { const n = 2 << (q & 7); ct = b.slice(p, p + n * 3); p += n * 3; }
    const minCode = b[p++], data = subs();
    // vứt bỏ khung trước theo cách nó yêu cầu
    if (prevDisp === 2 && prevRect) { const [rx, ry, rw, rh] = prevRect; for (let y = ry; y < ry + rh && y < H; y++) for (let x = rx; x < rx + rw && x < W; x++) img.data[(y * W + x) * 4 + 3] = 0; }
    else if (prevDisp === 3 && prevSave) img.data.set(prevSave);
    if (gce.disp === 3) prevSave = new Uint8ClampedArray(img.data);
    // LZW
    let len = 0; for (const s of data) len += s.length; const bytes = new Uint8Array(len); { let o = 0; for (const s of data) { bytes.set(s, o); o += s.length; } }
    const npx = w * h, idx = new Uint8Array(npx), clear = 1 << minCode, eoi = clear + 1;
    const pre = new Int16Array(4096), suf = new Uint8Array(4096), stk = new Uint8Array(4097);
    let size = minCode + 1, mask = (1 << size) - 1, next = eoi + 1, old = -1, first = 0, bits = 0, acc = 0, bi = 0, o = 0;
    for (let i = 0; i < clear; i++) { pre[i] = -1; suf[i] = i; }
    while (o < npx) {
      while (bits < size && bi < bytes.length) { acc |= bytes[bi++] << bits; bits += 8; }
      if (bits < size) break;
      let code = acc & mask; acc >>>= size; bits -= size;
      if (code === clear) { size = minCode + 1; mask = (1 << size) - 1; next = eoi + 1; old = -1; continue; }
      if (code === eoi) break;
      if (old === -1) { idx[o++] = suf[code]; old = code; first = code; continue; }
      let c2 = code, sp = 0;
      if (code >= next) { stk[sp++] = first; c2 = old; }
      while (c2 >= clear) { stk[sp++] = suf[c2]; c2 = pre[c2]; }
      first = suf[c2]; stk[sp++] = first;
      while (sp && o < npx) idx[o++] = stk[--sp];
      if (next < 4096) { pre[next] = old; suf[next] = first; next++; if (next > mask && size < 12) { size++; mask = (1 << size) - 1; } }
      old = code;
    }
    // vẽ (có xen dòng thì sắp lại thứ tự dòng)
    const rows = []; if (q & 0x40) { for (const [s, st] of [[0, 8], [4, 8], [2, 4], [1, 2]]) for (let y = s; y < h; y += st) rows.push(y); } else for (let y = 0; y < h; y++) rows.push(y);
    for (let r = 0; r < h; r++) { const y = y0 + rows[r]; if (y >= H) continue;
      for (let x = 0; x < w; x++) { const k = idx[r * w + x]; if (k === gce.tr || !ct) continue; const X = x0 + x; if (X >= W) continue; const d = (y * W + X) * 4;
        img.data[d] = ct[k * 3]; img.data[d + 1] = ct[k * 3 + 1]; img.data[d + 2] = ct[k * 3 + 2]; img.data[d + 3] = 255; } }
    g.putImageData(img, 0, 0); const f = cv(W, H); f.getContext('2d').drawImage(c, 0, 0); out.push(f); delays.push((gce.delay || 10) * 10);
    prevDisp = gce.disp; prevRect = [x0, y0, w, h]; gce = { disp: 0, delay: 10, tr: -1 };
  }
  return { frames: out, delays };
}

// ---------------------------------------------------------------- xoá nền
const alphaShare = c => { const d = c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 16) if (d[i] < 200) n++; return n / (d.length / 16); };
function borderColor(c) {            // màu nền chủ đạo ở mép ảnh (lượng tử 4 bit), và tỉ lệ mép mang màu đó
  const W = c.width, H = c.height, d = c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, W, H).data, cnt = new Map(), sum = new Map(); let tot = 0;
  const take = (x, y) => { const i = (y * W + x) * 4; if (d[i + 3] < 128) return; const k = (d[i] >> 4) << 8 | (d[i + 1] >> 4) << 4 | (d[i + 2] >> 4); cnt.set(k, (cnt.get(k) || 0) + 1);
    const s = sum.get(k) || [0, 0, 0]; s[0] += d[i]; s[1] += d[i + 1]; s[2] += d[i + 2]; sum.set(k, s); tot++; };
  for (let x = 0; x < W; x++) { take(x, 0); take(x, H - 1); } for (let y = 0; y < H; y++) { take(0, y); take(W - 1, y); }
  let best = -1, bn = 0; for (const [k, n] of cnt) if (n > bn) { bn = n; best = k; }
  if (best < 0) return { share: 0 }; const s = sum.get(best); return { share: bn / tot, rgb: [s[0] / bn, s[1] / bn, s[2] / bn] };
}
function keyOut(c, rgb, tol = 46) {            // loang từ mép: điểm gần màu nền thì trong suốt; mép mờ dần một chút cho khỏi răng cưa
  const W = c.width, H = c.height, g = c.getContext('2d', { willReadFrequently: true }), im = g.getImageData(0, 0, W, H), d = im.data, seen = new Uint8Array(W * H), q = new Int32Array(W * H); let qh = 0, qt = 0;
  const dist = i => Math.hypot(d[i * 4] - rgb[0], d[i * 4 + 1] - rgb[1], d[i * 4 + 2] - rgb[2]);
  const push = i => { if (!seen[i] && (d[i * 4 + 3] < 20 || dist(i) < tol)) { seen[i] = 1; q[qt++] = i; } };
  for (let x = 0; x < W; x++) { push(x); push((H - 1) * W + x); } for (let y = 0; y < H; y++) { push(y * W); push(y * W + W - 1); }
  while (qh < qt) { const i = q[qh++], x = i % W, y = (i / W) | 0; d[i * 4 + 3] = 0; if (x) push(i - 1); if (x < W - 1) push(i + 1); if (y) push(i - W); if (y < H - 1) push(i + W); }
  for (let i = 0; i < W * H; i++) { if (seen[i]) continue; const x = i % W, y = (i / W) | 0;
    if ((x && seen[i - 1]) || (x < W - 1 && seen[i + 1]) || (y && seen[i - W]) || (y < H - 1 && seen[i + W])) { const k = Math.min(1, dist(i) / (tol * 2)); d[i * 4 + 3] = Math.round(d[i * 4 + 3] * (.35 + .65 * k)); } }
  g.putImageData(im, 0, 0); return c;
}
function maskOut(c, mask) {            // mặt nạ 0/1 (W*H) từ AI tách nền → ảnh trong suốt, mép mềm 1 px
  const W = c.width, H = c.height, mc = cv(W, H), mg = mc.getContext('2d'), id = mg.createImageData(W, H);
  for (let i = 0; i < mask.length; i++) if (mask[i]) id.data[i * 4 + 3] = 255; mg.putImageData(id, 0, 0);
  const o = cv(W, H), og = o.getContext('2d'); og.drawImage(c, 0, 0); og.globalCompositeOperation = 'destination-in'; og.filter = 'blur(1px)'; og.drawImage(mc, 0, 0); return o;
}
// 'auto': ảnh đã trong suốt → giữ; mép một màu → xoá màu đó (tức thì); còn lại → AI tách nền từng khung (chậm hơn)
export async function cutBackground(frames, deps, onStep = () => {}) {
  if (frames.every(f => alphaShare(f) > .04)) return { frames, how: 'alpha' };
  const bc = borderColor(frames[0]);
  if (bc.share >= .6) return { frames: frames.map(f => keyOut(f, bc.rgb)), how: 'key' };
  const out = [];
  for (let i = 0; i < frames.length; i++) { onStep(i, frames.length); const m = await deps.autoMask(frames[i]); deps.keepBig(m, frames[i].width, frames[i].height); out.push(maskOut(frames[i], m)); }
  return { frames: out, how: 'ai' };
}

// ---------------------------------------------------------------- căn khung: một khung bao chung cho mọi khung (để hình không giật), cao FRAME_H
export function normalize(frames) {
  let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
  for (const f of frames) { const W = f.width, H = f.height, d = f.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, W, H).data;
    for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) if (d[(y * W + x) * 4 + 3] > 24) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } }
  if (x1 < 0) return [];
  x0 = Math.max(0, x0 - 3); y0 = Math.max(0, y0 - 3); const bw = Math.min(frames[0].width - x0, x1 - x0 + 6), bh = Math.min(frames[0].height - y0, y1 - y0 + 6);
  const k = Math.min(FRAME_H / bh, 2.4), w = Math.max(1, Math.round(bw * k)), h = Math.max(1, Math.round(bh * k));
  return frames.map(f => { const o = cv(w, h), g = o.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(f, x0, y0, bw, bh, 0, 0, w, h); return o; });
}

// ---------------------------------------------------------------- tệp → khung hình
const toCanvas = async blob => { const bm = await createImageBitmap(blob); const c = cv(bm.width, bm.height); c.getContext('2d').drawImage(bm, 0, 0); bm.close && bm.close(); return c; };
export async function framesFromFiles(files, deps, onStep = () => {}) {
  let frames = [], delays = [];
  const list = [...files].filter(f => /^image\//.test(f.type) || /\.(gif|png|jpe?g|webp)$/i.test(f.name || ''));
  list.sort((a, b) => (a.name || '').localeCompare(b.name || '', undefined, { numeric: true }));            // nhiều ảnh: theo tên (1.png, 2.png, …)
  for (const f of list) {
    const buf = await f.arrayBuffer(), head = new Uint8Array(buf.slice(0, 3));
    if (head[0] === 71 && head[1] === 73 && head[2] === 70) { const gif = decodeGif(buf); frames.push(...gif.frames); delays.push(...gif.delays); }
    else { frames.push(await toCanvas(new Blob([buf], { type: f.type || 'image/png' }))); delays.push(125); }
  }
  if (!frames.length) throw new Error('Không đọc được ảnh nào.');
  let fps = Math.round(1000 / (delays.reduce((a, b) => a + b, 0) / delays.length));
  if (frames.length > MAX_FRAMES) { const step = frames.length / MAX_FRAMES; frames = [...Array(MAX_FRAMES)].map((_, i) => frames[Math.floor(i * step)]); fps = Math.round(fps / step); }
  for (const f of frames) { const big = Math.max(f.width, f.height); if (big > 900) { const k = 900 / big, o = cv(Math.round(f.width * k), Math.round(f.height * k)); o.getContext('2d').drawImage(f, 0, 0, o.width, o.height); frames[frames.indexOf(f)] = o; } }
  const cut = await cutBackground(frames, deps, onStep);
  return { frames: normalize(cut.frames), fps: Math.max(2, Math.min(24, fps || 8)), how: cut.how };
}

// ---------------------------------------------------------------- lưu trong IndexedDB
const DB = () => new Promise((res, rej) => { const r = indexedDB.open('catarena', 1); r.onupgradeneeded = () => r.result.createObjectStore('kv'); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
const tx = async (mode, fn) => { const db = await DB(); return new Promise((res, rej) => { const t = db.transaction('kv', mode), s = t.objectStore('kv'), r = fn(s); t.oncomplete = () => res(r && r.result); t.onerror = () => rej(t.error); }); };
const toBlob = c => new Promise(r => c.toBlob(r, 'image/webp', .92));
export async function saveAnim(anim) {
  const o = { sig: anim.sig, states: {} };
  for (const [k, s] of Object.entries(anim.states)) o.states[k] = { fps: s.fps, frames: await Promise.all(s.frames.map(toBlob)) };
  await tx('readwrite', st => st.put(o, 'anim:me'));
}
export async function loadAnim() {
  let o; try { o = await tx('readonly', st => st.get('anim:me')); } catch (e) { return null; }
  if (!o) return null; const states = {};
  for (const [k, s] of Object.entries(o.states || {})) states[k] = { fps: s.fps, frames: await Promise.all(s.frames.map(toCanvas)) };
  return { sig: o.sig, states };
}
// dấu nhận ra ảnh chính: hoạt ảnh thuộc về con mèo nào (đổi ảnh chính thì hoạt ảnh cũ không dùng nữa)
export function catSig(c) {
  if (!c) return ''; const s = cv(8, 8), g = s.getContext('2d', { willReadFrequently: true }); g.drawImage(c, 0, 0, 8, 8);
  const d = g.getImageData(0, 0, 8, 8).data; let h = 0; for (let i = 0; i < d.length; i++) h = (h * 31 + (d[i] >> 3)) >>> 0; return c.width + 'x' + c.height + ':' + h.toString(36);
}
