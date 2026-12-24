// Pure domain logic. No DOM, no storage — importable by both the browser and Node tests.

export const hhmmToMinutes = (s) => {
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(s).trim());
  if (!m) return null;
  return Number(m[1]) * 60 + Number(m[2]);
};

export const minutesToHHMM = (m) => {
  if (m == null || !Number.isFinite(m)) return '—';
  const n = ((Math.round(m) % 1440) + 1440) % 1440;
  return `${String(Math.floor(n / 60)).padStart(2, '0')}:${String(n % 60).padStart(2, '0')}`;
};

export const formatZAR = (cents) => {
  if (cents == null || !Number.isFinite(cents)) return '—';
  // South African retail listings use a dot decimal; formatZAR below enforces it.
  return 'R' + (cents / 100).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
};

export const isExpired = (entry, today) => !!entry.validTo && entry.validTo < today;
export const isActive = (entry, today) =>
  !isExpired(entry, today) && entry.priceCents != null && !entry.excluded;

/** Count basket lines that qualify for a multi-buy bundle. */
export const bundleCount = (entry, basketLines) => {
  if (!entry.bundle) return Infinity;
  const keys = entry.bundleQualifyingKeys || [];
  return basketLines.filter((l) => l.bundleQ === true || keys.includes(l.matchKey)).length;
};

/** Wednesday pensioners discount: 5% off at PnP and Spar (not Woolworths). */
const PENSIONER_STORES = new Set(['pnp', 'spar']);
const PENSIONER_DISCOUNT = 0.05; // 5%

/** Apply pensioner discount to a cost if enabled and the shop participates. */
function applyPensionerDiscount(costCents, store, ctx) {
  if (!ctx.pensionerWednesday || !PENSIONER_STORES.has(store)) return { costCents, discountCents: 0 };
  const discount = Math.round(costCents * PENSIONER_DISCOUNT);
  return { costCents: costCents - discount, discountCents: discount };
}

/** Decide whether a price entry may be used for a shopping line. */
export function usable(entry, line, ctx) {
  const { today, basketLines = [], hasLoyaltyCard = false, sparRewards = false } = ctx;
  if (entry.excluded) return { ok: false, reason: `Excluded — ${entry.excluded}` };
  if (isExpired(entry, today)) return { ok: false, reason: 'Expired — re-check price' };
  if (entry.priceCents == null) return { ok: false, reason: 'No base price listed' };
  if (entry.unitCents == null) return { ok: false, reason: 'No unit price (pack size unknown)' };
  if (!entry.likeForLike) return { ok: false, reason: entry.note || 'Not like-for-like' };
  if (entry.loyalty && entry.store === 'pnp' && !hasLoyaltyCard) return { ok: false, reason: 'Smart Shopper card required' };
  if (entry.loyalty && entry.store === 'spar' && !sparRewards) return { ok: false, reason: 'SPAR Rewards card required' };
  if (entry.bundle) {
    const count = bundleCount(entry, basketLines);
    if (count < entry.bundleMinItems) {
      return { ok: false, reason: `${entry.bundle} — only ${count} of ${entry.bundleMinItems} qualifying items in basket` };
    }
  }
  const cost = lineCost(line, entry);
  if (cost == null) return { ok: false, reason: `Unit mismatch: line is ${line.unit}, price is per ${entry.packUnit}` };
  return { ok: true, reason: '' };
}

/** Cost of a shopping line using a price entry. Returns cents, or null when units cannot be compared. */
export function lineCost(line, entry) {
  if (line.qty == null) return null;
  const q = Number(line.qty);
  if (!Number.isFinite(q) || q <= 0) return null;
  const weightLike = (u) => u === 'kg' || u === 'g';
  const volumeLike = (u) => u === 'L' || u === 'ml';
  if (weightLike(line.unit) && entry.packUnit === 'kg' && entry.unitCents != null) {
    return Math.round((line.unit === 'g' ? q / 1000 : q) * entry.unitCents);
  }
  if (volumeLike(line.unit) && entry.packUnit === 'L' && entry.unitCents != null) {
    return Math.round((line.unit === 'ml' ? q / 1000 : q) * entry.unitCents);
  }
  if (line.unit === entry.packUnit && entry.packQty > 0) {
    return Math.round((q / entry.packQty) * entry.priceCents);
  }
  return null;
}

