// /admin?token=...: the review page, only with the secret ADMIN_TOKEN. The page itself is bundled here (not in the public site).
import page from '../tools/admin.html';

export function onRequest({ request, env }) {
  const t = new URL(request.url).searchParams.get('token') || '', a = env.ADMIN_TOKEN || '';
  let d = t.length === a.length && a ? 0 : 1; for (let i = 0; i < Math.min(t.length, a.length); i++) d |= t.charCodeAt(i) ^ a.charCodeAt(i);
  if (d) return new Response('token needed', { status: 403 });
  return new Response(page, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });
}
