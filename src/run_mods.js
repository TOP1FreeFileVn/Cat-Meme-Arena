/**
 * Modifier & rule layer for special game modes (Cat Odyssey, Skill Synergy,
 * Cat Fusion, Purgatory Curses, Weekly Abyss).
 *
 * Contract: when `S.mods` is null/undefined, regular battles, `settle()`,
 * `poolWin()`, and share-code fights do not call these hooks and remain
 * bit-for-bit identical to the base simulation.
 */

export const ODYSSEY_CARDS = [
  // Group A — Universal (8 cards, any cat)
  { id: 'giant_hp', group: 'core', rarity: 'common', icon: 'assets/ui/ui_bf_hp.png', stat: '+25% HP', enStat: '+25% HP', n: 'Máu Khổng Lồ', d: '+25% máu tối đa', enN: 'Giant HP', enD: '+25% Max HP' },
  { id: 'sharp_fang', group: 'core', rarity: 'common', icon: 'assets/ui/ui_bf_fang.png', stat: '+20% ST', enStat: '+20% ATK', n: 'Nanh Sắc', d: '+20% sát thương', enN: 'Sharp Fangs', enD: '+20% Attack' },
  { id: 'wind_wheel', group: 'core', rarity: 'common', icon: 'assets/ui/ui_bf_wind.png', stat: '+18% SPD', enStat: '+18% SPD', n: 'Bánh Xe Gió', d: '+18% tốc độ chạy', enN: 'Wind Wheel', enD: '+18% Speed' },
  { id: 'rapid_cd', group: 'core', rarity: 'rare', icon: 'assets/ui/ui_bf_cd.png', stat: '-20% CD', enStat: '-20% CD', n: 'Hồi Chiêu Nhanh', d: '-20% thời gian hồi', enN: 'Rapid CD', enD: '-20% Cooldown' },
  { id: 'open_shield', group: 'core', rarity: 'common', icon: 'assets/ui/ui_bf_shield.png', stat: '+250 Giáp', enStat: '+250 Shield', n: 'Khiên Mở Màn', d: 'Giáp ảo 250 máu', enN: 'Start Shield', enD: '250 HP shield' },
  { id: 'vampiric', group: 'core', rarity: 'rare', icon: 'assets/ui/ui_bf_vamp.png', stat: '15% Hút', enStat: '15% Leech', n: 'Hút Máu', d: 'Hồi 15% sát thương', enN: 'Vampiric', enD: '15% Lifesteal' },
  { id: 'first_strike', group: 'core', rarity: 'rare', icon: 'assets/ui/ui_bf_first.png', stat: '×2 Đòn đầu', enStat: '2× First', n: 'Nhất Kích', d: 'Đòn đầu tiên ×2', enN: 'First Strike', enD: '2× first hit' },
  { id: 'iron_stance', group: 'core', rarity: 'common', icon: 'assets/ui/ui_bf_iron.png', stat: '-50% Văng', enStat: '-50% KB', n: 'Chống Văng', d: 'Giảm 50% hất văng', enN: 'Iron Stance', enD: '-50% Knockback' },

  // Group B — Skill Mutations (10 cards, dedicated mutated Style C icons)
  { id: 'dart_fan', group: 'skill', skill: 'dart', rarity: 'rare', icon: 'assets/ui/ui_mut_dart.png', stat: '×3 Tia', enStat: '×3 Fan', n: 'Mưa Phi Tiêu', d: 'Ném 3 phi tiêu quạt', enN: 'Shuriken Fan', enD: '3-way fan throw' },
  { id: 'dash_stun', group: 'skill', skill: 'dash', rarity: 'rare', icon: 'assets/ui/ui_mut_dash.png', stat: 'Choáng +CD', enStat: 'Stun -30%CD', n: 'Húc Xuyên Phá', d: 'Choáng 0,45s, -30% CD', enN: 'Breaker Dash', enD: '0.45s stun, -30% CD' },
  { id: 'roar_quake', group: 'skill', skill: 'roar', rarity: 'rare', icon: 'assets/ui/ui_mut_roar.png', stat: '+35% Tầm', enStat: '+35% Range', n: 'Gầm Chấn Động', d: '+35% tầm, +90 đập tường', enN: 'Quake Roar', enD: '+35% range, +90 slam' },
  { id: 'toxic_stack', group: 'skill', skill: 'poison', rarity: 'rare', icon: 'assets/ui/ui_mut_poison.png', stat: '×3 Độc', enStat: '3× Stack', n: 'Kịch Độc', d: 'Độc ×3 tầng + làm chậm', enN: 'Venom Stack', enD: '3× poison + slow' },
  { id: 'yarn_bounce', group: 'skill', skill: 'yarn', rarity: 'rare', icon: 'assets/ui/ui_mut_yarn.png', stat: '6 Nảy', enStat: '6 Bounces', n: 'Len Nảy Điên', d: 'Nảy 6 lần, +20%/nảy', enN: 'Hyper Yarn', enD: '6 bounces, +20% each' },
  { id: 'pounce_reset', group: 'skill', skill: 'pounce', rarity: 'rare', icon: 'assets/ui/ui_mut_pounce.png', stat: '-50% CD', enStat: '-50% CD', n: 'Vồ Liên Hoàn', d: 'Vồ trúng hồi 50% CD', enN: 'Chain Pounce', enD: 'Hit refunds 50% CD' },
  { id: 'mine_sea', group: 'skill', skill: 'mine', rarity: 'rare', icon: 'assets/ui/ui_mut_mine.png', stat: '5 Bẫy cá', enStat: '5 Mines', n: 'Biển Bẫy Cá', d: '5 bẫy, +30% tầm nổ', enN: 'Minefield', enD: '5 mines, +30% radius' },
  { id: 'combo_over', group: 'skill', skill: 'combo', rarity: 'rare', icon: 'assets/ui/ui_mut_combo.png', stat: 'Mỗi 2 đòn', enStat: 'Every 2nd', n: 'Liên Hoàn ×2', d: 'Nổ 220% mỗi 2 va chạm', enN: 'Overdrive', enD: '220% every 2nd hit' },
  { id: 'thorns_venom', group: 'skill', skill: 'thorns', rarity: 'rare', icon: 'assets/ui/ui_mut_thorns.png', stat: '50% + Độc', enStat: '50% + Toxic', n: 'Giáp Gai Độc', d: 'Phản 50% + Độc 2s', enN: 'Venom Thorns', enD: '50% reflect + 2s toxic' },
  { id: 'lives_evo', group: 'skill', skill: 'lives', rarity: 'rare', icon: 'assets/ui/ui_mut_lives.png', stat: '45% + Buff', enStat: '45% + Buff', n: 'Chín Mạng+', d: 'Hồi 45% HP, +30% 5s', enN: 'Ascended 9', enD: '45% HP +30% 5s' },
];

