/**
 * Monetization Bridge for Android Google Play (AdMob Rewarded/Interstitial + Play Billing IAP).
 *
 * Implements the publisher-safe monetization model from docs/GDD_BENCHMARK.md §4 & §6:
 * - Zero Interstitial Ads during the first 2 matches (protects D1 Retention, avoids "Ad Hell").
 * - Interstitial pacing cap: at most once every 3 regular matches AND >= 90s cooldown.
 * - 4 high-intent Rewarded Ad placements:
 *     1) `revive`  : +1 Heart revive in Cat Odyssey (max 1/run, stage >= 2)
 *     2) `ticket`  : +1 Odyssey Ticket when out of daily tickets (max +2/day)
 *     3) `x2_boss` : x2 coins bonus after clearing an Odyssey Boss stage
 *     4) `reroll`  : Free Buff Shop reroll in Cat Odyssey
 * - Clean IAP catalog (`starter_pack`, `remove_ads`, `coins_500`, `coins_1500`).
 *
 * Native Android Bridge Contract (`window.CatBridge`):
 *   ads: true,
 *   billing: true,
 *   showRewarded(placement: string): Promise<{ ok: boolean }>,
 *   showInterstitial(placement: string): Promise<{ ok: boolean }>,
 *   purchase(sku: string): Promise<{ ok: boolean, token?: string }>,
 *   restorePurchases?(): Promise<{ skus: string[] }>
 *
 * On plain Web (without `window.CatBridge`), ad/IAP widgets stay hidden unless `?adtest=1`
 * is passed in the URL so web players and `tools/smoke_test.py` are completely unaffected.
 */

import { getLang } from './i18n.js';
import { track } from './telemetry.js';

const MON_KEY = 'catmon_v1';
const INT_MIN_MATCHES = 2;       // Lock interstitials on first 2 matches (FTUE protection)
const INT_EVERY_N = 3;           // At most 1 interstitial every 3 regular matches
const INT_COOLDOWN_MS = 90000;   // Minimum 90s between interstitials
const MAX_AD_TICKETS_PER_DAY = 2;

export const IAP_SKUS = [
  {
    sku: 'starter_pack',
    price: '$1.49',
    coins: 300,
    removeAds: true,
    unlockStar: true,
    oneTime: true,
    icon: 'assets/ui/ui_md_gift.png',
    vi: 'Gói Khởi Đầu',
    en: 'Starter Pack',
    viSub: '+300 xu · Mở 1 mèo sao · Bỏ QC xen kẽ',
    enSub: '+300 coins · Unlock 1 star cat · No interstitials',
  },
  {
    sku: 'remove_ads',
    price: '$2.99',
    coins: 100,
    removeAds: true,
    oneTime: true,
    icon: 'assets/ui/ui_bf_shield.png',
    vi: 'Tắt Quảng Cáo',
    en: 'Remove Ads',
    viSub: 'Tắt QC xen kẽ vĩnh viễn + 100 xu',
    enSub: 'No interstitial ads forever + 100 coins',
  },
  {
    sku: 'coins_500',
    price: '$1.99',
    coins: 500,
    icon: 'assets/ui/ui_coin.png',
    vi: 'Túi 500 Xu',
    en: '500 Coins',
    viSub: 'Mở mèo & kỹ năng nhanh hơn',
    enSub: 'Unlock cats & skills faster',
  },
  {
    sku: 'coins_1500',
    price: '$4.99',
    coins: 1500,
    icon: 'assets/ui/ui_coin.png',
    vi: 'Rương 1.500 Xu',
    en: '1,500 Coins',
    viSub: 'Tặng thêm 25% giá trị',
    enSub: '+25% bonus value',
  },
];

const CSS = `
.mon-box{display:flex;flex-direction:column;gap:8px;margin-top:8px}
.mon-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.mon-sku{display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center;padding:10px 8px;border:3px solid var(--ink);border-radius:14px;background:var(--cream);box-shadow:0 4px 0 var(--ink);cursor:pointer}
.mon-sku.feat{grid-column:1/-1;flex-direction:row;text-align:left;gap:10px;background:linear-gradient(180deg,#ffe07d,var(--gold))}
.mon-sku.owned{opacity:.58;cursor:default}
.mon-sku img{width:44px;height:44px;object-fit:contain;flex:none}
.mon-sku b{font:900 14px var(--head);color:var(--ink)}
.mon-sku small{font:700 11px system-ui;color:#2d4050;line-height:1.25}
.mon-price{display:inline-block;margin-top:2px;font:900 12px var(--head);padding:2px 8px;border-radius:8px;border:2px solid var(--ink);background:#fff;color:var(--ink)}
.mon-rvbtn{display:inline-flex;align-items:center;justify-content:center;gap:6px;background:linear-gradient(180deg,#7ee8b7,var(--mint))!important;color:var(--ink)!important}
`;

