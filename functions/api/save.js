// The signed-in player's game save: GET -> {data, updated} (data null if none yet); POST {data} -> {updated}.
// data is what the game keeps in localStorage (catcustom: cat picture, stats, moves, look; catwallet: coins, owned items).
// Like the browser copy it can be edited by the player, so coins here are not yet fit for real money (CLAUDE.md, "Chưa thật").
import { json, currentUser, sameOrigin } from '../../cloudflare/lib.js';

const MAX = 1_500_000;            // characters; the cat picture is the big part (a PNG under 450 KB as base64)

export async function onRequest({ request: req, env }) {
  const db = env.DB, u = await currentUser(db, req);
  if (!u) return json({ error: 'Chưa đăng nhập.' }, 401);
  if (req.method === 'GET') {
    const r = await db.prepare('SELECT data, updated FROM saves WHERE user_id = ?').bind(u.id).first();
    return json(r ? { data: JSON.parse(r.data), updated: r.updated } : { data: null, updated: 0 });
  }
  if (req.method !== 'POST') return json({ error: 'method' }, 405);
  if (!sameOrigin(req)) return json({ error: 'forbidden' }, 403);
  const t = await req.text();
  if (t.length > MAX) return json({ error: 'Bản lưu quá lớn.' }, 413);
  let d; try { d = JSON.parse(t); } catch { return json({ error: 'bad request' }, 400); }
  const data = d && d.data;
  if (!data || typeof data !== 'object' || Array.isArray(data)) return json({ error: 'bad request' }, 400);
  const keep = {};                                      // only the known keys
  for (const k of ['catcustom', 'catwallet']) if (typeof data[k] === 'string' && data[k].length < MAX) keep[k] = data[k];
  const now = Math.floor(Date.now() / 1000);
  await db.prepare('INSERT INTO saves (user_id, data, updated) VALUES (?, ?, ?) ON CONFLICT(user_id) DO UPDATE SET data = excluded.data, updated = excluded.updated').bind(u.id, JSON.stringify(keep), now).run();
  return json({ updated: now });
}
