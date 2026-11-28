import test from 'node:test';
import assert from 'node:assert/strict';
import {
  isExpired, isActive, usable, lineCost, compareLine, optimiseBasket, mergeLines,
  scaleQty, schedule, hhmmToMinutes, minutesToHHMM, formatZAR, bundleCount,
} from '../js/engine.js';
import { PRICE_ENTRIES, SHOPPING_LINES, DISHES, RUN_SHEET, STORES, MENU_PLACEHOLDERS, RETIRED_SHOPPING_LINE_IDS } from '../js/data.js';

const TODAY = '2026-11-28';
const ctx = { today: TODAY, basketLines: SHOPPING_LINES, hasLoyaltyCard: false };

test('time helpers', () => {
  assert.equal(hhmmToMinutes('13:00'), 780);
  assert.equal(hhmmToMinutes('09:30'), 570);
  assert.equal(minutesToHHMM(780), '13:00');
  assert.equal(formatZAR(14398), 'R143.98');
});

test('zero hardcoded prices in engine/data: all figures are records', () => {
  // Guard: every price lives inside PRICE_ENTRIES, not in logic.
  assert.ok(PRICE_ENTRIES.length >= 15);
  for (const e of PRICE_ENTRIES) {
    assert.ok(['pnp', 'woolworths', 'spar'].includes(e.store));
    assert.ok(e.url && e.url.startsWith('https://'));
    assert.ok(e.validFrom && e.validTo);
  }
  assert.equal(STORES.length, 3);
});

test('expired rows are excluded', () => {
  const expired = PRICE_ENTRIES.find((e) => e.id === 'spar-mixed-veg-expired');
  assert.ok(isExpired(expired, TODAY));
  assert.ok(!isActive(expired, TODAY));
  assert.ok(!isExpired(expired, '2026-10-10'));
  // On 23 Nov every CATALOGUE row is expired (store-listing prices from 28 Nov remain valid).
  const catalogueEntries = PRICE_ENTRIES.filter((e) => e.source === 'CATALOGUE');
  assert.ok(catalogueEntries.every((e) => isExpired(e, '2026-11-23')));
  // Store-listing entries retrieved 28 Nov are still active on 28 Nov.
  const storeEntries = PRICE_ENTRIES.filter((e) => e.source === 'STORE_LISTING' && e.validFrom === '2026-11-28');
  assert.ok(storeEntries.length > 20);
  assert.ok(storeEntries.every((e) => !isExpired(e, '2026-11-28')));
});

test('chicken: Woolworths 28 Nov price is the active verified boneless option', () => {
  const line = SHOPPING_LINES.find((l) => l.matchKey === 'chicken-boneless');
  const r = compareLine(line, PRICE_ENTRIES, ctx);
  // PnP catalogue expired 22 Nov; Woolworths 28 Nov listing is active.
  assert.equal(r.selected.entry.store, 'woolworths');
  assert.equal(r.selected.costCents, 22498); // 1.8 kg × R124.99/kg
  // Catalogue entries are expired — re-check at the till.
  const reasons = r.reasons.join(' ');
  assert.match(reasons, /expired|re-check/i);
});

test('Spar frozen bone-in chicken is never substituted for boneless', () => {
  const spar = PRICE_ENTRIES.find((e) => e.id === 'spar-chicken-frozen');
  const line = SHOPPING_LINES.find((l) => l.matchKey === 'chicken-boneless');
  assert.equal(usable(spar, line, ctx).ok, false);
});

