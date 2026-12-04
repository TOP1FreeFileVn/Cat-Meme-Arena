/**
 * Sandbox X vs Y mode (Step M1 of docs/GAME_MODES.md).
 *
 * Lets players pick ANY two fighters (11 featured channel cats, their own
 * custom cat, or any CAT-... share code), watch them fight live in the 3D/2D
 * arena, simulate 10 fights for win-rate stats, or share a direct `?vs=a,b`
 * matchup link.
 */

import { applyI18n, getLang, t } from './i18n.js';
import { track } from './telemetry.js';
import { ODYSSEY_CARDS, PURGATORY_CURSES, compileRunMods } from './run_mods.js';

const CSS = `
#scr-sandbox.on{display:flex;flex-direction:column;gap:12px}
#scr-sandbox .topbar h2{font-size:17px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:center}
.sb-head{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:center}
.sb-slot{display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px 8px;border:3px solid var(--ink);border-radius:16px;background:var(--cream);box-shadow:0 5px 0 var(--ink);cursor:pointer;transition:transform .1s,box-shadow .1s}
.sb-slot.on{background:#fff8dc;box-shadow:0 0 0 3px var(--gold),0 5px 0 var(--ink);transform:translateY(-2px)}
.sb-slot img{width:84px;height:84px;object-fit:contain;filter:drop-shadow(2px 0 0 #fff) drop-shadow(-2px 0 0 #fff) drop-shadow(0 2px 0 #fff) drop-shadow(0 -2px 0 #fff) drop-shadow(0 3px 0 #0004)}
.sb-slot b{font:900 14px var(--head);text-align:center;line-height:1.15;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sb-slot small{font:800 11px system-ui;color:var(--mut);text-transform:uppercase}
.sb-vs{font:900 26px var(--head);color:var(--gold);-webkit-text-stroke:2px var(--ink);text-shadow:0 3px 0 var(--ink);text-align:center}
.sb-tools{display:flex;gap:8px;flex-wrap:wrap}
.sb-tools .btn{flex:1;min-width:100px;font-size:13px;padding:8px 10px}
.sb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:8px}
.sb-pick{display:flex;flex-direction:column;align-items:center;gap:4px;padding:7px 4px 6px;border:3px solid var(--ink);border-radius:14px;background:linear-gradient(180deg,var(--court2),var(--court));box-shadow:0 4px 0 var(--ink);cursor:pointer;color:var(--ink)}
.sb-pick:active{transform:translateY(3px);box-shadow:0 1px 0 var(--ink)}
.sb-pick.sel-a{box-shadow:0 0 0 3px var(--gold),0 4px 0 var(--ink)}
.sb-pick.sel-b{box-shadow:0 0 0 3px var(--coral),0 4px 0 var(--ink)}
.sb-pick img{width:62px;height:62px;object-fit:contain;filter:drop-shadow(2px 0 0 #fff) drop-shadow(-2px 0 0 #fff) drop-shadow(0 2px 0 #fff) drop-shadow(0 -2px 0 #fff)}
.sb-pick b{display:block;width:100%;text-align:center;font:900 11px var(--head);background:var(--cream);border:2px solid var(--ink);border-radius:7px;padding:2px 3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sb-sim{display:flex;flex-direction:column;gap:8px}
.sb-bar{display:flex;height:22px;border:3px solid var(--ink);border-radius:11px;overflow:hidden;background:#d9c99f}
.sb-bar i{display:block;height:100%;transition:width .35s ease}
.sb-bar .la{background:linear-gradient(180deg,#ffd75e,var(--gold2))}
.sb-bar .lb{background:linear-gradient(180deg,#ff9a85,var(--coral))}
.sb-simrow{display:flex;justify-content:space-between;font:900 14px var(--head);gap:8px}
.sb-lobbybtn{width:100%;display:flex;align-items:center;justify-content:center;gap:8px;font-size:16px}
.sb-mods{display:flex;flex-direction:column;gap:8px}
.sb-mods summary{cursor:pointer;font:900 13px var(--head);text-transform:uppercase;display:flex;justify-content:space-between;align-items:center}
.sb-modchips{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:6px}
.sb-mchip{display:flex;flex-direction:column;align-items:center;gap:3px;font:900 10px var(--head);padding:6px 4px;border-radius:12px;border:2px solid var(--ink);background:#fffaf0;color:var(--ink);cursor:pointer;user-select:none;text-align:center;line-height:1.1}
.sb-mchip img{width:38px;height:38px;object-fit:contain}
.sb-mchip small{font:800 9px system-ui;color:var(--mut)}
.sb-mchip.on{background:var(--gold);box-shadow:0 3px 0 var(--ink);transform:translateY(-1px)}
.sb-mchip.curse.on{background:#ff8c7a;color:#fff;box-shadow:0 3px 0 var(--ink);transform:translateY(-1px)}
.sb-mchip.curse.on small{color:#fff0ed}
@media(min-width:920px){
  #scr-sandbox.on{display:grid;grid-template-columns:minmax(0,1fr) minmax(360px,1fr);gap:14px 24px;align-items:start}
  #scr-sandbox .topbar{grid-column:1/-1}
  #scr-sandbox .sb-leftcol{grid-column:1;display:flex;flex-direction:column;gap:12px}
  #scr-sandbox .sb-rightcol{grid-column:2;display:flex;flex-direction:column;gap:10px}
}
`;

