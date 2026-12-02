// /admin: the review page, only for a signed-in account listed in the secret ADMIN_USERS (see functions/api/[[path]].js, isAdmin).
// The page itself is bundled here (not in the public site). A token in the URL is no longer accepted.
import page from '../tools/admin.html';
import { isAdmin } from '../cloudflare/lib.js';

const html = (body, status) => new Response(body, { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });

export async function onRequest({ request, env }) {
  if (await isAdmin(request, env)) return html(page, 200);
  return html(`<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Trang duyệt</title>
<body style="font:16px/1.5 system-ui;background:#0b2233;color:#14202b;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0;padding:16px">
<div style="background:#f6ecd2;border:3px solid #14202b;border-radius:18px;padding:20px;max-width:420px"><b style="font-size:20px">Trang duyệt</b>
<p>Chỉ tài khoản quản trị vào được. Hãy mở game, bấm <b>Đăng nhập</b> ở góc trên Sảnh, đăng nhập bằng tài khoản quản trị rồi mở lại trang này.</p>
<p><a href="./" style="color:#2f7fa6;font-weight:800">Mở game</a></p></div></body></html>`, 403);
}