export const CARD_BY_ID = Object.fromEntries(ODYSSEY_CARDS.map(c => [c.id, c]));

export const PURGATORY_CURSES = [
  { id: 'iron_hide', bonus: 0.25, icon: 'assets/ui/ui_cu_iron.png', stat: 'Địch -20% ST', enStat: '-20% Taken', n: 'Giáp Sắt', d: 'Địch nhận ít 20% ST', enN: 'Iron Hide', enD: 'Foe -20% dmg taken' },
  { id: 'hyper_foe', bonus: 0.25, icon: 'assets/ui/ui_cu_speed.png', stat: 'Địch +20% SPD', enStat: 'Foe +20% SPD', n: 'Cuồng Tốc', d: 'Địch nhanh +20%', enN: 'Hyper Foe', enD: 'Foe +20% speed' },
  { id: 'giant_foe', bonus: 0.30, icon: 'assets/ui/ui_cu_giant.png', stat: 'Địch +30% HP', enStat: 'Foe +30% HP', n: 'Khổng Lồ', d: 'Địch +30% máu', enN: 'Titan Foe', enD: 'Foe +30% HP' },
  { id: 'super_bounce', bonus: 0.30, icon: 'assets/ui/ui_cu_bounce.png', stat: '×1,8 Văng', enStat: '1.8× Bounce', n: 'Siêu Nảy', d: 'Đập tường -40 HP', enN: 'Super Bounce', enD: 'Wall slam -40 HP' },
  { id: 'meteor_rain', bonus: 0.35, icon: 'assets/ui/ui_cu_meteor.png', stat: '120 ST / 4s', enStat: '120 DMG / 4s', n: 'Thiên Thạch', d: 'Nổ 120 ST mỗi 4s', enN: 'Meteor Rain', enD: '120 dmg every 4s' },
  { id: 'no_heal', bonus: 0.25, icon: 'assets/ui/ui_cu_noheal.png', stat: '-70% Hồi', enStat: '-70% Heal', n: 'Cấm Hồi Máu', d: 'Giảm 70% hồi máu', enN: 'Healing Ban', enD: '-70% healing' },
  { id: 'glass_start', bonus: 0.30, icon: 'assets/ui/ui_cu_glass.png', stat: '80% HP đầu', enStat: '80% Start HP', n: 'Máu Mỏng', d: 'Vào trận 80% HP', enN: 'Wounded', enD: 'Start at 80% HP' },
  { id: 'foe_shield', bonus: 0.25, icon: 'assets/ui/ui_cu_shield.png', stat: 'Địch +200 Giáp', enStat: 'Foe +200 Shd', n: 'Địch Có Khiên', d: 'Địch +200 giáp ảo', enN: 'Armored Foe', enD: 'Foe +200 shield' },
];

