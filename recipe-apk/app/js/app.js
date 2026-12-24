import * as D from './data.js';
import * as E from './engine.js';
import * as S from './store.js';
import * as R from './repository.js';

let state = S.load(D.SHOPPING_LINES);
let tab = 'home';
let cookIndex = 0;
let costView = 'split';
let singleShop = 'pnp';
let shopGroup = 'category';
let timers = state.timers || (state.timers = []);
let timerSeq = Math.max(0, ...timers.map((t) => Number(t.requestCode) || 0));
let timerClock = null;
let wakeLock = null;
let voiceRecognition = null;
let voiceListening = false;

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const storeName = (id) => D.STORES.find((s) => s.id === id)?.name || id;
const shortName = (id) => D.STORES.find((s) => s.id === id)?.short || id;

// Optional native Android bridge. Every call is a no-op in a normal browser.
// The injected object is provided by android/app/src/main/java/.../WebAppInterface.kt.
function native(name, ...args) {
  const a = globalThis.Android;
  try { return typeof a?.[name] === 'function' ? a[name](...args) : null; } catch { return null; }
}
function saveTimers() { state.timers = timers; S.save(state); }

function toast(msg) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(t._t);
  t._t = setTimeout(() => t.classList.remove('show'), 2600);
}

function openModal(title, html, onMount) {
  $('#modal-title').textContent = title;
  $('#modal-body').innerHTML = html;
  $('#modal-back').hidden = false;
  if (onMount) onMount($('#modal-body'));
}
function closeModal() { $('#modal-back').hidden = true; }

const isPendingLine = (l) => l.qty == null;
const heldStatus = (l) => l.dietClearancePending ? 'Dietary clearance pending'
  : l.clearancePending ? 'Host A clearance pending'
  : l.preparationPending ? 'Preparation pending'
  : isPendingLine(l) ? 'recipe pending' : null;
const isHeldLine = (l) => heldStatus(l) !== null;
const scaledQty = (l) => isPendingLine(l) ? null : E.scaleQty(l.qty, 10, state.guestCount);
const qtyText = (l) => {
  const status = heldStatus(l);
  if (isPendingLine(l)) return status || 'recipe pending';
  return `${scaledQty(l)} ${esc(l.unit)}${l.clearancePending ? ' · clearance pending' : ''}${l.dietClearancePending ? ' · dietary clearance pending' : ''}`;
};
const qtyValue = (l) => isPendingLine(l) ? (heldStatus(l) || 'recipe pending') : scaledQty(l);
const placeholdersHtml = () => D.MENU_PLACEHOLDERS.map((x) => `<li><strong>${esc(x.title)}</strong><span>${x.status ? `<em>${esc(x.status)}</em> — ` : ''}${esc(x.detail)}</span></li>`).join('');
// Basket lines carry the scaled quantity so costs follow the portion count.
const basketLines = () => state.lines.map((l) => ({ ...l, qty: scaledQty(l) }));
function ctx() {
  return { today: state.today, basketLines: basketLines(), hasLoyaltyCard: state.hasLoyaltyCard, sparRewards: state.sparRewards, pensionerWednesday: state.pensionerWednesday };
}
const allPrices = () => [...D.PRICE_ENTRIES, ...state.customPrices];
const basket = () => E.optimiseBasket(basketLines(), allPrices(), ctx());

function dishes() {
  return D.DISHES.map((d) => ({
    ...d,
    steps: d.steps.map((s) => ({ ...s, durationMin: state.durations[s.id] ?? s.durationMin })),
  }));
}
function allSteps() { return dishes().flatMap((d) => d.steps.map((s) => ({ ...s, dish: d.title }))); }

/** Cooking-day steps in chronological order (from the backward-planned engine). */
function timelineSteps() {
  const serve = state.serveTime ?? 780;
  const r = E.schedule(dishes(), serve);
  // Attach the dish title and recipe method to each itinerary step.
  const byId = new Map(allSteps().map((s) => [s.id, s]));
  return r.itinerary.map((s) => {
    const base = byId.get(s.id);
    const recipeId = D.STEP_RECIPE_MAP[s.id];
    const recipe = recipeId ? D.RECIPES.find((x) => x.id === recipeId) : null;
    return { ...s, dish: base?.dish || '', recipe };
  });
}

/** Minutes-since-midnight for "now" on the cooking day, or null if not today. */
function nowMinutes() {
  if (state.today !== '2026-12-25') return null;
  const d = new Date();
  return d.getHours() * 60 + d.getMinutes();
}

let runClock = null;
function ensureRunClock() {
  if (runClock) return;
  runClock = setInterval(() => { if (tab === 'run') { updateNowMarker(); updateLiveStatus(); } }, 30000);
}

/** Compute live ahead/behind status based on steps done vs the planned timeline. */
function liveStatus() {
  if (!state.cookStartedAt) return null;
  const elapsed = Math.round((Date.now() - state.cookStartedAt) / 60000); // minutes since Start
  const steps = timelineSteps();
  // Find the latest done step's planned end time.
  const doneSteps = steps.filter((s) => state.stepsDone[s.id]);
  if (!doneSteps.length) {
    // Nothing done yet — compare elapsed to the first step's planned duration.
    const first = steps[0];
    if (!first) return null;
    const delta = elapsed - (first.end - first.start);
    return { elapsed, delta, msg: delta > 2 ? `${delta} min behind on the first step` : delta < -2 ? `${-delta} min ahead` : 'on track' };
  }
  const lastDone = doneSteps[doneSteps.length - 1];
  const plannedEnd = lastDone.end;
  const cookingStart = steps[0]?.start ?? 0;
  const plannedElapsed = plannedEnd - cookingStart;
  const delta = elapsed - plannedElapsed;
  const remaining = steps.filter((s) => !state.stepsDone[s.id]);
  const nextStep = remaining[0];
  return { elapsed, delta, plannedEnd, nextStep, msg:
    delta > 2 ? `${delta} min behind — ${nextStep ? `"${nextStep.title}" should have started` : 'all done'}` :
    delta < -2 ? `${-delta} min ahead — relax` :
    'on track' };
}

function updateLiveStatus() {
  const el = $('#live-status');
  if (!el) return;
  const ls = liveStatus();
  if (!ls) { el.hidden = true; return; }
  el.hidden = false;
  const cls = ls.delta > 2 ? 'warn' : ls.delta < -2 ? 'info' : 'info';
  el.className = `banner ${cls}`;
  el.innerHTML = `<strong>Live: ${ls.msg}.</strong> ${ls.elapsed} min since you started cooking.`;
}

