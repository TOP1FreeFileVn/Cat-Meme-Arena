// Cài game như ứng dụng và mở lại khi mất mạng (2026-12-03). Trang và mã: luôn lấy bản mới trên mạng, mất mạng mới dùng bản lưu.
// vendor/, models/: file không đổi, dùng bản lưu. assets/: hiện bản lưu ngay rồi cập nhật ngầm. /api và /admin không bao giờ lưu.
const C = 'catarena-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n !== C).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url); if (r.method !== 'GET' || u.origin !== location.origin || /^\/(api|admin)(\/|$)/.test(u.pathname) || r.headers.has('range')) return;
  const key = r.mode === 'navigate' ? u.pathname : r, save = x => { if (x.ok && x.status === 200 && !x.redirected) { const c = x.clone(); e.waitUntil(caches.open(C).then(k => k.put(key, c)).catch(() => {})); } return x; };
  const old = () => caches.match(key), net = () => fetch(r).then(save);
  if (/^\/(vendor|models)\//.test(u.pathname)) e.respondWith(old().then(x => x || net()));
  else if (u.pathname.startsWith('/assets/')) e.respondWith(old().then(x => { const n = net(); if (!x) return n; e.waitUntil(n.catch(() => {})); return x; }));
  else e.respondWith(net().catch(() => old().then(x => x || Response.error())));
});
