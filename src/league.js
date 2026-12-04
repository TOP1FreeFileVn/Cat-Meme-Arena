// Leo giải kiểu CATS (chủ dự án 2026-12-03: "xem ref các game kiểu như này" -> "cats đi"). Học cách chơi, không chép hình hay giao diện:
//   Gara  = Sảnh có 4 ô lắp quanh con mèo (Tấn công, Hộ thân, Hào quang, Phụ kiện), bấm là đổi tại chỗ.
//   ĐẤU   = máy chọn sẵn đối thủ kế tiếp trên thang, vào trận ngay. Thắng lên một bậc, thua đứng yên. Hết 7 bậc thì lên giải.
// Chỉ dành cho mèo tự làm; mèo có sẵn (máu và chiêu gốc) vẫn đấu như cũ. Đối thủ dễ ở giải đầu rồi mạnh dần, không con nào vượt trần lực chiến 1050.
// Hình đối thủ là một dòng trong RIVALS: thay hình mới thì chỉ đổi `img`.
import { getLang } from './i18n.js';

const KEY = 'catleague_v1';
const RIVALS = [
  { id: 'spot', n: 'Đốm', en: 'Spot', img: 'assets/ui/nav_cat.png', sk: ['claw', 'shield'], w: [34, 33, 33] },
  { id: 'sleepy', n: 'Ngủ Gật', en: 'Sleepy', img: 'assets/ui/sk_nap.png', sk: ['nap', 'claw'], w: [50, 28, 22] },
  { id: 'loud', n: 'To Mồm', en: 'Loudmouth', img: 'assets/ui/sk_roar.png', sk: ['roar', 'dodge'], w: [30, 42, 28] },
  { id: 'fluff', n: 'Cục Lông', en: 'Furball', img: 'assets/ui/sk_hairball.png', sk: ['hairball', 'thorns'], w: [46, 30, 24] },
  { id: 'ghost', n: 'Ma Trắng', en: 'Boo', img: 'assets/ui/sk_ghost.png', sk: ['poison', 'ghost'], w: [26, 30, 44] },
  { id: 'hunter', n: 'Thợ Săn', en: 'Hunter', img: 'assets/ui/sk_pounce.png', sk: ['pounce', 'lives'], w: [30, 45, 25] },
  { id: 'angry', n: 'Quạu', en: 'Grumpy', img: 'assets/ui/sk_rage.png', sk: ['combo', 'rage'], w: [28, 48, 24] },
];
const LEAGUES = [['Ngõ Hẻm', 'Alley', 30], ['Khu Phố', 'Block', 40], ['Thành Phố', 'City', 50], ['Cả Nước', 'National', 60], ['Thế Giới', 'World', 80]];   // xu thưởng một lần khi qua giải
// chỉ số 35 đối thủ, cân bằng trận thật: tools/fit_league.py ghi dòng này
const STATS = [[20,20,21],[30,17,13],[16,24,16],[33,22,18],[17,20,30],[19,30,17],[17,31,16],[12,18,12],[25,17,14],[17,20,30],[17,26,15],[13,23,12],[16,16,16],[32,18,14],[13,16,24],[20,31,17],[16,28,15],[15,15,16],[23,13,11],[19,27,18],[31,20,16],[19,33,17],[18,18,18],[23,13,10],[14,21,14],[34,23,19],[16,19,29],[17,26,15],[26,15,12],[13,18,13],[26,17,14],[18,22,32],[18,27,16],[14,24,12],[17,16,17]];
const PAW_OF = ['orange', 'grey', 'black', 'white', 'mitten', 'box', 'dino', 'lucky'];            // tay của đối thủ leo giải (chỉ là hình)
const N = RIVALS.length, MAX = LEAGUES.length * N;

