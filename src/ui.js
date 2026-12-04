// Bố cục giao diện kiểu game di động (chủ dự án 2026-12-03: "thiết kế lại full UI... nhìn ref các game khác"). Chỉ sắp xếp lại các nút có sẵn và dựng
// phần nhìn; mọi thao tác vẫn là lệnh trong CMDS. Hình thức ở src/ui.css, cảnh nền ở assets/bg/.
const $ = id => document.getElementById(id), el = (tag, cls, html = '') => { const e = document.createElement(tag); if (cls) e.className = cls; e.innerHTML = html; return e; };
const esc = t => String(t ?? '').replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' })[c]);

export function init({ go }) {
  const home = $('scr-home');
  // Sảnh: icon hai cạnh, hàng nút chính ở dưới (Hành trình · ĐẤU · Kèo tự do)
  const L = el('div', 'side l'), R = el('div', 'side r'), row = el('div', 'playrow');
  home.append(L, R, row);
  const label = (b, t) => { if (b) { b.classList.add('sbtn'); if (!b.querySelector('em')) b.append(el('em', '', t)); } return b; };
  const put = () => {
    const daily = $('dailybtn'), code = home.querySelector('.codebox'), ody = $('lobbyodyssey'), sb = $('lobbysandbox');
    if (daily && daily.parentNode !== L) L.append(label(daily, 'Quà'));
    if (code && code.parentNode !== R) { const s = code.querySelector('summary'); s.innerHTML = '<img src="assets/ui/ui_md_duel.png" alt=""><em>Thách đấu</em>'; s.classList.add('sbtn'); R.append(code); }
    if (ody && ody.parentNode !== row) { row.prepend(ody); home.querySelector('.ody-lobbyrow')?.remove(); }
    if ($('lobbyplay').parentNode !== row) row.append($('lobbyplay'));
    if (sb && sb.parentNode !== row) row.append(sb);
  };
  put(); new MutationObserver(put).observe(home, { childList: true, subtree: true });

  document.body.classList.add('nocat');

  // ví xu ở góc phải mọi màn (Sảnh đã có nút riêng)
  const hud = el('button', 'btn', ''); hud.id = 'hudcoins'; hud.onclick = () => go('shop'); document.querySelector('.app').append(hud);
  const coin = () => { hud.innerHTML = $('coins2').innerHTML; }; coin(); new MutationObserver(coin).observe($('coins2'), { childList: true, characterData: true, subtree: true });

  // Chọn mèo: mèo đang chọn đứng trên sân khấu, danh sách ở khay bên dưới
  const mine = $('scr-mine'), hero = el('div', 'minehero'); hero.id = 'minehero'; mine.insertBefore(hero, $('minecard'));
  const tray = el('div', 'tray'); for (const h of mine.querySelectorAll('.rosterh, .roster')) tray.append(h); mine.append(tray);

  // Online: hai bên đối mặt
  const onl = $('scr-online'), vs = el('div', 'onlvs', '<span class="me"><img id="onlme" alt=""></span><b>VS</b><span class="who">?</span>'); onl.insertBefore(vs, onl.children[1]);

  // Xưởng: vừa đeo phụ kiện thì đưa khung đặt ra giữa màn hình
  const adj = $('accadj'); new MutationObserver(() => { if (!adj.hidden) setTimeout(() => $('acced').scrollIntoView({ block: 'center' }), 60); }).observe(adj, { attributes: true, attributeFilter: ['hidden'] });

  // Trận đấu: nút thoát, và khu đổi đối thủ là dải kéo ngang
  const top = $('scr-arena').querySelector('.topbar'), x = el('button', 'btn round', '✕'); x.id = 'arenaexit'; x.setAttribute('aria-label', 'Thoát trận'); x.onclick = () => go('home'); top.prepend(x);
}

export function mine(st, name, lc, hp, blurb, moves) {
  const h = $('minehero'), me = $('onlme'); h.hidden = !st; document.body.classList.toggle('nocat', !st); if (!st) return;
  const src = st.c.toDataURL('image/png'); if (me) me.src = src;
  h.innerHTML = `<img class="cat" src="${src}" alt=""><div class="info"><b class="nm">${esc(name)}</b><div class="chips"><span class="lcx">${lc}</span><span class="hpx">${hp}</span></div>`
    + (moves.length ? `<div class="mv">${moves.map(([k, n]) => `<span><img src="assets/ui/sk_${k}.png" alt=""><i>${esc(n)}</i></span>`).join('')}</div>` : blurb ? `<p>${esc(blurb)}</p>` : '') + '</div>';
}