/* ---------------- GANTT CHART (multi-lane timeline) ---------------- */
function ganttSvg(r) {
  const steps = r.itinerary;
  if (!steps.length) return '';
  const start = r.cookingStart;
  const end = r.serveMinutes;
  const span = end - start;
  if (span <= 0) return '';

  const LANES = [
    { id: 'OVEN', label: 'Oven', cap: 2 },
    { id: 'STOVETOP', label: 'Stove', cap: 2 },
    { id: 'COOK', label: 'Cook', cap: 1 },
  ];

  // Assign each step to a lane slot.
  const slots = { OVEN: [], STOVETOP: [], COOK: [] };
  for (const s of steps) {
    const lane = s.handsOn ? 'COOK' : s.resource;
    const key = LANES.some((l) => l.id === lane) ? lane : null;
    if (!key) continue;
    // Find a free slot (no overlap).
    const arr = slots[key];
    let slotIdx = 0;
    for (let i = 0; i < arr.length + 1; i++) {
      const conflicts = arr.filter((b) => b.slot === i && b.start < s.end && b.end > s.start);
      if (!conflicts.length) { slotIdx = i; break; }
    }
    arr.push({ id: s.id, title: s.title, start: s.start, end: s.end, slot: slotIdx, handsOn: s.handsOn, temp: s.temp });
  }

  const W = 680, H = 170;
  const padL = 52, padR = 8, padT = 18;
  const chartW = W - padL - padR;
  const x = (m) => padL + ((m - start) / span) * chartW;
  const laneH = 36;
  const laneGap = 8;

  let svg = `<svg class="gantt" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Multi-lane cooking timeline">`;

  // Time axis ticks every 30 min.
  for (let m = Math.ceil(start / 30) * 30; m <= end; m += 30) {
    const xx = x(m);
    svg += `<line x1="${xx}" y1="${padT}" x2="${xx}" y2="${H - 18}" stroke="var(--line)" stroke-width="0.5"/>`;
    svg += `<text x="${xx}" y="${H - 5}" font-size="9" fill="var(--muted)" text-anchor="middle">${E.minutesToHHMM(m)}</text>`;
  }

  // Lanes.
  let yOff = padT;
  for (const lane of LANES) {
    const blocks = slots[lane.id];
    const maxSlot = blocks.length ? Math.max(...blocks.map((b) => b.slot)) : 0;
    const laneTop = yOff;
    const laneBot = yOff + laneH + maxSlot * (laneH / Math.max(lane.cap, maxSlot + 1));

    // Lane label and background.
    svg += `<text x="6" y="${laneTop + 14}" font-size="10" font-weight="700" fill="var(--green)">${lane.label}</text>`;
    svg += `<rect x="${padL}" y="${laneTop}" width="${chartW}" height="${laneBot - laneTop}" fill="var(--soft)" rx="4" opacity="0.4"/>`;

    // Blocks.
    for (const b of blocks) {
      const bx = x(b.start);
      const bw = Math.max(2, x(b.end) - x(b.start) - 1);
      const bh = (laneBot - laneTop) / Math.max(lane.cap, maxSlot + 1) - 2;
      const by = laneTop + b.slot * (bh + 2) + 1;
      const fill = b.handsOn ? 'var(--berry)' : b.temp ? '#c47a3e' : 'var(--green2)';
      const title = `${E.minutesToHHMM(b.start)}–${E.minutesToHHMM(b.end)} ${b.title}`;
      svg += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="3" fill="${fill}" opacity="0.85"><title>${esc(title)}</title></rect>`;
    }
    yOff = laneBot + laneGap;
  }

  // Free windows as dashed gold bands on the COOK lane.
  for (const f of r.cookFree) {
    const fx = x(f.start), fw = Math.max(2, x(f.end) - x(f.start) - 1);
    svg += `<rect x="${fx}" y="${padT + 2}" width="${fw}" height="${yOff - padT - laneGap - 2}" fill="none" stroke="var(--gold)" stroke-width="1" stroke-dasharray="3,2" rx="3" opacity="0.6"><title>Free ${f.end - f.start} min</title></rect>`;
  }

  // Now marker.
  const now = nowMinutes();
  if (now != null && now >= start && now <= end) {
    const nx = x(now);
    svg += `<line x1="${nx}" y1="${padT - 4}" x2="${nx}" y2="${yOff}" stroke="var(--bad)" stroke-width="1.5"/>`;
    svg += `<circle cx="${nx}" cy="${padT - 4}" r="3" fill="var(--bad)"><title>Now: ${E.minutesToHHMM(now)}</title></circle>`;
  }

  // Serve line.
  const sx = x(end);
  svg += `<line x1="${sx}" y1="${padT - 6}" x2="${sx}" y2="${yOff}" stroke="var(--gold)" stroke-width="2"/>`;
  svg += `<text x="${sx}" y="${padT - 8}" font-size="8" fill="var(--gold)" text-anchor="middle">SERVE</text>`;

  svg += '</svg>';
  return svg;
}
function updateNowMarker() {
  const now = nowMinutes();
  $$('.tl-now').forEach((el) => el.classList.remove('tl-now'));
  if (now == null) return;
  // Highlight the step that is currently in progress, or the next one if in a gap.
  const el = $(`[data-now-step]`);
  if (!el) return;
  // Find the right step by scanning all data-start / data-end attributes.
  for (const li of $$('.tl-task')) {
    const start = Number(li.dataset.start);
    const end = Number(li.dataset.end);
    if (now >= start && now < end) { li.classList.add('tl-now'); return; }
  }
  // Not in a task — highlight the next upcoming one.
  for (const li of $$('.tl-task')) {
    if (Number(li.dataset.start) > now) { li.classList.add('tl-now'); return; }
  }
}

function applyTheme() {
  const t = state.theme;
  document.body.dataset.theme = t === 'auto'
    ? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
    : t;
  const scale = Math.max(100, Math.min(150, Number(state.textScale) || 100));
  document.body.style.zoom = String(scale / 100);
  document.body.classList.toggle('high-contrast', !!state.highContrast);
  native('setTextZoom', scale);
}

function renderHeader() {
  const b = basket();
  $('#status-pill').textContent = `${state.guestCount} at the table · ${Math.round(b.coverage * 100)}% priced`;
  const gd = $('#guest-display');
  if (gd) gd.textContent = `${state.guestCount} ${state.guestCount === 1 ? 'guest' : 'guests'}`;
  const sub = document.querySelector('.topbar .sub');
  if (sub) sub.textContent = `Port Alfred · ${state.guestCount} at the table · alcohol-free`;
  $('#foot-meta').textContent = `Prices captured 28 Nov 2026 · viewing as ${state.today}`;
}

/* ---------------- HOME ---------------- */
function renderHome() {
  const b = basket();
  const g = state.guestCount;
  const dishes = D.RECIPES;
  const courses = {};
  for (const r of dishes) {
    const c = r.course.split(/[—(]/)[0].trim();
    (courses[c] ||= []).push(r);
  }

  const courseOrder = ['On arrival', 'First course', 'Main', 'Separate platter', 'Dessert', 'Extras sideboard'];

  const courseHtml = courseOrder.filter(c => courses[c]).map(course => {
    const items = courses[course];
    return `<div class="home-course">
      <div class="home-course-title">${esc(course)}</div>
      ${items.map(r => `
        <div class="home-dish" data-act="recipe-open" data-recipe="${esc(r.id)}">
          ${r.img ? `<img class="home-dish-img" src="img/${esc(r.img)}" alt="${esc(r.name)}" loading="lazy">` : ''}
          <div class="home-dish-name">${esc(r.name)}</div>
        </div>`).join('')}
    </div>`;
  }).join('');

  $('#view').innerHTML = `
    <div class="home-hero">
      <div class="home-hero-overlay">
        <div class="home-hero-star">✦</div>
        <h1 class="home-hero-title">Christmas Lunch</h1>
        <div class="home-hero-sub">Port Alfred · ${g} at the table</div>
        <div class="home-hero-tag">Alcohol-free grazing table</div>
      </div>
    </div>

    <div class="home-stats">
      <div class="home-stat" data-act="go-tab" data-tab="recipes">
        <div class="home-stat-num">${dishes.length}</div>
        <div class="home-stat-label">Recipes</div>
      </div>
      <div class="home-stat" data-act="go-tab" data-tab="shop">
        <div class="home-stat-num">${b.totalCount}</div>
        <div class="home-stat-label">Shopping items</div>
      </div>
      <div class="home-stat" data-act="go-tab" data-tab="cost">
        <div class="home-stat-num">${E.formatZAR(b.totalCents)}</div>
        <div class="home-stat-label">Estimated cost${b.discountCents > 0 ? ' (Wed)' : ''}</div>
      </div>
    </div>

    <div class="home-menu">
      <div class="home-menu-header">
        <div class="home-menu-line"></div>
        <span>The Menu</span>
        <div class="home-menu-line"></div>
      </div>
      ${courseHtml}
    </div>

    <div class="home-actions">
      <button class="home-action-btn" data-act="go-tab" data-tab="run">
        <span class="home-action-icon">⏰</span>
        <span>Run sheet</span>
      </button>
      <button class="home-action-btn" data-act="go-tab" data-tab="cook">
        <span class="home-action-icon">🍳</span>
        <span>Cook mode</span>
      </button>
      <button class="home-action-btn" data-act="go-tab" data-tab="shop">
        <span class="home-action-icon">🛒</span>
        <span>Shopping</span>
      </button>
      <button class="home-action-btn" data-act="go-tab" data-tab="cost">
        <span class="home-action-icon">💰</span>
        <span>Cost &amp; route</span>
      </button>
    </div>

    <div class="home-footer-note">
      ${g !== 10 ? `Scaled to ${g} ${g === 1 ? 'guest' : 'guests'} · ` : ''}Alcohol-free · 10 place settings · Spar closed Christmas Day
    </div>`;
}

/* ---------------- RUN SHEET ---------------- */
function renderRun() {
  const serve = state.serveTime ?? 780;
  const r = E.schedule(dishes(), serve);
  const b = basket();
  const m2t = E.minutesToHHMM;

  // Oven temperature schedule lines.
  const ovenHtml = (r.ovenSchedule || []).length ? (r.ovenSchedule || []).map((o) =>
    `<li class="oven-temp"><b class="mono">${m2t(o.time)}</b> <span>${esc(o.note)}</span></li>`).join('')
    : '<li class="muted small">No oven steps.</li>';

  // --- Serve time selector ---
  const serveOpts = [660, 690, 720, 750, 780, 810, 840].map((m) =>
    `<option value="${m}"${m === serve ? ' selected' : ''}>${m2t(m)}</option>`).join('');

  // --- Day-before prep checklist ---
  const prepRows = r.prep.map((s) => `
    <li class="prep-item">
      <span class="prep-time">${s.durationMin} min</span>
      <span class="prep-title">${esc(s.title)}</span>
      <span class="prep-res ${s.handsOn ? 'active' : 'passive'}">${s.handsOn ? 'hands-on' : 'unattended'} · ${esc(s.resource)}</span>
    </li>`).join('');
  const prepMin = r.prep.reduce((a, s) => a + Number(s.durationMin), 0);

  // --- Cooking-day itinerary timeline ---
  // Merge scheduled steps and cook-free windows into one chronological list.
  const timeline = [];
  for (const s of r.itinerary) timeline.push({ kind: 'task', start: s.start, end: s.end, data: s });
  for (const f of r.cookFree) timeline.push({ kind: 'free', start: f.start, end: f.end });
  timeline.sort((a, b) => a.start - b.start);

  const tlHtml = timeline.map((t) => {
    if (t.kind === 'free') {
      const mins = t.end - t.start;
      return `<li class="tl-free">
        <b class="mono">${m2t(t.start)}–${m2t(t.end)}</b>
        <span><em>Free ${mins} min</em> — reheat the pilaf &amp; cauliflower purée (made ahead), set the table, prep platters.</span>
      </li>`;
    }
    const s = t.data;
    const done = !!state.stepsDone[s.id];
    return `<li class="tl-task ${s.handsOn ? 'tl-active' : 'tl-passive'} ${done ? 'tl-done' : ''}" data-start="${s.start}" data-end="${s.end}">
      <input type="checkbox" data-stepdone="${esc(s.id)}" ${done ? 'checked' : ''} aria-label="Mark ${esc(s.title)} as done" class="tl-check">
      <b class="mono">${m2t(s.start)}–${m2t(s.end)}</b>
      <span><strong>${esc(s.title)}</strong>
        <div class="small muted">${esc(s.dish)} · ${s.handsOn ? 'hands-on' : 'unattended'} · ${esc(s.resource)}${s.temp ? ` · ${s.temp} \u00b0C` : ''} · ${s.durationMin} min</div></span>
      <span class="tl-actions">
        <button class="btn tiny" data-act="speak-step" data-step="${esc(s.id)}" aria-label="Speak this step">🔊</button>
        <span class="tl-badge ${s.handsOn ? 'active' : 'passive'}">${s.handsOn ? 'cook' : 'auto'}</span>
      </span>
    </li>`;
  }).join('');

  // Progress bar for cooking-day steps.
  const daySteps = timeline.filter((t) => t.kind === 'task');
  const doneCount = daySteps.filter((t) => state.stepsDone[t.data.id]).length;
  const pct = daySteps.length ? Math.round((doneCount / daySteps.length) * 100) : 0;

  const runSheet = D.RUN_SHEET.map((e) => `
    <li><b>${esc(e.time)}</b><span>${esc(e.task)}</span><div class="phase">${e.phase === 'prep' ? 'make-ahead' : 'Christmas Day'}</div></li>`).join('');

  const stepRows = allSteps().map((s) => `
    <div class="step">
      ${s.img ? `<img class="step-img" src="img/${esc(s.img)}" alt="${esc(s.title)}" loading="lazy">` : ''}
      <div class="t">${esc(s.title)}</div>
      <input type="number" min="1" max="720" step="5" data-dur="${esc(s.id)}"
             value="${s.durationMin ?? ''}" placeholder="Set time" aria-label="Duration in minutes for ${esc(s.title)}">
      <div class="meta">${esc(s.dish)} · ${esc(s.resource)} · ${s.handsOn ? 'hands-on' : 'unattended'}${s.phase === 'prep' ? ' · make-ahead' : ''}
        ${s.durationMin ? `${s.durationMin} min` : '<span class="warn">needs a duration</span>'}
        ${s.note ? ` · ${esc(s.note)}` : ''}</div>
    </div>`).join('');

  const lastEnd = r.itinerary.length ? Math.max(...r.itinerary.map((s) => s.end)) : serve;
  const onTime = lastEnd <= serve;

  $('#view').innerHTML = `
    <h2 class="sec">Run sheet &amp; timeline</h2>
    <p class="lede">Every cooking step is planned backward from your serve time so lunch is ready on the dot. The cook is modelled as one pair of hands — hands-on tasks are serialised so you're never asked to do two things at once, while the oven and stove run unattended in the background.</p>
    <div class="rule"></div>

    <div class="card serve-card">
      <div class="serve-row">
        <label for="serve-time"><strong>Lunch at</strong></label>
        <select id="serve-time" data-serve="time">${serveOpts}</select>
        <span class="muted small">— recalculates</span>
        <button class="btn small" data-act="delay-10" title="Shift everything 10 min later">+10 min</button>
        <button class="btn small" data-act="export-ics" title="Export to your phone calendar">📅 Calendar</button>
        <button class="btn small" data-act="speak-itinerary" title="Read the whole itinerary out loud">🔊 Read all</button>
      </div>
      <div class="serve-row" style="margin-top:8px">
        ${state.cookStartedAt
          ? `<button class="btn small ${liveStatus()?.delta > 2 ? 'warn-btn' : 'primary'}" data-act="cook-stop">⏹ Stop tracking</button><span class="small muted">Tracking since ${new Date(state.cookStartedAt).toLocaleTimeString('en-ZA',{hour:'2-digit',minute:'2-digit'})}</span>`
          : `<button class="btn small primary" data-act="cook-start" title="Start tracking real time against the plan">▶ Start cooking</button><span class="small muted">Tracks your real progress against the plan</span>`}
      </div>
      <div class="banner info" id="live-status" hidden></div>
    </div>

    <div class="card">
      <h3>Cooking day — ready by ${m2t(serve)}</h3>
      <div class="row" style="margin-bottom:12px">
        <div class="stat"><div class="v">${m2t(r.cookingStart)}</div><div class="k">start cooking</div></div>
        <div class="stat"><div class="v">${r.handsOnMin}</div><div class="k">min hands-on</div></div>
        <div class="stat"><div class="v">${r.freeMinutes}</div><div class="k">min buffer</div></div>
        <div class="stat"><div class="v">${r.conflicts.length}</div><div class="k">conflicts</div></div>
      </div>
      ${r.conflicts.length === 0
        ? `<div class="banner info"><strong>No conflicts.</strong> The schedule below tells you exactly what to do, minute by minute, from ${m2t(r.cookingStart)} to ${m2t(serve)}.</div>`
        : `<div class="banner warn"><strong>${r.conflicts.length} conflict(s) detected.</strong> Adjust durations below.</div>`}
      <div class="progress-bar-wrap">
        <div class="progress-bar-info"><span>${doneCount} of ${daySteps.length} steps done</span><button class="btn small" data-act="go-cook" title="Step through the cooking timeline one at a time">🍳 Cook mode</button></div>
        <div class="progress-bar"><i style="width:${pct}%"></i></div>
      </div>
      <ul class="tl itinerary">${tlHtml}</ul>
      <div class="banner ${onTime ? 'info' : 'warn'}" style="margin-top:10px">
        <strong>${onTime ? `Everything is ready by ${m2t(serve)}${r.freeMinutes > 0 ? ` with ${r.freeMinutes} min to spare` : ''}` : `Running ${lastEnd - serve} min late — start earlier or shorten steps`}</strong>
      </div>
    </div>

    <div class="card">
      <h3>Resource timeline</h3>
      <p class="lede">See oven, stovetop and cook load at a glance. <b style="color:var(--berry)">Burgundy</b> = hands-on, <b style="color:var(--green2)">green</b> = unattended oven/stove, <b style="color:#c47a3e">orange</b> = oven with temp, dashed gold = free window.</p>
      <div class="gantt-wrap">${ganttSvg(r)}</div>
    </div>

    <div class="card">
      <h3>Oven temperature schedule</h3>
      <p class="lede">When to preheat and when to change the temperature. Two shelves share one temperature.</p>
      <ul class="oven-list">${ovenHtml}</ul>
    </div>

    <div class="card">
      <h3>Day before — make ahead (${prepMin} min total)</h3>
      <p class="lede">These are done in advance so Christmas Day is just assemble-and-serve. Tick them off as you go.</p>
      <ul class="prep-list">${prepRows}</ul>
    </div>

    <div class="card">
      <h3>The documented run sheet</h3>
      <p class="lede">Human-validated plan: one cook, one oven in two batches, alcohol-free. Smoked gammon on a separate platter; the strawberry &amp; pecan coconut bombe is dairy-free (make the condensed coconut milk at home — see recipe); coconut rice pudding is Host A/dietitian cleared.</p>
      <ul class="tl">${runSheet}</ul>
    </div>

    <div class="card">
      <h3>Override step durations</h3>
      <p class="lede">Every step has a framework estimate. Enter your own minutes to override — the timeline above updates instantly. Saved on this device.</p>
      ${stepRows}
      <div class="btn-row"><button class="btn small" data-act="clear-durations">Clear my durations</button><button class="btn small" data-act="clear-done">Clear done ticks</button></div>
    </div>

    <div class="banner ${b.complete ? 'info' : 'warn'}"><strong>Cost data is ${Math.round(b.coverage * 100)}% complete</strong>
      ${b.missing.length} lines still need a price. The cost tab shows a partial subtotal only — never a final total.</div>`;
  ensureRunClock();
  updateNowMarker();
  updateLiveStatus();
}

/* ---------------- COOK MODE ---------------- */
function ensureTimerClock() {
  if (timerClock) return;
  timerClock = setInterval(() => { processTimers(); paintTimers(); }, 1000);
}
function processTimers() {
  const now = Date.now();
  let changed = false;
  for (const t of timers) {
    if (t.endsAt <= now && !t.notified) {
      t.notified = true;
      changed = true;
      toast(`Timer done: ${t.label}`);
      // On Android the exact alarm already supplied sound + notification.
      if (!t.native) {
        speak(`${t.label} timer finished`);
        if ('Notification' in window && Notification.permission === 'granted') {
          new Notification('Christmas Lunch', { body: `${t.label} — time's up` });
        }
      }
    }
  }
  if (changed) saveTimers();
}
function paintTimers() {
  const box = $('#timers-box');
  if (!box) return;
  const now = Date.now();
  box.innerHTML = timers.length ? timers.map((t) => {
    const left = Math.max(0, t.endsAt - now);
    const done = left === 0;
    const pct = Math.round((left / t.totalMs) * 100);
    return `<div class="timer ${done ? 'done' : ''}" data-timer-id="${t.id}">
      <div class="n">${esc(t.label)}</div>
      <div class="v">${done ? 'DONE' : mmss(left)}</div>
      <div class="progress"><i style="width:${pct}%"></i></div>
      <button class="btn small" data-act="timer-remove" data-id="${t.id}">Remove</button>
    </div>`;
  }).join('') : '<p class="small muted">No timers running. Add one above.</p>';
}
const mmss = (ms) => `${String(Math.floor(ms / 60000)).padStart(2, '0')}:${String(Math.floor((ms % 60000) / 1000)).padStart(2, '0')}`;