const FEATURED_ORDER = ['sam', 'gch', 'giga', 'clap', 'pop', 'larry', 'mew', 'ninja', 'oiia', 'ban', 'huh'];

function makeThumbUrl(img, canvas) {
  if (canvas) {
    try { return canvas.toDataURL('image/png'); } catch (e) {}
  }
  return img?.src || '';
}

export function initSandbox(ctx) {
  const { $, ST, PRE, CMDS, go, startFight, sticker, mySticker, decode, newSim, step, real, toast, Q, getProg } = ctx;
  // Bản giới thiệu (ctx.demo = danh sách id mèo): chỉ các mèo đó, không mèo tự làm, không mã, không buff.
  const DEMO = Array.isArray(ctx.demo) ? ctx.demo : null;
  const ROSTER = DEMO ? DEMO.map(id => PRE.find(p => p.id === id)).filter(Boolean) : PRE;

  // Inject scoped stylesheet once
  if (!document.getElementById('sandbox-css')) {
    const st = document.createElement('style');
    st.id = 'sandbox-css';
    st.textContent = CSS;
    document.head.appendChild(st);
  }

  // Order presets so channel stars (Samurai Cheems, Giga Cheems, Giga Cat...) appear first
  const orderedPresets = DEMO ? ROSTER : [
    ...FEATURED_ORDER.map(id => PRE.find(p => p.id === id)).filter(Boolean),
    ...PRE.filter(p => !FEATURED_ORDER.includes(p.id)),
  ];

  const pickAlive = (pref, exclude) => {
    for (const id of pref) {
      if (id !== exclude && ROSTER.some(p => p.id === id)) return id;
    }
    const any = ROSTER.find(p => p.id !== exclude) || ROSTER[0];
    return any ? any.id : 'pop';
  };
  const defLeft = pickAlive(['sam', 'giga', 'clap', 'pop'], null);
  const defRight = pickAlive(['gch', 'giga', 'ban', 'clap', 'pop'], defLeft);

  // State: each side is `{ type: 'preset', id }` | `{ type: 'mine' }` | `{ type: 'code', code }`
  const SB = {
    active: 'left',
    left: { type: 'preset', id: defLeft },
    right: { type: 'preset', id: defRight },
    leftCards: [],
    rightCards: [],
    curses: [],
    lastSim: null,
  };

  function resolveToken(tok) {
    if (!tok) return null;
    const raw = String(tok).trim();
    if (raw === 'mine' && !DEMO && ST.cat && ST.cfg) return { type: 'mine' };
    const low = raw.toLowerCase();
    const pre = ROSTER.find(p => p.id === low || p.cfg.orig === low);
    if (pre) return { type: 'preset', id: pre.id };
    if (DEMO) return null;
    const dec = decode(raw);
    if (dec) return { type: 'code', code: raw.toUpperCase() };
    return null;
  }

  function tokenOf(spec) {
    if (spec.type === 'preset') return spec.id;
    if (spec.type === 'code') return spec.code;
    return 'mine';
  }

  function resolveFighter(spec) {
    if (spec.type === 'mine' && !DEMO && ST.cat && ST.cfg) {
      return {
        cfg: ST.cfg,
        name: ST.name || 'Mèo',
        st: mySticker(),
        thumb: makeThumbUrl(null, ST.cat),
        aura: ST.isPreset ? null : ST.look.aura,
        say: ST.isPreset ? '' : (ST.look.say || ''),
        hp: real(ST.cfg).maxhp,
      };
    }
    if (spec.type === 'code' && !DEMO) {
      const cfg = decode(spec.code);
      if (cfg) {
        const fb = PRE.find(p => p.id === 'pop') || PRE[0];
        return {
          cfg,
          name: spec.code,
          st: sticker(fb.img, fb.id),
          thumb: fb.src,
          aura: null,
          say: '',
          hp: real(cfg).maxhp,
        };
      }
    }
    const p = ROSTER.find(x => x.id === spec.id) || ROSTER[0];
    return {
      cfg: p.cfg,
      name: p.name,
      st: sticker(p.img, p.id),
      thumb: p.src,
      aura: null,
      say: '',
      hp: real(p.cfg).maxhp,
    };
  }

  async function ensureDecoded(spec) {
    if (spec.type === 'preset') {
      const p = PRE.find(x => x.id === spec.id);
      if (p && p.img && !p.img.complete) {
        try { await p.img.decode(); } catch (e) {}
      }
    }
  }

  // Create Sandbox screen inside .app
  const app = document.querySelector('.app');
  const sec = document.createElement('section');
  sec.className = 'screen';
  sec.id = 'scr-sandbox';
  sec.innerHTML = `
    <div class="topbar">
      <button class="btn" id="sb-back">Quay lại</button>
      <h2 style="margin:0;flex:1">Sàn kèo tự do</h2>
      <button class="btn" id="sb-share">Chép link</button>
    </div>
    <div class="sb-leftcol">
      <div class="sb-head">
        <button class="sb-slot on" id="sb-slot-left" type="button">
          <small>Bên trái</small>
          <img id="sb-img-left" alt="">
          <b id="sb-name-left">—</b>
          <small id="sb-hp-left"></small>
        </button>
        <div class="sb-vs">VS</div>
        <button class="sb-slot" id="sb-slot-right" type="button">
          <small>Bên phải</small>
          <img id="sb-img-right" alt="">
          <b id="sb-name-right">—</b>
          <small id="sb-hp-right"></small>
        </button>
      </div>
      <div class="sb-tools">
        <button class="btn" id="sb-swap" type="button">Đổi bên</button>
        <button class="btn" id="sb-rand" type="button">Ngẫu nhiên</button>
        <button class="btn" id="sb-sim10" type="button">Đấu 10 trận</button>
      </div>
      <button class="btn primary xl playbtn" id="sb-fight" type="button">
        <img src="assets/ui/ui_md_duel.png" alt="" draggable="false"><span>Đấu ngay</span>
      </button>
      <div class="panel sb-sim" id="sb-simbox" hidden>
        <div class="sb-simrow"><span id="sb-s-left"></span><span id="sb-s-right"></span></div>
        <div class="sb-bar"><i class="la" id="sb-bar-l" style="width:50%"></i><i class="lb" id="sb-bar-r" style="width:50%"></i></div>
        <p class="note" id="sb-s-note" style="margin:0"></p>
      </div>
    </div>
    <div class="sb-rightcol">
      <div class="panel" style="display:flex;flex-direction:column;gap:8px">
        <b class="title" id="sb-picktitle" style="font-size:14px;text-transform:uppercase">Chọn đấu sĩ cho bên trái</b>
        <div class="sb-grid" id="sb-grid"></div>
        <div class="row" style="margin-top:4px">
          <input class="field" id="sb-code" placeholder="CAT-XXX-XXXX" autocomplete="off">
          <button class="btn" id="sb-codebtn" type="button">Chọn mã</button>
        </div>
      </div>
      <details class="panel sb-mods" id="sb-modsbox" open>
        <summary><span id="sb-modstitle">Chọn Buff & Luật sân</span><span id="sb-modscnt"></span></summary>
        <div id="sb-modsbody"></div>
      </details>
    </div>
  `;
  const bar = $('bar');
  app.insertBefore(sec, bar || null);

  // Inject quick entry button on Lobby (below Cats/Create row, above challenge codebox)
  const codebox = document.querySelector('#scr-home .codebox');
  if (codebox && !document.getElementById('lobbysandbox')) {
    const btn = document.createElement('button');
    btn.id = 'lobbysandbox';
    btn.type = 'button';
    btn.className = 'btn ghost sb-lobbybtn';
    btn.innerHTML = '<img src="assets/ui/ui_md_sandbox.png" alt="" draggable="false"><span>Kèo tự do</span>';
    btn.onclick = () => openSandbox();
    codebox.parentNode.insertBefore(btn, codebox);
  }

  function shareUrl() {
    const a = tokenOf(SB.left), b = tokenOf(SB.right);
    const u = new URL(location.href);
    u.search = '';
    u.hash = '';
    u.searchParams.set('vs', `${a},${b}`);
    return u.toString();
  }

  function render() {
    const L = resolveFighter(SB.left);
    const R = resolveFighter(SB.right);
    const en = getLang() === 'en';

    $('sb-slot-left').classList.toggle('on', SB.active === 'left');
    $('sb-slot-right').classList.toggle('on', SB.active === 'right');
    $('sb-img-left').src = L.thumb;
    $('sb-name-left').textContent = L.name;
    $('sb-hp-left').textContent = (en ? 'HP ' : 'Máu ') + L.hp;

    $('sb-img-right').src = R.thumb;
    $('sb-name-right').textContent = R.name;
    $('sb-hp-right').textContent = (en ? 'HP ' : 'Máu ') + R.hp;

    $('sb-picktitle').textContent = SB.active === 'left'
      ? (en ? 'Pick Left Fighter' : 'Chọn đấu sĩ cho bên trái')
      : (en ? 'Pick Right Fighter' : 'Chọn đấu sĩ cho bên phải');

    const grid = $('sb-grid');
    const items = [];
    if (!DEMO && ST.cat && ST.cfg && !ST.isPreset) {
      items.push({
        spec: { type: 'mine' },
        key: 'mine',
        name: ST.name || (en ? 'My Cat' : 'Mèo của tôi'),
        thumb: makeThumbUrl(null, ST.cat),
      });
    }
    for (const p of orderedPresets) {
      items.push({ spec: { type: 'preset', id: p.id }, key: p.id, name: p.name, thumb: p.src });
    }
    const lk = tokenOf(SB.left), rk = tokenOf(SB.right);
    const prog = getProg && getProg();
    grid.innerHTML = items.map(it => {
      const locked = !DEMO && prog && it.key !== 'mine' && !prog.ownsCat(it.key);
      const pr = locked ? prog.catPrice(it.key) : null;
      const tag = locked ? `<span class="locktag ${pr.disc ? 'disc' : ''}"><img src="assets/ui/ui_coin.png" alt="">${pr.price}</span>` : '';
      const cls = ['sb-pick', it.key === lk ? 'sel-a' : '', it.key === rk ? 'sel-b' : '', locked ? 'locked' : ''].filter(Boolean).join(' ');
      return `<button class="${cls}" type="button" data-sb-pick="${it.key}">${tag}<img src="${it.thumb}" alt="" draggable="false"><b>${it.name.replace(/[<>&]/g, '')}</b></button>`;
    }).join('');
    grid.querySelectorAll('[data-sb-pick]').forEach(b => {
      b.onclick = () => {
        const k = b.dataset.sbPick;
        if (prog && k !== 'mine' && SB.active === 'left' && !prog.ownsCat(k)) {
          if (!prog.unlockCat(k)) return;
        }
        pickSide(SB.active, k === 'mine' ? { type: 'mine' } : { type: 'preset', id: k });
      };
    });

    if (SB.lastSim) {
      const s = SB.lastSim;
      $('sb-simbox').hidden = false;
      $('sb-s-left').textContent = `${s.leftName}: ${s.leftWins}/${s.n} (${s.leftPct}%)`;
      $('sb-s-right').textContent = `${s.rightName}: ${s.rightWins}/${s.n} (${100 - s.leftPct}%)`;
      $('sb-bar-l').style.width = s.leftPct + '%';
      $('sb-bar-r').style.width = (100 - s.leftPct) + '%';
      $('sb-s-note').textContent = en
        ? `Simulated ${s.n} fights (alternating sides) · Avg duration ${s.avgT}s`
        : `Mô phỏng ${s.n} trận (đổi bên công bằng) · Trung bình ${s.avgT} giây/trận`;
    } else {
      $('sb-simbox').hidden = true;
    }

    // Render Buff & Curse Picker for active side + Arena
    const sideCards = SB.active === 'left' ? SB.leftCards : SB.rightCards;
    const totalMods = SB.leftCards.length + SB.rightCards.length + SB.curses.length;
    const activeLabel = SB.active === 'left' ? (en ? 'Left' : 'Bên trái') : (en ? 'Right' : 'Bên phải');
    $('sb-modstitle').textContent = en ? `Buffs (${activeLabel}) & Arena Curses` : `Chọn Buff (${activeLabel}) & Luật sân`;
    $('sb-modscnt').textContent = totalMods ? `(${totalMods})` : '';
    const coreCards = ODYSSEY_CARDS.filter(c => c.group === 'core');
    const mb = $('sb-modsbody');
    mb.innerHTML = `
      <div class="sb-modchips">
        ${coreCards.map(c => `<button class="sb-mchip ${sideCards.includes(c.id) ? 'on' : ''}" type="button" data-sb-card="${c.id}" title="${en ? c.enD : c.d}"><img src="${c.icon}" alt="" draggable="false"><span>${en ? c.enN : c.n}</span><small>${en ? c.enStat : c.stat}</small></button>`).join('')}
      </div>
      <p class="note" style="margin:8px 0 2px;font-weight:900">${en ? 'Purgatory Curses' : 'Lời Nguyền'}</p>
      <div class="sb-modchips">
        ${PURGATORY_CURSES.map(c => `<button class="sb-mchip curse ${SB.curses.includes(c.id) ? 'on' : ''}" type="button" data-sb-curse="${c.id}" title="${en ? c.enD : c.d}"><img src="${c.icon}" alt="" draggable="false"><span>${en ? c.enN : c.n}</span><small>${en ? c.enStat : c.stat}</small></button>`).join('')}
      </div>
      ${totalMods ? `<button class="btn" id="sb-modsclear" type="button" style="margin-top:8px;font-size:12px;padding:5px 10px">${en ? 'Clear' : 'Xoá buff'}</button>` : ''}
    `;
    mb.querySelectorAll('[data-sb-card]').forEach(b => {
      b.onclick = () => {
        const arr = SB.active === 'left' ? SB.leftCards : SB.rightCards;
        const id = b.dataset.sbCard, idx = arr.indexOf(id);
        if (idx >= 0) arr.splice(idx, 1); else arr.push(id);
        SB.lastSim = null;
        render();
      };
    });
    mb.querySelectorAll('[data-sb-curse]').forEach(b => {
      b.onclick = () => {
        const id = b.dataset.sbCurse, idx = SB.curses.indexOf(id);
        if (idx >= 0) SB.curses.splice(idx, 1); else SB.curses.push(id);
        SB.lastSim = null;
        render();
      };
    });
    const clr = $('sb-modsclear');
    if (clr) clr.onclick = () => { SB.leftCards = []; SB.rightCards = []; SB.curses = []; SB.lastSim = null; render(); };

    if (getLang() === 'en') applyI18n(sec);
  }

  function pickSide(side, spec) {
    if (!spec) return false;
    if (side === 'right') SB.right = spec;
    else SB.left = spec;
    SB.lastSim = null;
    render();
    return true;
  }

  function openSandbox() {
    const prog = getProg && getProg();
    if (prog) prog.recordProgress('explore', 1);
    go('sandbox');
    render();
    return true;
  }

  async function launchSandboxFight({ left, right, seed } = {}) {
    if (left) {
      const sp = resolveToken(left);
      if (sp) SB.left = sp;
    }
    if (right) {
      const sp = resolveToken(right);
      if (sp) SB.right = sp;
    }
    await Promise.all([ensureDecoded(SB.left), ensureDecoded(SB.right)]);
    const L = resolveFighter(SB.left);
    const R = resolveFighter(SB.right);
    if (!L.cfg || !R.cfg) return false;
    ST.lastOnline = false;
    ST.oppName = R.name;
    go('arena');
    const hasMods = SB.leftCards.length || SB.rightCards.length || SB.curses.length;
    track('sandbox_fight', { left: tokenOf(SB.left), right: tokenOf(SB.right), buff_cnt: SB.leftCards.length + SB.rightCards.length + SB.curses.length });
    const mods = hasMods ? compileRunMods({ playerCards: SB.leftCards, enemyCards: SB.rightCards, curses: SB.curses }) : null;
    startFight(R.cfg, R.st, R.name, seed, {
      leftCfg: L.cfg,
      leftSt: L.st,
      leftName: L.name,
      leftAura: L.aura,
      leftSay: L.say,
      aura: R.aura,
      say: R.say,
      mods,
      sandbox: true,
      onAgain: () => launchSandboxFight({}),
    });
    return { left: L.name, right: R.name };
  }

  function simBatch({ left, right, n = 10, seed = 4200 } = {}) {
    if (left) {
      const sp = resolveToken(left);
      if (sp) SB.left = sp;
    }
    if (right) {
      const sp = resolveToken(right);
      if (sp) SB.right = sp;
    }
    const L = resolveFighter(SB.left);
    const R = resolveFighter(SB.right);
    const count = Math.max(2, Math.min(40, Math.round(n) || 10));
    let leftWins = 0, totalT = 0;
    const hasMods = SB.leftCards.length || SB.rightCards.length || SB.curses.length;
    track('sandbox_fight', { left: tokenOf(SB.left), right: tokenOf(SB.right), buff_cnt: SB.leftCards.length + SB.rightCards.length + SB.curses.length });
    for (let i = 0; i < count; i++) {
      const flip = i % 2 === 1;
      const mods = hasMods ? compileRunMods({
        playerCards: flip ? SB.rightCards : SB.leftCards,
        enemyCards: flip ? SB.leftCards : SB.rightCards,
        curses: SB.curses,
      }) : null;
      const S = newSim(flip ? R.cfg : L.cfg, flip ? L.cfg : R.cfg, seed + i * 31, mods);
      while (S.over < 0) {
        step(S);
        S.ev.length = 0;
      }
      totalT += S.t;
      const leftWon = flip ? S.over === 1 : S.over === 0;
      if (leftWon) leftWins++;
    }
    const res = {
      leftName: L.name,
      rightName: R.name,
      leftWins,
      rightWins: count - leftWins,
      n: count,
      leftPct: Math.round((leftWins / count) * 100),
      avgT: +(totalT / count).toFixed(1),
    };
    SB.lastSim = res;
    if (ST.screen === 'sandbox') render();
    return res;
  }

  // Wire buttons
  $('sb-back').onclick = () => go('home');
  $('sb-slot-left').onclick = () => { SB.active = 'left'; render(); };
  $('sb-slot-right').onclick = () => { SB.active = 'right'; render(); };
  $('sb-swap').onclick = () => {
    const tmp = SB.left;
    SB.left = SB.right;
    SB.right = tmp;
    SB.lastSim = null;
    render();
  };
  $('sb-rand').onclick = () => {
    const pool = [...ROSTER];
    const i = (Math.random() * pool.length) | 0;
    let j = (Math.random() * (pool.length - 1)) | 0;
    if (j >= i) j++;
    SB.left = { type: 'preset', id: pool[i].id };
    SB.right = { type: 'preset', id: pool[j].id };
    SB.lastSim = null;
    render();
  };
  $('sb-sim10').onclick = () => simBatch({ n: 10 });
  $('sb-fight').onclick = () => launchSandboxFight({});
  $('sb-codebtn').onclick = () => {
    const raw = $('sb-code').value.trim();
    const sp = resolveToken(raw);
    if (!sp || sp.type !== 'code') {
      toast(getLang() === 'en' ? 'Invalid cat code.' : 'Mã mèo không hợp lệ.');
      return;
    }
    pickSide(SB.active, sp);
    $('sb-code').value = '';
  };
  $('sb-share').onclick = async () => {
    const u = shareUrl();
    try {
      if (navigator.share) {
        await navigator.share({ title: 'Cat Meme Arena — X vs Y', url: u });
        return;
      }
    } catch (e) {
      if (e.name === 'AbortError') return;
    }
    navigator.clipboard?.writeText(u);
    toast(t('Đã chép link kèo!'));
  };

  // Register CMDS (following CLAUDE.md rule: every player action is a CMD)
  CMDS.open_sandbox = { d: 'Mở Sàn kèo tự do (X vs Y)', a: {}, run: () => openSandbox() };
  CMDS.sandbox_pick = {
    d: 'Chọn đấu sĩ cho bên trái hoặc phải ở Sàn kèo tự do',
    a: { side: 'left|right', id: 'preset id | mine', code: 'CAT-XXX-XXXX' },
    run: ({ side = 'left', id, code } = {}) => {
      const sp = resolveToken(code || id);
      return sp ? pickSide(side, sp) : false;
    },
  };
  CMDS.sandbox_fight = {
    d: 'Bắt đầu trận đấu Sàn kèo tự do (X vs Y)',
    a: { left: 'preset id | mine | CAT-...', right: 'preset id | mine | CAT-...', seed: 'number' },
    run: (a = {}) => launchSandboxFight(a),
  };
  CMDS.sandbox_sim10 = {
    d: 'Mô phỏng nhanh 10 trận giữa 2 đấu sĩ đang chọn để xem % thắng',
    a: { left: 'optional', right: 'optional', n: '2..40' },
    run: (a = {}) => simBatch(a),
  };
  CMDS.sandbox_link = {
    d: 'Lấy link mở thẳng kèo ?vs=a,b hiện tại',
    a: {},
    run: () => shareUrl(),
  };
  CMDS.sandbox_buffs = {
    d: 'Đặt danh sách thẻ Buff hoặc Lời nguyền cho Sàn kèo tự do',
    a: { side: 'left|right|curse', cards: 'string[]' },
    run: ({ side = 'left', cards = [] } = {}) => {
      if (DEMO) return false;
      const arr = Array.isArray(cards) ? [...cards] : [];
      if (side === 'right') SB.rightCards = arr;
      else if (side === 'curse') SB.curses = arr;
      else SB.leftCards = arr;
      SB.lastSim = null;
      if (ST.screen === 'sandbox') render();
      return { leftCards: [...SB.leftCards], rightCards: [...SB.rightCards], curses: [...SB.curses] };
    },
  };

  // Handle direct `?vs=a,b` URL on load (1-tap from YouTube Shorts/Community)
  const vsParam = Q.get('vs');
  if (vsParam) {
    const parts = vsParam.split(',').map(s => s.trim()).filter(Boolean);
    if (parts.length >= 2) {
      const a = resolveToken(parts[0]), b = resolveToken(parts[1]);
      if (a && b) {
        SB.left = a;
        SB.right = b;
        setTimeout(() => launchSandboxFight({}), 120);
      }
    }
  }

  return { open: openSandbox, render, state: SB };
}