export const CURSE_BY_ID = Object.fromEntries(PURGATORY_CURSES.map(c => [c.id, c]));

export function curseMultiplier(curseIds = []) {
  let mult = 1;
  for (const id of curseIds) mult += CURSE_BY_ID[id]?.bonus || 0;
  return +mult.toFixed(2);
}

/**
 * Compiles player cards + Purgatory curses + optional enemy modifiers into a
 * single `{ sides: [s0, s1], arena }` object ready for `newSim()`.
 */
export function compileRunMods({ playerCards = [], enemyCards = [], curses = [], extraEnemy = null } = {}) {
  const s0 = compileCardsToSideMod(playerCards);
  const s1 = compileCardsToSideMod(enemyCards);
  if (extraEnemy) {
    if (extraEnemy.hpMult) s1.hpMult *= extraEnemy.hpMult;
    if (extraEnemy.dmgMult) s1.dmgMult *= extraEnemy.dmgMult;
    if (extraEnemy.spdMult) s1.spdMult *= extraEnemy.spdMult;
  }
  const arena = defaultArenaMod();
  for (const id of curses) {
    if (id === 'iron_hide') s1.dmgTakenMult *= 0.8;
    else if (id === 'hyper_foe') { s1.spdMult *= 1.2; s1.cdMult *= 0.85; }
    else if (id === 'giant_foe') { s1.hpMult *= 1.3; s1.scale *= 1.12; }
    else if (id === 'super_bounce') { arena.kbMult *= 1.8; arena.wallSlamDmg += 40; }
    else if (id === 'meteor_rain') { arena.meteorEvery = arena.meteorEvery ? Math.max(2, arena.meteorEvery * 0.75) : 4; }
    else if (id === 'no_heal') { s0.healMult *= 0.3; }
    else if (id === 'glass_start') { s0.startHpRatio = Math.max(0.4, s0.startHpRatio * 0.8); }
    else if (id === 'foe_shield') { s1.startShield += 200; }
  }
  return { sides: [s0, s1], arena };
}

export function defaultSideMod() {
  return {
    hpMult: 1,
    dmgMult: 1,
    spdMult: 1,
    cdMult: 1,
    dmgTakenMult: 1,
    kbTakenMult: 1,
    kbDealtMult: 1,
    healMult: 1,
    scale: 1,
    startHpRatio: 1,
    startShield: 0,
    lifesteal: 0,
    firstHitMult: 1,
    dodgeBonus: 0,
    cards: [],
    mut: {},
    synergy: null,
    fusion: null,
  };
}

export function defaultArenaMod() {
  return {
    kbMult: 1,
    wallSlamDmg: 0,
    meteorEvery: 0,
    meteorDmg: 120,
    meteorR: 42,
    meteorWindup: 1.0,
    ruleId: null,
  };
}

/**
 * Compiles a list of picked Odyssey card IDs into a clean `sideMod` object.
 */
export function compileCardsToSideMod(cardIds = []) {
  const m = defaultSideMod();
  m.cards = [...cardIds];
  for (const id of cardIds) {
    if (id === 'giant_hp') m.hpMult *= 1.25;
    else if (id === 'sharp_fang') m.dmgMult *= 1.2;
    else if (id === 'wind_wheel') m.spdMult *= 1.18;
    else if (id === 'rapid_cd') m.cdMult = Math.max(0.35, m.cdMult * 0.8);
    else if (id === 'open_shield') m.startShield += 250;
    else if (id === 'vampiric') m.lifesteal = Math.min(0.6, m.lifesteal + 0.15);
    else if (id === 'first_strike') m.firstHitMult = m.firstHitMult > 1 ? m.firstHitMult + 0.6 : 2;
    else if (id === 'iron_stance') m.kbTakenMult *= 0.5;
    else if (CARD_BY_ID[id]?.group === 'skill') {
      m.mut[id] = (m.mut[id] || 0) + 1;
    }
  }
  return m;
}