function speak(text) {
  if (native('speak', text)) return; // native TextToSpeech is more reliable on MIUI
  try { if ('speechSynthesis' in window) { speechSynthesis.cancel(); speechSynthesis.speak(new SpeechSynthesisUtterance(text)); } } catch { /* unsupported */ }
}
async function requestWakeLock() {
  native('setCookMode', true);
  native('keepScreenOn', true);
  try { if ('wakeLock' in navigator && !wakeLock) wakeLock = await navigator.wakeLock.request('screen'); } catch { /* denied */ }
}
function releaseWakeLock() {
  native('setCookMode', false);
  native('keepScreenOn', false);
  try { wakeLock?.release(); } catch { /* noop */ }
  wakeLock = null;
}

/* ---------------- VOICE CONTROL (Cook Mode) ---------------- */
const SpeechRec = globalThis.SpeechRecognition || globalThis.webkitSpeechRecognition;

function startVoice() {
  if (voiceListening) { stopVoice(); return; }
  if (!SpeechRec) { toast('Voice control needs Chrome/Android — try the APK'); return; }
  try {
    voiceRecognition = new SpeechRec();
    voiceRecognition.continuous = true;
    voiceRecognition.interimResults = false;
    voiceRecognition.lang = 'en-ZA';
    voiceRecognition.onresult = (e) => {
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const transcript = e.results[i][0].transcript.trim().toLowerCase();
        handleVoiceCommand(transcript);
      }
    };
    voiceRecognition.onerror = (e) => {
      if (e.error === 'not-allowed') { toast('Microphone permission needed — see Android settings'); stopVoice(); }
    };
    voiceRecognition.onend = () => {
      // Restart if still wanted (it stops on silence).
      if (voiceListening) try { voiceRecognition.start(); } catch { /* noop */ }
    };
    voiceRecognition.start();
    voiceListening = true;
    toast('Listening — say "next", "back", "repeat", "timer", or "done"');
    render(); // update mic button state
  } catch (e) { toast('Voice control unavailable on this device'); }
}

function stopVoice() {
  voiceListening = false;
  if (voiceRecognition) { try { voiceRecognition.onend = null; voiceRecognition.stop(); } catch { /* noop */ } voiceRecognition = null; }
  const btn = $('#voice-toggle');
  if (btn) { btn.classList.remove('listening'); btn.textContent = '🎤 Start voice'; }
}

function handleVoiceCommand(text) {
  if (/^(next|forward|continue)/.test(text)) { cookIndex = Math.min(cookIndex + 1, timelineSteps().length - 1); toast('▶ Next step'); render(); }
  else if (/^(back|previous|prev)/.test(text)) { cookIndex = Math.max(0, cookIndex - 1); toast('◀ Previous'); render(); }
  else if (/^(repeat|again|read)/.test(text)) {
    const s = timelineSteps()[cookIndex];
    let txt = `${s.title}. ${s.dish}. ${s.handsOn ? 'Hands on.' : 'Unattended.'} ${s.durationMin} minutes.`;
    if (s.recipe && s.recipe.method.length) txt += ' Method: ' + s.recipe.method.map((m, i) => `Step ${i + 1}. ${m}`).join(' ');
    speak(txt);
  }
  else if (/^timer|start timer|set timer/.test(text)) { const s = timelineSteps()[cookIndex]; const min = s.durationMin || 10; addTimerFromVoice(s.title, min); }
  else if (/^(done|complete|finished|ready)/.test(text)) {
    const s = timelineSteps()[cookIndex];
    if (s) { state.stepsDone[s.id] = !state.stepsDone[s.id]; S.save(state); toast(state.stepsDone[s.id] ? '✓ Step done' : 'Step unmarked'); render(); }
  }
  else if (/^stop|quit|cancel/.test(text)) { stopVoice(); toast('Voice control stopped'); }
}

function addTimerFromVoice(label, min) {
  const requestCode = ++timerSeq;
  const armed = !!native('scheduleTimer', label, min, requestCode);
  native('requestNotificationPermission');
  timers.push({ id: `t${Date.now()}`, requestCode, label, native: armed, endsAt: Date.now() + min * 60000, totalMs: min * 60000, notified: false });
  if (!armed && 'Notification' in window && Notification.permission === 'default') Notification.requestPermission();
  saveTimers(); toast(`⏱ ${min} min timer started (voice)`); render();
}