/** Compare the three shops for one line. Never guesses a missing shop. */
export function compareLine(line, entries, ctx) {
  if (line.qty == null) {
    const reason = line.dietClearancePending ? 'Dietary clearance pending — no quantity yet'
      : line.preparationPending ? 'Preparation pending — no quantity yet'
      : 'Recipe pending — no quantity yet';
    return { status: 'no-price', options: [], reasons: [reason] };
  }
  if (!line.matchKey) return { status: 'no-price', options: [], reasons: ['No verified product match'] };
  const candidates = entries.filter((e) => e.matchKey === line.matchKey);
  const reasons = [];
  const perStore = new Map();
  for (const e of candidates) {
    const u = usable(e, line, ctx);
    if (!u.ok) { reasons.push(`${e.store}: ${u.reason}`); continue; }
    const prev = perStore.get(e.store);
    const rawCost = lineCost(line, e);
    const { costCents, discountCents } = applyPensionerDiscount(rawCost, e.store, ctx);
    if (!prev || e.unitCents < prev.unitCents) {
      perStore.set(e.store, { entry: e, costCents, discountCents, rawCostCents: rawCost });
    }
  }
  const options = [...perStore.values()].sort((a, b) => a.costCents - b.costCents);
  if (options.length === 0) {
    return { status: 'no-price', options: [], reasons };
  }
  if (options.length === 1) {
    return { status: 'single', options, reasons, selected: options[0], savingCents: 0,
      label: 'Single source — insufficient data to compare' };
  }
  const dearest = options[options.length - 1];
  return {
    status: 'compared', options, reasons, selected: options[0],
    savingCents: Math.max(0, dearest.costCents - options[0].costCents),
    label: `Cheapest verified: ${options[0].entry.store}`,
  };
}

/** Whole-basket optimisation. Returns a partial total — never a final one when gaps remain. */
export function optimiseBasket(lines, entries, ctx) {
  const rows = lines.map((line) => ({ line, ...compareLine(line, entries, ctx) }));
  const priced = rows.filter((r) => r.selected);
  const totalCents = priced.reduce((sum, r) => sum + r.selected.costCents, 0);
  const discountCents = priced.reduce((sum, r) => sum + (r.selected.discountCents || 0), 0);
  const split = {};
  for (const r of priced) {
    const s = r.selected.entry.store;
    (split[s] ||= []).push({ line: r.line, costCents: r.selected.costCents, product: r.selected.entry.product });
  }
  const missing = rows.filter((r) => !r.selected).map((r) => r.line);
  return {
    rows, totalCents, discountCents, missing, split,
    pricedCount: priced.length,
    totalCount: lines.length,
    coverage: lines.length ? priced.length / lines.length : 0,
    complete: missing.length === 0,
  };
}

export const mergeLines = (lines) => {
  const map = new Map();
  for (const l of lines) {
    const key = `${l.name.trim().toLowerCase()}|${l.unit}`;
    const prev = map.get(key);
    if (prev) {
      // A held duplicate stays pending; adding null as zero would invent a quantity.
      if (prev.qty == null || l.qty == null) prev.qty = null;
      else prev.qty = Number(prev.qty) + Number(l.qty);
    } else map.set(key, { ...l });
  }
  return [...map.values()];
};

export const scaleQty = (qty, fromGuests, toGuests) => {
  if (qty == null) return null;
  const n = Number(qty);
  if (!Number.isFinite(n)) return null;
  return Math.round((n * toGuests / fromGuests) * 1000) / 1000;
};

/**
 * Backward resource-constrained cooking schedule.
 *
 * Plans every day-of step backward from the serve time so food is ready exactly
 * on time. The cook is modelled as a capacity-1 resource (one pair of hands):
 * hands-on tasks are serialised so the cook is never asked to do two things at
 * once, while passive tasks (oven roasting, resting) overlap with active work.
 *
 * Resources & capacities:
 *   COOK (virtual)     1  — every hands-on step occupies the cook
 *   OVEN               2  — two shelves
 *   STOVETOP           2  — two burners (grill pan counts as a burner)
 *   FRIDGE/FREEZER     ∞
 *   COUNTER (passive)  ∞
 *
 * Steps with phase: 'prep' are make-ahead (day before) and returned separately.
 */