export function normalizeMods(raw) {
  if (!raw) return null;
  const buildSide = src => {
    const base = src && Array.isArray(src.cards) && src.cards.length && !src._compiled
      ? Object.assign(compileCardsToSideMod(src.cards), src, { _compiled: true })
      : Object.assign(defaultSideMod(), src || {});
    base.mut = { ...(base.mut || {}) };
    if (base.cards && base.cards.length) {
      for (const id of base.cards) {
        if (CARD_BY_ID[id]?.group === 'skill' && !base.mut[id]) base.mut[id] = 1;
      }
    }
    if (base.fusion) base.fusion = { meter: 0, active: false, fired: false, ...base.fusion };
    return base;
  };
  const s0 = buildSide(raw.sides?.[0] || raw.player);
  const s1 = buildSide(raw.sides?.[1] || raw.enemy);
  const arena = Object.assign(defaultArenaMod(), raw.arena || {});
  return { sides: [s0, s1], arena, _meteorT: arena.meteorEvery > 0 ? arena.meteorEvery : 0 };
}

export function applyInitMods(S) {
  const M = S.mods;
  if (!M) return;
  for (let i = 0; i < 2; i++) {
    const f = S.f[i];
    const m = M.sides[i];
    f.mod = m;
    f._arenaKb = M.arena.kbMult;
    if (m.hpMult !== 1) {
      f.maxhp = Math.max(1, Math.round(f.maxhp * m.hpMult));
      f.hp = f.maxhp;
    }
    if (m.startHpRatio !== 1) {
      f.hp = Math.max(1, Math.round(f.maxhp * m.startHpRatio));
    }
    if (m.dmgMult !== 1) f.dmg *= m.dmgMult;
    if (m.spdMult !== 1) f.speed *= m.spdMult;
    if (m.scale !== 1) f.R *= m.scale;
    f.ashield = Math.max(0, m.startShield || 0);
    f.firstHitReady = m.firstHitMult > 1;
    f._mineDropCd = 0;
    f._roarSlam = 0;
    f._evoT = 0;
    f._pStack = 0;
  }
}

/**
 * Runs inside `hurt()` BEFORE shield/HP subtraction.
 */
export function preHurt(S, t, amt, kind, src) {
  const tm = t.mod;
  const sm = src && src.mod;
  if (tm && tm.dodgeBonus > 0 && S.r() < tm.dodgeBonus) {
    S.ev.push({ k: 'miss', t, dodge: true });
    return { skip: true, amt: 0 };
  }
  let out = amt;
  if (src && src._evoT > 0) out *= 1.3;
  if (sm && src.firstHitReady && src !== t) {
    out *= sm.firstHitMult;
    src.firstHitReady = false;
    S.ev.push({ k: 'firsthit', t: src });
  }
  if (tm && tm.dmgTakenMult !== 1) {
    out *= tm.dmgTakenMult;
  }
  return { skip: false, amt: out };
}

/**
 * Absorbs damage into virtual starting shield (`f.ashield`) before HP loss.
 */
export function absorbShield(S, t, amt) {
  if (!(t.ashield > 0) || !(amt > 0)) return amt;
  const absorbed = Math.min(t.ashield, amt);
  t.ashield -= absorbed;
  S.ev.push({ k: 'ashield', t, amt: absorbed, left: t.ashield });
  return amt - absorbed;
}

/**
 * Runs inside `hurt()` AFTER damage is dealt to `t`.
 */
