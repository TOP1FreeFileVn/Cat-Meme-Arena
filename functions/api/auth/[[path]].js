// Accounts: email + password, Google, Facebook (owner 2026-12-02). Sessions are an HttpOnly cookie "sid" (see cloudflare/lib.js).
//   GET  /api/auth/me                 -> {user: {id, name, email, providers, hasPassword} | null, providers: {google, facebook}}
//   POST /api/auth/register           {email, password, name}
//   POST /api/auth/login              {email, password}
//   POST /api/auth/logout
//   POST /api/auth/delete             delete the account, its save and links (the photos sent for review stay until the reviewer deletes them)
//   GET  /api/auth/google | /facebook -> sign-in page of that site; it comes back to /api/auth/<site>/callback
// Google / Facebook only work once their app keys are set as secrets (GOOGLE_CLIENT_ID + GOOGLE_CLIENT_SECRET,
// FACEBOOK_APP_ID + FACEBOOK_APP_SECRET); until then /me reports them as off and the game hides those buttons.
import { json, hex, hashPassword, checkPassword, startSession, currentUser, endSession, setCookie, readCookie, limited, sameOrigin } from '../../../cloudflare/lib.js';

const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,24}$/i;
const PROVIDERS = {
  google: {
    on: env => !!(env.GOOGLE_CLIENT_ID && env.GOOGLE_CLIENT_SECRET),
    auth: (env, redirect, state) => 'https://accounts.google.com/o/oauth2/v2/auth?' + new URLSearchParams({ client_id: env.GOOGLE_CLIENT_ID, redirect_uri: redirect, response_type: 'code', scope: 'openid email profile', state, prompt: 'select_account' }),
    async profile(env, redirect, code) {
      const t = await (await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ code, client_id: env.GOOGLE_CLIENT_ID, client_secret: env.GOOGLE_CLIENT_SECRET, redirect_uri: redirect, grant_type: 'authorization_code' }) })).json();
      if (!t.access_token) return null;
      const u = await (await fetch('https://openidconnect.googleapis.com/v1/userinfo', { headers: { Authorization: 'Bearer ' + t.access_token } })).json();
      return u.sub ? { sub: String(u.sub), email: u.email_verified ? String(u.email || '').toLowerCase() : '', name: String(u.name || '') } : null;
    },
  },
  facebook: {
    on: env => !!(env.FACEBOOK_APP_ID && env.FACEBOOK_APP_SECRET),
    auth: (env, redirect, state) => 'https://www.facebook.com/v19.0/dialog/oauth?' + new URLSearchParams({ client_id: env.FACEBOOK_APP_ID, redirect_uri: redirect, state, scope: 'email,public_profile' }),
    async profile(env, redirect, code) {
      const t = await (await fetch('https://graph.facebook.com/v19.0/oauth/access_token?' + new URLSearchParams({ client_id: env.FACEBOOK_APP_ID, client_secret: env.FACEBOOK_APP_SECRET, redirect_uri: redirect, code }))).json();
      if (!t.access_token) return null;
      const u = await (await fetch('https://graph.facebook.com/me?' + new URLSearchParams({ fields: 'id,name,email', access_token: t.access_token }))).json();
      return u.id ? { sub: String(u.id), email: String(u.email || '').toLowerCase(), name: String(u.name || '') } : null;     // Facebook only returns confirmed emails
    },
  },
};

async function me(db, req, env) {
  const u = await currentUser(db, req), providers = Object.fromEntries(Object.entries(PROVIDERS).map(([k, p]) => [k, p.on(env)]));
  if (!u) return { user: null, providers };
  const { results } = await db.prepare('SELECT provider FROM identities WHERE user_id = ?').bind(u.id).all();
  return { user: { id: u.id, name: u.name, email: u.email || '', providers: results.map(r => r.provider), hasPassword: !!u.pass }, providers };
}
const ipOf = req => req.headers.get('CF-Connecting-IP') || 'local';