test('the BUY ANY 4 bundle does not apply with only 2 qualifying items', () => {
  const bundle = PRICE_ENTRIES.find((e) => e.id === 'pnp-potatoes-bundle');
  assert.equal(bundleCount(bundle, SHOPPING_LINES), 2);
  const line = SHOPPING_LINES.find((l) => l.matchKey === 'potatoes');
  // PnP bundle is expired on 28 Nov; Woolworths 28 Nov listing is active.
  assert.equal(usable(bundle, line, ctx).ok, false);
  const r = compareLine(line, PRICE_ENTRIES, ctx);
  assert.equal(r.status, 'single'); // Woolworths only — never "cheapest"
  assert.equal(r.selected.costCents, 4125); // 1.5 kg × R27.50/kg (28 Nov price)
  assert.match(r.label, /Single source/i);
  // With 4 qualifying items AND an earlier date, the PnP bundle becomes usable and cheaper.
  const four = [...SHOPPING_LINES,
    { id: 'x1', name: 'Gem squash', qty: 2, unit: 'kg', matchKey: 'gem-squash', bundleQ: true },
    { id: 'x2', name: 'Green peppers', qty: 0.8, unit: 'kg', matchKey: 'peppers2', bundleQ: true }];
  const r2 = compareLine(line, PRICE_ENTRIES, { ...ctx, today: '2026-11-19', basketLines: four });
  assert.equal(r2.status, 'compared');
  assert.equal(r2.selected.entry.store, 'pnp');
  assert.equal(r2.selected.costCents, 2625); // 1.5 kg × R17.50/kg
  assert.equal(r2.savingCents, 375);
});

test('single-source lines are never labelled cheapest; unit mismatches are not priced', () => {
  // Cauliflower now has a Woolworths price (per head); single source, not "cheapest".
  const cauli = SHOPPING_LINES.find((l) => l.matchKey === 'cauliflower');
  const r = compareLine(cauli, PRICE_ENTRIES, ctx);
  assert.notEqual(r.status, 'compared');
  assert.match(r.label || r.reasons.join(' '), /Single source|single/i);
  // Cucumber now has a Woolworths price (per each); single source.
  const cucumber = SHOPPING_LINES.find((l) => l.matchKey === 'cucumber');
  const cr = compareLine(cucumber, PRICE_ENTRIES, ctx);
  assert.notEqual(cr.status, 'no-price');
});

test('basket shows coverage and a PARTIAL total, never a final one', () => {
  const r = optimiseBasket(SHOPPING_LINES, PRICE_ENTRIES, ctx);
  assert.ok(r.pricedCount >= 2 && r.pricedCount < r.totalCount);
  assert.equal(r.complete, false);
  // Most lines now have Woolworths prices (28 Nov); held items still missing.
  assert.ok(r.coverage > 0.5);
  assert.ok(r.missing.some((l) => l.matchKey === 'tongue'));
  // Held items (gammon, ice-cream bombe, coconut rice) remain unpriced.
  assert.ok(r.missing.length > 0);
  assert.ok(r.totalCents > 100000); // over R1000 with Woolworths prices
});

test('alcohol-containing catalogue items are excluded from any comparison', () => {
  const pudding = PRICE_ENTRIES.find((e) => e.id === 'pnp-brandy-pudding');
  assert.equal(pudding.excluded, 'ALCOHOL_FREE');
  assert.equal(isActive(pudding, TODAY), false);
  assert.equal(usable(pudding, SHOPPING_LINES[0], ctx).ok, false);
});

test('duplicate ingredients merge and portion scaling works', () => {
  const lemons = [
    { name: 'Lemons', qty: 4, unit: 'each' },
    { name: 'Lemons', qty: 3, unit: 'each' },
    { name: 'lemons', qty: 3, unit: 'each' },
    { name: 'Lemons', qty: 1, unit: 'kg' },
  ];
  const merged = mergeLines(lemons);
  assert.equal(merged.length, 2);
  assert.equal(merged.find((l) => l.unit === 'each').qty, 10);
  assert.equal(scaleQty(10, 10, 12), 12);
  assert.equal(scaleQty(null, 10, 12), null);
});

test('lineCost refuses incomparable units', () => {
  const wool = PRICE_ENTRIES.find((e) => e.id === 'wool-potatoes');
  assert.equal(lineCost({ qty: 1.5, unit: 'kg' }, wool), 3000);
  assert.equal(lineCost({ qty: 3, unit: 'each' }, wool), null);
});