export function postHurt(S, t, amt, kind, src, hurtFn, CONTACT) {
  if (!(amt > 0)) return;
  const sm = src && src.mod;
  const tm = t && t.mod;
  if (sm && sm.lifesteal > 0 && src !== t && src.hp > 0) {
    const heal = amt * sm.lifesteal * (sm.healMult ?? 1);
    if (heal > 0) {
      src.hp = Math.min(src.maxhp, src.hp + heal);
      S.ev.push({ k: 'lifesteal', t: src, amt: heal });
    }
  }
  // Skill mutation: Venom Thorns (+20% extra reflect + 2s poison)
  if (tm && tm.mut.thorns_venom && t.has('thorns') && src && src !== t && CONTACT && CONTACT.has(kind)) {
    if (hurtFn) hurtFn(S, src, amt * 0.2, 'thorns', t);
    src.poison = Math.max(src.poison, 2);
    src.pdps = Math.max(src.pdps, t.dmg * 0.18);
  }
  // Skill mutation: Minefield (drop an extra fish mine when hit, 1.2s ICD)
  if (tm && tm.mut.mine_sea && t.has('mine') && t.hp > 0 && !(t._mineDropCd > 0)) {
    t._mineDropCd = 1.2;
    const mines = S.zones.filter(z => z.o === t && z.ty === 'mine');
    if (mines.length >= 5) mines[0].life = 0;
    S.zones.push({ x: t.x, y: t.y, r: 21, ty: 'mine', o: t, life: 7, arm: 0.45 });
    S.ev.push({ k: 'cast', t, s: 'mine' });
  }
  // Charge Fusion meter for both combatants
  for (const [fighter, rate] of [[t, 0.085], [src, 0.055]]) {
    const fu = fighter && fighter.mod && fighter.mod.fusion;
    if (fu && !fu.active && fighter.hp > 0) {
      fu.meter = Math.min(100, fu.meter + amt * rate);
      if (fu.meter >= 100) {
        fu.active = true;
        fighter.R *= 1.15;
        S.ev.push({ k: 'fusion', t: fighter, partner: fu.partner });
      }
    }
  }
}

/**
 * Skill cast mutations called right after custom skill casts inside `step()`.
 */
export function onCast(S, f, e, skill, atkFn, hurtFn, launchFn) {
  const mut = f.mod && f.mod.mut;
  if (!mut) return;
  if (skill === 'dart' && mut.dart_fan) {
    const last = S.shots[S.shots.length - 1];
    if (last && last.o === f) {
      last.mul = 0.6;
      const base = Math.atan2(last.vy, last.vx);
      const spd = Math.hypot(last.vx, last.vy);
      for (const off of [-0.24, 0.24]) {
        S.shots.push({
          x: f.x, y: f.y,
          vx: Math.cos(base + off) * spd,
          vy: Math.sin(base + off) * spd,
          o: f, life: 1.2, mul: 0.6,
        });
      }
    }
  } else if (skill === 'yarn' && mut.yarn_bounce) {
    const last = S.shots[S.shots.length - 1];
    if (last && last.o === f && last.ty === 'yarn') {
      last.b = 6;
      last.life = 5;
      last._grow = 1.2;
    }
  } else if (skill === 'mine' && mut.mine_sea) {
    const last = S.zones[S.zones.length - 1];
    if (last && last.o === f && last.ty === 'mine') last.r = 21;
  } else if (skill === 'roar' && mut.roar_quake) {
    const d = Math.hypot(e.x - f.x, e.y - f.y) || 1;
    if (d >= 190 && d < 256) {
      hurtFn(S, e, atkFn(f) * 1.3, 'roar', f);
    }
    if (d < 256 && e.hp > 0) {
      launchFn(e, (e.x - f.x) / d, (e.y - f.y) / d, 380, 0.4, 4);
      e._roarSlam = 1.2;
    }
  }
}

/**
 * Called on contact / dash / pounce / poison hits for skill mutations.
 */
export function onSkillHit(S, f, e, kind) {
  const mut = f.mod && f.mod.mut;
  if (!mut) return;
  if (kind === 'dash' && mut.dash_stun) {
    e.daze = Math.max(e.daze, 0.45);
    if (f.cd.dash > 0) f.cd.dash *= 0.7;
  }
  if (kind === 'pounce' && mut.pounce_reset) {
    if (f.cd.pounce > 0) f.cd.pounce *= 0.5;
  }
  if (kind === 'poison' && mut.toxic_stack) {
    e._pStack = Math.min(3, (e._pStack || 0) + 1);
    e.poison = 3.2;
    e.pdps = f.dmg * 0.18 * e._pStack;
    e.slow = Math.max(e.slow, 0.5);
  }
}

/**
 * Called right after Nine Lives revives `f`.
 */
export function onRevive(S, f) {
  if (f.mod && f.mod.mut.lives_evo) {
    f.hp = f.maxhp * 0.45;
    f._evoT = 5;
    f.R *= 1.15;
    S.ev.push({ k: 'lives_evo', t: f });
  }
}

