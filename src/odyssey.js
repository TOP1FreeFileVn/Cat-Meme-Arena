/**
 * Cat Odyssey (Step M2 of docs/GAME_MODES.md).
 *
 * PvZ Fusion-inspired 10-stage (and 5-stage Quick) roguelike run:
 * 2 Hearts, Shop with 18 Mutation Cards + Reroll, Boss Badges, and Run
 * persistence in localStorage.
 */

import { ODYSSEY_CARDS, CARD_BY_ID, PURGATORY_CURSES, CURSE_BY_ID, curseMultiplier, compileRunMods } from './run_mods.js';
import { applyI18n, getLang } from './i18n.js';
import { track } from './telemetry.js';

const RUN_KEY = 'catodyssey_run_v1';
const META_KEY = 'catodyssey_meta_v1';
const REROLL_COST = 10;

const BADGES = [
  { id: 'sam', vi: 'Hạ Samurai Cheems', en: 'Samurai Slayer', icon: 'assets/ui/ui_bg_sam.png' },
  { id: 'larry', vi: 'Hạ Evil Larry', en: 'Bone Breaker', icon: 'assets/ui/ui_bg_larry.png' },
  { id: 'ban', vi: 'Hạ Banana Cat', en: 'Tear Tamer', icon: 'assets/ui/ui_bg_ban.png' },
  { id: 'giga', vi: 'Hạ Giga Cat', en: 'Giga Crusher', icon: 'assets/ui/ui_bg_giga.png' },
  { id: 'huh', vi: 'Hạ Huh Cat', en: 'UFO Survivor', icon: 'assets/ui/ui_bg_huh.png' },
  { id: 'gch', vi: 'Diệt Giga Cheems', en: 'Giga Cheems Bane', icon: 'assets/ui/ui_bg_gch.png' },
  { id: 'clear5', vi: 'Vượt 5 Ải Nhanh', en: 'Quick Run Clear', icon: 'assets/ui/ui_bg_clear5.png' },
  { id: 'clear10', vi: 'Phá Đảo Odyssey', en: 'Odyssey Champion', icon: 'assets/ui/ui_bg_clear10.png' },
];

const CSS = `
#scr-odyssey.on{display:flex;flex-direction:column;gap:12px}
#scr-odyssey .topbar h2{font-size:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:center}
.ody-lobbyrow{display:flex;gap:8px;width:100%}
.ody-lobbyrow .btn{flex:1;font-size:14px;padding:9px 8px;display:flex;align-items:center;justify-content:center;gap:6px}
.ody-lobbyrow .btn img{width:24px;height:24px;object-fit:contain;flex:none}
.ody-lobbybtn{background:linear-gradient(180deg,#ff9a85,var(--coral))!important;color:#fff!important;text-shadow:0 2px 0 var(--ink)}
.ody-strip{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:#0e3b54;border:3px solid var(--ink);border-radius:14px;padding:8px 12px;color:#fff;font:900 13px var(--head)}
.ody-strip .pill{background:var(--cream);color:var(--ink);border:2px solid var(--ink);border-radius:9px;padding:2px 8px}
.ody-strip .pill.gold{background:var(--gold)}
.ody-strip .pill.hearts{background:#ff6f59;color:#fff}
.ody-track{display:flex;gap:5px;overflow-x:auto;padding:4px 2px}
.ody-node{flex:1;min-width:28px;height:32px;border:2px solid var(--ink);border-radius:9px;background:#16506f;color:#bfe1f3;display:grid;place-items:center;font:900 12px var(--head)}
.ody-node.done{background:var(--mint);color:var(--ink)}
.ody-node.cur{background:var(--gold);color:var(--ink);transform:scale(1.08);box-shadow:0 3px 0 var(--ink)}
.ody-node.boss{border-color:var(--gold)}
.ody-opp{display:flex;gap:12px;align-items:center}
.ody-opp img{width:88px;height:88px;object-fit:contain;flex:none;filter:drop-shadow(2px 0 0 #fff) drop-shadow(-2px 0 0 #fff) drop-shadow(0 2px 0 #fff) drop-shadow(0 -2px 0 #fff) drop-shadow(0 3px 0 #0004)}
.ody-tag{display:inline-block;font:900 11px var(--head);padding:2px 8px;border-radius:8px;border:2px solid var(--ink);background:var(--gold);text-transform:uppercase;margin-bottom:4px}
.ody-tag.boss{background:var(--coral);color:#fff}
.ody-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.ody-card{display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center;padding:10px 6px;border:3px solid var(--ink);border-radius:16px;background:var(--cream);box-shadow:0 5px 0 var(--ink);cursor:pointer;transition:transform .1s}
.ody-card:hover{transform:translateY(-2px)}.ody-card:active{transform:translateY(3px);box-shadow:0 1px 0 var(--ink)}
.ody-card img{width:64px;height:64px;object-fit:contain}
.ody-card.rare{background:linear-gradient(180deg,#fff9df,#f7e7a8)}
.ody-card.skill{background:linear-gradient(180deg,#e6f9ff,#c5ecfa)}
.ody-card.curse{background:linear-gradient(180deg,#ffe4e1,#f8b8b0);border-color:#5a1414}
.ody-card b{font:900 13px var(--head);color:var(--ink);line-height:1.15}
.ody-card .statpill{font:900 11px var(--head);padding:2px 7px;border-radius:8px;border:2px solid var(--ink);background:var(--gold);color:var(--ink);white-space:nowrap}
.ody-card.curse .statpill{background:var(--coral);color:#fff}
.ody-card small{font:800 10px var(--head);text-transform:uppercase;letter-spacing:.4px;color:var(--mut)}
.ody-card.curse small{color:#8c1d18}
.ody-owned{display:flex;flex-wrap:wrap;gap:6px}
.ody-chip{display:inline-flex;align-items:center;gap:4px;font:800 12px system-ui;padding:3px 8px 3px 4px;border-radius:999px;border:2px solid var(--ink);background:#fff8dc;color:var(--ink)}
.ody-chip img{width:20px;height:20px;object-fit:contain}
.ody-chip.skill{background:#d7f4ff}
.ody-chip.curse{background:#ffd7d2;color:#6e1414}
.ody-badges{display:flex;flex-wrap:wrap;gap:6px}
.ody-badge{display:inline-flex;align-items:center;gap:5px;font:800 12px system-ui;padding:4px 9px 4px 5px;border-radius:10px;border:2px solid var(--ink);background:var(--gold);color:var(--ink)}
.ody-badge img{width:22px;height:22px;object-fit:contain;flex:none}
.ody-badge.lock{background:#123d56;color:#7ca4bc;border-color:#0b2333;opacity:.75}
.ody-badge.lock img{filter:grayscale(.65) opacity(.8)}
.ody-modegrid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ody-mode{display:flex;flex-direction:column;gap:5px;align-items:center;text-align:center;padding:12px 10px;border:3px solid var(--ink);border-radius:16px;background:var(--cream);box-shadow:0 5px 0 var(--ink);cursor:pointer}
.ody-mode img{width:54px;height:54px;object-fit:contain}
.ody-mode.main{background:linear-gradient(180deg,#ffe07d,var(--gold))}
.ody-mode.purg{grid-column:1/-1;flex-direction:row;text-align:left;gap:12px;background:linear-gradient(180deg,#ff8c7a,#e8523f);color:#fff}
.ody-mode.purg img{width:56px;height:56px;flex:none;background:var(--cream);border:2.5px solid var(--ink);border-radius:14px;padding:4px;box-sizing:border-box}
.ody-mode b{font:900 16px var(--head)}.ody-mode span{font:800 12px system-ui;color:#2d4050}
.ody-mode.purg span{color:#fff0ed}
#ody-arena-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px 10px;border:3px solid var(--ink);border-radius:12px;background:#0e3b54;color:#fff;font:900 12px var(--head)}
#ody-arena-bar[hidden]{display:none!important}
@media(min-width:920px){
  #scr-odyssey.on{display:grid;grid-template-columns:minmax(0,1fr) minmax(360px,1fr);gap:14px 24px;align-items:start}
  #scr-odyssey .topbar,#scr-odyssey .ody-strip,#scr-odyssey .ody-track{grid-column:1/-1}
  #scr-odyssey .ody-col1{grid-column:1;display:flex;flex-direction:column;gap:12px}
  #scr-odyssey .ody-col2{grid-column:2;display:flex;flex-direction:column;gap:12px}
  .ody-cards{grid-template-columns:repeat(3,1fr)}
}
`;