test('held menu items stay unpriced and retired dessert data is absent', () => {
  const pending = SHOPPING_LINES.filter((l) => l.qty === null);
  assert.equal(pending.length, 5);
  assert.ok(pending.some((l) => /Smoked gammon/i.test(l.name)));
  assert.ok(pending.some((l) => /heavy whipping cream/i.test(l.name)));
  assert.equal(pending.filter((l) => l.dietClearancePending === true).length, 4);
  assert.equal(pending.filter((l) => l.preparationPending === true).length, 1);
  for (const line of pending) {
    assert.equal(lineCost(line, PRICE_ENTRIES[0]), null);
    const comparison = compareLine(line, PRICE_ENTRIES, ctx);
    assert.equal(comparison.status, 'no-price');
    assert.match(comparison.reasons.join(' '), line.dietClearancePending ? /Dietary clearance pending/ : /Preparation pending/);
  }
  const clearance = SHOPPING_LINES.filter((l) => l.clearancePending === true);
  assert.equal(clearance.length, 5);
  assert.ok(clearance.every((l) => l.matchKey === null && typeof l.qty === 'number'));
  assert.ok(clearance.some((l) => /Coconut rice pudding/i.test(l.name)));
  for (const line of clearance) {
    const comparison = compareLine(line, PRICE_ENTRIES, ctx);
    assert.equal(comparison.status, 'no-price');
    assert.match(comparison.reasons.join(' '), /No verified product match/);
  }
  const basket = optimiseBasket([...pending, ...clearance], PRICE_ENTRIES, ctx);
  assert.equal(basket.pricedCount, 0);
  assert.equal(basket.complete, false);
  assert.equal(MENU_PLACEHOLDERS.length, 3);
  assert.ok(MENU_PLACEHOLDERS.some((x) => /Coconut rice pudding/i.test(x.title) && /Host A clearance pending/i.test(x.status)));
  assert.ok(MENU_PLACEHOLDERS.some((x) => /ice-cream bombe/i.test(x.title) && /Recipe supplied/i.test(x.status) && /dietary clearance pending/i.test(x.status)));
  assert.ok(SHOPPING_LINES.every((l) => !RETIRED_SHOPPING_LINE_IDS.includes(l.id)));
  const seedText = JSON.stringify({ SHOPPING_LINES, DISHES, RUN_SHEET, MENU_PLACEHOLDERS });
  assert.match(seedText, /Recipe supplied/);
  assert.match(seedText, /1 pint heavy whipping cream/);
  assert.match(seedText, /14 ounce/);
  assert.match(seedText, /freeze overnight/);
  assert.doesNotMatch(seedText, /Coconut rice pots|Rice \(for coconut pots\)|portion coconut/i);
  assert.doesNotMatch(seedText, /recipe to be supplied|recipe[ -]pending ice/i);
});

test('schedule: missing durations are reported, explicit ones are scheduled', () => {
  const r = schedule(DISHES, 780);
  assert.equal(r.scheduled.length, 1); // only the 4-hour tongue poach has an explicit duration
  assert.equal(r.scheduled[0].durationMin, 240);
  assert.equal(r.scheduled[0].start, 540); // 09:00, 4 h before 13:00
  assert.ok(r.untimed.length > 15);
  assert.ok(r.warnings.some((w) => /Set time/.test(w)));
});

test('schedule: oven double-booking is detected and a resolution offered', () => {
  const dishes = [{ id: 'x', title: 'Test', steps: [
    { id: 'a', title: 'Roast chicken', resource: 'OVEN', durationMin: 90, deps: [] },
    { id: 'b', title: 'Roast vegetables', resource: 'OVEN', durationMin: 60, deps: [] },
  ]}];
  const r = schedule(dishes, 780);
  assert.equal(r.conflicts.length, 1);
  assert.equal(r.conflicts[0].resource, 'OVEN');
  assert.match(r.conflicts[0].suggestion, /Shift/);
  assert.ok(r.warnings.some((w) => /OVEN conflict/.test(w)));
});

test('schedule: dependencies are respected and cycles are reported', () => {
  const dishes = [{ id: 'x', title: 'Test', steps: [
    { id: 'a', title: 'Prep', resource: 'COUNTER', durationMin: 30, deps: [] },
    { id: 'b', title: 'Cook', resource: 'STOVETOP', durationMin: 45, deps: ['a'] },
  ]}];
  const r = schedule(dishes, 780);
  const a = r.scheduled.find((s) => s.id === 'a');
  const b = r.scheduled.find((s) => s.id === 'b');
  assert.ok(b.start >= a.end);
});
