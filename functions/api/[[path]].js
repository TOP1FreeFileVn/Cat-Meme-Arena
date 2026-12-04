// Cloudflare Pages Functions: the "approve before online" API, same routes and replies as tools/serve.py (local prototype).
// Storage: D1 (binding DB, table cats, see cloudflare/schema.sql) for the records, R2 (binding PHOTOS) for the photos.
// Who may review (2026-12-02, owner: "tài khoản game"): a signed-in account whose id is in the secret ADMIN_USERS (comma list of user ids;
// ids, not emails, because emails are not verified yet and anyone could register the owner's email first). Scripts (smoke test) may
// instead send the secret ADMIN_TOKEN in the X-Admin-Token header; it is no longer accepted in the URL, where it would end up in history.
// Owner 2026-11-30: "muốn vác mèo đánh online phải duyệt". A photo that is not approved is never served to anyone but the reviewer.

const MAX_BODY = 700_000, MAX_IMAGE = 450_000, MAX_PENDING = 500, PER_HOUR = 6;
const RIMS = new Set(['white', 'gold', 'ink', 'neon', 'rainbow']);          // keep in step with RIMS / AURAS / ACCS in index.html and tools/serve.py
const AURAS = new Set(['none', 'spark', 'fire', 'toxic', 'bolt', 'ghost']);
const ACCS = new Set(['glasses', 'bow', 'band', 'horns', 'halo', 'crown']);
const PAWS = new Set(['none', 'white', 'orange', 'black', 'grey', 'mitten', 'box', 'dino', 'lucky']);            // src/paws.js
const REASONS = ['Không phải ảnh mèo', 'Có người trong ảnh', 'Nội dung không phù hợp', 'Tên hoặc câu gáy không phù hợp', 'Nhân vật có bản quyền', 'Ảnh cắt chưa rõ'];
const CODE = /^CAT-[0-9A-Z]{3}-[0-9A-Z]{4,5}$/, ID = /^[0-9a-f]{10}$/;