export function initLeague(ctx) {
  const { $, ST, CMDS, SKILLS, SLOTS, AURAS, ACCS, WALLET, saveWallet, toast, go, startFight, sticker, owns, getProg, getMon, refresh } = ctx;
  const L = { won: 0, streak: 0, best: 0 };
  try { const s = JSON.parse(localStorage.getItem(KEY)); for (const k in L) if (Number.isInteger(s?.[k]) && s[k] >= 0) L[k] = s[k]; } catch (e) {}
  L.won = Math.min(L.won, MAX);
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(L)); } catch (e) {} };
  const T = (vi, en) => getLang() === 'en' ? en : vi;
  const mineOk = () => !!(ST.cat && ST.cfg && !ST.isPreset && !ST.cfg.orig);
  const at = won => { const w = Math.min(won, MAX - 1); return { lg: Math.floor(w / N), step: w % N }; };
  const lgName = i => T(LEAGUES[i][0], LEAGUES[i][1]);

  function rival(won) {
    const { lg, step } = at(won), r = RIVALS[(step + lg * 2) % N], [hp, dmg, spd] = STATS[lg * N + step] || r.w, pas = lg >= 1 ? [SLOTS.pas.o[(step + lg) % SLOTS.pas.o.length]] : [], c = { hp, dmg, spd, skills: [...r.sk, ...pas] };            // từ giải 2 đối thủ có nội tại
    return { ...r, name: T(r.n, r.en), cfg: c };
  }

  async function fight({ seed } = {}) {
    if (!mineOk()) return false;
    const r = rival(L.won), im = new Image(); im.src = r.img; await im.decode();
    closeSheet(); ST.lastOnline = false; ST.oppCode = null; ST.oppName = r.name; go('arena');
    startFight(r.cfg, sticker(im, 'rv' + r.id), r.name, seed, { mode: 'league', paw: PAW_OF[L.won % PAW_OF.length], onFinish: ({ won }) => finish(won), onAgain: () => fight() });
    return { league: at(L.won).lg + 1, step: at(L.won).step + 1, rival: r.name };
  }

  function finish(won) {
    const before = at(L.won), pay = getProg().awardRegularMatch(won), say = [];
    if (won) {
      L.streak++; L.best = Math.max(L.best, L.streak);
      if (L.won < MAX) {
        L.won++;
        if (L.won % N === 0) {
          const bonus = LEAGUES[before.lg][2]; WALLET.coins += bonus; saveWallet();
          say.push(L.won < MAX ? T(`Lên giải ${LEAGUES[before.lg + 1][0]}! Thưởng ${bonus} xu.`, `Promoted to the ${LEAGUES[before.lg + 1][1]} league! +${bonus} coins.`) : T(`Vô địch Thế Giới! Thưởng ${bonus} xu.`, `World champion! +${bonus} coins.`));
        } else say.push(T(`Giải ${lgName(before.lg)}: bậc ${L.won % N}/${N}.`, `${lgName(before.lg)} league: ${L.won % N}/${N}.`));
      }
      if (L.streak > 1) say.push(T(`Chuỗi ${L.streak} trận thắng.`, `${L.streak} wins in a row.`));
    } else L.streak = 0;
    save();
    say.push(pay.gain > 0 ? T(`Nhận ${pay.gain} xu.`, `+${pay.gain} coins.`) : T(`Đạt trần ${pay.cap} xu/ngày.`, `Daily limit of ${pay.cap} coins reached.`));
    $('rtext').textContent += ' ' + say.join(' ');
    $('again').textContent = won ? T('Đấu tiếp', 'Next fight') : T('Đấu lại', 'Try again');
    getMon()?.maybeInterstitial('regular_end');
  }

  // ---- Gara: thanh giải và 4 ô lắp ở Sảnh ----
  const home = $('scr-home'), el = (t, c) => { const e = document.createElement(t); e.className = c; return e; };
  const bar = el('button', 'lgbar'); bar.id = 'lgbar'; bar.onclick = () => CMDS.league_open.run();
  const gl = el('div', 'gslots l'), gr = el('div', 'gslots r'); home.append(bar, gl, gr);
  const sheet = el('div', 'gsheet'); sheet.hidden = true; document.querySelector('.app').append(sheet);
  const closeSheet = () => { sheet.hidden = true; };
  const PARTS = {
    atk: () => [T('Tấn công', 'Attack'), ST.cfg.skills.find(k => SLOTS.atk.o.includes(k)), k => `assets/ui/sk_${k}.png`],
    def: () => [T('Hộ thân', 'Defense'), ST.cfg.skills.find(k => SLOTS.def.o.includes(k)), k => `assets/ui/sk_${k}.png`],
    pas: () => [T('Nội tại', 'Passive'), ST.cfg.skills.find(k => SLOTS.pas.o.includes(k)), k => `assets/ui/sk_${k}.png`],
    aura: () => [T('Hào quang', 'Aura'), ST.look.aura !== 'none' ? ST.look.aura : null, k => `assets/ui/aura_${k}.png`],
    acc: () => [T('Phụ kiện', 'Gear'), ST.look.acc[0]?.id, k => ctx.accSrc(k)],
    paw: () => [T('Tay mèo', 'Paws'), ST.look.paw !== 'none' ? ST.look.paw : null, k => ctx.pawSrc(k)],
  };
  function lobby() {
    closeSheet();
    const ok = mineOk(); bar.hidden = gl.hidden = gr.hidden = !ok; if (!ok) return;
    const { lg, step } = at(L.won), done = L.won >= MAX;
    bar.innerHTML = `<b>${T('Giải ' + lgName(lg), lgName(lg) + ' league')}</b><span>${RIVALS.map((_, i) => `<i class="${done || i < step ? 'on' : i === step ? 'now' : ''}"></i>`).join('')}</span>`;
    const slot = p => { const [n, cur, src] = PARTS[p](); return `<button class="gslot${cur ? '' : ' empty'}" data-part="${p}">${cur ? `<img src="${src(cur)}" alt="">` : '<u>+</u>'}<em>${n}</em></button>`; };
    gl.innerHTML = slot('atk') + slot('def') + slot('paw'); gr.innerHTML = slot('pas') + slot('aura') + slot('acc');
  }
  home.addEventListener('click', e => { const b = e.target.closest('[data-part]'); if (b) CMDS.garage_open.run({ part: b.dataset.part }); });

  function openPart(p) {
    if (!mineOk() || !PARTS[p]) return false;
    const [n, cur, src] = PARTS[p](), skill = p === 'atk' || p === 'def' || p === 'pas', prog = getProg();
    const opts = skill ? SLOTS[p].o.map(k => [k, SKILLS[k].n, prog.ownsSkill(k) ? 0 : prog.skillPrice(k), SKILLS[k].d])
      : Object.entries(p === 'aura' ? AURAS : p === 'paw' ? ctx.PAWS : ACCS).filter(([k]) => k !== 'none').map(([k, v]) => [k, v.n, owns(p, k) ? 0 : v.p, '']);
    const on = k => p === 'acc' ? ST.look.acc.some(a => a.id === k) : k === cur, info = skill && cur ? SKILLS[cur].d : '';
    sheet.innerHTML = `<div class="gbox"><header><b>${n}</b><button class="btn x" data-close aria-label="${T('Đóng', 'Close')}">✕</button></header><div class="ggrid">`
      + opts.map(([k, nm, pr]) => `<button class="gopt${on(k) ? ' on' : ''}${pr ? ' lock' : ''}" data-opt="${k}"><img src="${src(k)}" alt=""><span>${nm}</span>${pr ? `<small><img src="assets/ui/ui_coin.png" alt="">${pr}</small>` : ''}</button>`).join('')
      + `</div>${info ? `<p>${info}</p>` : ''}</div>`;
    sheet.dataset.part = p; sheet.hidden = false; return true;
  }
  async function choose(k) {
    const p = sheet.dataset.part; let r;
    if (p === 'atk' || p === 'def' || p === 'pas') r = CMDS.set_move.run({ slot: p, skill: ST.cfg.skills.includes(k) ? null : k });
    else if (p === 'aura') r = CMDS.set_look.run({ aura: ST.look.aura === k ? 'none' : k });
    else if (p === 'paw') r = CMDS.set_look.run({ paw: ST.look.paw === k ? 'none' : k });
    else r = CMDS.toggle_acc.run({ id: k });
    const top = sheet.querySelector('.gbox').scrollTop;
    refresh(); openPart(p); sheet.querySelector('.gbox').scrollTop = top;
    if (r && r.then) { await r; if (ST.screen === 'home') { const open = !sheet.hidden; refresh(); if (open) openPart(p); } }
  }
  function openLadder() {
    if (!mineOk()) return false;
    const { lg, step } = at(L.won), done = L.won >= MAX;
    sheet.innerHTML = `<div class="gbox"><header><b>${T('Giải ' + lgName(lg), lgName(lg) + ' league')}</b><button class="btn x" data-close aria-label="${T('Đóng', 'Close')}">✕</button></header><ol class="ladder">`
      + RIVALS.map((_, i) => { const r = rival(lg * N + i), st = done || i < step ? 'won' : i === step ? 'now' : ''; return `<li class="${st}"><u>${i + 1}</u><img src="${r.img}" alt=""><b>${r.name}</b><span>${r.cfg.skills.map(k => `<img src="assets/ui/sk_${k}.png" alt="${SKILLS[k].n}">`).join('')}</span></li>`; }).reverse().join('')
      + `</ol><button class="btn primary xl" data-fight>${T('Đấu', 'Fight')}</button></div>`;
    delete sheet.dataset.part; sheet.hidden = false; return true;
  }
  sheet.onclick = e => {
    if (e.target === sheet || e.target.closest('[data-close]')) return closeSheet();
    if (e.target.closest('[data-fight]')) return fight();
    const b = e.target.closest('[data-opt]'); if (b) choose(b.dataset.opt);
  };

  CMDS.league_fight = { d: 'Đấu với đối thủ kế tiếp trên thang giải (chỉ mèo tự làm)', a: {}, run: a => fight(a) };
  CMDS.league_open = { d: 'Mở thang giải: 7 đối thủ của giải hiện tại', a: {}, run: () => openLadder() };
  CMDS.garage_open = { d: 'Mở khay chọn đồ lắp cho mèo ngay ở Sảnh', a: { part: 'atk|def|pas|paw|aura|acc' }, run: ({ part }) => openPart(part) };
  return { lobby, rival, ok: mineOk, back: () => { const open = !sheet.hidden; closeSheet(); return open; }, get state() { return { ...L, ...at(L.won) }; } };
}