function renderCook() {
  const steps = timelineSteps();
  const s = steps[Math.min(cookIndex, steps.length - 1)] || { title: 'No steps', dish: '' };
  const now = nowMinutes();
  const nowHint = now != null && s.start != null
    ? (now >= s.start && now < s.end ? ' (in progress now)' : s.start > now ? ` (starts ${E.minutesToHHMM(s.start)})` : ' (past)')
    : '';
  const done = !!state.stepsDone[s.id];
  const recipe = s.recipe;
  const methodHtml = recipe && recipe.method.length ? `
    <div class="cook-method">
      <div class="cook-method-title">How to cook — ${esc(recipe.name)}</div>
      <ol class="cook-method-list">${recipe.method.map((m) => `<li>${esc(m)}</li>`).join('')}</ol>
      ${recipe.notes ? `<div class="cook-method-notes">${esc(recipe.notes)}</div>` : ''}
    </div>` : '<div class="cook-method"><p class="small muted">No detailed method for this step — follow the run sheet guidance.</p></div>';
  $('#view').innerHTML = `
    <h2 class="sec">Cook mode</h2>
    <p class="lede">Steps in cooking order — the same timeline as the Run sheet. One at a time, huge text, read-aloud and multiple named timers. Screen stays on while you are here.</p>
    <div class="rule"></div>
    <div class="cook-step">
      <div class="k">Step ${cookIndex + 1} of ${steps.length} · ${esc(s.dish)}${nowHint}</div>
      ${s.img ? `<img class="cook-img" src="img/${esc(s.img)}" alt="${esc(s.title)}" loading="lazy">` : ''}
      <h3>${esc(s.title)}</h3>
      <div class="dish">${esc(s.resource)} · ${s.handsOn ? 'hands-on' : 'unattended'} · ${s.durationMin ? `${s.durationMin} min` : 'set time in the Run sheet tab'}${s.start != null ? ` · ${E.minutesToHHMM(s.start)}–${E.minutesToHHMM(s.end)}` : ''}
        ${s.note ? ` · ${esc(s.note)}` : ''}</div>
    </div>
    ${methodHtml}
    <div class="btn-row">
      <button class="btn" data-act="cook-prev">← Previous</button>
      <button class="btn primary" data-act="cook-next">Next step →</button>
      <button class="btn ${done ? '' : 'primary'}" data-act="cook-done">${done ? '✓ Done' : 'Mark done'}</button>
      <button class="btn" data-act="cook-say">🔊 Read method</button>
      <button class="btn" data-act="cook-timer">⏱ Timer for this step</button>
    </div>
    <div class="voice-bar ${voiceListening ? 'listening' : ''}">
      <button class="btn ${voiceListening ? 'primary' : ''}" id="voice-toggle" data-act="voice-toggle">${voiceListening ? '🔴 Listening — tap to stop' : '🎤 Start voice control'}</button>
      <span class="small muted">${SpeechRec ? 'Say: next · back · repeat · timer · done · stop' : 'Voice control works in the Android APK'}</span>
    </div>
    <div class="card">
      <h3>Timers</h3>
      <div class="row">
        <label class="field"><span>Label</span><input id="timer-label" value="${esc(s.title)}"></label>
        <label class="field"><span>Minutes</span><input id="timer-min" type="number" min="1" max="480" value="${s.durationMin || 10}"></label>
        <button class="btn primary" data-act="timer-add" style="flex:0 0 auto">Add timer</button>
      </div>
      <div class="timers" id="timers-box"></div>
    </div>
    <div class="banner info"><strong>Dietary guardrails</strong>
      Alcohol-free table for all ten. Smoked gammon has its own board, knife and tongs — prep last, wash hands, change utensils, and never pass shared gravy over its platter. Smoked gammon is not for Host A or Guest B. The strawberry & pecan coconut bombe is dairy-free and suitable for Host A (check labels for milk cross-contamination). Coconut rice pudding is Host A/dietitian cleared and served to all.
      Nuts and seeds are finely chopped; both hosts in their 80s, including Host A, get boneless chicken and tender vegetables.</div>`;
  paintTimers();
  ensureTimerClock();
  requestWakeLock();
}

/* ---------------- RECIPES ---------------- */
function renderRecipes() {
  const g = state.guestCount;
  const scaleFactor = g / 10;
  const cards = D.RECIPES.map((r) => {
    const held = r.held ? '<span class="tag" style="background:#f8ecee;color:#8d3242;border-color:#d4b3b8">Held — clearance pending</span> ' : '';
    // Scale prep and cook times for larger batches (+~10% per extra 2 guests over 10)
    const timeAdj = g > 10 ? 1 + Math.ceil((g - 10) / 2) * 0.1 : 1;
    const prepMin = r.prepMin != null ? Math.round(r.prepMin * timeAdj) : null;
    const cookMin = r.cookMin != null && r.cookMin > 0 ? Math.round(r.cookMin * timeAdj) : r.cookMin;
    const prepLabel = prepMin != null ? `${prepMin} min` : '—';
    const cookLabel = cookMin != null ? (cookMin === 0 ? 'no cook' : `${cookMin} min`) : '—';
    const servesLabel = r.serves > 0 ? (g === 10 ? `${r.serves}` : `${g}`) : 'TBC';
    return `
    <div class="recipe-card" data-recipe="${esc(r.id)}">
      ${r.img ? `<img class="recipe-img" src="img/${esc(r.img)}" alt="${esc(r.name)}" loading="lazy">` : ''}
      <div class="recipe-body">
        <div class="recipe-course">${esc(r.course)}</div>
        <h3>${esc(r.name)}</h3>
        <div class="recipe-times">
          <span class="rt"><b>Prep</b> ${prepLabel}</span>
          <span class="rt"><b>Cook</b> ${cookLabel}</span>
          <span class="rt"><b>Serves</b> ${servesLabel}</span>
        </div>
        ${held}
        <button class="btn primary" data-act="recipe-open" data-recipe="${esc(r.id)}" style="margin-top:8px">View full recipe →</button>
      </div>
    </div>`;
  }).join('');

  const guestNote = g === 10 ? '' : ` <strong>Scaled to ${g} guests</strong> — ingredient quantities, cooking times and prices are adjusted from the base-10 recipe.`;
  $('#view').innerHTML = `
    <h2 class="sec">Recipes</h2>
    <p class="lede">All 18 dishes with full ingredient lists, method, prep time and cooking time. Tap any recipe to see the details. Adjust the guest count at the top of the screen to scale everything.${guestNote}</p>
    <div class="rule"></div>
    <div class="banner info"><strong>18 recipes</strong> for ${g} ${g === 1 ? 'person' : 'people'}. ${g !== 10 ? `Quantities and times scaled from the base-10 recipe; prices adjusted in the Shopping and Cost tabs.` : 'Times shown are for 10 people.'}</div>
    <div class="recipe-grid">${cards}</div>`;
}

function openRecipe(id) {
  const r = D.RECIPES.find((x) => x.id === id);
  if (!r) return;
  const g = state.guestCount;
  const scaleFactor = g / 10;
  const held = r.held ? `<div class="banner warn"><strong>Held — do not cook yet.</strong> ${esc(r.notes)}</div>` : '';
  // Scale cooking times for larger batches
  const timeAdj = g > 10 ? 1 + Math.ceil((g - 10) / 2) * 0.1 : 1;
  const prepMin = r.prepMin != null ? Math.round(r.prepMin * timeAdj) : null;
  const cookMin = r.cookMin != null && r.cookMin > 0 ? Math.round(r.cookMin * timeAdj) : r.cookMin;
  const prepLabel = prepMin != null ? `${prepMin} min${g !== 10 && r.prepMin != null ? ` (base: ${r.prepMin})` : ''}` : 'Not specified';
  const cookLabel = cookMin != null ? (cookMin === 0 ? 'No cooking required' : `${cookMin} min${g !== 10 && r.cookMin != null && r.cookMin > 0 ? ` (base: ${r.cookMin})` : ''}`) : 'Not specified';
  const servesLabel = r.serves > 0 ? `${g} ${g === 1 ? 'person' : 'people'}` : 'To be confirmed';
  const totalTime = (prepMin ?? 0) + (cookMin ?? 0);
  const totalLabel = totalTime > 0 ? `${totalTime} min` : '—';

  // Scale ingredient quantities — parse numbers from ingredient text and scale them
  const scaledIngredients = r.ingredients.map((ing) => scaleIngredientText(ing, scaleFactor));

  openModal(r.name, `
    ${r.img ? `<img class="recipe-img-modal" src="img/${esc(r.img)}" alt="${esc(r.name)}">` : ''}
    <div class="recipe-course">${esc(r.course)}</div>
    ${g !== 10 ? `<div class="banner info" style="margin-top:8px"><strong>Scaled to ${g} guests</strong> — quantities adjusted ×${scaleFactor.toFixed(2)} from the base-10 recipe. Cooking times adjusted for batch size.</div>` : ''}
    <div class="recipe-times-modal">
      <div><b>Prep time</b><br>${prepLabel}</div>
      <div><b>Cook time</b><br>${cookLabel}</div>
      <div><b>Total</b><br>${totalLabel}</div>
      <div><b>Serves</b><br>${servesLabel}</div>
    </div>
    <h3 style="margin:14px 0 8px">Ingredients${g !== 10 ? ` (for ${g})` : ''}</h3>
    <ul class="recipe-ing">${scaledIngredients.map((i) => `<li>${esc(i)}</li>`).join('')}</ul>
    <h3 style="margin:14px 0 8px">Method</h3>
    <ol class="recipe-method">${r.method.map((m) => `<li>${esc(m)}</li>`).join('')}</ol>
    ${r.notes ? `<div class="banner info" style="margin-top:12px"><strong>Notes</strong> ${esc(r.notes)}</div>` : ''}
    ${held}
  `);
}

/** Scale numeric quantities in an ingredient string by a factor. */
function scaleIngredientText(text, factor) {
  if (factor === 1) return text;
  // Scale total weights/volumes: kg, g, ml, L — these are total amounts for the recipe
  // Scale count units: tins, cans, packs, bunches, punnets, jars, cloves, sprigs, bulbs, heads
  // Do NOT scale "each" (per-item weight) or "small"/"large" (descriptors)
  const units = 'kg|g|ml|L|tins?|cans?|packs?|bunches?|punnets?|jars?|cloves|sprigs?|bulbs?|heads?';
  let result = text.replace(new RegExp(`(\\d+(?:\\.\\d+)?)\\s*(${units})\\b`, 'gi'), (match, num, unit) => {
    const scaled = Math.round(Number(num) * factor * 10) / 10;
    return `${scaled} ${unit}`;
  });
  // Scale leading item counts: "10 pears", "3 avocados", "2 heads" at start of line
  result = result.replace(/^(\d+)\s+/, (match, num) => {
    return `${Math.round(Number(num) * factor)} `;
  });
  return result;
}