export async function onRequest({ request: req, env, params }) {
  const db = env.DB, path = (params.path || []).join('/'), url = new URL(req.url);

  if (req.method === 'GET' && path === 'me') return json(await me(db, req, env));

  // ---- Google / Facebook ----
  const m = path.match(/^(google|facebook)(\/callback)?$/);
  if (req.method === 'GET' && m) {
    const p = PROVIDERS[m[1]], redirect = `${url.origin}/api/auth/${m[1]}/callback`;
    if (!p.on(env)) return Response.redirect(`${url.origin}/?login=off`, 302);
    if (!m[2]) {                                       // step 1: send the player to Google / Facebook with a one-time state
      const state = hex(16);
      return new Response(null, { status: 302, headers: { Location: p.auth(env, redirect, state), 'Set-Cookie': setCookie(req, 'oauth_state', state, 600) } });
    }
    const back = (q, cookie) => new Response(null, { status: 302, headers: [['Location', `${url.origin}/?login=${q}`], ['Set-Cookie', setCookie(req, 'oauth_state', '', 0)], ...(cookie ? [['Set-Cookie', cookie]] : [])] });
    const state = url.searchParams.get('state') || '', code = url.searchParams.get('code') || '';
    if (!code || !state || state !== readCookie(req, 'oauth_state')) return back('fail');
    let prof; try { prof = await p.profile(env, redirect, code); } catch { prof = null; }
    if (!prof) return back('fail');
    const now = Math.floor(Date.now() / 1000), cur = await currentUser(db, req);
    let link = await db.prepare('SELECT user_id FROM identities WHERE provider = ? AND sub = ?').bind(m[1], prof.sub).first(), userId = link && link.user_id;
    if (!userId) {
      // already signed in: link this site to that account; otherwise an account with the same confirmed email; otherwise a new account
      userId = cur ? cur.id : prof.email ? (await db.prepare('SELECT id FROM users WHERE email = ?').bind(prof.email).first())?.id : null;
      if (!userId) { userId = hex(8); await db.prepare('INSERT INTO users (id, email, name, pass, created) VALUES (?, ?, ?, NULL, ?)').bind(userId, prof.email || null, prof.name.slice(0, 24), now).run(); }
      await db.prepare('INSERT INTO identities (provider, sub, user_id) VALUES (?, ?, ?)').bind(m[1], prof.sub, userId).run();
    }
    return back('ok', await startSession(db, req, userId));
  }

  if (req.method !== 'POST') return json({ error: 'unknown' }, 404);
  if (!sameOrigin(req)) return json({ error: 'forbidden' }, 403);
  let d = {}; try { d = await req.json(); } catch { }
  d = d && typeof d === 'object' ? d : {};

  if (path === 'register' || path === 'login') {
    if (await limited(db, 'auth:' + ipOf(req), 30)) return json({ error: 'Thử quá nhiều lần. Đợi một lúc rồi thử lại.' }, 429);
    const email = String(d.email || '').trim().toLowerCase(), pw = String(d.password || '');
    if (!EMAIL.test(email)) return json({ error: 'Email không đúng.' }, 400);
    if (path === 'register') {
      const name = String(d.name || '').trim().slice(0, 24) || email.split('@')[0].slice(0, 24);
      if (pw.length < 8 || pw.length > 200) return json({ error: 'Mật khẩu cần ít nhất 8 ký tự.' }, 400);
      if (await db.prepare('SELECT 1 FROM users WHERE email = ?').bind(email).first()) return json({ error: 'Email này đã có tài khoản. Hãy đăng nhập.' }, 409);
      const id = hex(8);
      await db.prepare('INSERT INTO users (id, email, name, pass, created) VALUES (?, ?, ?, ?, ?)').bind(id, email, name, await hashPassword(pw), Math.floor(Date.now() / 1000)).run();
      return json({ ok: true }, 200, { 'Set-Cookie': await startSession(db, req, id) });
    }
    const u = await db.prepare('SELECT id, pass FROM users WHERE email = ?').bind(email).first();
    if (!(await checkPassword(pw, u && u.pass))) return json({ error: 'Sai email hoặc mật khẩu.' }, 401);
    return json({ ok: true }, 200, { 'Set-Cookie': await startSession(db, req, u.id) });
  }
  if (path === 'logout') return json({ ok: true }, 200, { 'Set-Cookie': await endSession(db, req) });
  if (path === 'delete') {
    const u = await currentUser(db, req); if (!u) return json({ error: 'Chưa đăng nhập.' }, 401);
    if (u.pass && !(await checkPassword(String(d.password || ''), u.pass))) return json({ error: 'Sai mật khẩu.' }, 401);
    await db.batch(['sessions', 'identities', 'saves'].map(t => db.prepare(`DELETE FROM ${t} WHERE user_id = ?`).bind(u.id)).concat([db.prepare('DELETE FROM users WHERE id = ?').bind(u.id)]));
    return json({ ok: true }, 200, { 'Set-Cookie': setCookie(req, 'sid', '', 0) });
  }
  return json({ error: 'unknown' }, 404);
}