const RESOURCE_CAP = {
  COOK: 1, OVEN: 2, STOVETOP: 2,
  FRIDGE: Infinity, FREEZER: Infinity, COOLER: Infinity, COUNTER: Infinity,
};

function resourcesFor(s) {
  const res = [];
  if (s.handsOn) res.push('COOK');
  const cap = RESOURCE_CAP[s.resource];
  if (Number.isFinite(cap) && cap < Infinity) res.push(s.resource);
  return res;
}

/** Max concurrent busy intervals on a resource during [start, end). */
function maxConcurrent(intervals, start, end) {
  const pts = [];
  for (const iv of intervals) {
    if (iv.start < end && iv.end > start) {
      pts.push([iv.start, 1]);
      pts.push([iv.end, -1]);
    }
  }
  // -1 (end) sorts before +1 (start) at the same point so touching intervals
  // don't count as overlapping.
  pts.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  let cur = 0, mx = 0;
  for (const [, d] of pts) { cur += d; mx = Math.max(mx, cur); }
  return mx;
}

/** Latest finish ≤ desiredFinish where [finish-dur, finish] fits the resource,
 *  and start ≥ minStart (dependency lower bound). */
function latestFeasibleFinish(desiredFinish, dur, intervals, cap, minStart = 0) {
  let finish = desiredFinish;
  for (let iter = 0; iter <= intervals.length + 2; iter++) {
    const start = finish - dur;
    if (start < minStart) {
      // Can't go earlier — clamp to minStart and check if it fits there.
      const clampedFinish = minStart + dur;
      if (maxConcurrent(intervals, minStart, clampedFinish) < cap) return clampedFinish;
      // Doesn't fit at minStart either — return it; the conflict detector will report it.
      return clampedFinish;
    }
    if (maxConcurrent(intervals, start, finish) < cap) return finish;
    // Push earlier — to the start of the earliest conflicting interval.
    const conflict = intervals
      .filter((iv) => iv.start < finish && iv.end > start)
      .sort((a, b) => a.start - b.start)[0];
    if (!conflict) return finish;
    finish = conflict.start;
  }
  return finish;
}

export function schedule(dishes, serveMinutes = 780, opts = {}) {
  const all = dishes.flatMap((d) => d.steps.map((s) => ({ ...s, dish: d.title })));

  // Iterative scheduling: the first pass may run past the serve time because
  // the COOK serialization repair pushes overlapping hands-on tasks later.
  // If so, reduce the effective serve time (pushing all latestStart values
  // earlier in the backward pass) and retry. The real serve time is kept
  // for display; the cooking simply starts earlier.
  let effectiveServe = serveMinutes;
  for (let attempt = 0; attempt < 10; attempt++) {
    const result = scheduleOnce(all, effectiveServe);
    const lastEnd = result.itinerary.length
      ? Math.max(...result.itinerary.map((s) => s.end)) : serveMinutes;
    if (lastEnd <= serveMinutes || attempt === 9) {
      result.serveMinutes = serveMinutes;
      result.cookingStart = result.itinerary.length
        ? Math.min(...result.itinerary.map((s) => s.start)) : serveMinutes;
      result.freeMinutes = Math.max(0, serveMinutes - lastEnd);
      // Recompute warnings against the real serve time.
      result.warnings = result.warnings.filter((w) => !/after the target serve time/.test(w));
      if (lastEnd > serveMinutes)
        result.warnings.push(`Some steps finish ${lastEnd - serveMinutes} min after the target serve time — start earlier or shorten steps.`);
      return result;
    }
    // Push earlier by the overrun + 5 min buffer.
    effectiveServe = effectiveServe - Math.max(lastEnd - serveMinutes + 5, 10);
  }
  return scheduleOnce(all, serveMinutes);
}

