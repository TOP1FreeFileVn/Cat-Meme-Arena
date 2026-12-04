/**
 * Game economy & daily pacing controller (docs/ECONOMY.md).
 *
 * Controls all player progression & daily session rhythm (~15–20 min/day):
 * - Gradual unlock of 8 featured channel cats (~40% off after beating in Odyssey;
 *   Giga Cheems auto-unlocks free when clearing 10 Stages).
 * - Optional strict locking of 9 advanced custom skills & extra daily remakes
 *   (active by default on deployed domains or `?econ=strict`).
 * - Daily coin cap (80/day from regular matches: 12 win / 5 loss) + Odyssey
 *   first-clear vs repeat anti-farm.
 * - Daily Odyssey Tickets (3 runs/day, resets daily).
 * - 7-Day Login Streak Check-in (+15..+80 coins) + 3 Daily Quests (+30 coins/day)
 *   + Daily Hub popup with red badge dot when rewards are ready.
 * - Gift Code redemption panel in Shop (for YouTube Shorts CTA).
 */

import { getLang } from './i18n.js';
import { track } from './telemetry.js';

const PROG_KEY = 'catprog_v1';
const ODY_META_KEY = 'catodyssey_meta_v1';

export const DAILY_COIN_CAP = 80;
export const DAILY_ODY_TICKETS = 3;
export const REG_WIN_COINS = 12;
export const REG_LOSE_COINS = 5;
export const REMAKE_COINS = 40;
export const CHECKIN_REWARDS = [15, 20, 25, 30, 35, 40, 80];

export const DAILY_QUESTS = [
  { id: 'fight2', kind: 'fight', goal: 2, reward: 10, vi: 'Đấu 2 trận bất kỳ', en: 'Play 2 battles' },
  { id: 'ody2', kind: 'ody_clear', goal: 2, reward: 10, vi: 'Vượt 2 ải Hành trình mèo', en: 'Clear 2 Odyssey stages' },
  { id: 'explore1', kind: 'explore', goal: 1, reward: 10, vi: 'Thử Sandbox hoặc chỉnh mèo', en: 'Try Sandbox or edit your cat' },
];

// [normalPrice, discountedPriceAfterOdysseyDefeat]; omitted = free starter (pop, clap, giga)
export const CAT_PRICES = {
  ninja: [120, 70],
  oiia: [180, 100],
  mew: [260, 150],
  sam: [350, 200],
  larry: [450, 260],
  ban: [550, 320],
  huh: [700, 400],
  gch: [900, 500],
};

// 9 advanced skills (BASE8 are always free)
export const SKILL_PRICES = {
  yarn: 80,
  hairball: 80,
  pounce: 100,
  thorns: 100,
  rage: 120,
  mine: 150,
  combo: 150,
  dodge: 160,
  lives: 200,
  // passives, batch 1 (2026-12-04): whet and rico are free
  corner: 140,
  molt: 180,
};

// Promo Gift Codes (1-time per player; rotate/add new ones per YouTube Short)
export const GIFT_CODES = {
  CATARENA: 50,
  SAMURAI: 40,
  ODYSSEY: 40,
};