const json = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
const hex = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => b.toString(16).padStart(2, '0')).join('');
function same(a, b) {            // constant-time string compare
  a = String(a || ''); b = String(b || ''); if (!a || a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0;
}
import { isAdmin, sha256, limited, sameOrigin } from '../../cloudflare/lib.js';

function cleanLook(look) {
  look = look && typeof look === 'object' ? look : {};
  const num = (v, lo, hi, d) => typeof v === 'number' && isFinite(v) ? Math.max(lo, Math.min(hi, v)) : d;
  const acc = (Array.isArray(look.acc) ? look.acc : []).slice(0, 2).filter(a => a && ACCS.has(a.id)).map(a => ({ id: a.id, dx: num(a.dx, -.7, .7, 0), dy: num(a.dy, -.6, 1, 0), s: num(a.s, .3, 3, 1), r: num(a.r, -3.1416, 3.1416, 0), f: a.f === true }));
  return { rim: RIMS.has(look.rim) ? look.rim : 'white', aura: AURAS.has(look.aura) ? look.aura : 'none', paw: PAWS.has(look.paw) ? look.paw : 'white', acc };
}
const row = r => r && { ...r, look: JSON.parse(r.look || '{}'), drawn: !!r.drawn };
const pub = r => ({ id: r.id, name: r.name, say: r.say, code: r.code, look: r.look });

async function body(req) {
  const n = +(req.headers.get('Content-Length') || 0);
  if (n > MAX_BODY) return null;
  const t = await req.text(); if (!t || t.length > MAX_BODY) return null;
  try { const d = JSON.parse(t); return d && typeof d === 'object' && !Array.isArray(d) ? d : null; } catch { return null; }
}

export async function onRequest({ request: req, env }) {
  const url = new URL(req.url), p = url.pathname, db = env.DB;
  if (req.method === 'GET') {
    if (p === '/api/status') {
      const r = await db.prepare('SELECT state, reason, key FROM cats WHERE id = ?').bind(url.searchParams.get('id') || '').first();
      if (!r || !same(url.searchParams.get('key'), r.key)) return json({ error: 'not found' }, 404);
      return json({ state: r.state, reason: r.reason || '' });
    }
    if (p === '/api/online') {
      const { results } = await db.prepare("SELECT id, name, say, code, look FROM cats WHERE state = 'approved' ORDER BY time").all();
      return json(results.map(r => pub(row(r))));
    }
    if (p === '/api/admin/pending') {
      if (!(await isAdmin(req, env))) return json({ error: 'forbidden' }, 403);
      const { results: c } = await db.prepare('SELECT state, COUNT(*) n FROM cats GROUP BY state').all();
      const counts = { pending: 0, approved: 0, rejected: 0 }; for (const x of c) counts[x.state] = x.n;
      const { results } = await db.prepare(`SELECT id, name, say, code, look, state, reason, time, drawn, (SELECT GROUP_CONCAT(r.reason, ' · ') FROM reports r WHERE r.cat_id = cats.id) reports FROM cats WHERE state = ? ORDER BY time`).bind(url.searchParams.get('state') || 'pending').all();
      return json({ reasons: REASONS, counts, items: results.map(row) });
    }
    const m = p.match(/^\/api\/img\/([0-9a-f]{10})\.png$/);
    if (m) {
      const r = await db.prepare('SELECT state FROM cats WHERE id = ?').bind(m[1]).first();
      if (!r || (r.state !== 'approved' && !(await isAdmin(req, env)))) return new Response('not found', { status: 404 });
      const o = await env.PHOTOS.get(m[1] + '.png'); if (!o) return new Response('not found', { status: 404 });
      return new Response(o.body, { headers: { 'Content-Type': 'image/png', 'Cache-Control': r.state === 'approved' ? 'public, max-age=300' : 'no-store' } });
    }
    return json({ error: 'unknown' }, 404);
  }
  if (req.method !== 'POST') return json({ error: 'method' }, 405);
  const d = await body(req);
  if (!d) return json({ error: 'bad request' }, 400);

  if (p === '/api/submit') {
    const now = Math.floor(Date.now() / 1000), ip = req.headers.get('CF-Connecting-IP') || 'local';
    await db.prepare('DELETE FROM hits WHERE t < ?').bind(now - 3600).run();
    const h = await db.prepare('SELECT COUNT(*) n FROM hits WHERE ip = ?').bind(ip).first();
    if (h.n >= PER_HOUR) return json({ error: 'Gửi quá nhiều lần. Thử lại sau một giờ.' }, 429);
    const q = await db.prepare("SELECT COUNT(*) n FROM cats WHERE state = 'pending'").first();
    if (q.n >= MAX_PENDING) return json({ error: 'Hàng chờ duyệt đang đầy. Thử lại sau.' }, 503);
    const name = String(d.name || '').trim().slice(0, 24), say = String(d.say || '').trim().slice(0, 40), code = String(d.code || ''), img = String(d.image || '');
    if (!name || !CODE.test(code) || !img.startsWith('data:image/png;base64,') || d.agree !== true) return json({ error: 'Thiếu tên, mã, ảnh hoặc chưa đồng ý điều kiện.' }, 400);
    let png; try { png = Uint8Array.from(atob(img.slice(22)), c => c.charCodeAt(0)); } catch { return json({ error: 'Ảnh hỏng.' }, 400); }
    const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
    if (png.length > MAX_IMAGE || !sig.every((b, i) => png[i] === b)) return json({ error: 'Ảnh phải là PNG và nhỏ hơn 450 KB.' }, 400);
    const id = hex(5), key = hex(8);
    await env.PHOTOS.put(id + '.png', png, { httpMetadata: { contentType: 'image/png' } });
    await db.batch([
      db.prepare("INSERT INTO cats (id, key, state, reason, name, say, code, look, time, drawn) VALUES (?, ?, 'pending', '', ?, ?, ?, ?, ?, ?)").bind(id, key, name, say, code, JSON.stringify(cleanLook(d.look)), now, d.drawn === true ? 1 : 0),
      db.prepare('INSERT INTO hits (ip, t) VALUES (?, ?)').bind(ip, now)]);
    return json({ id, key, state: 'pending' });
  }
  if (p === '/api/report') {            // a player reports an approved cat; the address is kept only as a hash
    if (!sameOrigin(req)) return json({ error: 'forbidden' }, 403);
    const ip = req.headers.get('CF-Connecting-IP') || 'local', id = String(d.id || ''); if (!ID.test(id)) return json({ error: 'not found' }, 404);
    if (await limited(db, 'report:' + ip, 20)) return json({ error: 'Báo cáo quá nhiều lần. Thử lại sau.' }, 429);
    const r = await db.prepare("SELECT id FROM cats WHERE id = ? AND state = 'approved'").bind(id).first(); if (!r) return json({ error: 'not found' }, 404);
    await db.prepare('INSERT OR IGNORE INTO reports (cat_id, who, reason, t) VALUES (?, ?, ?, ?)').bind(id, await sha256(id + ip), String(d.reason || '').slice(0, 60), Math.floor(Date.now() / 1000)).run();
    const n = (await db.prepare('SELECT COUNT(*) n FROM reports WHERE cat_id = ?').bind(id).first()).n;
    if (n >= 3) await db.prepare("UPDATE cats SET state = 'pending' WHERE id = ?").bind(id).run();
    return json({ ok: true });
  }
  if (p === '/api/update') {
    const r = await db.prepare('SELECT key, state FROM cats WHERE id = ?').bind(String(d.id || '')).first();
    if (!r || !same(d.key, r.key)) return json({ error: 'not found' }, 404);
    if (!CODE.test(String(d.code || ''))) return json({ error: 'bad code' }, 400);
    await db.prepare('UPDATE cats SET code = ?, look = ? WHERE id = ?').bind(d.code, JSON.stringify(cleanLook(d.look)), d.id).run();
    return json({ state: r.state });
  }
  if (!(await isAdmin(req, env))) return json({ error: 'forbidden' }, 403);
  if (p === '/api/admin/reset_limits') { await db.prepare('DELETE FROM hits').run(); return json({ ok: true }); }
  if (p === '/api/admin/decide' || p === '/api/admin/delete') {
    const id = String(d.id || ''); if (!ID.test(id)) return json({ error: 'not found' }, 404);
    const r = await db.prepare('SELECT id FROM cats WHERE id = ?').bind(id).first();
    if (!r) return json({ error: 'not found' }, 404);
    if (p.endsWith('delete')) { await env.PHOTOS.delete(id + '.png'); await db.batch([db.prepare('DELETE FROM cats WHERE id = ?').bind(id), db.prepare('DELETE FROM reports WHERE cat_id = ?').bind(id)]); return json({ deleted: id }); }
    await db.prepare('DELETE FROM reports WHERE cat_id = ?').bind(id).run();            // reviewed again: old reports no longer count
    const ok = d.ok === true, state = ok ? 'approved' : 'rejected';
    await db.prepare('UPDATE cats SET state = ?, reason = ? WHERE id = ?').bind(state, ok ? '' : String(d.reason || '').slice(0, 80), id).run();
    return json({ state });
  }
  return json({ error: 'unknown' }, 404);
}