function scheduleOnce(all, serveMinutes) {
  const byId = new Map(all.map((s) => [s.id, s]));

  // Split make-ahead (prep) from cook-on-the-day (day).
  const prep = all.filter((s) => s.phase === 'prep');
  const day = all.filter((s) => s.phase !== 'prep');

  const untimed = day.filter((s) => !(Number(s.durationMin) > 0));
  const timed = day.filter((s) => Number(s.durationMin) > 0);
  const timedIds = new Set(timed.map((s) => s.id));

  const depsOf = (s) => (s.deps || []).filter((d) => timedIds.has(d));
  const successors = new Map(timed.map((s) => [s.id, []]));
  for (const s of timed) for (const d of depsOf(s)) (successors.get(d) || []).push(s.id);

  // Topological order (Kahn); cycles are reported rather than guessed around.
  const indeg = new Map(timed.map((s) => [s.id, depsOf(s).length]));
  const queue = timed.filter((s) => indeg.get(s.id) === 0).map((s) => s.id);
  const order = [];
  while (queue.length) {
    const id = queue.shift();
    order.push(id);
    for (const nxt of successors.get(id) || []) {
      indeg.set(nxt, indeg.get(nxt) - 1);
      if (indeg.get(nxt) === 0) queue.push(nxt);
    }
  }
  const cyclic = timed.length !== order.length;

  // Backward pass: latest finish = earliest of successors' latest start, else serve time.
  const latestStart = new Map();
  const latestFinish = new Map();
  for (const id of [...order].reverse()) {
    const s = byId.get(id);
    const succ = successors.get(id) || [];
    const lf = succ.length ? Math.min(...succ.map((n) => latestStart.get(n))) : serveMinutes;
    latestFinish.set(id, lf);
    latestStart.set(id, lf - Number(s.durationMin));
  }

  // Backward resource-constrained scheduling.
  // Process latest-finishing first (closest to the deadline), then latest-starting.
  const sorted = [...timed].sort((a, b) =>
    latestFinish.get(b.id) - latestFinish.get(a.id) ||
    latestStart.get(b.id) - latestStart.get(a.id));

  // Forward placement: process in topological order (deps before dependents)
  // so we know each dependency's ACTUAL end time. Place each task as late as
  // possible (≤ latestStart from the backward pass) for food quality, but
  // when resources conflict, push earlier using the real dep end — not a
  // conservative backward-pass estimate that creates artificial conflicts.
  const busy = {};                       // resource -> [{start, end}]
  const endById = new Map();
  const scheduled = [];

  for (const id of order) {
    const s = byId.get(id);
    const dur = Number(s.durationMin);
    const res = resourcesFor(s);

    // Actual dependency end times (deps are already placed).
    const depEnds = depsOf(s).map((d) => endById.get(d) ?? 0);
    const depLB = depEnds.length ? Math.max(...depEnds) : 0;

    // Target finish = latestStart + dur (as late as possible for freshness).
    const targetFinish = (latestStart.get(id) ?? serveMinutes) + dur;

    // Find the latest finish ≤ targetFinish that fits ALL resources,
    // with start ≥ depLB (actual dep end).
    let finish = targetFinish;
    let prev;
    do {
      prev = finish;
      for (const r of res) {
        const f = latestFeasibleFinish(finish, dur, busy[r] || [], RESOURCE_CAP[r], depLB);
        finish = Math.min(finish, f);
      }
    } while (finish < prev);

    const start = finish - dur;

    // Record.
    for (const r of res) (busy[r] = busy[r] || []).push({ start, end: finish });
    endById.set(id, finish);
    scheduled.push({ ...s, start, end: finish, handsOn: !!s.handsOn });
  }

  scheduled.sort((a, b) => a.start - b.start || a.id.localeCompare(b.id));

  // COOK serialization repair: walk forward through hands-on tasks and push
  // any that overlap their predecessor to start right after it ends. This
  // guarantees the cook (capacity 1) is never double-booked. If pushing a
  // task later makes it finish after serve, that shows as "running late"
  // rather than a conflict — which is actionable for the cook.
  const cookTasks = scheduled.filter((s) => s.handsOn).sort((a, b) => a.start - b.start);
  for (let i = 1; i < cookTasks.length; i++) {
    const prev = cookTasks[i - 1];
    const curr = cookTasks[i];
    if (curr.start < prev.end) {
      const newStart = prev.end;
      const dur = curr.end - curr.start;
      const newEnd = newStart + dur;
      // Update the task in the scheduled array.
      const idx = scheduled.findIndex((s) => s.id === curr.id);
      scheduled[idx] = { ...scheduled[idx], start: newStart, end: newEnd };
      cookTasks[i] = scheduled[idx];
      // Update endById for dependents.
      endById.set(curr.id, newEnd);
    }
  }
  scheduled.sort((a, b) => a.start - b.start || a.id.localeCompare(b.id));

  // Detect any residual conflicts (COOK conflicts should now be resolved).
  const conflicts = [];
  for (let i = 0; i < scheduled.length; i++)
    for (let j = i + 1; j < scheduled.length; j++) {
      const a = scheduled[i], b = scheduled[j];
      if (a.start >= b.end || b.start >= a.end) continue;
      if (a.handsOn && b.handsOn) // cook clash
        conflicts.push({ a: a.title, b: b.title, resource: 'COOK',
          overlapMinutes: Math.min(a.end, b.end) - Math.max(a.start, b.start) });
      else if (a.resource === b.resource && Number.isFinite(RESOURCE_CAP[a.resource])) {
        const cap = RESOURCE_CAP[a.resource];
        if (maxConcurrent([...(busy[a.resource] || [])], Math.max(a.start, b.start), Math.min(a.end, b.end)) > cap)
          conflicts.push({ a: a.title, b: b.title, resource: a.resource,
            overlapMinutes: Math.min(a.end, b.end) - Math.max(a.start, b.start) });
      }
    }

  // Cook busy / free windows.
  const cookBusy = scheduled
    .filter((s) => s.handsOn)
    .sort((a, b) => a.start - b.start)
    .map((s) => ({ start: s.start, end: s.end, title: s.title }));

  const cookingStart = scheduled.length ? Math.min(...scheduled.map((s) => s.start)) : serveMinutes;
  const cookFree = [];
  let cursor = cookingStart;
  for (const b of cookBusy) {
    if (b.start > cursor) cookFree.push({ start: cursor, end: b.start });
    cursor = Math.max(cursor, b.end);
  }
  if (cursor < serveMinutes) cookFree.push({ start: cursor, end: serveMinutes });
  const freeMinutes = cookFree.reduce((sum, f) => sum + (f.end - f.start), 0);

  const handsOnMin = scheduled.filter((s) => s.handsOn).reduce((sum, s) => sum + (s.end - s.start), 0);

  // Oven temperature schedule — when to preheat and when to change temperature.
  // Groups oven steps by their time windows and emits temperature change points.
  const ovenSteps = scheduled.filter((s) => s.resource === 'OVEN' && s.temp != null)
    .sort((a, b) => a.start - b.start);
  const ovenSchedule = [];
  for (const s of ovenSteps) {
    const last = ovenSchedule[ovenSchedule.length - 1];
    if (!last || last.temp !== s.temp) {
      ovenSchedule.push({ time: s.start, temp: s.temp, action: last ? 'change' : 'preheat',
        note: `${last ? 'Change oven to' : 'Preheat oven to'} ${s.temp} \u00b0C` });
    }
  }

  const warnings = [];
  for (const s of untimed) warnings.push(`"${s.title}" needs a duration before it can be scheduled.`);
  if (cyclic) warnings.push('A dependency cycle was found — check step dependencies.');
  if (scheduled.some((s) => s.end > serveMinutes)) warnings.push('Some steps finish after the target serve time.');
  for (const c of conflicts) warnings.push(`${c.resource} conflict: ${c.a} vs ${c.b} (${c.overlapMinutes} min).`);
  // Oven temperature mismatch warning when two overlapping oven steps need different temps.
  for (let i = 0; i < ovenSteps.length; i++)
    for (let j = i + 1; j < ovenSteps.length; j++) {
      const a = ovenSteps[i], b = ovenSteps[j];
      if (a.start < b.end && b.start < a.end && a.temp !== b.temp) {
        const lo = Math.min(a.temp, b.temp), hi = Math.max(a.temp, b.temp);
        warnings.push(`Oven temp clash: ${a.title} (${a.temp}\u00b0C) overlaps ${b.title} (${b.temp}\u00b0C) \u2014 ${hi - lo}\u00b0C apart.`);
      }
    }

  return {
    itinerary: scheduled,
    prep,
    conflicts,
    warnings,
    untimed,
    serveMinutes,
    cookingStart,
    cookBusy,
    cookFree,
    freeMinutes,
    handsOnMin,
    ovenSchedule,
  };
}