function seededRng(seed) {
  let s = (seed >>> 0) || 1;
  return () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function loadJSON(key, fallback) {
  try {
    const v = JSON.parse(localStorage.getItem(key) || 'null');
    if (v && typeof v === 'object') return v;
  } catch (e) {}
  return fallback;
}

function saveJSON(key, val) {
  try {
    if (val == null) localStorage.removeItem(key);
    else localStorage.setItem(key, JSON.stringify(val));
  } catch (e) {}
}

export function initOdyssey(ctx) {
  const { $, ST, PRE, CMDS, go, startFight, sticker, mySticker, real, toast, WALLET, saveWallet, normalize, BASE8, getProg, getMon } = ctx;

  if (!document.getElementById('odyssey-css')) {
    const st = document.createElement('style');
    st.id = 'odyssey-css';
    st.textContent = CSS;
    document.head.appendChild(st);
  }

  let RUN = loadJSON(RUN_KEY, null);
  const META = Object.assign({ badges: [], best10: 0, best5: 0, clears: 0 }, loadJSON(META_KEY, {}));

  function persistRun() { saveJSON(RUN_KEY, RUN); updateLobbyBtn(); }
  function persistMeta() { saveJSON(META_KEY, META); }

  function awardBadge(id) {
    if (!id || META.badges.includes(id)) return false;
    META.badges.push(id);
    persistMeta();
    return true;
  }

  function makeDummyCfg(seed, elite = false) {
    const r = seededRng(seed);
    const s1 = BASE8[(r() * BASE8.length) | 0];
    let s2 = BASE8[(r() * BASE8.length) | 0];
    if (s2 === s1) s2 = BASE8[(BASE8.indexOf(s1) + 2) % BASE8.length];
    const cfg = { hp: 34, dmg: 34, spd: 32, skills: [s1, s2] };
    normalize(cfg);
    return { cfg, elite };
  }

  const hasPre = id => PRE.some(p => p.id === id);
  const pickPre = (pref, r, fallbackMod = null, fallbackName = null) => {
    const alive = pref.filter(hasPre);
    if (alive.length) {
      const id = alive[(r() * alive.length) | 0];
      return { kind: 'preset', id };
    }
    return {
      kind: 'dummy',
      seed: ((r() * 1e6) | 0) + 17,
      elite: true,
      name: fallbackName ? fallbackName[0] : 'Mèo Tinh Anh',
      enName: fallbackName ? fallbackName[1] : 'Elite Cat',
      enemyMod: fallbackMod || { hpMult: 1.15, dmgMult: 1.1 },
    };
  };

  function visibleBadges() {
    return BADGES.filter(b => b.id === 'clear5' || b.id === 'clear10' || hasPre(b.id));
  }

  function trialPreset() {
    return PRE.find(p => p.id === 'sam') || PRE.find(p => p.id === 'giga') || PRE[0];
  }

  function buildStages(mode, seed) {
    const r = seededRng(seed);
    if (mode === '5' || mode === 'purgatory') {
      const purg = mode === 'purgatory';
      const s1 = pickPre(['clap', 'ninja', 'pop'], r);
      const s2 = pickPre(['sam', 'oiia', 'ban'], r, { hpMult: 1.15, dmgMult: 1.1 }, ['Thủ Lĩnh Đấu Trường', 'Arena Captain']);
      const s3 = pickPre(['larry', 'ban', 'ninja'], r, { hpMult: 1.2, dmgMult: 1.12 }, ['Chiến Binh Bóng Đêm', 'Shadow Fighter']);
      const s4 = pickPre(['giga', 'mew', 'sam'], r, { hpMult: 1.25, dmgMult: 1.15 }, ['Siêu Mèo Tinh Anh', 'Apex Elite']);
      const s5 = hasPre('gch')
        ? { kind: 'preset', id: 'gch' }
        : pickPre(['giga', 'sam', 'ban'], r, { hpMult: 1.35, dmgMult: 1.18 }, ['Trùm Cuối Odyssey', 'Odyssey Overlord']);
      if (s5.kind === 'preset' && s5.id !== 'gch') s5.enemyMod = { hpMult: 1.35, dmgMult: 1.18 };
      return [
        { ...s1, role: 'normal', pts: 15, coins: purg ? 20 : 15, boss: false },
        { ...s2, role: 'miniboss', pts: 25, coins: purg ? 40 : 30, boss: true, badge: s2.id || null },
        { ...s3, role: 'miniboss', pts: 30, coins: purg ? 45 : 35, boss: true, heal: 1, badge: s3.id || null },
        { ...s4, role: 'elite', pts: 30, coins: purg ? 55 : 40, boss: false, badge: s4.id || null, picks: 2 },
        { ...s5, role: 'final', pts: 0, coins: purg ? 90 : 60, boss: true, badge: s5.id || null },
      ];
    }
    const st2 = pickPre(['clap', 'ninja', 'pop'], r);
    const st3 = pickPre(['oiia', 'clap', 'pop'], r);
    const st4 = pickPre(['sam', 'ban', 'oiia'], r, { hpMult: 1.15, dmgMult: 1.1 }, ['Thủ Lĩnh Ải 4', 'Stage 4 Boss']);
    const st5 = pickPre(['pop', 'mew', 'ninja'], r);
    const st7 = pickPre(['larry', 'ban', 'oiia'], r, { hpMult: 1.22, dmgMult: 1.12 }, ['Thủ Lĩnh Ải 7', 'Stage 7 Boss']);
    const st8 = pickPre(['giga', 'sam', 'ban'], r, { hpMult: 1.25, dmgMult: 1.14 }, ['Chiến Thần Ải 8', 'Stage 8 Champion']);
    const st9 = pickPre(['huh', 'ban', 'ninja'], r, { hpMult: 1.28, dmgMult: 1.15 }, ['Hộ Vệ Cổng Trùm', 'Gatekeeper']);
    const st10 = hasPre('gch')
      ? { kind: 'preset', id: 'gch' }
      : pickPre(['giga', 'sam', 'ban'], r, { hpMult: 1.4, dmgMult: 1.2 }, ['Trùm Cuối Odyssey', 'Odyssey Overlord']);
    if (st10.kind === 'preset' && st10.id !== 'gch') st10.enemyMod = { hpMult: 1.4, dmgMult: 1.2 };
    return [
      { kind: 'dummy', seed: seed + 11, name: 'Mèo Lính Mới', enName: 'Rookie Cat', role: 'normal', pts: 10, coins: 10, boss: false },
      { ...st2, role: 'normal', pts: 15, coins: 15, boss: false },
      { ...st3, role: 'normal', pts: 15, coins: 15, boss: false },
      { ...st4, role: 'miniboss', pts: 25, coins: 30, boss: true, badge: st4.id || null },
      { ...st5, role: 'normal', pts: 20, coins: 20, boss: false },
      { kind: 'dummy', seed: seed + 61, elite: true, name: 'Mèo Tinh Anh', enName: 'Elite Cat', role: 'elite', pts: 20, coins: 25, boss: false, enemyMod: { hpMult: 1.15, dmgMult: 1.1 } },
      { ...st7, role: 'miniboss', pts: 30, coins: 35, boss: true, heal: 1, badge: st7.id || null },
      { ...st8, role: 'elite', pts: 25, coins: 40, boss: false, badge: st8.id || null },
      { ...st9, role: 'elite', pts: 30, coins: 45, boss: false, badge: st9.id || null, picks: 2 },
      { ...st10, role: 'final', pts: 0, coins: 120, boss: true, badge: st10.id || null },
    ];
  }

  function resolveStageEnemy(st) {
    const en = getLang() === 'en';
    if (st.kind === 'preset') {
      const p = PRE.find(x => x.id === st.id) || PRE[0];
      return {
        cfg: p.cfg,
        name: p.name,
        img: p.img,
        thumb: p.src,
        st: sticker(p.img, p.id),
        hp: real(p.cfg).maxhp,
        badge: st.badge || (['sam', 'larry', 'ban', 'giga', 'huh', 'gch'].includes(p.id) ? p.id : null),
        enemyMod: st.enemyMod || null,
      };
    }
    const { cfg } = makeDummyCfg(st.seed, !!st.elite);
    const fb = PRE.find(x => x.id === (st.elite ? 'mew' : 'pop')) || PRE[0];
    const hp = Math.round(real(cfg).maxhp * (st.enemyMod?.hpMult || 1));
    return {
      cfg,
      name: en ? (st.enName || st.name) : st.name,
      img: fb.img,
      thumb: fb.src,
      st: sticker(fb.img, fb.id),
      hp,
      badge: null,
      enemyMod: st.enemyMod || null,
    };
  }

  function draftCards(run) {
    const r = seededRng((run.seed || 1) + run.stage * 97 + (run.rolls || 0) * 31 + run.cards.length * 7);
    const catSkills = (ST.cfg && !ST.cfg.orig && Array.isArray(ST.cfg.skills)) ? ST.cfg.skills : [];
    const skillPool = ODYSSEY_CARDS.filter(c => c.group === 'skill' && catSkills.includes(c.skill) && !run.cards.includes(c.id));
    const corePool = ODYSSEY_CARDS.filter(c => c.group === 'core');

    const picked = [];
    const takeFrom = pool => {
      const avail = pool.filter(c => !picked.includes(c.id));
      if (!avail.length) return false;
      picked.push(avail[(r() * avail.length) | 0].id);
      return true;
    };
    // Always offer 1 matching skill mutation when available
    if (skillPool.length) takeFrom(skillPool);
    while (picked.length < 3) {
      if (skillPool.length && r() < 0.35 && takeFrom(skillPool)) continue;
      if (!takeFrom(corePool)) break;
    }
    return picked;
  }

  function draftCurses(run) {
    const r = seededRng((run.seed || 1) + run.stage * 131 + (run.curses?.length || 0) * 17);
    const avail = PURGATORY_CURSES.filter(c => !(run.curses || []).includes(c.id));
    const pool = avail.length >= 3 ? [...avail] : [...PURGATORY_CURSES];
    const out = [];
    while (out.length < 3 && pool.length) {
      const idx = (r() * pool.length) | 0;
      out.push(pool.splice(idx, 1)[0].id);
    }
    return out;
  }

  function curseLabel(id) {
    const c = CURSE_BY_ID[id];
    if (!c) return { n: id, d: '', stat: '', icon: 'assets/ui/ui_md_purgatory.png', bonus: 0 };
    const en = getLang() === 'en';
    return { n: en ? c.enN : c.n, d: en ? c.enD : c.d, stat: en ? c.enStat : c.stat, icon: c.icon, bonus: Math.round((c.bonus || 0) * 100) };
  }

  function ownedCursesHtml(curses) {
    if (!curses || !curses.length) return '';
    return curses.map(id => {
      const c = curseLabel(id);
      return `<span class="ody-chip curse"><img src="${c.icon}" alt="">${c.n}</span>`;
    }).join('');
  }

  // Create Odyssey screen
  const app = document.querySelector('.app');
  const sec = document.createElement('section');
  sec.className = 'screen';
  sec.id = 'scr-odyssey';
  sec.innerHTML = `
    <div class="topbar">
      <button class="btn" id="ody-back">Quay lại</button>
      <h2 style="margin:0;flex:1">Hành trình mèo</h2>
      <button class="btn" id="ody-abandon" hidden>Bỏ cuộc</button>
    </div>
    <div id="ody-body" style="display:contents"></div>
  `;
  app.insertBefore(sec, $('bar') || null);

  // Arena HUD banner during Odyssey fights
  const arenaBar = document.createElement('div');
  arenaBar.id = 'ody-arena-bar';
  arenaBar.hidden = true;
  const vsbar = document.querySelector('#scr-arena .vsbar');
  if (vsbar) vsbar.parentNode.insertBefore(arenaBar, vsbar);

  // Lobby button (pairs nicely next to Sandbox button)
  let lobbyBtn = null;
  function mountLobbyBtn() {
    const sbBtn = $('lobbysandbox');
    const codebox = document.querySelector('#scr-home .codebox');
    const anchor = sbBtn || codebox;
    if (!anchor || $('lobbyodyssey')) return;
    const row = document.createElement('div');
    row.className = 'ody-lobbyrow';
    const ob = document.createElement('button');
    ob.id = 'lobbyodyssey';
    ob.type = 'button';
    ob.className = 'btn ody-lobbybtn';
    ob.onclick = () => openOdyssey();
    row.appendChild(ob);
    anchor.parentNode.insertBefore(row, anchor);
    if (sbBtn) {
      sbBtn.classList.remove('sb-lobbybtn');
      row.appendChild(sbBtn);
    }
    lobbyBtn = ob;
    updateLobbyBtn();
  }

  function updateLobbyBtn() {
    if (!lobbyBtn) return;
    const en = getLang() === 'en';
    const ic = '<img src="assets/ui/ui_md_odyssey.png" alt="" draggable="false">';
    if (RUN && (RUN.phase === 'map' || RUN.phase === 'shop' || RUN.phase === 'curse')) {
      const h = '♥'.repeat(Math.max(0, RUN.hearts));
      lobbyBtn.innerHTML = `${ic}<span>${en ? `Odyssey ${RUN.stage + 1}/${RUN.stages.length} ${h}` : `Hành trình ${RUN.stage + 1}/${RUN.stages.length} ${h}`}</span>`;
    } else {
      lobbyBtn.innerHTML = `${ic}<span>${en ? 'Odyssey' : 'Hành trình'}</span>`;
    }
  }

  function cardLabel(id) {
    const c = CARD_BY_ID[id];
    if (!c) return { n: id, d: '', stat: '', icon: 'assets/ui/ui_bf_hp.png', group: 'core', rarity: 'common' };
    const en = getLang() === 'en';
    return { n: en ? c.enN : c.n, d: en ? c.enD : c.d, stat: en ? c.enStat : c.stat, icon: c.icon, group: c.group, rarity: c.rarity };
  }

  function ownedChipsHtml(cards) {
    if (!cards || !cards.length) {
      return `<span class="note">${getLang() === 'en' ? 'None' : 'Chưa có'}</span>`;
    }
    const counts = new Map();
    for (const id of cards) counts.set(id, (counts.get(id) || 0) + 1);
    return [...counts.entries()].map(([id, n]) => {
      const c = cardLabel(id);
      return `<span class="ody-chip ${c.group === 'skill' ? 'skill' : ''}"><img src="${c.icon}" alt="">${c.n}${n > 1 ? ' ×' + n : ''}</span>`;
    }).join('');
  }

  function badgesHtml() {
    const en = getLang() === 'en';
    return visibleBadges().map(b => {
      const has = META.badges.includes(b.id);
      return `<span class="ody-badge ${has ? '' : 'lock'}"><img src="${b.icon}" alt="" draggable="false"><span>${en ? b.en : b.vi}</span></span>`;
    }).join('');
  }

  function render() {
    const en = getLang() === 'en';
    const body = $('ody-body');
    const active = RUN && (RUN.phase === 'map' || RUN.phase === 'shop' || RUN.phase === 'curse');
    $('ody-abandon').hidden = !active;
    updateLobbyBtn();

    // No active run or finished run -> Start / Summary hub
    if (!RUN || RUN.phase === 'win' || RUN.phase === 'lose') {
      const finished = RUN && (RUN.phase === 'win' || RUN.phase === 'lose');
      const hasCat = !!(ST.cat && ST.cfg);
      const tr = trialPreset();
      const catName = hasCat ? ST.name : (en ? `Trial: ${tr.name}` : `Dùng thử: ${tr.name}`);
      const visBadges = visibleBadges();
      const ownedVis = visBadges.filter(b => META.badges.includes(b.id)).length;
      const mon = getMon && getMon();
      const ticketsLeft = getProg ? getProg().odyTicketsLeft() : 3;
      const canRevive = !!(finished && RUN.phase === 'lose' && RUN.stage >= 1 && !RUN.revived && mon && mon.adsEnabled());
      const canAdTicket = !!(ticketsLeft <= 0 && mon && mon.canAdTicket());
      body.innerHTML = `
        <div class="ody-col1">
          ${finished ? `
            <div class="panel" style="background:${RUN.phase === 'win' ? '#e7f9ee' : '#fdecea'}">
              <b class="title" style="font-size:20px">${RUN.phase === 'win' ? (en ? 'ODYSSEY CLEARED!' : 'PHÁ ĐẢO HÀNH TRÌNH!') : (en ? 'RUN ENDED' : 'KẾT THÚC HÀNH TRÌNH')}</b>
              <p class="note" style="margin:6px 0">${en
                ? `Reached Stage ${Math.min(RUN.stage + (RUN.phase === 'win' ? 0 : 1), RUN.stages.length)}/${RUN.stages.length} · Earned +${RUN.coinsEarned || 0} coins · ${RUN.cards.length} cards`
                : `Đạt Ải ${Math.min(RUN.stage + (RUN.phase === 'win' ? 0 : 1), RUN.stages.length)}/${RUN.stages.length} · Nhận +${RUN.coinsEarned || 0} xu · ${RUN.cards.length} thẻ đột biến`}</p>
              <div class="ody-owned">${ownedChipsHtml(RUN.cards)}</div>
              ${canRevive ? `<button class="btn mon-rvbtn" id="ody-revive-ad" type="button" style="margin-top:8px;width:100%">${en ? 'Watch Ad · Revive +1 Heart' : 'Xem QC · Hồi +1 Tim đánh tiếp'}</button>` : ''}
            </div>` : ''}
          <div class="ody-strip">
            <span class="pill gold">${catName.replace(/[<>&]/g, '')}</span>
            <span class="pill hearts">♥♥</span>
            <span class="pill" style="margin-left:auto">${en ? 'Tickets' : 'Vé'} ${ticketsLeft}/3</span>
            ${canAdTicket ? `<button class="btn mon-rvbtn" id="ody-ticket-ad" type="button" style="padding:3px 9px;font-size:12px">${en ? '+1 Ticket (Ad)' : '+1 Vé (QC)'}</button>` : ''}
          </div>
          <div class="ody-modegrid">
            <button class="ody-mode main" id="ody-start10" type="button">
              <img src="assets/ui/ui_md_odyssey.png" alt="" draggable="false">
              <b>${en ? '10 Stages' : '10 Ải Chuẩn'}</b>
              <span>+120 ${en ? 'coins' : 'xu'}</span>
            </button>
            <button class="ody-mode" id="ody-start5" type="button">
              <img src="assets/ui/ui_md_quick.png" alt="" draggable="false">
              <b>${en ? '5 Stages' : '5 Ải Nhanh'}</b>
              <span>+60 ${en ? 'coins' : 'xu'}</span>
            </button>
            <button class="ody-mode purg" id="ody-startpurg" type="button">
              <img src="assets/ui/ui_md_purgatory.png" alt="" draggable="false">
              <div><b>${en ? 'Purgatory' : 'Luyện Ngục'}</b>
              <span style="display:block;margin-top:2px">${en ? 'Buffs + Curses · Up to ×2.5 coins' : 'Chọn Buff + Lời Nguyền · Thưởng tới ×2,5 xu'}</span></div>
            </button>
          </div>
        </div>
        <div class="ody-col2">
          <div class="panel">
            <b class="title" style="font-size:14px;text-transform:uppercase">${en ? 'Boss Badges' : 'Huy hiệu diệt Boss'} (${ownedVis}/${visBadges.length})</b>
            <div class="ody-badges" style="margin-top:8px">${badgesHtml()}</div>
            <p class="note" style="margin:8px 0 0">${en
              ? `Best: ${META.best10}/10 (Full) · ${META.best5}/5 (Quick) · Clears: ${META.clears}`
              : `Kỷ lục: ${META.best10}/10 (Chuẩn) · ${META.best5}/5 (Nhanh) · Số lần phá đảo: ${META.clears}`}</p>
          </div>
        </div>
      `;
      $('ody-start10').onclick = () => startRun({ mode: '10' });
      $('ody-start5').onclick = () => startRun({ mode: '5' });
      $('ody-startpurg').onclick = () => startRun({ mode: 'purgatory' });
      const revBtn = $('ody-revive-ad');
      if (revBtn && mon) {
        revBtn.onclick = () => mon.showRewarded('revive', () => {
          RUN.hearts = 1;
          RUN.phase = 'map';
          RUN.revived = true;
          persistRun();
          render();
          toast(en ? 'Revived with +1 Heart!' : 'Đã hồi +1 Tim! Chiến tiếp nào!');
        });
      }
      const tickBtn = $('ody-ticket-ad');
      if (tickBtn && mon) {
        tickBtn.onclick = () => mon.showRewarded('ticket', () => {
          if (getProg) getProg().grantExtraOdyTicket();
          render();
          toast(en ? '+1 Odyssey Ticket!' : 'Đã nhận +1 Vé Hành Trình!');
        });
      }
      if (en) applyI18n(sec);
      return;
    }

    // Active run header strip + stage track
    const st = RUN.stages[RUN.stage];
    const enemy = resolveStageEnemy(st);
    const heartsStr = '♥'.repeat(RUN.hearts) + '♡'.repeat(Math.max(0, RUN.maxHearts - RUN.hearts));
    const trackHtml = RUN.stages.map((s, i) => {
      const cls = ['ody-node', i < RUN.stage ? 'done' : i === RUN.stage ? 'cur' : '', s.boss ? 'boss' : ''].filter(Boolean).join(' ');
      const inner = i < RUN.stage ? '✓' : s.boss ? '<img src="assets/ui/ui_bg_clear10.png" alt="" style="width:18px;height:18px;object-fit:contain">' : (i + 1);
      return `<div class="${cls}" title="${en ? 'Stage' : 'Ải'} ${i + 1}">${inner}</div>`;
    }).join('');

    if (RUN.phase === 'curse') {
      const offer = RUN.curseOffer || [];
      const mult = curseMultiplier(RUN.curses || []);
      body.innerHTML = `
        <div class="ody-strip">
          <span class="pill gold">${en ? 'PURGATORY' : 'LUYỆN NGỤC'} · ${en ? 'STAGE' : 'ẢI'} ${RUN.stage + 1}/${RUN.stages.length}</span>
          <span class="pill hearts">${heartsStr}</span>
          <span class="pill">×${mult} ${en ? 'coins' : 'xu'}</span>
        </div>
        <div class="ody-track">${trackHtml}</div>
        <div class="ody-col1" style="grid-column:1/-1">
          <h3 style="margin:0;color:#ffb4a8">${en ? 'Pick 1 Curse' : 'Chọn 1 Lời Nguyền'}</h3>
          <div class="ody-cards" id="ody-curse-offer">
            ${offer.map((id, idx) => {
              const c = curseLabel(id);
              return `<button class="ody-card curse" type="button" data-cpick="${idx}" title="${c.d}">
                <small>+${c.bonus}% ${en ? 'COINS' : 'XU'}</small>
                <img src="${c.icon}" alt="" draggable="false">
                <b>${c.n}</b>
                <span class="statpill">${c.stat}</span>
              </button>`;
            }).join('')}
          </div>
          <div class="panel">
            <b class="title" style="font-size:12px;text-transform:uppercase">${en ? 'Active' : 'Đang có'}</b>
            <div class="ody-owned" style="margin-top:6px">${ownedChipsHtml(RUN.cards)}${ownedCursesHtml(RUN.curses)}</div>
          </div>
        </div>
      `;
      body.querySelectorAll('[data-cpick]').forEach(b => {
        b.onclick = () => pickCurse({ index: +b.dataset.cpick });
      });
      if (en) applyI18n(sec);
      return;
    }

    if (RUN.phase === 'shop') {
      const offer = RUN.offer || [];
      const canReroll = RUN.pts >= REROLL_COST;
      const badgeText = RUN.stage === 0
        ? (en ? `STAGE 1/${RUN.stages.length} · OPENING BUFF` : `ẢI 1/${RUN.stages.length} · BUFF MỞ MÀN`)
        : `${en ? 'STAGE' : 'ẢI'} ${RUN.stage}/${RUN.stages.length} ✓`;
      const mon = getMon && getMon();
      const canAdReroll = !!(mon && mon.adsEnabled());
      body.innerHTML = `
        <div class="ody-strip">
          <span class="pill gold">${badgeText}</span>
          <span class="pill hearts">${heartsStr}</span>
          <span class="pill">★ ${RUN.pts} ${en ? 'pts' : 'điểm'}</span>
          <span style="margin-left:auto">${en ? `Pick ${RUN.picksLeft} card` : `Chọn ${RUN.picksLeft} thẻ`}</span>
        </div>
        <div class="ody-track">${trackHtml}</div>
        <div class="ody-col1" style="grid-column:1/-1">
          <div class="row" style="justify-content:space-between;flex-wrap:wrap">
            <h3 style="margin:0">${en ? 'Mutation Card Shop' : 'Shop Thẻ Đột Biến'}</h3>
            <div class="row" style="gap:6px">
              ${canAdReroll ? `<button class="btn mon-rvbtn" id="ody-reroll-ad" type="button">${en ? 'Free Reroll (Ad)' : 'Đổi miễn phí (QC)'}</button>` : ''}
              <button class="btn" id="ody-reroll" type="button" ${canReroll ? '' : 'disabled'}>${en ? `Reroll (${REROLL_COST} pts)` : `Đổi thẻ (${REROLL_COST} điểm)`}</button>
            </div>
          </div>
          <div class="ody-cards" id="ody-offer">
            ${offer.map((id, idx) => {
              const c = cardLabel(id);
              const tag = c.group === 'skill' ? (en ? 'SKILL' : 'CHIÊU') : (c.rarity === 'rare' ? (en ? 'RARE' : 'HIẾM') : 'BUFF');
              return `<button class="ody-card ${c.group === 'skill' ? 'skill' : c.rarity}" type="button" data-pick="${idx}" title="${c.d}">
                <small>${tag}</small>
                <img src="${c.icon}" alt="" draggable="false">
                <b>${c.n}</b>
                <span class="statpill">${c.stat}</span>
              </button>`;
            }).join('')}
          </div>
          <div class="panel">
            <b class="title" style="font-size:13px;text-transform:uppercase">${en ? 'Active Cards' : 'Thẻ đang có'} (${RUN.cards.length})</b>
            <div class="ody-owned" style="margin-top:6px">${ownedChipsHtml(RUN.cards)}</div>
          </div>
        </div>
      `;
      $('ody-reroll').onclick = () => rerollShop();
      const rrAd = $('ody-reroll-ad');
      if (rrAd && mon) {
        rrAd.onclick = () => mon.showRewarded('reroll', () => {
          RUN.rolls = (RUN.rolls || 0) + 1;
          RUN.offer = draftCards(RUN);
          persistRun();
          render();
        });
      }
      body.querySelectorAll('[data-pick]').forEach(b => {
        b.onclick = () => pickCard({ index: +b.dataset.pick });
      });
      if (en) applyI18n(sec);
      return;
    }

    // Active run MAP phase (ready to fight current stage)
    const roleLabel = st.role === 'final'
      ? (en ? 'FINAL BOSS' : 'ĐẠI BOSS')
      : st.role === 'miniboss'
        ? 'MINI-BOSS'
        : st.role === 'elite'
          ? (en ? 'ELITE' : 'TINH ANH')
          : (en ? `STAGE ${RUN.stage + 1}` : `ẢI ${RUN.stage + 1}`);

    body.innerHTML = `
      <div class="ody-strip">
        <span class="pill gold">${en ? 'STAGE' : 'ẢI'} ${RUN.stage + 1}/${RUN.stages.length}</span>
        <span class="pill hearts">${heartsStr}</span>
        <span class="pill">★ ${RUN.pts} ${en ? 'pts' : 'điểm'}</span>
        <span style="margin-left:auto">+${RUN.coinsEarned || 0} ${en ? 'coins' : 'xu'}</span>
      </div>
      <div class="ody-track">${trackHtml}</div>
      <div class="ody-col1">
        <div class="panel ody-opp">
          <img src="${enemy.thumb}" alt="" draggable="false">
          <div style="min-width:0;flex:1">
            <span class="ody-tag ${st.boss ? 'boss' : ''}">${roleLabel}</span>
            <b style="display:block;font:900 20px var(--head)">${enemy.name.replace(/[<>&]/g, '')}</b>
            <p class="note" style="margin:3px 0 0">${en ? 'HP' : 'Máu'} ${enemy.hp} · ${en ? `Reward +${st.coins} coins, +${st.pts} pts` : `Thưởng +${st.coins} xu, +${st.pts} điểm`}${st.heal ? (en ? ' · +1 Heart' : ' · Hồi 1 Tim') : ''}</p>
          </div>
        </div>
        <button class="btn primary xl playbtn" id="ody-fight" type="button">
          <img src="assets/ui/ui_md_duel.png" alt="" draggable="false"><span>${en ? `Fight Stage ${RUN.stage + 1}` : `Đấu Ải ${RUN.stage + 1}`}</span>
        </button>
        ${!ST.isPreset && ST.cat ? `<button class="btn" id="ody-edit" type="button">${en ? 'Edit Cat Build (Workshop)' : 'Chỉnh build mèo (Xưởng)'}</button>` : ''}
      </div>
      <div class="ody-col2">
        <div class="panel">
          <b class="title" style="font-size:14px;text-transform:uppercase">${en ? 'Active Buffs & Curses' : 'Thẻ đột biến & Lời nguyền'} (${RUN.cards.length}${(RUN.curses && RUN.curses.length) ? ' · <img src="assets/ui/ui_md_purgatory.png" alt="" style="width:15px;height:15px;vertical-align:-2px"> ' + RUN.curses.length : ''})</b>
          <div class="ody-owned" style="margin-top:8px">${ownedChipsHtml(RUN.cards)}${ownedCursesHtml(RUN.curses)}</div>
        </div>
      </div>
    `;
    $('ody-fight').onclick = () => fightStage({});
    const editBtn = $('ody-edit');
    if (editBtn) editBtn.onclick = () => go('card');
    if (en) applyI18n(sec);
  }

  function startRun({ mode = '10', seed, free = false } = {}) {
    const prog = getProg && getProg();
    if (!free && prog && !prog.consumeOdyTicket()) return false;
    const s = seed ?? ((Math.random() * 1e9) | 0);
    const m = mode === 'purgatory' ? 'purgatory' : mode === '5' ? '5' : '10';
    RUN = {
      mode: m,
      seed: s,
      stage: 0,
      hearts: 2,
      maxHearts: 2,
      pts: 15,
      rolls: 0,
      cards: [],
      curses: [],
      offer: [],
      curseOffer: [],
      picksLeft: 1,
      phase: 'shop',
      coinsEarned: 0,
      stages: buildStages(m, s),
    };
    RUN.offer = draftCards(RUN);
    persistRun();
    track('ody_run_start', { mode: RUN.mode, ticket_left: prog ? prog.odyTicketsLeft() : 3 });
    go('odyssey');
    render();
    return { mode: RUN.mode, stages: RUN.stages.length, hearts: RUN.hearts, phase: RUN.phase, offer: [...RUN.offer] };
  }

  function updateArenaBar(st) {
    if (!RUN || !st) { arenaBar.hidden = true; return; }
    const en = getLang() === 'en';
    const h = '♥'.repeat(Math.max(0, RUN.hearts));
    const chips = RUN.cards.slice(-4).map(id => cardLabel(id).n).join(' · ');
    arenaBar.hidden = false;
    arenaBar.textContent = `${en ? 'ODYSSEY' : 'HÀNH TRÌNH'} ${RUN.stage + 1}/${RUN.stages.length}${st.boss ? ' · BOSS' : ''} · ${h}${chips ? ' · ' + chips : ''}`;
  }

  async function fightStage({ seed } = {}) {
    if (!RUN || RUN.phase !== 'map') return false;
    const st = RUN.stages[RUN.stage];
    const enemy = resolveStageEnemy(st);
    if (enemy.img && !enemy.img.complete) {
      try { await enemy.img.decode(); } catch (e) {}
    }

    // Use player's cat if available; otherwise fallback to an active trial preset
    const hasCat = !!(ST.cat && ST.cfg);
    const trial = trialPreset();
    if (!hasCat && trial.img && !trial.img.complete) {
      try { await trial.img.decode(); } catch (e) {}
    }
    const leftCfg = hasCat ? ST.cfg : trial.cfg;
    const leftSt = hasCat ? mySticker() : sticker(trial.img, trial.id);
    const leftName = hasCat ? ST.name : trial.name;
    const leftAura = hasCat && !ST.isPreset ? ST.look.aura : null;
    const leftSay = hasCat && !ST.isPreset ? ST.look.say : '';

    const mods = compileRunMods({ playerCards: RUN.cards, curses: RUN.curses || [], extraEnemy: enemy.enemyMod || null });

    ST.lastOnline = false;
    ST.oppName = enemy.name;
    go('arena');
    updateArenaBar(st);

    const matchSeed = seed ?? ((RUN.seed + RUN.stage * 1009 + (Math.random() * 997 | 0)) >>> 0);
    startFight(enemy.cfg, enemy.st, enemy.name, matchSeed, {
      leftCfg,
      leftSt,
      leftName,
      leftAura,
      leftSay,
      mods,
      mode: 'odyssey',
      onFinish: ({ won }) => handleStageFinish(won, st, enemy),
      onAgain: () => {
        if (RUN && RUN.phase === 'shop') { go('odyssey'); render(); }
        else if (RUN && RUN.phase === 'map') fightStage({});
        else { go('odyssey'); render(); }
      },
    });
    return { stage: RUN.stage + 1, enemy: enemy.name, cards: RUN.cards.length };
  }

  function handleStageFinish(won, st, enemy) {
    if (!RUN) return;
    const en = getLang() === 'en';
    const againBtn = $('again');
    track('ody_stage_result', { mode: RUN.mode, stage: RUN.stage + 1, won: !!won, hearts: won ? RUN.hearts : Math.max(0, RUN.hearts - 1) });
    if (won) {
      const prog = getProg && getProg();
      const stageKey = `${RUN.mode}:${RUN.stage}`;
      const mult = curseMultiplier(RUN.curses || []);
      const scaledCoins = Math.round((st.coins || 15) * mult);
      const rw = prog ? prog.awardOdysseyStage(stageKey, scaledCoins) : { gain: scaledCoins, firstClear: true };
      const gain = rw.gain;
      if (!prog) { WALLET.coins += gain; saveWallet(); }
      RUN.coinsEarned = (RUN.coinsEarned || 0) + gain;
      RUN.pts = (RUN.pts || 0) + (st.pts || 15);
      if (st.heal && RUN.hearts < RUN.maxHearts) RUN.hearts++;
      if (enemy.badge) awardBadge(enemy.badge);

      const clearedCount = RUN.stage + 1;
      if (RUN.mode === '10') META.best10 = Math.max(META.best10, clearedCount);
      else META.best5 = Math.max(META.best5, clearedCount);

      if (clearedCount >= RUN.stages.length) {
        RUN.stage = clearedCount;
        RUN.phase = 'win';
        META.clears = (META.clears || 0) + 1;
        awardBadge(RUN.mode === '10' ? 'clear10' : 'clear5');
        persistMeta();
        persistRun();
        $('rtext').textContent += en ? ` Odyssey Cleared! +${gain} coins.` : ` Phá đảo! Nhận +${gain} xu.`;
        if (againBtn) againBtn.textContent = en ? 'View Summary' : 'Xem tổng kết';
      } else {
        RUN.stage = clearedCount;
        RUN.phase = 'shop';
        RUN.picksLeft = st.picks || 1;
        RUN.offer = draftCards(RUN);
        persistMeta();
        persistRun();
        $('rtext').textContent += en ? ` +${gain} coins · +${st.pts} Shop pts.` : ` Nhận +${gain} xu · +${st.pts} điểm Shop.`;
        if (againBtn) againBtn.textContent = en ? 'Pick Mutation Card →' : 'Chọn Thẻ Đột Biến →';
      }
      const mon = getMon && getMon();
      let x2 = document.getElementById('ody-x2-ad');
      if (x2) x2.remove();
      if (st.boss && gain > 0 && mon && mon.adsEnabled() && againBtn && againBtn.parentNode) {
        x2 = document.createElement('button');
        x2.id = 'ody-x2-ad';
        x2.type = 'button';
        x2.className = 'btn mon-rvbtn';
        x2.textContent = en ? `Watch Ad · +${gain} Bonus Coins (×2)` : `Xem QC · Nhận thêm +${gain} xu (×2)`;
        x2.onclick = () => {
          x2.disabled = true;
          mon.showRewarded('x2_boss', () => {
            WALLET.coins += gain;
            saveWallet();
            if (RUN) { RUN.coinsEarned = (RUN.coinsEarned || 0) + gain; persistRun(); }
            x2.remove();
            toast(en ? `Boss Bonus +${gain} coins!` : `Thưởng ×2 Boss: +${gain} xu!`);
          }).then(r => { if (!r || !r.ok) x2.disabled = false; });
        };
        againBtn.parentNode.insertBefore(x2, againBtn);
      }
    } else {
      RUN.hearts = Math.max(0, RUN.hearts - 1);
      if (RUN.hearts <= 0) {
        RUN.phase = 'lose';
        persistRun();
        $('rtext').textContent += en ? ' Out of Hearts — Run Over.' : ' Hết Tim — Kết thúc hành trình.';
        if (againBtn) againBtn.textContent = en ? 'Run Summary' : 'Xem tổng kết';
      } else {
        persistRun();
        $('rtext').textContent += en ? ` Lost 1 Heart (${RUN.hearts} left).` : ` Mất 1 Tim (còn ${RUN.hearts} Tim).`;
        if (againBtn) againBtn.textContent = en ? 'Retry Stage' : 'Đấu lại ải này';
      }
    }
  }

  function pickCard({ index, id } = {}) {
    if (!RUN || RUN.phase !== 'shop') return false;
    const chosen = id && CARD_BY_ID[id] ? id : RUN.offer[index ?? 0];
    if (!chosen) return false;
    RUN.cards.push(chosen);
    track('ody_buff_pick', { card_id: chosen, stage: RUN.stage + 1 });
    RUN.picksLeft = Math.max(0, (RUN.picksLeft || 1) - 1);
    if (RUN.picksLeft > 0) {
      RUN.rolls = (RUN.rolls || 0) + 1;
      RUN.offer = draftCards(RUN);
    } else {
      RUN.offer = [];
      if (RUN.mode === 'purgatory') {
        RUN.phase = 'curse';
        RUN.curseOffer = draftCurses(RUN);
      } else {
        RUN.phase = 'map';
      }
    }
    persistRun();
    if (ST.screen === 'odyssey') render();
    return { picked: chosen, cards: [...RUN.cards], phase: RUN.phase, curseOffer: [...(RUN.curseOffer || [])] };
  }

  function pickCurse({ index, id } = {}) {
    if (!RUN || RUN.phase !== 'curse') return false;
    const chosen = id && CURSE_BY_ID[id] ? id : (RUN.curseOffer || [])[index ?? 0];
    if (!chosen) return false;
    if (!RUN.curses) RUN.curses = [];
    RUN.curses.push(chosen);
    track('ody_curse_pick', { card_id: chosen, stage: RUN.stage + 1 });
    RUN.curseOffer = [];
    RUN.phase = 'map';
    persistRun();
    if (ST.screen === 'odyssey') render();
    return { picked: chosen, curses: [...RUN.curses], mult: curseMultiplier(RUN.curses), phase: RUN.phase };
  }

  function rerollShop() {
    if (!RUN || RUN.phase !== 'shop' || RUN.pts < REROLL_COST) return false;
    RUN.pts -= REROLL_COST;
    RUN.rolls = (RUN.rolls || 0) + 1;
    RUN.offer = draftCards(RUN);
    persistRun();
    if (ST.screen === 'odyssey') render();
    return { pts: RUN.pts, offer: [...RUN.offer] };
  }

  function abandonRun() {
    RUN = null;
    arenaBar.hidden = true;
    persistRun();
    if (ST.screen === 'odyssey') render();
    return true;
  }

  function openOdyssey() {
    arenaBar.hidden = true;
    go('odyssey');
    render();
    return true;
  }

  $('ody-back').onclick = () => go('home');
  $('ody-abandon').onclick = () => abandonRun();

  // Hide arena bar when navigating away from arena
  const origBar = $('bar');
  if (origBar) origBar.addEventListener('click', () => { arenaBar.hidden = true; });

  // Register CMDS
  CMDS.ody_open = { d: 'Mở màn hình Hành trình mèo (Cat Odyssey)', a: {}, run: () => openOdyssey() };
  CMDS.ody_start = { d: 'Bắt đầu Hành trình mèo (mode: 10|5)', a: { mode: '10|5', seed: 'number' }, run: a => startRun(a) };
  CMDS.ody_fight = { d: 'Vào trận đấu của ải hiện tại trong Hành trình mèo', a: { seed: 'number' }, run: a => fightStage(a) };
  CMDS.ody_pick_card = { d: 'Chọn 1 Thẻ Đột Biến trong Shop', a: { index: '0|1|2', id: 'card id' }, run: a => pickCard(a) };
  CMDS.ody_pick_curse = { d: 'Chọn 1 Lời Nguyền Luyện Ngục (tăng thưởng xu)', a: { index: '0|1|2', id: 'curse id' }, run: a => pickCurse(a) };
  CMDS.ody_reroll = { d: 'Đổi 3 thẻ mới trong Shop (tốn 10 điểm)', a: {}, run: () => rerollShop() };
  CMDS.ody_abandon = { d: 'Bỏ hành trình hiện tại', a: {}, run: () => abandonRun() };
  CMDS.ody_state = {
    d: 'Đọc trạng thái Hành trình mèo và Huy hiệu đã mở',
    a: {},
    run: () => ({
      run: RUN,
      badges: [...META.badges],
      best10: META.best10,
      best5: META.best5,
      clears: META.clears,
      mods: RUN ? compileRunMods({ playerCards: RUN.cards, curses: RUN.curses || [] }) : null,
    }),
  };

  mountLobbyBtn();
  return { open: openOdyssey, render, hideArenaBar: () => { arenaBar.hidden = true; } };
}