/* ---------------- SHOPPING ---------------- */
function renderShop() {
  const b = basket();
  const rowById = new Map(b.rows.map((r) => [r.line.id, r]));
  const groups = {};
  for (const l of state.lines) {
    const key = shopGroup === 'shop'
      ? (rowById.get(l.id)?.selected?.entry.store ? storeName(rowById.get(l.id).selected.entry.store) : 'No shop assigned')
      : l.category;
    (groups[key] ||= []).push(l);
  }
  const body = Object.keys(groups).sort().map((g) => `
    <div class="group-title">${esc(g)}</div>
    ${groups[g].map((l) => {
      const r = rowById.get(l.id);
      const heldLabel = heldStatus(l);
      const price = heldLabel
        ? `<span class="tag gold">${esc(heldLabel)}</span>`
        : r?.selected
          ? `<span class="tag ${r.status === 'compared' ? '' : 'gold'}">${r.status === 'compared' ? '✓ ' : ''}${shortName(r.selected.entry.store)} ${E.formatZAR(r.selected.costCents)}</span>`
          : '<span class="tag rose">unpriced</span>';
      return `<div class="line ${l.ticked ? 'done' : ''}">
        <input type="checkbox" data-tick="${esc(l.id)}" ${l.ticked ? 'checked' : ''} aria-label="Mark ${esc(l.name)} as bought">
        <div class="name">${esc(l.name)}${l.note ? `<div class="small muted">${esc(l.note)}</div>` : ''}
          <div class="small"><label style="display:inline-flex;gap:6px;align-items:center;text-transform:none;letter-spacing:0;font-weight:400;margin:4px 0 0">
            <input type="checkbox" data-pantry="${esc(l.id)}" ${l.pantry ? 'checked' : ''}> Already in pantry</label></div></div>
        <div class="qty">${qtyText(l)}</div>
        <div class="price">${price}<br>${heldLabel ? '<span class="small muted">no price entry</span>' : `<button class="btn small" data-act="add-price" data-id="${esc(l.id)}">+ price</button>`}</div>
      </div>`;
    }).join('')}`).join('');

  const ticked = state.lines.filter((l) => l.ticked).length;
  $('#view').innerHTML = `
    <h2 class="sec">Shopping list</h2>
    <p class="lede">Auto-generated from the menu and scaled to ${state.guestCount} people at the table. Duplicate ingredients are merged. Everything works offline.</p>
    <div class="rule"></div>
    <div class="grid3" style="margin-bottom:14px">
      <div class="stat"><div class="v">${state.lines.length}</div><div class="k">lines</div></div>
      <div class="stat"><div class="v">${ticked}</div><div class="k">ticked off</div></div>
      <div class="stat"><div class="v">${Math.round(b.coverage * 100)}%</div><div class="k">price coverage</div></div>
    </div>
    <div class="card">
      <div class="row" style="margin-bottom:8px">
        <label class="field"><span>People at the table</span><input type="number" min="1" max="40" data-set="guestCount" value="${state.guestCount}"></label>
        <label class="field"><span>Group by</span><select data-set="shopGroup"><option value="category" ${shopGroup === 'category' ? 'selected' : ''}>Aisle / category</option><option value="shop" ${shopGroup === 'shop' ? 'selected' : ''}>Cheapest shop</option></select></label>
      </div>
      <div class="btn-row">
        <button class="btn small primary" data-act="share-shop">📲 Share to WhatsApp</button>
        <button class="btn small" data-act="add-adhoc">+ Ad-hoc item</button>
        <button class="btn small" data-act="export-csv">Export CSV</button>
        <button class="btn small" data-act="print-cards">Print large-print list</button>
        <button class="btn small" data-act="untick-all">Clear ticks</button>
      </div>
      ${body}
    </div>
    <div class="banner warn"><strong>Spar Port Alfred is closed on Christmas Day</strong>
      Do all shopping by 24 December. The Agenda tab will flag any task placed on the 25th.</div>`;
}

/* ---------------- AGENDA ---------------- */
function renderAgenda() {
  const closures = D.STORE_CLOSURES.filter((c) => c.date === state.today);
  const events = D.RUN_SHEET.map((e, i) => {
    const override = state.agendaOverrides[i];
    const when = override || e.time;
    const isXmas = /25 December|2026-12-25/.test(when);
    return `<li><b>${esc(when)} ${isXmas ? '<span class="bad">(shop closed)</span>' : ''}</b>
      <span>${esc(e.task)}</span>
      <div class="phase">${e.phase === 'prep' ? 'make-ahead' : 'Christmas Day'} ·
      <button class="btn small" data-act="agenda-move" data-i="${i}">Reschedule</button></div></li>`;
  }).join('');

  $('#view').innerHTML = `
    <h2 class="sec">Agenda</h2>
    <p class="lede">Seeded from the documented run sheet. Reminders use notifications while the app is open; store closures are checked against your viewing date.</p>
    <div class="rule"></div>
    <div class="card">
      <label class="field"><span>Viewing date</span><input type="date" data-set="today" value="${state.today}"></label>
      <div class="btn-row">
        <button class="btn small" data-act="date-preset" data-d="2026-11-19">19 Nov (research)</button>
        <button class="btn small" data-act="date-preset" data-d="2026-11-23">23 Nov (prices expire)</button>
        <button class="btn small" data-act="date-preset" data-d="2026-12-25">25 Dec (Christmas)</button>
      </div>
    </div>
    ${closures.length ? `<div class="banner bad"><strong>${esc(closures[0].label)}</strong>
      Any shopping task on this date must move to 24 December or earlier.</div>` : ''}
    <div class="card"><h3>Prep &amp; cook calendar</h3><ul class="tl">${events}</ul></div>
    <div class="card">
      <h3>Reminders</h3>
      <p class="lede">Notifications are optional and only requested when you add a timer or reminder.</p>
      <div class="btn-row"><button class="btn small" data-act="ask-notifications">Enable notifications</button>
      <button class="btn small" data-act="remind-today">Remind me about today's prep</button></div>
    </div>
    <div class="card"><h3>Store hours (Port Alfred)</h3>
      <div class="table-wrap"><table><thead><tr><th>Shop</th><th>Hours</th><th>Note</th></tr></thead><tbody>
      ${D.STORES.map((s) => `<tr><td><strong>${esc(s.name)}</strong></td><td class="small">${esc(s.hours)}</td><td class="small">${esc(s.note)}</td></tr>`).join('')}
      </tbody></table></div></div>`;
}

/* ---------------- COST & ROUTE ---------------- */
function renderCost() {
  const prices = allPrices();
  const b = basket();
  const compared = b.rows.filter((r) => r.status === 'compared');
  const single = b.rows.filter((r) => r.status === 'single');
  const unpriced = b.rows.filter((r) => !r.selected);

  const compareRows = b.rows.filter((r) => r.options.length || r.reasons.length).map((r) => {
    const heldLabel = heldStatus(r.line);
    const cells = D.STORES.map((s) => {
      const o = r.options.find((x) => x.entry.store === s.id);
      return `<td class="nowrap">${o ? `<strong>${E.formatZAR(o.costCents)}</strong><div class="small muted">${E.formatZAR(o.entry.unitCents)}/unit</div>` : '<span class="muted small">no price</span>'}</td>`;
    }).join('');
    const statusText = heldLabel || (r.status === 'compared' ? 'cheapest verified' : r.status === 'single' ? 'single source' : 'insufficient data');
    return `<tr><td><strong>${esc(r.line.name)}</strong><div class="small muted">${qtyText(r.line)} · ${esc(statusText)}</div></td>
      ${cells}<td class="nowrap">${r.selected ? E.formatZAR(r.selected.costCents) : '—'}</td>
      <td>${heldLabel ? '<span class="small muted">no price entry</span>' : `<button class="btn small" data-act="add-price" data-id="${esc(r.line.id)}">+ price</button>`}</td></tr>`;
  }).join('');

  const split = D.STORES.map((s) => {
    const items = b.split[s.id] || [];
    const subtotal = items.reduce((a, x) => a + x.costCents, 0);
    return `<div class="card"><h3>${esc(s.name)} <span class="tag">${items.length} lines · ${E.formatZAR(subtotal)}</span></h3>
      ${items.length ? `<ul class="small">${items.map((x) => `<li>${esc(x.line.name)} — ${E.formatZAR(x.costCents)} <span class="muted">(${esc(x.product)})</span></li>`).join('')}</ul>` : '<p class="small muted">No priced lines assigned here.</p>'}
      </div>`;
  }).join('');

  const shopLines = state.lines.map((l) => {
    const r = b.rows.find((x) => x.line.id === l.id);
    const here = r?.selected?.entry.store === singleShop;
    const heldLabel = heldStatus(l);
    return `<div class="line ${l.ticked ? 'done' : ''}"><div class="name">${esc(l.name)}</div>
      <div class="qty">${heldLabel ? `<span class="tag gold">${esc(heldLabel)}</span>` : here ? E.formatZAR(r.selected.costCents) : '<span class="tag rose">no price here</span>'}</div></div>`;
  }).join('');
  const shopTotal = Object.values(b.split[singleShop] || []).reduce((a, x) => a + x.costCents, 0);

  const freshness = prices.filter((p) => p.validTo || p.excluded).map((p) => {
    const expired = E.isExpired(p, state.today);
    const excluded = !!p.excluded;
    return `<tr><td>${esc(shortName(p.store))}</td><td><strong>${esc(p.product)}</strong></td>
      <td class="nowrap">${p.priceCents != null ? E.formatZAR(p.priceCents) : '—'}</td>
      <td class="nowrap small">${p.validTo || 'user-entered'}</td>
      <td>${excluded ? '<span class="tag rose">EXCLUDED · alcohol</span>' : expired ? '<span class="tag rose">Expired — re-check price</span>' : '<span class="tag">current</span>'}</td></tr>`;
  }).join('');

  $('#view').innerHTML = `
    <h2 class="sec">Cost &amp; cheaper route</h2>
    <p class="lede">Every figure below is a source-linked record — never a guess. Pick n Pay, Woolworths and Spar only.</p>
    <div class="rule"></div>

    <div class="banner ${b.complete ? 'info' : 'warn'}">
      <strong>${b.pricedCount} of ${b.totalCount} lines priced (${Math.round(b.coverage * 100)}%) — ${b.missing.length} prices still needed</strong>
      No full-basket total is available. The figure below is a <strong>partial subtotal</strong> of priced lines only, valid until the catalogue dates shown.
    </div>
    <div class="grid3" style="margin-bottom:14px">
      <div class="stat"><div class="v">${E.formatZAR(b.totalCents)}</div><div class="k">partial subtotal${b.discountCents > 0 ? ' (after Wed discount)' : ''}</div></div>
      <div class="stat"><div class="v">${compared.length}</div><div class="k">lines comparable</div></div>
      <div class="stat"><div class="v">${single.length}</div><div class="k">single-source lines</div></div>
    </div>
    ${b.discountCents > 0 ? `<div class="banner info"><strong>Wednesday pensioners discount applied</strong> — saved ${E.formatZAR(b.discountCents)} (5% off Pick n Pay &amp; Spar lines). Toggle in the More tab.</div>` : ''}
    <div class="btn-row">
      <button class="btn small ${costView === 'split' ? 'primary' : ''}" data-act="cost-view" data-v="split">Cheapest split basket</button>
      <button class="btn small ${costView === 'single' ? 'primary' : ''}" data-act="cost-view" data-v="single">Single shop</button>
      <button class="btn small ${costView === 'compare' ? 'primary' : ''}" data-act="cost-view" data-v="compare">Compare table</button>
    </div>

    <div id="cost-body">${costView === 'split' ? `
      <div class="banner info"><strong>Cheapest verified route per line</strong>
        Like-for-like current prices only. Frozen bone-in chicken and non-matching products are excluded, not substituted.</div>
      ${compared.map((r) => `<div class="card"><h3>${esc(r.line.name)}</h3>
        <p class="small">Cheapest: <strong>${esc(storeName(r.selected.entry.store))}</strong> — ${E.formatZAR(r.selected.costCents)}
        (${E.formatZAR(r.selected.entry.unitCents)}/unit). ${r.savingCents ? `Saving ${E.formatZAR(r.savingCents)} vs the dearest verified option.` : ''}</p>
        <p class="small muted">${esc(r.selected.entry.note || '')}</p>
        ${r.reasons.length ? `<p class="small muted">Excluded: ${esc(r.reasons.join(' · '))}</p>` : ''}</div>`).join('')}
      <h2 class="sec" style="margin-top:20px">Shop-by-shop split</h2><div class="grid2">${split}</div>`
    : costView === 'single' ? `
      <div class="card"><label class="field"><span>Buy everything at</span><select data-set="singleShop">
        ${D.STORES.map((s) => `<option value="${s.id}" ${singleShop === s.id ? 'selected' : ''}>${esc(s.name)}</option>`).join('')}
      </select></label>
      <div class="banner warn"><strong>${esc(storeName(singleShop))}: ${E.formatZAR(shopTotal)} partial</strong>
        Lines marked “no price here” have no verified price at this shop. The app does not estimate them.</div>
      ${shopLines}</div>`
    : `
      <div class="table-wrap"><table><thead><tr><th>Line</th>${D.STORES.map((s) => `<th>${esc(s.short)}</th>`).join('')}<th>Best</th><th></th></tr></thead>
      <tbody>${compareRows || '<tr><td colspan="6" class="muted">No comparable prices yet.</td></tr>'}</tbody></table></div>
      <p class="small muted" style="margin-top:10px">A line priced at only one shop is labelled “single source”, never “cheapest”. Fewer than two like-for-like prices = “insufficient data to compare”.</p>`}</div>

    <div class="card" style="margin-top:16px"><h3>Price freshness &amp; exclusions</h3>
      <p class="lede">Catalogue rows expire on their valid-until date and are excluded from all totals. Alcohol-containing items are excluded from the alcohol-free table.</p>
      <div class="table-wrap"><table><thead><tr><th>Shop</th><th>Product</th><th>Price</th><th>Valid to</th><th>Status</th></tr></thead><tbody>${freshness}</tbody></table></div>
    </div>

    <div class="card"><h3>Add a price from a till slip</h3>
      <p class="lede">${unpriced.length} lines still need a price. Two taps, works offline, timestamped and kept in your history.</p>
      <div class="btn-row">${unpriced.slice(0, 8).map((r) => `<button class="btn small" data-act="add-price" data-id="${esc(r.line.id)}">+ ${esc(r.line.name)}</button>`).join('')}</div>
      ${unpriced.length > 8 ? `<p class="small muted">…and ${unpriced.length - 8} more in the Shopping tab.</p>` : ''}
    </div>

    <div class="banner info"><strong>Optional travel cost</strong>
      Currently ${E.formatZAR(state.travelCostCents)} per extra shop (you enter it in More). A saving of only a few rand on potatoes is not worth a separate trip.</div>`;
}