const CSS = `
.rcard.locked,.sb-pick.locked{position:relative}
.rcard.locked img,.sb-pick.locked img{filter:grayscale(.75) brightness(.78)}
.locktag{position:absolute;top:5px;right:5px;font:900 10px var(--head);padding:2px 6px;border-radius:8px;border:2px solid var(--ink);background:var(--gold);color:var(--ink);z-index:2;white-space:nowrap}
.locktag.disc{background:var(--mint)}
.move.locked{opacity:.78;position:relative}
.move.locked .mprice{position:absolute;top:2px;right:3px;font:900 9px var(--head);padding:1px 4px;border-radius:6px;border:1.5px solid var(--ink);background:var(--gold);color:var(--ink)}
.giftbox{display:flex;flex-direction:column;gap:8px;margin-bottom:4px}
.giftbox .row{gap:8px}
.capline{display:block;font:800 12px system-ui;color:#0e3b54;margin-top:2px}
#dailybtn{position:relative;padding:4px 7px;min-width:38px;display:inline-flex;align-items:center;justify-content:center}
#dailybtn img{width:24px;height:24px;object-fit:contain;display:block}
#dailybtn .dot{position:absolute;top:-4px;right:-4px;width:11px;height:11px;border-radius:50%;background:var(--coral);border:2px solid var(--ink)}
#daily-modal{position:fixed;inset:0;z-index:80;background:#071a26c8;display:grid;place-items:center;padding:14px}
#daily-modal[hidden]{display:none!important}
#daily-modal>.panel{width:min(480px,100%);max-height:88svh;overflow:auto;position:relative;display:flex;flex-direction:column;gap:10px}
#daily-modal .x{position:absolute;top:10px;right:10px;padding:4px 10px;font-size:13px}
.d-days{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}
.d-day{display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 2px;border:2px solid var(--ink);border-radius:10px;background:#fffaf0;font:900 11px var(--head);text-align:center}
.d-day.done{background:var(--mint)}
.d-day.cur{background:var(--gold);box-shadow:0 3px 0 var(--ink)}
.d-day small{font:800 9px system-ui;color:var(--mut)}
.d-q{display:flex;align-items:center;gap:8px;padding:8px 10px;border:2px solid var(--ink);border-radius:12px;background:#fffaf0}
.d-q .grow{min-width:0}
.d-q b{display:block;font:900 13px var(--head);line-height:1.2}
.d-q small{font:700 11px system-ui;color:var(--mut)}
.d-q .btn{padding:6px 10px;font-size:12px;flex:none}
.d-limits{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
.d-lim{padding:7px 6px;border:2px solid var(--ink);border-radius:11px;background:#0e3b54;color:#fff;text-align:center}
.d-lim b{display:block;font:900 15px var(--head);color:var(--gold)}
.d-lim small{display:block;font:700 10px system-ui;color:#cfe3ee}
`;

