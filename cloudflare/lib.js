// Shared helpers for the Pages Functions (functions/): JSON replies, random ids, password hashing, login sessions.
export const json = (obj, status = 200, headers = {}) => new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...headers } });
export const hex = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => b.toString(16).padStart(2, '0')).join('');
const toHex = buf => [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
const fromHex = h => new Uint8Array(h.match(/../g).map(x => parseInt(x, 16)));
export function same(a, b) {            // constant-time string compare
  a = String(a || ''); b = String(b || ''); if (!a || a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0;
}
export const sha256 = async s => toHex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));

// ---- passwords: PBKDF2-SHA256, 100 000 rounds (the most Workers allows), 16-byte salt ----
const ROUNDS = 100_000;
async function derive(pw, salt, rounds) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']);
  return toHex(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: rounds }, k, 256));
}
export async function hashPassword(pw) { const salt = crypto.getRandomValues(new Uint8Array(16)); return `pbkdf2$${ROUNDS}$${toHex(salt)}$${await derive(pw, salt, ROUNDS)}`; }
export async function checkPassword(pw, stored) {
  const [kind, rounds, salt, hash] = String(stored || '').split('$');
  if (kind !== 'pbkdf2' || !hash) { await derive(pw, new Uint8Array(16), ROUNDS); return false; }      // same time whether or not the account exists
  return same(await derive(pw, fromHex(salt), +rounds), hash);
}

// ---- sessions: random 32-byte cookie, the database keeps only its sha256 ----
export const SESSION_DAYS = 30;
const cookieOf = req => Object.fromEntries((req.headers.get('Cookie') || '').split(/;\s*/).filter(Boolean).map(c => { const i = c.indexOf('='); return [c.slice(0, i), c.slice(i + 1)]; }));
export const readCookie = (req, name) => cookieOf(req)[name] || '';
export function setCookie(req, name, value, maxAge) {
  const secure = new URL(req.url).protocol === 'https:' ? '; Secure' : '';          // http only on this computer (wrangler pages dev)
  return `${name}=${value}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${maxAge}${secure}`;
}
export async function startSession(db, req, userId) {
  const token = hex(32), now = Math.floor(Date.now() / 1000);
  await db.prepare('INSERT INTO sessions (id, user_id, expires) VALUES (?, ?, ?)').bind(await sha256(token), userId, now + SESSION_DAYS * 86400).run();
  return setCookie(req, 'sid', token, SESSION_DAYS * 86400);
}
export async function currentUser(db, req) {
  const t = readCookie(req, 'sid'); if (!/^[0-9a-f]{64}$/.test(t)) return null;
  const r = await db.prepare('SELECT u.id, u.email, u.name, u.pass, s.expires FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.id = ?').bind(await sha256(t)).first();
  if (!r || r.expires < Date.now() / 1000) return null;
  return r;
}
export async function endSession(db, req) {
  const t = readCookie(req, 'sid'); if (/^[0-9a-f]{64}$/.test(t)) await db.prepare('DELETE FROM sessions WHERE id = ?').bind(await sha256(t)).run();
  return setCookie(req, 'sid', '', 0);
}

// ---- rate limit on the hits table (per address per hour) ----
export async function limited(db, key, perHour) {
  const now = Math.floor(Date.now() / 1000);
  await db.prepare('DELETE FROM hits WHERE t < ?').bind(now - 3600).run();
  const h = await db.prepare('SELECT COUNT(*) n FROM hits WHERE ip = ?').bind(key).first();
  if (h.n >= perHour) return true;
  await db.prepare('INSERT INTO hits (ip, t) VALUES (?, ?)').bind(key, now).run();
  return false;
}
// POSTs that change state must come from this site (with SameSite=Lax cookies this stops other sites posting for a logged-in player)
export function sameOrigin(req) { const o = req.headers.get('Origin'); return !o || o === new URL(req.url).origin; }

// ---- reviewer: a signed-in account listed in the secret ADMIN_USERS (user ids), or scripts with the secret ADMIN_TOKEN in X-Admin-Token ----
export async function isAdmin(req, env) {
  if (env.ADMIN_TOKEN && same(req.headers.get('X-Admin-Token'), env.ADMIN_TOKEN)) return true;
  const ids = String(env.ADMIN_USERS || '').split(',').map(x => x.trim()).filter(Boolean);
  if (!ids.length) return false;
  const u = await currentUser(env.DB, req);
  return !!u && ids.includes(u.id);
}