/* ---------------- MORE ---------------- */
/** Build the ingredient-level dietary safety matrix for Host A. */
function dietaryMatrixHtml() {
  const matrix = D.INGREDIENT_MATRIX;
  const restrictions = D.HOST_A_RESTRICTIONS;
  const flagLabel = D.DIETARY_FLAGS;
  // Scan all recipe ingredients for flagged keywords.
  const hits = [];
  for (const r of D.RECIPES) {
    for (const ing of r.ingredients) {
      const lower = ing.toLowerCase();
      for (const [keyword, info] of Object.entries(matrix)) {
        if (lower.includes(keyword)) {
          hits.push({ recipe: r.name, ingredient: ing, keyword, info });
          break; // one hit per ingredient
        }
      }
    }
  }
  if (!hits.length) return '<p class="small muted">No flagged ingredients found.</p>';

  const cell = (restrictions, info) => {
    if (info.restrictions.includes('check')) return '<td class="amber">⚠️</td>';
    return restrictions.map((r) => info.restrictions.includes(r)
      ? '<td class="red">🔴</td>'
      : '<td class="green">—</td>').join('');
  };

  const headerCells = restrictions.map((r) => `<th>${esc(flagLabel[r])}</th>`).join('');
  const rows = hits.map((h) => `<tr>
    <td><strong>${esc(h.keyword)}</strong><div class="small muted">${esc(h.recipe)}</div></td>
    <td class="small">${esc(h.ingredient)}</td>
    ${cell(restrictions, h.info)}
    <td class="small">${esc(h.info.mitigation)}</td>
  </tr>`).join('');

  return `<div class="table-wrap"><table class="diet-matrix"><thead><tr>
    <th>Ingredient</th><th>In recipe</th>${headerCells}<th>Action for Host A</th>
  </tr></thead><tbody>${rows}</tbody></table></div>
  <div class="legend">
    <span class="red">🔴 violates</span>
    <span class="amber">⚠️ check label</span>
    <span class="green">— safe</span>
  </div>`;
}

function renderMore() {
  const flags = Object.entries(D.DIETARY_FLAGS);
  $('#view').innerHTML = `
    <h2 class="sec">More</h2>
    <p class="lede">Settings, dietary guardrails, backup and printable cards. Nothing leaves this device.</p>
    <div class="rule"></div>

    <div class="card"><h3>Dietary guardrails</h3>
      <p class="lede">Host A is one of the hosts. Labels, not medical advice. Confirm the final ingredient list with Host A and her oncology dietitian.</p>
      ${flags.map(([k, v]) => `<span class="tag ${k === 'ALCOHOL_FREE' ? 'rose' : ''}">${esc(v)}</span>`).join('')}
      <div class="banner bad" style="margin-top:12px"><strong>Excluded from the alcohol-free table</strong>
        PnP Brandy Pudding and PnP Brandy Christmas Fruit Cake are flagged and never suggested. No wine, beer or vanilla extract anywhere.</div>
      <div class="banner info"><strong>Shared table is safe for all ten</strong>
        No sugar, yeast, wheat, dairy, vinegar, alcohol or charred cooking. Cinnamon-baked pears remain the documented shared-safe dessert; the strawberry & pecan coconut bombe is dairy-free (coconut cream and homemade condensed coconut milk (simmered from coconut milk + sugar) — check labels for milk cross-contamination if Host A has a diagnosed allergy). Coconut rice pudding is Host A/dietitian cleared and served to all. </div>
      <div class="banner warn"><strong>Smoked gammon is a separate platter</strong>
        Smoked gammon is a separate cured-pork platter with its own board, knife and tongs, not for Host A or Guest B. The strawberry & pecan coconut bombe is dairy-free — made with coconut cream, homemade condensed coconut milk (coconut milk simmered with sugar), frozen strawberries and pecans. Check every label for milk derivatives and cross-contamination warnings if anyone has a diagnosed milk allergy.</div>
    </div>

    <div class="card"><h3>Ingredient safety matrix (Host A)</h3>
      <p class="lede">Every ingredient cross-referenced against Host A's restrictions: no sugar, yeast, wheat, dairy, vinegar, alcohol. Red = violates — a separate Host A portion or substitution is needed. Amber = check the label.</p>
      ${dietaryMatrixHtml()}
    </div>

    <div class="card"><h3>Settings</h3>
      <div class="grid2">
        <label class="field"><span>Viewing date</span><input type="date" data-set="today" value="${state.today}"></label>
        <label class="field"><span>People at the table (scales quantities)</span><input type="number" min="1" max="40" data-set="guestCount" value="${state.guestCount}"></label>
        <label class="field"><span>Travel cost per extra shop (R)</span><input type="number" min="0" step="0.01" data-set="travelCostCents" value="${(state.travelCostCents / 100).toFixed(2)}"></label>
        <label class="field"><span>Theme</span><select data-set="theme">
          <option value="auto" ${state.theme === 'auto' ? 'selected' : ''}>System</option>
          <option value="light" ${state.theme === 'light' ? 'selected' : ''}>Light</option>
          <option value="dark" ${state.theme === 'dark' ? 'selected' : ''}>Dark (AMOLED)</option></select></label>
        <label class="field"><span>Text size (large-print)</span><select data-set="textScale">
          ${[100, 110, 125, 150].map((n) => `<option value="${n}" ${Number(state.textScale) === n ? 'selected' : ''}>${n}%</option>`).join('')}</select></label>
      </div>
      <label class="row" style="display:flex;align-items:center;gap:10px;text-transform:none;letter-spacing:0;flex:0 0 auto">
        <input type="checkbox" data-set="hasLoyaltyCard" ${state.hasLoyaltyCard ? 'checked' : ''} style="flex:0 0 auto">
        <span>I have a Smart Shopper card (PnP loyalty prices)</span></label>
      <label class="row" style="display:flex;align-items:center;gap:10px;text-transform:none;letter-spacing:0;flex:0 0 auto">
        <input type="checkbox" data-set="sparRewards" ${state.sparRewards ? 'checked' : ''} style="flex:0 0 auto">
        <span>I have a SPAR Rewards card</span></label>
      <label class="row" style="display:flex;align-items:center;gap:10px;text-transform:none;letter-spacing:0;flex:0 0 auto">
        <input type="checkbox" data-set="pensionerWednesday" ${state.pensionerWednesday ? 'checked' : ''} style="flex:0 0 auto">
        <span>Wednesday pensioners discount (5% off at PnP &amp; Spar)</span></label>
      <label class="row" style="display:flex;align-items:center;gap:10px;text-transform:none;letter-spacing:0;flex:0 0 auto">
        <input type="checkbox" data-set="highContrast" ${state.highContrast ? 'checked' : ''} style="flex:0 0 auto">
        <span>High-contrast mode</span></label>
    </div>

    <div class="card"><h3>MIUI reliability (Android only)</h3>
      <p class="lede">Timers use exact alarms, a Cook Mode foreground service and reboot restoration. On Xiaomi, also disable battery restrictions for this app. These buttons do nothing in a browser.</p>
      <div class="btn-row">
        <button class="btn small" data-act="open-battery-settings">Battery optimisation</button>
        <button class="btn small" data-act="open-alarm-settings">Exact alarms</button>
        <button class="btn small" data-act="open-notification-settings">Notifications</button>
      </div>
    </div>

    <div class="card"><h3>Optional LAN sync (off by default)</h3>
      <p class="lede">Core features work in airplane mode. If you run the included zero-dependency sync service on your own computer, enter its address here; nothing is sent unless you tap a button. Only user-entered prices are ever pushed.</p>
      <label class="field"><span>Sync service base URL</span><input data-set="syncUrl" value="${esc(state.syncUrl)}" placeholder="http://192.168.1.20:8787"></label>
      <div class="btn-row">
        <button class="btn small" data-act="sync-test">Test connection</button>
        <button class="btn small" data-act="sync-now">Sync backup</button>
        <button class="btn small" data-act="sync-prices">Push manual prices</button>
      </div>
      <p class="small muted">JSON contract: <code>OPTIONAL-SYNC.md</code>. Reference server: <code>sync-service/server.mjs</code>.</p>
    </div>

    <div class="card"><h3>Backup &amp; data</h3>
      <div class="btn-row">
        <button class="btn small" data-act="export-json">Export backup (JSON)</button>
        <button class="btn small" data-act="import-json">Import backup</button>
        <button class="btn small" data-act="print-cards">Print large-print cards</button>
        <button class="btn small" data-act="reset">Reset to seed data</button>
      </div>
      <input type="file" id="import-file" accept="application/json,.json" hidden>
      <p class="small muted">Recipes, prices with timestamps, agenda, checklist state and your durations are all included. Import/export round-trip is tested in <code>npm test</code>.</p>
    </div>

    <div class="card"><h3>Seed sources</h3>
      <ul class="small">
        <li><a href="${D.SOURCES.pnpCatalogue}" target="_blank" rel="noopener">Pick n Pay Eastern Cape catalogue, 16–22 Nov 2026</a></li>
        <li><a href="${D.SOURCES.sparPortAlfred}" target="_blank" rel="noopener">Spar Port Alfred specials, 09–22 Nov 2026</a></li>
        <li><a href="${D.SOURCES.woolChicken}" target="_blank" rel="noopener">Woolworths chicken listings</a></li>
        <li><a href="${D.SOURCES.woolFood}" target="_blank" rel="noopener">Woolworths — “promotions in store and online may vary”</a></li>
      </ul>
      <p class="small muted">Full research with every figure, source and caveat: <code>VERIFIED-PRICES.md</code>.</p>
    </div>`;
}