function dayKey(offsetDays = 0) {
  const d = new Date();
  if (offsetDays) d.setDate(d.getDate() + offsetDays);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function loadProg() {
  try {
    const p = JSON.parse(localStorage.getItem(PROG_KEY) || 'null');
    if (p && typeof p === 'object') return p;
  } catch (e) {}
  return {};
}

function getOdyBadges() {
  try {
    const m = JSON.parse(localStorage.getItem(ODY_META_KEY) || 'null');
    if (m && Array.isArray(m.badges)) return m.badges;
  } catch (e) {}
  return [];
}

function defaultStrictMode() {
  const q = new URLSearchParams(location.search).get('econ');
  if (q === 'strict') return true;
  if (q === 'free') return false;
  const host = location.hostname;
  if (host === '127.0.0.1' || host === 'localhost' || !host) return false;
  return true;
}

export function initProgression(ctx) {
  const { $, ST, PRE, SKILLS, CMDS, WALLET, saveWallet, toast, rosterRender, showCard, sandbox } = ctx;

  if (!document.getElementById('prog-css')) {
    const st = document.createElement('style');
    st.id = 'prog-css';
    st.textContent = CSS;
    document.head.appendChild(st);
  }

  const P = Object.assign(
    {
      day: dayKey(),
      earned: 0,
      remakes: 0,
      odyUsed: 0,
      firstMade: false,
      redeemed: [],
      odyCleared: [],
      lastCheckin: '',
      streak: 0,
      qProg: { fight: 0, ody_clear: 0, explore: 0 },
      qClaimed: [],
    },
    loadProg()
  );
  let strictSkills = defaultStrictMode();

  function syncDay() {
    const k = dayKey();
    if (P.day !== k) {
      P.day = k;
      P.earned = 0;
      P.remakes = 0;
      P.odyUsed = 0;
      P.qProg = { fight: 0, ody_clear: 0, explore: 0 };
      P.qClaimed = [];
      saveProg();
    }
  }

  function saveProg() {
    try { localStorage.setItem(PROG_KEY, JSON.stringify(P)); } catch (e) {}
    updateCapUi();
    updateDailyDot();
  }

  // ---- Daily Check-in (7-day streak) ----
  function canCheckin() {
    syncDay();
    return P.lastCheckin !== P.day;
  }

  function nextCheckinDay() {
    syncDay();
    if (P.lastCheckin === P.day) return P.streak; // already claimed today
    const yest = dayKey(-1);
    if (P.lastCheckin === yest && P.streak < 7) return P.streak + 1;
    return 1;
  }

  function claimCheckin() {
    syncDay();
    const en = getLang() === 'en';
    if (P.lastCheckin === P.day) {
      toast(en ? 'Already checked in today!' : 'Bạn đã điểm danh hôm nay rồi!');
      return { ok: false, reason: 'claimed' };
    }
    const dayNum = nextCheckinDay();
    const reward = CHECKIN_REWARDS[dayNum - 1] || 15;
    P.lastCheckin = P.day;
    P.streak = dayNum;
    WALLET.coins += reward;
    saveWallet();
    saveProg();
    toast(en ? `Day ${dayNum} Check-in: +${reward} coins!` : `Điểm danh Ngày ${dayNum}: nhận +${reward} xu!`);
    track('daily_claim', { type: 'checkin', day: dayNum, coins: reward });
    if (dailyModal && !dailyModal.hidden) renderDailyModal();
    return { ok: true, day: dayNum, reward, coins: WALLET.coins };
  }

  // ---- Daily Quests ----
  function recordProgress(kind, delta = 1) {
    syncDay();
    if (!P.qProg) P.qProg = { fight: 0, ody_clear: 0, explore: 0 };
    P.qProg[kind] = (P.qProg[kind] || 0) + delta;
    saveProg();
    if (dailyModal && !dailyModal.hidden) renderDailyModal();
  }

  function claimQuest(id) {
    syncDay();
    const q = DAILY_QUESTS.find(x => x.id === id);
    const en = getLang() === 'en';
    if (!q) return { ok: false, reason: 'invalid' };
    if (P.qClaimed.includes(id)) return { ok: false, reason: 'claimed' };
    const cur = (P.qProg && P.qProg[q.kind]) || 0;
    if (cur < q.goal) {
      toast(en ? 'Quest not completed yet.' : 'Chưa hoàn thành nhiệm vụ này.');
      return { ok: false, reason: 'incomplete' };
    }
    P.qClaimed.push(id);
    WALLET.coins += q.reward;
    saveWallet();
    saveProg();
    toast(en ? `Quest reward: +${q.reward} coins!` : `Nhiệm vụ hoàn tất: +${q.reward} xu!`);
    track('daily_claim', { type: 'quest', id, coins: q.reward });
    if (dailyModal && !dailyModal.hidden) renderDailyModal();
    return { ok: true, id, reward: q.reward, coins: WALLET.coins };
  }

  function unclaimedCount() {
    syncDay();
    let n = canCheckin() ? 1 : 0;
    for (const q of DAILY_QUESTS) {
      if (!P.qClaimed.includes(q.id) && ((P.qProg && P.qProg[q.kind]) || 0) >= q.goal) n++;
    }
    return n;
  }

  // ---- Daily Odyssey Tickets ----
  function odyTicketsLeft() {
    syncDay();
    return Math.max(0, DAILY_ODY_TICKETS - (P.odyUsed || 0));
  }

  function consumeOdyTicket() {
    syncDay();
    const en = getLang() === 'en';
    if ((P.odyUsed || 0) >= DAILY_ODY_TICKETS) {
      toast(en
        ? `Out of daily Odyssey tickets (0/${DAILY_ODY_TICKETS}) — resets tomorrow!`
        : `Hết Vé Hành Trình hôm nay (0/${DAILY_ODY_TICKETS}) — quay lại ngày mai nhận 3 vé mới!`);
      return false;
    }
    P.odyUsed = (P.odyUsed || 0) + 1;
    saveProg();
    return true;
  }

  function grantExtraOdyTicket() {
    syncDay();
    P.odyUsed = Math.max(-2, (P.odyUsed || 0) - 1);
    saveProg();
    if (dailyModal && !dailyModal.hidden) renderDailyModal();
    return odyTicketsLeft();
  }

  // ---- Cat & Skill Unlocks ----
  function ownsCat(id) {
    if (!CAT_PRICES[id]) return true;
    if (WALLET.owned.includes('cat:' + id)) return true;
    if (id === 'gch' && getOdyBadges().includes('clear10')) return true;
    return false;
  }

  function catPrice(id) {
    const pr = CAT_PRICES[id];
    if (!pr) return { price: 0, disc: false };
    const badges = getOdyBadges();
    const disc = badges.includes(id) || (id === 'gch' && badges.includes('gch'));
    return { price: disc ? pr[1] : pr[0], disc, base: pr[0] };
  }

  function unlockCat(id) {
    if (ownsCat(id)) return true;
    const pre = PRE.find(p => p.id === id);
    if (!pre) return false;
    const { price, disc } = catPrice(id);
    const en = getLang() === 'en';
    if (WALLET.coins < price) {
      const need = price - WALLET.coins;
      const tip = !disc
        ? (en ? ' Beat it in Cat Odyssey for a ~40% discount!' : ' Hạ trong Hành trình mèo để giảm ~40% giá!')
        : '';
      toast(en
        ? `Need ${need} more coins to unlock ${pre.name} (${price} coins).${tip}`
        : `Thiếu ${need} xu để mở ${pre.name} (${price} xu).${tip}`);
      return false;
    }
    WALLET.coins -= price;
    WALLET.owned.push('cat:' + id);
    saveWallet();
    toast(en ? `Unlocked ${pre.name}! (-${price} coins)` : `Đã mở ${pre.name}! (trừ ${price} xu)`);
    track('cat_unlock', { id, price, discounted: !!disc });
    if (rosterRender) rosterRender();
    if (sandbox && ST.screen === 'sandbox') sandbox.render();
    return true;
  }

  function ownsSkill(skill) {
    if (!strictSkills || !SKILL_PRICES[skill]) return true;
    return WALLET.owned.includes('sk:' + skill);
  }

  function skillPrice(skill) {
    if (!strictSkills) return 0;
    return SKILL_PRICES[skill] || 0;
  }

  function unlockSkill(skill) {
    if (ownsSkill(skill)) return true;
    const price = SKILL_PRICES[skill];
    if (!price) return true;
    const nm = SKILLS[skill]?.n || skill;
    const en = getLang() === 'en';
    if (WALLET.coins < price) {
      toast(en
        ? `Need ${price - WALLET.coins} more coins to unlock skill (${price} coins).`
        : `Thiếu ${price - WALLET.coins} xu để mở chiêu "${nm}" (${price} xu).`);
      return false;
    }
    WALLET.coins -= price;
    WALLET.owned.push('sk:' + skill);
    saveWallet();
    toast(en ? `Unlocked skill! (-${price} coins)` : `Đã mở chiêu "${nm}"! (trừ ${price} xu)`);
    track('skill_unlock', { id: skill, price });
    if (showCard && ST.cfg) showCard();
    return true;
  }

  // ---- Match & Odyssey Coin Caps ----
  function awardRegularMatch(won) {
    syncDay();
    recordProgress('fight', 1);
    const raw = won ? REG_WIN_COINS : REG_LOSE_COINS;
    const left = Math.max(0, DAILY_COIN_CAP - P.earned);
    const gain = Math.min(raw, left);
    if (gain > 0) {
      WALLET.coins += gain;
      P.earned += gain;
      saveWallet();
      saveProg();
    }
    const firstFight = !(P.qProg && P.qProg.fight > 1);
    track(firstFight ? 'ftue_first_fight_end' : 'match_end', { won: !!won, gain });
    return { gain, capped: left <= 0, earned: P.earned, cap: DAILY_COIN_CAP };
  }

  function awardOdysseyStage(stageKey, fullCoins) {
    syncDay();
    recordProgress('fight', 1);
    recordProgress('ody_clear', 1);
    if (!P.odyCleared.includes(stageKey)) {
      P.odyCleared.push(stageKey);
      WALLET.coins += fullCoins;
      saveWallet();
      saveProg();
      return { gain: fullCoins, firstClear: true };
    }
    const left = Math.max(0, DAILY_COIN_CAP - P.earned);
    const gain = Math.min(5, left);
    if (gain > 0) {
      WALLET.coins += gain;
      P.earned += gain;
      saveWallet();
      saveProg();
    }
    return { gain, firstClear: false };
  }

  function chargeRemakeIfNeeded(hasExistingSavedCat) {
    syncDay();
    recordProgress('explore', 1);
    if (!strictSkills) return true;
    if (!hasExistingSavedCat && !P.firstMade) {
      P.firstMade = true;
      saveProg();
      return true;
    }
    if (P.remakes < 1) {
      P.remakes++;
      saveProg();
      return true;
    }
    const en = getLang() === 'en';
    if (WALLET.coins < REMAKE_COINS) {
      toast(en
        ? `Free daily remake used! Extra cat costs ${REMAKE_COINS} coins.`
        : `Hết lượt tạo miễn phí hôm nay! Tạo thêm mèo tốn ${REMAKE_COINS} xu.`);
      return false;
    }
    WALLET.coins -= REMAKE_COINS;
    P.remakes++;
    saveWallet();
    saveProg();
    toast(en ? `New cat slot (-${REMAKE_COINS} coins)` : `Tạo mèo mới (trừ ${REMAKE_COINS} xu)`);
    return true;
  }

  function redeemCode(raw) {
    const code = String(raw || '').trim().toUpperCase();
    const en = getLang() === 'en';
    const reward = GIFT_CODES[code];
    if (!reward) {
      toast(en ? 'Invalid gift code.' : 'Mã quà tặng không đúng.');
      return { ok: false, reason: 'invalid' };
    }
    if (P.redeemed.includes(code)) {
      toast(en ? 'You already claimed this code.' : 'Bạn đã nhập mã này rồi.');
      return { ok: false, reason: 'used' };
    }
    P.redeemed.push(code);
    WALLET.coins += reward;
    saveWallet();
    saveProg();
    toast(en ? `Code ${code}: +${reward} coins!` : `Mã ${code}: nhận +${reward} xu!`);
    return { ok: true, code, reward, coins: WALLET.coins };
  }

  // ---- Daily Hub Modal & Lobby Button ----
  let dailyBtn = null;
  let dailyModal = null;

  function updateDailyDot() {
    if (!dailyBtn) return;
    const dot = dailyBtn.querySelector('.dot');
    if (dot) dot.hidden = unclaimedCount() <= 0;
  }

  function renderDailyModal() {
    if (!dailyModal) return;
    syncDay();
    const en = getLang() === 'en';
    const claimableToday = canCheckin();
    const curDay = nextCheckinDay();
    const daysHtml = CHECKIN_REWARDS.map((rw, idx) => {
      const d = idx + 1;
      const done = claimableToday ? d < curDay : d <= P.streak;
      const isCur = claimableToday && d === curDay;
      return `<div class="d-day ${done ? 'done' : ''} ${isCur ? 'cur' : ''}">
        <small>${en ? 'D' : 'N'}${d}</small>
        <span>${done ? '✓' : '+' + rw}</span>
      </div>`;
    }).join('');

    const questsHtml = DAILY_QUESTS.map(q => {
      const val = Math.min(q.goal, (P.qProg && P.qProg[q.kind]) || 0);
      const claimed = P.qClaimed.includes(q.id);
      const ready = !claimed && val >= q.goal;
      return `<div class="d-q">
        <div class="grow">
          <b>${en ? q.en : q.vi}</b>
          <small>${val}/${q.goal} · +${q.reward} ${en ? 'coins' : 'xu'}</small>
        </div>
        <button class="btn ${ready ? 'primary' : ''}" type="button" data-qclaim="${q.id}" ${ready ? '' : 'disabled'}>
          ${claimed ? (en ? 'Done' : 'Đã nhận') : ready ? (en ? 'Claim' : 'Nhận') : `${val}/${q.goal}`}
        </button>
      </div>`;
    }).join('');

    const remLeft = Math.max(0, 1 - (P.remakes || 0));
    dailyModal.querySelector('.panel').innerHTML = `
      <button class="btn x" id="daily-x" type="button">✕</button>
      <b class="title" style="font-size:19px">${en ? 'Daily Progress' : 'Tiến trình hôm nay'}</b>
      <div class="d-limits">
        <div class="d-lim"><b>${P.earned}/${DAILY_COIN_CAP}</b><small>${en ? 'Match Coins' : 'Xu đấu thường'}</small></div>
        <div class="d-lim"><b>${odyTicketsLeft()}/${DAILY_ODY_TICKETS}</b><small>${en ? 'Odyssey Tickets' : 'Vé Hành trình'}</small></div>
        <div class="d-lim"><b>${remLeft}/1</b><small>${en ? 'Free Remake' : 'Đổi mèo Free'}</small></div>
      </div>
      <b class="title" style="font-size:13px;text-transform:uppercase">${en ? '7-Day Check-in' : 'Điểm danh 7 ngày'}</b>
      <div class="d-days">${daysHtml}</div>
      <button class="btn ${claimableToday ? 'primary' : ''}" id="daily-checkin" type="button" ${claimableToday ? '' : 'disabled'}>
        ${claimableToday
          ? (en ? `Claim Day ${curDay} (+${CHECKIN_REWARDS[curDay - 1]} coins)` : `Điểm danh Ngày ${curDay} (+${CHECKIN_REWARDS[curDay - 1]} xu)`)
          : (en ? 'Checked in today ✓' : 'Đã điểm danh hôm nay ✓')}
      </button>
      <b class="title" style="font-size:13px;text-transform:uppercase">${en ? 'Daily Quests (+30/day)' : 'Nhiệm vụ hôm nay (+30 xu/ngày)'}</b>
      ${questsHtml}
    `;
    $('daily-x').onclick = () => { dailyModal.hidden = true; };
    $('daily-checkin').onclick = () => claimCheckin();
    dailyModal.querySelectorAll('[data-qclaim]').forEach(b => {
      b.onclick = () => claimQuest(b.dataset.qclaim);
    });
  }

  function openDaily() {
    if (!dailyModal) return false;
    renderDailyModal();
    dailyModal.hidden = false;
    return true;
  }

  function mountDailyUi() {
    const top = document.querySelector('.lobbytop');
    if (top && !document.getElementById('dailybtn')) {
      const btn = document.createElement('button');
      btn.id = 'dailybtn';
      btn.type = 'button';
      btn.className = 'btn';
      btn.title = 'Tiến trình hôm nay / Daily Progress';
      btn.setAttribute('aria-label', 'Quà ngày');
      btn.innerHTML = '<img src="assets/ui/ui_md_gift.png" alt="" draggable="false"><i class="dot"></i>';
      btn.onclick = () => openDaily();
      const langBtn = document.getElementById('langbtn');
      top.insertBefore(btn, langBtn || document.getElementById('coins2') || null);
      dailyBtn = btn;
    }
    if (!document.getElementById('daily-modal')) {
      const m = document.createElement('div');
      m.id = 'daily-modal';
      m.hidden = true;
      m.innerHTML = '<div class="panel" role="dialog" aria-modal="true"></div>';
      m.onclick = e => { if (e.target === m) m.hidden = true; };
      document.querySelector('.app')?.appendChild(m);
      dailyModal = m;
    }
    updateDailyDot();
  }

  // ---- Shop Daily Cap & Gift Code Panel ----
  let capEl = null;
  function mountShopWidgets() {
    const coinbar = document.querySelector('#scr-shop .coinbar');
    if (!coinbar) return;
    const subSpan = coinbar.querySelector('.grow span');
    if (subSpan && !document.getElementById('prog-cap')) {
      subSpan.textContent = `Thắng trận +${REG_WIN_COINS} xu, thua +${REG_LOSE_COINS} xu (tối đa ${DAILY_COIN_CAP} xu/ngày).`;
      capEl = document.createElement('span');
      capEl.id = 'prog-cap';
      capEl.className = 'capline';
      coinbar.querySelector('.grow').appendChild(capEl);
    }
    if (!document.getElementById('giftbox')) {
      const box = document.createElement('div');
      box.id = 'giftbox';
      box.className = 'panel giftbox';
      box.innerHTML = `
        <b class="title" style="font-size:14px;text-transform:uppercase">Mã quà tặng (Gift Code)</b>
        <div class="row">
          <input class="field" id="giftin" placeholder="Nhập mã từ kênh Shorts (vd: CATARENA)" autocomplete="off">
          <button class="btn primary" id="giftgo" type="button">Nhận</button>
        </div>
      `;
      coinbar.parentNode.insertBefore(box, coinbar.nextSibling);
      $('giftgo').onclick = () => {
        const res = redeemCode($('giftin').value);
        if (res.ok) $('giftin').value = '';
      };
    }
    updateCapUi();
  }

  function updateCapUi() {
    syncDay();
    if (!capEl) return;
    const en = getLang() === 'en';
    capEl.textContent = en
      ? `Today: ${P.earned}/${DAILY_COIN_CAP} coins · ${odyTicketsLeft()}/${DAILY_ODY_TICKETS} Odyssey tickets`
      : `Hôm nay: ${P.earned}/${DAILY_COIN_CAP} xu · ${odyTicketsLeft()}/${DAILY_ODY_TICKETS} Vé Hành trình`;
  }

  // Register CMDS
  CMDS.unlock_cat = {
    d: 'Mở khoá một con mèo có sẵn bằng xu',
    a: { id: Object.keys(CAT_PRICES).join('|') },
    run: ({ id } = {}) => unlockCat(id),
  };
  CMDS.unlock_skill = {
    d: 'Mở khoá một chiêu nâng cao bằng xu (khi bật chế độ khoá chiêu)',
    a: { skill: Object.keys(SKILL_PRICES).join('|') },
    run: ({ skill } = {}) => unlockSkill(skill),
  };
  CMDS.redeem_code = {
    d: 'Nhập mã quà tặng (Gift Code) từ kênh Shorts để nhận xu (1 lần mỗi mã)',
    a: { code: 'string' },
    run: ({ code } = {}) => redeemCode(code),
  };
  CMDS.open_daily = {
    d: 'Mở bảng Tiến trình hôm nay (điểm danh 7 ngày, 3 nhiệm vụ ngày, hạn mức)',
    a: {},
    run: () => openDaily(),
  };
  CMDS.claim_checkin = {
    d: 'Nhận thưởng điểm danh hàng ngày (chuỗi 7 ngày)',
    a: {},
    run: () => claimCheckin(),
  };
  CMDS.claim_quest = {
    d: 'Nhận thưởng 1 nhiệm vụ ngày đã hoàn thành',
    a: { id: DAILY_QUESTS.map(q => q.id).join('|') },
    run: ({ id } = {}) => claimQuest(id),
  };
  CMDS.set_econ_mode = {
    d: 'Bật/tắt chế độ khoá 9 chiêu nâng cao & phí tạo mèo mới',
    a: { strict: 'true|false' },
    run: ({ strict } = {}) => {
      strictSkills = !!strict;
      if (showCard && ST.cfg) showCard();
      return strictSkills;
    },
  };
  CMDS.econ_state = {
    d: 'Đọc trạng thái kinh tế & tiến trình hôm nay',
    a: {},
    run: () => {
      syncDay();
      return {
        coins: WALLET.coins,
        dailyEarned: P.earned,
        dailyCap: DAILY_COIN_CAP,
        odyTicketsLeft: odyTicketsLeft(),
        odyTicketsCap: DAILY_ODY_TICKETS,
        canCheckin: canCheckin(),
        streak: P.streak,
        quests: DAILY_QUESTS.map(q => ({
          id: q.id,
          progress: (P.qProg && P.qProg[q.kind]) || 0,
          goal: q.goal,
          claimed: P.qClaimed.includes(q.id),
        })),
        strictSkills,
        unlockedCats: PRE.filter(p => ownsCat(p.id)).map(p => p.id),
        lockedCats: PRE.filter(p => !ownsCat(p.id)).map(p => ({ id: p.id, ...catPrice(p.id) })),
        unlockedSkills: Object.keys(SKILL_PRICES).filter(k => ownsSkill(k)),
        redeemed: [...P.redeemed],
      };
    },
  };

  mountShopWidgets();
  mountDailyUi();

  return {
    ownsCat,
    catPrice,
    unlockCat,
    ownsSkill,
    skillPrice,
    unlockSkill,
    odyTicketsLeft,
    consumeOdyTicket,
    grantExtraOdyTicket,
    recordProgress,
    claimCheckin,
    claimQuest,
    openDaily,
    awardRegularMatch,
    awardOdysseyStage,
    chargeRemakeIfNeeded,
    redeemCode,
    updateCapUi,
    get strictSkills() { return strictSkills; },
  };
}