/**
 * Per-tick arena & fighter modifier updates.
 */
export function stepArena(S, dt, hurtFn, K) {
  const M = S.mods;
  if (!M) return;
  const A = M.arena;

  for (const f of S.f) {
    if (f._mineDropCd > 0) f._mineDropCd -= dt;
    if (f._roarSlam > 0) f._roarSlam -= dt;
    if (f._evoT > 0) {
      f._evoT -= dt;
      if (f._evoT <= 0) f.R /= 1.15;
    }
    if (f.poison <= 0) f._pStack = 0;
  }

  // Wall slam damage (arena curse OR Quake Roar mutation)
  for (let i = S.ev.length - 1; i >= 0; i--) {
    const ev = S.ev[i];
    if (ev.k === 'slam' && !ev._modDone && ev.t && ev.t.hp > 0) {
      ev._modDone = true;
      let dmg = A.wallSlamDmg || 0;
      if (ev.t._roarSlam > 0) {
        dmg += 90;
        ev.t._roarSlam = 0;
      }
      if (dmg > 0) hurtFn(S, ev.t, dmg, 'wallslam', null);
    }
  }

  // Timed meteor zones (Meteor Rain curse)
  if (A.meteorEvery > 0) {
    M._meteorT -= dt;
    if (M._meteorT <= 0) {
      M._meteorT = A.meteorEvery;
      const pad = A.meteorR + 12;
      const mx = pad + S.r() * (K.W - pad * 2);
      const my = pad + S.r() * (K.H - pad * 2);
      S.zones.push({
        ty: 'meteor',
        x: mx,
        y: my,
        r: A.meteorR,
        o: null,
        life: A.meteorWindup,
        maxLife: A.meteorWindup,
        dmg: A.meteorDmg,
      });
      S.ev.push({ k: 'meteor_warn', x: mx, y: my, r: A.meteorR });
    }
  }
  for (const z of S.zones) {
    if (z.ty === 'meteor' && z.life <= 0 && !z._boom) {
      z._boom = true;
      S.ev.push({ k: 'meteor_boom', x: z.x, y: z.y, r: z.r });
      for (const f of S.f) {
        if (f.hp > 0 && Math.hypot(f.x - z.x, f.y - z.y) < z.r + f.R * 0.7) {
          hurtFn(S, f, z.dmg, 'meteor', null);
        }
      }
    }
  }
}

/**
 * Draws mode-specific battle overlays (Meteor warning rings & virtual shields)
 * on the shared 2D overlay canvas so they work identically in 3D and 2D `?gl=0`.
 */
export function drawOverlay(g, S, t) {
  if (!S || !S.mods) return;
  // Meteor warning zones
  for (const z of S.zones) {
    if (z.ty !== 'meteor' || z.life <= 0) continue;
    const u = 1 - Math.max(0, z.life) / (z.maxLife || 1);
    g.save();
    g.translate(z.x, z.y);
    g.fillStyle = `rgba(255,95,60,${0.14 + 0.34 * u})`;
    g.beginPath();
    g.arc(0, 0, z.r * (0.25 + 0.75 * u), 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = 'rgba(255,105,65,0.95)';
    g.lineWidth = 3;
    g.setLineDash([7, 5]);
    g.beginPath();
    g.arc(0, 0, z.r, 0, Math.PI * 2);
    g.stroke();
    // Falling meteor orb during last 35% of windup
    if (u > 0.65) {
      const drop = (1 - u) / 0.35;
      const py = -120 * drop;
      g.setLineDash([]);
      g.fillStyle = '#ffc93c';
      g.strokeStyle = '#ff4b2b';
      g.lineWidth = 3;
      g.beginPath();
      g.arc(0, py, 12, 0, Math.PI * 2);
      g.fill();
      g.stroke();
    }
    g.restore();
  }
  // Virtual opening shield bubble (`ashield > 0`)
  for (const f of S.f) {
    if (!(f.ashield > 0) || f.hp <= 0) continue;
    g.save();
    g.translate(f.x, f.y);
    g.rotate(-t * 1.4);
    g.strokeStyle = 'rgba(110,235,255,0.9)';
    g.fillStyle = 'rgba(110,235,255,0.12)';
    g.lineWidth = 3;
    g.setLineDash([12, 7]);
    g.beginPath();
    g.arc(0, 0, f.R + 7, 0, Math.PI * 2);
    g.fill();
    g.stroke();
    g.restore();
  }
}