/* ---------------- PRINT CARDS ---------------- */
function printCards() {
  const dishesHtml = D.DISHES.map((d) => `<h2>${esc(d.title)}</h2><ul>${d.steps.map((s) => `<li>${esc(s.title)}</li>`).join('')}</ul>`).join('');
  $('#print-sheet').innerHTML = `
    <h1>Christmas Lunch for Ten</h1>
    <p>Port Alfred · 13:00 sitting · fully alcohol-free</p>
    ${dishesHtml}
    <h2>Large-print dish labels</h2>
    <div class="label">SHARED — SAFE FOR ALL<small>No sugar · no yeast · no wheat · no dairy · no vinegar · alcohol-free</small></div>
    <div class="label">SMOKED GAMMON — NOT FOR HOST A OR GUEST B<small>Own board, own knife, own tongs · quantity/preparation pending</small></div>
    <div class="label">COCONUT BOMBE — DAIRY-FREE<small>Strawberry & pecan · coconut cream + homemade condensed coconut milk · check labels for milk cross-contamination</small></div>
    <div class="label">COCONUT RICE PUDDING — DAIRY-FREE · CLEARED<small>No added sugar · Host A/dietitian cleared</small></div>
    <div class="label">EXTRAS SIDEBOARD<small>For the nine · alcohol-free</small></div>
    <h2>Shopping checklist</h2>
    <ul>${state.lines.map((l) => `<li>☐ ${esc(l.name)} — ${qtyText(l)}</li>`).join('')}</ul>`;
  if (native('printPage')) return; // Android PrintManager, not WebView.print()
  window.print();
}