function todayKey() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function loadMon() {
  const base = {
    day: todayKey(),
    adTicketsToday: 0,
    matchesTotal: 0,
    matchesSinceInt: 0,
    lastIntAt: 0,
    removeAds: false,
    ownedSkus: [],
  };
  try {
    const raw = JSON.parse(localStorage.getItem(MON_KEY) || 'null');
    if (raw && typeof raw === 'object') {
      return Object.assign(base, raw, { ownedSkus: Array.isArray(raw.ownedSkus) ? raw.ownedSkus : [] });
    }
  } catch (e) {}
  return base;
}

export function initMonetize(ctx) {
  const { $, PRE, WALLET, saveWallet, toast, CMDS, Q, getProg, rosterRender } = ctx;

  if (!document.getElementById('monetize-css')) {
    const st = document.createElement('style');
    st.id = 'monetize-css';
    st.textContent = CSS;
    document.head.appendChild(st);
  }

  const M = loadMon();
  const adTestMode = !!(Q && Q.get('adtest') === '1');

  function syncDay() {
    const d = todayKey();
    if (M.day !== d) {
      M.day = d;
      M.adTicketsToday = 0;
      saveMon();
    }
  }

  function saveMon() {
    try { localStorage.setItem(MON_KEY, JSON.stringify(M)); } catch (e) {}
  }

  function bridge() {
    return (typeof window !== 'undefined' && window.CatBridge) || null;
  }

  function adsEnabled() {
    const b = bridge();
    return !!(adTestMode || (b && b.ads));
  }

  function billingEnabled() {
    const b = bridge();
    return !!(adTestMode || (b && b.billing));
  }

  function canAdTicket() {
    syncDay();
    return adsEnabled() && M.adTicketsToday < MAX_AD_TICKETS_PER_DAY;
  }

  async function showRewarded(placement, onReward) {
    syncDay();
    const en = getLang() === 'en';
    track('ad_rv_offer', { placement });
    const b = bridge();
    let ok = false;
    if (b && typeof b.showRewarded === 'function') {
      try {
        const res = await b.showRewarded(placement);
        ok = !!(res && res.ok);
      } catch (e) {
        ok = false;
      }
    } else if (adTestMode) {
      ok = true;
    } else {
      toast(en ? 'Rewarded ads are available on the Android app.' : 'Quảng cáo thưởng khả dụng trên bản ứng dụng Android.');
      return { ok: false, reason: 'no_bridge' };
    }

    if (!ok) {
      toast(en ? 'Ad was not completed.' : 'Chưa xem hết quảng cáo để nhận thưởng.');
      return { ok: false, reason: 'dismissed' };
    }

    track('ad_rv_complete', { placement });
    if (placement === 'ticket') {
      M.adTicketsToday++;
      saveMon();
    }
    const extra = typeof onReward === 'function' ? await onReward() : null;
    return { ok: true, placement, extra };
  }

  async function maybeInterstitial(placement = 'regular_end') {
    M.matchesTotal++;
    M.matchesSinceInt++;
    saveMon();
    if (M.removeAds || !adsEnabled()) return { shown: false, reason: M.removeAds ? 'remove_ads' : 'disabled' };
    if (M.matchesTotal <= INT_MIN_MATCHES) return { shown: false, reason: 'ftue_shield' };
    if (M.matchesSinceInt < INT_EVERY_N) return { shown: false, reason: 'pacing' };
    if (Date.now() - M.lastIntAt < INT_COOLDOWN_MS) return { shown: false, reason: 'cooldown' };

    const b = bridge();
    let shown = false;
    if (b && typeof b.showInterstitial === 'function') {
      try {
        const res = await b.showInterstitial(placement);
        shown = !!(res && res.ok);
      } catch (e) {
        shown = false;
      }
    } else if (adTestMode) {
      shown = true;
    }

    if (shown) {
      M.matchesSinceInt = 0;
      M.lastIntAt = Date.now();
      saveMon();
      track('ad_int_show', { placement, match_num: M.matchesTotal });
    }
    return { shown, match_num: M.matchesTotal };
  }

  async function purchaseSku(sku) {
    const item = IAP_SKUS.find(x => x.sku === sku);
    const en = getLang() === 'en';
    if (!item) return { ok: false, reason: 'unknown_sku' };
    if (item.oneTime && M.ownedSkus.includes(sku)) {
      toast(en ? 'Already owned!' : 'Bạn đã sở hữu gói này!');
      return { ok: false, reason: 'already_owned' };
    }
    track('iap_view', { sku, price_usd: item.price });

    const b = bridge();
    let ok = false;
    if (b && typeof b.purchase === 'function') {
      try {
        const res = await b.purchase(sku);
        ok = !!(res && res.ok);
      } catch (e) {
        ok = false;
      }
    } else if (adTestMode) {
      ok = true;
    } else {
      toast(en ? 'In-app purchases open on Google Play Android.' : 'Mua gói xu mở trên bản Google Play Android.');
      return { ok: false, reason: 'no_bridge' };
    }

    if (!ok) return { ok: false, reason: 'cancelled' };

    if (item.coins) WALLET.coins += item.coins;
    if (item.removeAds) M.removeAds = true;
    if (item.oneTime && !M.ownedSkus.includes(sku)) M.ownedSkus.push(sku);

    let unlockedCat = null;
    if (item.unlockStar && getProg) {
      const prog = getProg();
      const target = PRE.find(p => p.id === 'sam' && !prog.ownsCat('sam'))
        || PRE.find(p => !prog.ownsCat(p.id));
      if (target) {
        WALLET.owned.push('cat:' + target.id);
        unlockedCat = target.name;
      }
    }

    saveWallet();
    saveMon();
    if (rosterRender) rosterRender();
    renderShopPackBox();
    track('iap_purchase', { sku, price_usd: item.price, coins: item.coins || 0 });
    toast(en
      ? `Purchased ${item.en}! +${item.coins || 0} coins${unlockedCat ? ` + ${unlockedCat}` : ''}`
      : `Đã mua ${item.vi}! +${item.coins || 0} xu${unlockedCat ? ` + mở ${unlockedCat}` : ''}`);
    return { ok: true, sku, coins: WALLET.coins, unlockedCat, removeAds: M.removeAds };
  }

  function renderShopPackBox() {
    const shop = $('scr-shop');
    if (!shop) return;
    let box = document.getElementById('mon-shop-box');
    if (!billingEnabled()) {
      if (box) box.hidden = true;
      return;
    }
    if (!box) {
      box = document.createElement('div');
      box.id = 'mon-shop-box';
      box.className = 'panel mon-box';
      const firstPanel = shop.querySelector('.panel');
      if (firstPanel) shop.insertBefore(box, firstPanel.nextSibling);
      else shop.appendChild(box);
    }
    box.hidden = false;
    const en = getLang() === 'en';
    box.innerHTML = `
      <b class="title" style="font-size:14px;text-transform:uppercase">${en ? 'Store Packs (Google Play)' : 'Gói Ưu Đãi (Google Play)'}</b>
      <div class="mon-grid">
        ${IAP_SKUS.map(it => {
          const owned = !!(it.oneTime && M.ownedSkus.includes(it.sku));
          return `
            <button class="mon-sku ${it.sku === 'starter_pack' ? 'feat' : ''} ${owned ? 'owned' : ''}" type="button" data-sku="${it.sku}" ${owned ? 'disabled' : ''}>
              <img src="${it.icon}" alt="" draggable="false">
              <div>
                <b>${en ? it.en : it.vi}</b>
                <small style="display:block">${en ? it.enSub : it.viSub}</small>
                <span class="mon-price">${owned ? (en ? 'Owned ✓' : 'Đã sở hữu ✓') : it.price}</span>
              </div>
            </button>`;
        }).join('')}
      </div>
    `;
    box.onclick = e => {
      const b = e.target.closest('[data-sku]');
      if (b && !b.disabled) purchaseSku(b.dataset.sku);
    };
  }

  // Register CMDS
  if (CMDS) {
    CMDS.monetize_state = {
      d: 'Xem trạng thái cầu nối Quảng cáo & Gói nạp (Android Play Store)',
      a: {},
      run: () => {
        syncDay();
        return {
          adsEnabled: adsEnabled(),
          billingEnabled: billingEnabled(),
          adTestMode,
          removeAds: M.removeAds,
          adTicketsToday: M.adTicketsToday,
          maxAdTicketsPerDay: MAX_AD_TICKETS_PER_DAY,
          matchesTotal: M.matchesTotal,
          matchesSinceInt: M.matchesSinceInt,
          ownedSkus: [...M.ownedSkus],
        };
      },
    };
    CMDS.ad_rewarded = {
      d: 'Gọi luồng xem Quảng cáo thưởng theo vị trí (revive|ticket|x2_boss|reroll)',
      a: { placement: 'revive|ticket|x2_boss|reroll' },
      run: ({ placement = 'ticket' } = {}) => showRewarded(placement),
    };
    CMDS.ad_interstitial = {
      d: 'Kiểm tra và gọi Quảng cáo xen kẽ theo luật chống làm phiền (khoá 2 trận đầu)',
      a: { placement: 'string' },
      run: ({ placement = 'regular_end' } = {}) => maybeInterstitial(placement),
    };
    CMDS.iap_buy = {
      d: 'Mua gói IAP theo mã (starter_pack|remove_ads|coins_500|coins_1500)',
      a: { sku: IAP_SKUS.map(x => x.sku).join('|') },
      run: ({ sku } = {}) => purchaseSku(sku),
    };
  }

  renderShopPackBox();

  return {
    adsEnabled,
    billingEnabled,
    canAdTicket,
    showRewarded,
    maybeInterstitial,
    purchaseSku,
    renderShopPackBox,
    get removeAds() { return M.removeAds; },
  };
}