/**
 * Generate an iCalendar (.ics) file from a schedule.
 * Each itinerary step becomes a VEVENT with a VALARM 5 minutes before.
 * @param {object} result - return value of schedule()
 * @param {string} dateStr - YYYY-MM-DD for the cooking day
 * @returns {string} iCalendar text
 */
export function toICS(result, dateStr = '2026-12-25') {
  const [yy, mm, dd] = dateStr.split('-').map(Number);
  const pad = (n) => String(n).padStart(2, '0');
  const toDT = (mins) => {
    const h = Math.floor(((mins % 1440) + 1440) % 1440 / 60);
    const m = Math.floor(((mins % 1440) + 1440) % 1440 % 60);
    return `${yy}${pad(mm)}${pad(dd)}T${pad(h)}${pad(m)}00`;
  };
  const stamp = `${yy}${pad(mm)}${pad(dd)}T000000`;

  let lines = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Christmas Lunch Buffet//Cooking Itinerary//EN',
    'CALSCALE:GREGORIAN',
    `X-WR-CALNAME:Christmas Lunch ${dateStr}`,
  ];

  // Serve event
  const serveEnd = result.serveMinutes + 60;
  lines.push('BEGIN:VEVENT');
  lines.push(`UID:serve-${dateStr}@christmas-lunch`);
  lines.push(`DTSTAMP:${stamp}`);
  lines.push(`DTSTART:${toDT(result.serveMinutes)}`);
  lines.push(`DTEND:${toDT(serveEnd)}`);
  lines.push('SUMMARY:🍽 Serve lunch');
  lines.push('DESCRIPTION:Lunch is served!');
  lines.push('BEGIN:VALARM');
  lines.push('TRIGGER:-PT5M');
  lines.push('ACTION:DISPLAY');
  lines.push('DESCRIPTION:5 minutes until lunch is served');
  lines.push('END:VALARM');
  lines.push('END:VEVENT');

  // Oven temperature events
  for (const o of result.ovenSchedule || []) {
    lines.push('BEGIN:VEVENT');
    lines.push(`UID:oven-${o.time}-${dateStr}@christmas-lunch`);
    lines.push(`DTSTAMP:${stamp}`);
    lines.push(`DTSTART:${toDT(o.time)}`);
    lines.push(`DTEND:${toDT(o.time + 2)}`);
    lines.push(`SUMMARY:🔥 ${o.note}`);
    lines.push('BEGIN:VALARM');
    lines.push('TRIGGER:-PT2M');
    lines.push('ACTION:DISPLAY');
    lines.push(`DESCRIPTION:${o.note}`);
    lines.push('END:VALARM');
    lines.push('END:VEVENT');
  }

  // Step events
  for (const s of result.itinerary) {
    const icon = s.handsOn ? '👨‍🍳' : '⏳';
    lines.push('BEGIN:VEVENT');
    lines.push(`UID:${s.id}-${dateStr}@christmas-lunch`);
    lines.push(`DTSTAMP:${stamp}`);
    lines.push(`DTSTART:${toDT(s.start)}`);
    lines.push(`DTEND:${toDT(s.end)}`);
    lines.push(`SUMMARY:${icon} ${s.title}`);
    const desc = `${s.dish} | ${s.handsOn ? 'hands-on' : 'unattended'} | ${s.resource}${s.temp ? ' @ ' + s.temp + '\u00b0C' : ''} | ${s.durationMin} min`;
    lines.push(`DESCRIPTION:${desc.replace(/\n/g, '\\n')}`);
    // Alarm 5 min before each step
    lines.push('BEGIN:VALARM');
    lines.push('TRIGGER:-PT5M');
    lines.push('ACTION:DISPLAY');
    lines.push(`DESCRIPTION:In 5 min: ${s.title}`);
    lines.push('END:VALARM');
    lines.push('END:VEVENT');
  }

  lines.push('END:VCALENDAR');
  return lines.join('\r\n');
}