/* ---------------- EXPORTS ---------------- */
function download(name, text, type = 'text/plain') {
  // Android WebView cannot save blob: URLs; the native bridge uses the
  // system document picker instead. In a browser, fall through to Blob.
  if (native('exportText', name, text, type)) return;
  const blob = new Blob([text], { type });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
function applyBackupText(text) {
  state = S.importJSON(text, D.SHOPPING_LINES);
  timers = state.timers || (state.timers = []);
  timerSeq = Math.max(0, ...timers.map((t) => Number(t.requestCode) || 0));
  native('cancelAllTimers');
  const now = Date.now();
  for (const t of timers) {
    if (!t.notified && t.endsAt > now) {
      const mins = Math.max(1, Math.ceil((t.endsAt - now) / 60000));
      t.native = !!native('scheduleTimer', t.label, mins, t.requestCode || (t.requestCode = ++timerSeq));
    }
  }
  saveTimers();
  render();
  toast('Backup imported');
}
// Called by the native document picker with base64 UTF-8 text.
window.__nativeImport = (b64) => {
  try {
    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    applyBackupText(new TextDecoder().decode(bytes));
  } catch (err) { toast(`Import failed: ${err.message}`); }
};

/* ---------------- OPTIONAL LAN SYNC ---------------- */
function syncBase() {
  const url = String(state.syncUrl || '').trim();
  if (!url) { toast('Add a LAN sync URL in More first'); return null; }
  try { return R.normaliseBaseUrl(url); } catch (err) { toast(err.message); return null; }
}
function ensureDeviceId() {
  if (!state.deviceId) {
    state.deviceId = `device-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    S.save(state);
  }
  return state.deviceId;
}
async function syncNow() {
  const base = syncBase(); if (!base) return;
  try {
    const remote = await R.pullBackup(base);
    if (remote && R.newer(state.syncedAt, remote.updatedAt)) {
      applyBackupText(JSON.stringify(remote.state));
      state.syncedAt = remote.updatedAt; S.save(state);
      toast('Pulled newer backup from sync service');
    } else {
      const result = await R.pushBackup(base, state, ensureDeviceId());
      state.syncedAt = result?.updatedAt || new Date().toISOString(); S.save(state);
      toast('Backup pushed — sync service is optional');
    }
  } catch (err) { toast(`Sync failed: ${err.message}`); }
}
async function testSync() {
  const base = syncBase(); if (!base) return;
  try { const h = await R.health(base); toast(`Sync OK · ${h?.service || 'service'}`); }
  catch (err) { toast(`Sync test failed: ${err.message}`); }
}
async function syncPrices() {
  const base = syncBase(); if (!base) return;
  try {
    const result = await R.pushPrices(base, state.customPrices, ensureDeviceId());
    toast(`${result?.accepted ?? state.customPrices.length} manual prices pushed`);
  } catch (err) { toast(`Price sync failed: ${err.message}`); }
}
function exportCSV() {
  const b = basket();
  const byId = new Map(b.rows.map((r) => [r.line.id, r]));
  const q = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
  const rows = [['Item', 'Quantity', 'Unit', 'Category', 'Price status', 'Cost (ZAR)', 'Ticked', 'Pantry'].map(q).join(',')];
  for (const l of state.lines) {
    const r = byId.get(l.id);
    rows.push([l.name, qtyValue(l), l.unit, l.category,
      heldStatus(l) ?? (r?.status || 'no-price'), r?.selected ? (r.selected.costCents / 100).toFixed(2) : '',
      l.ticked ? 'yes' : 'no', l.pantry ? 'yes' : 'no'].map(q).join(','));
  }
  download('christmas-lunch-shopping.csv', rows.join('\n'), 'text/csv');
  toast('Shopping list exported');
}

/** Format the shopping list as plain text grouped by store, for sharing via WhatsApp/SMS. */
function shareShoppingList() {
  const b = basket();
  const byStore = {};
  for (const r of b.rows) {
    if (!r.selected) continue;
    const store = storeName(r.selected.entry.store);
    (byStore[store] ||= []).push({ name: r.line.name, qty: qtyText(r.line), cost: E.formatZAR(r.selected.costCents) });
  }
  // Unpriced items go under "To buy (no price)".
  const unpriced = b.rows.filter((r) => !r.selected).map((r) => ({ name: r.line.name, qty: qtyText(r.line) }));
  if (unpriced.length) byStore['To buy (check price)'] = unpriced;

  let txt = `🛒 Christmas Lunch Shopping (${state.guestCount} people)\n`;
  for (const [store, items] of Object.entries(byStore)) {
    txt += `\n📍 ${store}:\n`;
    for (const it of items) {
      txt += `  □ ${it.name} — ${it.qty}`;
      if (it.cost) txt += ` ${it.cost}`;
      txt += '\n';
    }
  }
  txt += `\nTotal: ${E.formatZAR(b.totalCents)}${b.discountCents > 0 ? ' (after Wed discount)' : ''} (${Math.round(b.coverage * 100)}% priced)\n`;
  txt += `Spar closed Christmas Day — shop by 24 Dec.`;

  // Native Android share (Intent.ACTION_SEND) is more reliable than WebView share.
  if (native('shareText', txt)) { toast('Sharing shopping list…'); return; }
  // Browser fallback: navigator.share or copy to clipboard.
  if (navigator.share) {
    navigator.share({ title: 'Christmas Lunch Shopping', text: txt }).then(() => toast('Shared')).catch(() => {});
  } else {
    try { navigator.clipboard.writeText(txt); toast('Shopping list copied — paste into WhatsApp'); }
    catch { toast('Sharing not available on this device'); }
  }
}

/* ---------------- ADD PRICE MODAL ---------------- */
function addPriceModal(lineId) {
  const line = state.lines.find((l) => l.id === lineId);
  if (!line || isHeldLine(line)) return;
  openModal('Add a price', `
    <p class="lede">${esc(line.name)} · ${qtyText(line)}. Enter the amount you actually paid — the app never guesses.</p>
    <label class="field"><span>Shop</span><select id="p-store">${D.STORES.map((s) => `<option value="${s.id}">${esc(s.name)}</option>`).join('')}</select></label>
    <label class="field"><span>Amount paid for this line (R)</span><input id="p-amount" type="number" min="0" step="0.01" placeholder="0.00" required></label>
    <label class="field"><span>Source</span><select id="p-source"><option value="RECEIPT">Till slip</option><option value="MANUAL">Manual entry</option></select></label>
    <label class="field"><span>Note (optional)</span><input id="p-note" placeholder="e.g. special, 2 kg pack"></label>
    <div class="btn-row"><button class="btn primary" data-act="save-price" data-id="${esc(line.id)}">Save price</button>
    <button class="btn" data-act="close-modal">Cancel</button></div>`, (root) => $('#p-amount', root)?.focus());
}
function savePrice(lineId) {
  const line = state.lines.find((l) => l.id === lineId);
  const amount = Number($('#p-amount')?.value);
  if (!line || isHeldLine(line)) { toast(`${heldStatus(line) || 'Held item'} — no price entry yet`); return; }
  if (!Number.isFinite(amount) || amount <= 0) { toast('Enter a valid amount'); return; }
  const cents = Math.round(amount * 100);
  const qty = Number(scaledQty(line)) || Number(line.qty) || 1;
  state.customPrices.push({
    id: `user-${Date.now()}`, store: $('#p-store').value, matchKey: line.matchKey || `custom-${line.id}`,
    product: `${line.name} (entered)`, packQty: qty, packUnit: line.unit,
    priceCents: cents, unitCents: Math.round(cents / qty),
    validFrom: state.today, validTo: null, source: $('#p-source').value, url: null,
    promotion: false, loyalty: false, likeForLike: true,
    note: $('#p-note').value || 'User-entered — confirmed',
  });
  S.save(state); closeModal(); render(); toast(`Price saved for ${line.name}`);
}

/* ---------------- EVENTS ---------------- */
function render() {
  applyTheme();
  renderHeader();
  ({ home: renderHome, run: renderRun, cook: renderCook, recipes: renderRecipes, shop: renderShop, agenda: renderAgenda, cost: renderCost, more: renderMore })[tab]();
  $$('#tabs button').forEach((b) => b.classList.toggle('active', b.dataset.tab === tab));
  window.scrollTo({ top: 0, behavior: 'instant' });
}

$('#tabs').addEventListener('click', (e) => {
  const btn = e.target.closest('button[data-tab]');
  if (!btn) return;
  if (tab === 'cook' && btn.dataset.tab !== 'cook') { releaseWakeLock(); stopVoice(); }
  tab = btn.dataset.tab;
  render();
});
$('#btn-print').addEventListener('click', printCards);
$('#modal-close').addEventListener('click', closeModal);
$('#guest-minus').addEventListener('click', () => { state.guestCount = Math.max(1, state.guestCount - 1); S.save(state); render(); });
$('#guest-plus').addEventListener('click', () => { state.guestCount = Math.min(40, state.guestCount + 1); S.save(state); render(); });
$('#modal-back').addEventListener('click', (e) => { if (e.target.id === 'modal-back') closeModal(); });

document.addEventListener('click', (e) => {
  const t = e.target.closest('[data-act]');
  if (!t) return;
  const { act, id } = t.dataset;
  switch (act) {
    case 'close-modal': closeModal(); break;
    case 'go-tab': tab = t.dataset.tab; render(); break;
    case 'go-cook': { cookIndex = 0; tab = 'cook'; render(); break; }
    case 'recipe-open': openRecipe(t.dataset.recipe); break;
    case 'add-price': addPriceModal(id); break;
    case 'save-price': savePrice(id); break;
    case 'clear-durations': state.durations = {}; S.save(state); render(); toast('Durations cleared'); break;
    case 'clear-done': state.stepsDone = {}; S.save(state); render(); toast('Done ticks cleared'); break;
    case 'cook-start': state.cookStartedAt = Date.now(); S.save(state); render(); toast('▶ Tracking started — tick steps as you finish them'); break;
    case 'cook-stop': state.cookStartedAt = null; S.save(state); render(); toast('Tracking stopped'); break;
    case 'delay-10': state.serveTime = (state.serveTime ?? 780) + 10; S.save(state); render(); toast('Pushed everything 10 min later'); break;
    case 'export-ics': {
      const r = E.schedule(dishes(), state.serveTime ?? 780);
      const ics = E.toICS(r, '2026-12-25');
      download('christmas-lunch-itinerary.ics', ics, 'text/calendar');
      toast('Calendar exported — import into Google/Apple Calendar');
      break;
    }
    case 'speak-itinerary': {
      const r = E.schedule(dishes(), state.serveTime ?? 780);
      const m2t = E.minutesToHHMM;
      let txt = `Cooking itinerary for lunch at ${m2t(r.serveMinutes)}. `;
      txt += `Start cooking at ${m2t(r.cookingStart)}. `;
      for (const s of r.itinerary) {
        txt += `At ${m2t(s.start)}, ${s.title}. `;
        if (s.temp) txt += `Oven at ${s.temp} degrees. `;
      }
      txt += `At ${m2t(r.serveMinutes)}, serve lunch.`;
      speak(txt);
      toast('Reading itinerary aloud');
      break;
    }
    case 'speak-step': {
      const s = timelineSteps().find((x) => x.id === id) || allSteps().find((x) => x.id === id);
      if (s) speak(`${s.title}. ${s.dish}. ${s.handsOn ? 'Hands on.' : 'Unattended.'} ${s.durationMin} minutes.${s.temp ? ` Oven at ${s.temp} degrees.` : ''}`);
      break;
    }
    case 'cook-next': cookIndex = Math.min(cookIndex + 1, timelineSteps().length - 1); render(); break;
    case 'cook-prev': cookIndex = Math.max(0, cookIndex - 1); render(); break;
    case 'cook-done': {
      const s = timelineSteps()[cookIndex];
      if (s) { state.stepsDone[s.id] = !state.stepsDone[s.id]; S.save(state); render(); toast(state.stepsDone[s.id] ? 'Step marked done' : 'Step unmarked'); }
      break;
    }
    case 'voice-toggle': startVoice(); break;
    case 'cook-say': {
      const s = timelineSteps()[cookIndex];
      let txt = `${s.title}. ${s.dish}. ${s.handsOn ? 'Hands on.' : 'Unattended.'} ${s.durationMin} minutes.`;
      if (s.recipe && s.recipe.method.length) {
        txt += ' Method: ' + s.recipe.method.map((m, i) => `Step ${i + 1}. ${m}`).join(' ');
      }
      speak(txt);
      break;
    }
    case 'cook-timer': $('#timer-label').value = timelineSteps()[cookIndex].title; $('#timer-min').focus(); break;
    case 'timer-add': {
      const label = $('#timer-label').value.trim() || 'Timer';
      const min = Math.max(1, Number($('#timer-min').value) || 10);
      const requestCode = ++timerSeq;
      const armed = !!native('scheduleTimer', label, min, requestCode);
      native('requestNotificationPermission');
      timers.push({ id: `t${Date.now()}`, requestCode, label, native: armed,
        endsAt: Date.now() + min * 60000, totalMs: min * 60000, notified: false });
      if (!armed && 'Notification' in window && Notification.permission === 'default') Notification.requestPermission();
      saveTimers(); paintTimers(); ensureTimerClock();
      toast(armed ? `${min} min exact-alarm timer started` : `${min} min timer started`);
      break;
    }
    case 'timer-remove': {
      const gone = timers.find((x) => x.id === id);
      if (gone?.requestCode) native('cancelTimer', gone.requestCode);
      timers = timers.filter((x) => x.id !== id);
      saveTimers(); paintTimers(); break;
    }
    case 'add-adhoc': openModal('Add an item', `
      <label class="field"><span>Name</span><input id="a-name" placeholder="e.g. ice packs"></label>
      <label class="field"><span>Quantity</span><input id="a-qty" type="number" min="1" value="1"></label>
      <label class="field"><span>Unit</span><input id="a-unit" value="each"></label>
      <div class="btn-row"><button class="btn primary" data-act="save-adhoc">Add to list</button>
      <button class="btn" data-act="close-modal">Cancel</button></div>`); break;
    case 'save-adhoc': {
      const name = $('#a-name').value.trim();
      if (!name) { toast('Give the item a name'); return; }
      state.lines.push({ id: `adhoc-${Date.now()}`, name, qty: Number($('#a-qty').value) || 1,
        unit: $('#a-unit').value.trim() || 'each', category: 'Ad-hoc', matchKey: null, ticked: false, pantry: false });
      S.save(state); closeModal(); render(); toast('Item added'); break;
    }
    case 'export-csv': exportCSV(); break;
    case 'share-shop': shareShoppingList(); break;
    case 'export-json': download('christmas-lunch-backup.json', S.exportJSON(state), 'application/json'); toast('Backup exported'); break;
    case 'import-json': if (!native('importText')) $('#import-file')?.click(); break;
    case 'print-cards': printCards(); break;
    case 'untick-all': state.lines.forEach((l) => { l.ticked = false; }); S.save(state); render(); break;
    case 'reset': native('cancelAllTimers'); state = S.reset(D.SHOPPING_LINES); timers = state.timers; cookIndex = 0; render(); toast('Reset to seed data'); break;
    case 'cost-view': costView = t.dataset.v; render(); break;
    case 'date-preset': state.today = t.dataset.d; S.save(state); render(); toast(`Viewing as ${state.today}`); break;
    case 'agenda-move': {
      const i = Number(t.dataset.i);
      openModal('Reschedule task', `
        <p class="lede">${esc(D.RUN_SHEET[i].task)}</p>
        <label class="field"><span>New date / time label</span><input id="ag-when" value="${esc(state.agendaOverrides[i] || D.RUN_SHEET[i].time)}"></label>
        <div class="btn-row"><button class="btn primary" data-act="save-agenda" data-i="${i}">Save</button>
        <button class="btn" data-act="agenda-24" data-i="${i}">Move to 24 December</button></div>`);
      break;
    }
    case 'save-agenda': state.agendaOverrides[Number(t.dataset.i)] = $('#ag-when').value; S.save(state); closeModal(); render(); break;
    case 'agenda-24': state.agendaOverrides[Number(t.dataset.i)] = '24 December (before shops close)'; S.save(state); closeModal(); render(); toast('Moved to 24 December'); break;
    case 'ask-notifications':
      native('requestNotificationPermission');
      if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission().then(() => toast('Notifications updated'));
      } else toast('Notifications updated in Android settings if needed');
      break;
    case 'remind-today': toast(`Today (${state.today}): check the run sheet`); speak('Check today’s preparation tasks'); break;
    case 'open-battery-settings': native('openBatterySettings'); toast('MIUI: set this app to “No restrictions”'); break;
    case 'open-alarm-settings': native('openExactAlarmSettings'); toast('Allow exact alarms for reliable timers'); break;
    case 'open-notification-settings': native('openNotificationSettings'); toast('Android notification settings'); break;
    case 'sync-now': syncNow(); break;
    case 'sync-test': testSync(); break;
    case 'sync-prices': syncPrices(); break;
  }
});

document.addEventListener('change', (e) => {
  const el = e.target;
  if (el.dataset.dur !== undefined) {
    const v = Number(el.value);
    if (v > 0) state.durations[el.dataset.dur] = v;
    else delete state.durations[el.dataset.dur];
    S.save(state); render(); return;
  }
  if (el.dataset.serve !== undefined) {
    const v = Number(el.value);
    if (v > 0) state.serveTime = v;
    S.save(state); render(); return;
  }
  if (el.dataset.stepdone !== undefined) {
    if (el.checked) state.stepsDone[el.dataset.stepdone] = true;
    else delete state.stepsDone[el.dataset.stepdone];
    S.save(state); render(); return;
  }
  if (el.dataset.tick !== undefined) {
    const l = state.lines.find((x) => x.id === el.dataset.tick);
    if (l) { l.ticked = el.checked; S.save(state); render(); } return;
  }
  if (el.dataset.pantry !== undefined) {
    const l = state.lines.find((x) => x.id === el.dataset.pantry);
    if (l) { l.pantry = el.checked; S.save(state); render(); } return;
  }
  if (el.id === 'import-file' && el.files?.[0]) {
    const reader = new FileReader();
    reader.onload = () => {
      try { applyBackupText(String(reader.result)); }
      catch (err) { toast(`Import failed: ${err.message}`); }
    };
    reader.readAsText(el.files[0]); return;
  }
  if (el.dataset.set) {
    const k = el.dataset.set;
    if (k === 'shopGroup') { shopGroup = el.value; render(); return; }
    if (k === 'singleShop') { singleShop = el.value; render(); return; }
    if (k === 'hasLoyaltyCard') state.hasLoyaltyCard = el.checked;
    else if (k === 'sparRewards') state.sparRewards = el.checked;
    else if (k === 'pensionerWednesday') state.pensionerWednesday = el.checked;
    else if (k === 'highContrast') state.highContrast = el.checked;
    else if (k === 'travelCostCents') state.travelCostCents = Math.round((Number(el.value) || 0) * 100);
    else if (k === 'guestCount') state.guestCount = Math.max(1, Number(el.value) || 10);
    else if (k === 'textScale') state.textScale = Math.max(100, Math.min(150, Number(el.value) || 100));
    else state[k] = el.value;
    S.save(state); render(); return;
  }
});

document.addEventListener('visibilitychange', () => {
  if (document.hidden) releaseWakeLock();
  else if (tab === 'cook') requestWakeLock();
});

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
}

// Timers survive a page reload. Native exact alarms survive an app kill / reboot
// and are restored by BootReceiver, so do not re-arm them here.
if (timers.some((t) => !t.notified && t.endsAt > Date.now())) ensureTimerClock();

render();
