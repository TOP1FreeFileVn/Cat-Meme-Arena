/**
 * Lightweight zero-CDN Telemetry & KPI Analytics Bridge (docs/GDD_BENCHMARK.md §7.2).
 *
 * Tracks the 14 Soft-Launch / UA KPI events locally and forwards them to the
 * Android native Firebase Analytics bridge when wrapped (`window.CatBridge.logEvent`).
 *
 * Native Android Bridge Contract (optional):
 *   window.CatBridge.logEvent(eventName: string, params: Record<string, string|number|boolean>)
 */

const TELEM_KEY = 'cattelem_v1';
const MAX_RING = 100;

function todayKey() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function daysBetween(a, b) {
  if (!a || !b) return 0;
  const t1 = Date.parse(a + 'T00:00:00Z');
  const t2 = Date.parse(b + 'T00:00:00Z');
  if (!Number.isFinite(t1) || !Number.isFinite(t2)) return 0;
  return Math.max(0, Math.round((t2 - t1) / 86400000));
}

function loadState() {
  const today = todayKey();
  const base = {
    firstDay: today,
    lastDay: today,
    sessions: 0,
    matches: 0,
    rvOffers: 0,
    rvComplete: 0,
    intShown: 0,
    iapCount: 0,
    counts: {},
  };
  try {
    const raw = JSON.parse(localStorage.getItem(TELEM_KEY) || 'null');
    if (raw && typeof raw === 'object') {
      return Object.assign(base, raw, { counts: { ...(raw.counts || {}) } });
    }
  } catch (e) {}
  return base;
}

const STATE = loadState();
const RING = [];

function persist() {
  try { localStorage.setItem(TELEM_KEY, JSON.stringify(STATE)); } catch (e) {}
}

export function getDayN() {
  return daysBetween(STATE.firstDay, todayKey());
}

export function track(name, params = {}) {
  if (!name || typeof name !== 'string') return;
  const clean = { day_n: getDayN() };
  for (const [k, v] of Object.entries(params || {})) {
    if (v === undefined || v === null) continue;
    if (typeof v === 'number' || typeof v === 'boolean') clean[k] = v;
    else clean[k] = String(v).slice(0, 64);
  }

  STATE.lastDay = todayKey();
  STATE.counts[name] = (STATE.counts[name] || 0) + 1;
  if (name === 'ftue_first_fight_end' || name === 'match_end') STATE.matches++;
  else if (name === 'ad_rv_offer') STATE.rvOffers++;
  else if (name === 'ad_rv_complete') STATE.rvComplete++;
  else if (name === 'ad_int_show') STATE.intShown++;
  else if (name === 'iap_purchase') STATE.iapCount++;
  persist();

  RING.push({ t: Date.now(), name, params: clean });
  if (RING.length > MAX_RING) RING.shift();

  // Forward to native Android Firebase Analytics bridge if present
  try {
    if (window.CatBridge && typeof window.CatBridge.logEvent === 'function') {
      window.CatBridge.logEvent(name, clean);
    }
  } catch (e) {}
}

export function initTelemetry({ CMDS } = {}) {
  STATE.sessions = (STATE.sessions || 0) + 1;
  persist();
  track('session_start', { sessions: STATE.sessions });

  if (CMDS) {
    CMDS.telemetry_dump = {
      d: 'Xem tổng hợp sự kiện đo lường (FTUE / Retention / Ads / IAP)',
      a: {},
      run: () => ({
        dayN: getDayN(),
        firstDay: STATE.firstDay,
        sessions: STATE.sessions,
        matches: STATE.matches,
        rvOffers: STATE.rvOffers,
        rvComplete: STATE.rvComplete,
        intShown: STATE.intShown,
        iapCount: STATE.iapCount,
        counts: { ...STATE.counts },
        recent: RING.slice(-20),
      }),
    };
  }

  return { track, getDayN, state: STATE, recent: () => [...RING] };
}
