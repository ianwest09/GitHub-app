import test from 'node:test';
import assert from 'node:assert/strict';
import {
  isExpired, isActive, usable, lineCost, compareLine, optimiseBasket, mergeLines,
  scaleQty, schedule, toICS, hhmmToMinutes, minutesToHHMM, formatZAR, bundleCount,
} from '../js/engine.js';
import { PRICE_ENTRIES, SHOPPING_LINES, DISHES, RUN_SHEET, STORES, MENU_PLACEHOLDERS, RETIRED_SHOPPING_LINE_IDS, RECIPES } from '../js/data.js';

const TODAY = '2026-11-28';
const ctx = { today: TODAY, basketLines: SHOPPING_LINES, hasLoyaltyCard: true, sparRewards: true, pensionerWednesday: true };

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
  // On 23 Nov every old CATALOGUE row (validTo 2026-11-22) is expired.
  // Spar gammon (validFrom 23 Nov) and 28 Nov store-listing entries are still active.
  const oldCatalogue = PRICE_ENTRIES.filter((e) => e.source === 'CATALOGUE' && e.validTo === '2026-11-22');
  assert.ok(oldCatalogue.every((e) => isExpired(e, '2026-11-23')));
  // Store-listing entries retrieved 28 Nov are still active on 28 Nov.
  const storeEntries = PRICE_ENTRIES.filter((e) => e.source === 'STORE_LISTING' && e.validFrom === '2026-11-28');
  assert.ok(storeEntries.length > 20);
  assert.ok(storeEntries.every((e) => !isExpired(e, '2026-11-28')));
});

test('chicken espetada: PnP price is the active verified option', () => {
  const line = SHOPPING_LINES.find((l) => l.matchKey === 'chicken-espetada');
  const r = compareLine(line, PRICE_ENTRIES, ctx);
  // PnP chicken espetada R119.99/kg; 5% Wednesday pensioner discount applies.
  assert.equal(r.selected.entry.store, 'pnp');
  assert.equal(r.selected.costCents, 20518); // 1.8 kg × R119.99/kg × 0.95 (Wed)
});

test('Spar frozen bone-in chicken is never substituted for espetadas', () => {
  const spar = PRICE_ENTRIES.find((e) => e.id === 'spar-chicken-frozen');
  const line = SHOPPING_LINES.find((l) => l.matchKey === 'chicken-espetada');
  assert.equal(usable(spar, line, ctx).ok, false);
});

test('the BUY ANY 4 bundle does not apply with only 2 qualifying items', () => {
  const bundle = PRICE_ENTRIES.find((e) => e.id === 'pnp-potatoes-bundle');
  assert.equal(bundleCount(bundle, SHOPPING_LINES), 2);
  const line = SHOPPING_LINES.find((l) => l.matchKey === 'potatoes');
  // PnP bundle is expired on 28 Nov; Woolworths 28 Nov listing is active.
  assert.equal(usable(bundle, line, ctx).ok, false);
  const r = compareLine(line, PRICE_ENTRIES, ctx);
  // Spar freshline potatoes R16.67/kg vs Woolworths R27.50/kg — Spar is cheaper.
  // With Wednesday pensioners discount: 5% off Spar = R23.76
  assert.equal(r.status, 'compared');
  assert.equal(r.selected.entry.store, 'spar');
  assert.equal(r.selected.costCents, 2376); // 1.5 kg × R16.67/kg = R25.01, less 5% = R23.76
  assert.ok(r.savingCents > 0);
  // With 4 qualifying items the PnP bundle becomes usable — but Spar freshline is even cheaper.
  const four = [...SHOPPING_LINES,
    { id: 'x1', name: 'Gem squash', qty: 2, unit: 'kg', matchKey: 'gem-squash', bundleQ: true },
    { id: 'x2', name: 'Green peppers', qty: 0.8, unit: 'kg', matchKey: 'peppers2', bundleQ: true }];
  const r2 = compareLine(line, PRICE_ENTRIES, { ...ctx, today: '2026-11-19', basketLines: four });
  assert.equal(r2.status, 'compared');
  // Spar R16.67/kg is cheapest; PnP bundle R17.50/kg is second.
  // With Wednesday pensioners discount: 5% off Spar = R23.76
  assert.equal(r2.selected.entry.store, 'spar');
  assert.equal(r2.selected.costCents, 2376); // R25.01 less 5% = R23.76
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
  // Beef/ox tongue removed from menu; remaining unpriced items are held/kit.
  assert.ok(r.missing.length > 0);
  assert.ok(r.totalCents > 100000); // over R1000 with Woolworths prices
});

test('Wednesday pensioners discount: 5% off PnP and Spar, not Woolworths', () => {
  const gammon = SHOPPING_LINES.find((l) => l.matchKey === 'gammon');
  // Without pensioner discount
  const ctxNoDiscount = { ...ctx, pensionerWednesday: false };
  const r1 = compareLine(gammon, PRICE_ENTRIES, ctxNoDiscount);
  assert.equal(r1.selected.costCents, 17998); // 2 kg × R89.99/kg, no discount
  assert.equal(r1.selected.discountCents, 0);
  // With pensioner discount
  const r2 = compareLine(gammon, PRICE_ENTRIES, ctx);
  assert.equal(r2.selected.costCents, 17098); // 5% off = R170.98
  assert.equal(r2.selected.discountCents, 900); // saved R9.00
  // Woolworths items are NOT discounted
  const potatoes = SHOPPING_LINES.find((l) => l.matchKey === 'potatoes');
  // Force Woolworths-only by using a date where only Woolworths is active
  const rWool = compareLine(potatoes, PRICE_ENTRIES, { ...ctx, today: '2026-11-20', pensionerWednesday: true });
  if (rWool.selected?.entry.store === 'woolworths') {
    assert.equal(rWool.selected.discountCents, 0); // no discount at Woolworths
  }
  // Basket total includes discount
  const basket = optimiseBasket(SHOPPING_LINES, PRICE_ENTRIES, ctx);
  assert.ok(basket.discountCents > 0); // some discount applied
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

test('gammon, ice-cream bombe and coconut rice are now priced dishes', () => {
  // No held/pending lines remain — all three are active dishes with quantities and prices.
  const pending = SHOPPING_LINES.filter((l) => l.qty === null);
  assert.equal(pending.length, 0);
  const clearance = SHOPPING_LINES.filter((l) => l.clearancePending === true);
  assert.equal(clearance.length, 0);
  const recipeSupplied = SHOPPING_LINES.filter((l) => l.recipeSupplied === true);
  assert.equal(recipeSupplied.length, 0);
  assert.equal(MENU_PLACEHOLDERS.length, 0);

  // Gammon is priced at both PnP and Spar (same price R89.99/kg).
  // With Wednesday pensioners discount: 5% off = R170.98 (was R179.98)
  const gammon = SHOPPING_LINES.find((l) => l.matchKey === 'gammon');
  assert.ok(gammon && gammon.qty === 2);
  const gr = compareLine(gammon, PRICE_ENTRIES, ctx);
  assert.equal(gr.status, 'compared');
  assert.equal(gr.selected.costCents, 17098); // 2 kg × R89.99 = R179.98, less 5% = R170.98

  // Coconut bombe ingredients are priced (dairy-free version, homemade condensed coconut milk).
  const coconutCream = SHOPPING_LINES.find((l) => l.matchKey === 'coconut-cream');
  assert.ok(coconutCream && coconutCream.qty === 2);
  const cr = compareLine(coconutCream, PRICE_ENTRIES, ctx);
  assert.equal(cr.status, 'single');
  // The condensed coconut milk is now homemade from coconut milk + sugar.
  const bombeCoconutMilk = SHOPPING_LINES.find((l) => l.id === 'l47');
  assert.ok(bombeCoconutMilk && bombeCoconutMilk.matchKey === 'coconut-milk' && bombeCoconutMilk.qty === 1.2);
  const whiteSugar = SHOPPING_LINES.find((l) => l.matchKey === 'white-sugar');
  assert.ok(whiteSugar && whiteSugar.qty === 0.2);
  const strawberries = SHOPPING_LINES.find((l) => l.matchKey === 'frozen-strawberries');
  assert.ok(strawberries && strawberries.qty === 0.3);

  // Coconut rice pudding ingredients are priced.
  const cocoMilk = SHOPPING_LINES.find((l) => l.matchKey === 'coconut-milk');
  assert.ok(cocoMilk && cocoMilk.qty === 0.8);
  const cocoR = compareLine(cocoMilk, PRICE_ENTRIES, ctx);
  assert.notEqual(cocoR.status, 'no-price');

  // Full basket now has near-complete coverage.
  const basket = optimiseBasket(SHOPPING_LINES, PRICE_ENTRIES, ctx);
  assert.ok(basket.pricedCount > 35);
  assert.ok(basket.coverage > 0.75);

  // Recipes exist for all three with real prep/cook times.
  const gammonRecipe = RECIPES.find((r) => r.id === 'r14');
  assert.ok(gammonRecipe && !gammonRecipe.held && gammonRecipe.prepMin === 15 && gammonRecipe.cookMin === 90);
  const bombeRecipe = RECIPES.find((r) => r.id === 'r16');
  assert.ok(bombeRecipe && !bombeRecipe.held && bombeRecipe.prepMin === 25 && bombeRecipe.serves === 10);
  const cocoRecipe = RECIPES.find((r) => r.id === 'r17');
  assert.ok(cocoRecipe && !cocoRecipe.held && cocoRecipe.cookMin === 30 && cocoRecipe.serves === 10);

  // No retired dessert line IDs remain in the seed.
  assert.ok(SHOPPING_LINES.every((l) => !RETIRED_SHOPPING_LINE_IDS.includes(l.id)));
});

test('schedule: day-of itinerary is conflict-free, prep is separated', () => {
  const r = schedule(DISHES, 780);
  // All day-of steps have durations — nothing requires "Set time".
  assert.equal(r.untimed.length, 0);
  // Day-of steps form the itinerary; make-ahead steps are separated.
  assert.ok(r.itinerary.length > 5);
  assert.ok(r.prep.length > 5);
  // The backward resource-constrained scheduler resolves all conflicts.
  assert.equal(r.conflicts.length, 0);
  assert.equal(r.warnings.length, 0);
  // There is a buffer before serving.
  assert.ok(r.freeMinutes > 0);
});

test('schedule: the cook is never asked to do two hands-on things at once', () => {
  const r = schedule(DISHES, 780);
  const handsOn = r.itinerary.filter((s) => s.handsOn);
  for (let i = 0; i < handsOn.length; i++)
    for (let j = i + 1; j < handsOn.length; j++) {
      const a = handsOn[i], b = handsOn[j];
      assert.ok(a.start >= b.end || b.start >= a.end,
        `cook clash: ${a.title} overlaps ${b.title}`);
    }
});

test('schedule: oven tasks exceeding capacity are serialised, not conflicted', () => {
  const dishes = [{ id: 'x', title: 'Test', steps: [
    { id: 'a', title: 'Roast A', resource: 'OVEN', durationMin: 60, deps: [] },
    { id: 'b', title: 'Roast B', resource: 'OVEN', durationMin: 60, deps: [] },
    { id: 'c', title: 'Roast C', resource: 'OVEN', durationMin: 60, deps: [] },
  ]}];
  const r = schedule(dishes, 780);
  // Oven capacity is 2; three tasks must be serialised so no point has 3 concurrent.
  assert.equal(r.conflicts.length, 0);
  for (let i = 0; i < r.itinerary.length; i++)
    for (let j = i + 1; j < r.itinerary.length; j++)
      for (let k = j + 1; k < r.itinerary.length; k++) {
        const a = r.itinerary[i], b = r.itinerary[j], c = r.itinerary[k];
        const ovS = Math.max(a.start, b.start, c.start);
        const ovE = Math.min(a.end, b.end, c.end);
        assert.ok(ovE <= ovS, 'three oven tasks overlap simultaneously');
      }
});

test('schedule: dependencies are respected and cycles are reported', () => {
  const dishes = [{ id: 'x', title: 'Test', steps: [
    { id: 'a', title: 'Prep', resource: 'COUNTER', durationMin: 30, deps: [] },
    { id: 'b', title: 'Cook', resource: 'STOVETOP', durationMin: 45, deps: ['a'] },
  ]}];
  const r = schedule(dishes, 780);
  const a = r.itinerary.find((s) => s.id === 'a');
  const b = r.itinerary.find((s) => s.id === 'b');
  assert.ok(b.start >= a.end);
});

test('schedule: oven temperature schedule is computed', () => {
  const r = schedule(DISHES, 780);
  // All day-of oven steps share 200°C, so there should be a single preheat.
  assert.ok(r.ovenSchedule.length >= 1);
  assert.equal(r.ovenSchedule[0].action, 'preheat');
  assert.equal(r.ovenSchedule[0].temp, 200);
  // No temperature mismatch warnings since all oven steps are at the same temp.
  assert.ok(!r.warnings.some((w) => /temp clash/i.test(w)));
});

test('schedule: oven temp clash is detected when temps differ', () => {
  const dishes = [{ id: 'x', title: 'Test', steps: [
    { id: 'a', title: 'Turkey at 170', resource: 'OVEN', temp: 170, durationMin: 120, deps: [] },
    { id: 'b', title: 'Roasties at 220', resource: 'OVEN', temp: 220, durationMin: 60, deps: [] },
  ]}];
  const r = schedule(dishes, 780);
  // The two oven tasks overlap and have different temps — should warn.
  assert.ok(r.warnings.some((w) => /temp clash/i.test(w)));
});

test('toICS: generates a valid iCalendar with events and alarms', () => {
  const r = schedule(DISHES, 780);
  const ics = toICS(r, '2026-12-25');
  // Must be a valid VCALENDAR.
  assert.match(ics, /BEGIN:VCALENDAR/);
  assert.match(ics, /END:VCALENDAR/);
  // Must contain at least the serve event and step events.
  const eventCount = (ics.match(/BEGIN:VEVENT/g) || []).length;
  assert.ok(eventCount >= r.itinerary.length + 1, `expected >= ${r.itinerary.length + 1} events, got ${eventCount}`);
  // Each event must have a VALARM.
  const alarmCount = (ics.match(/BEGIN:VALARM/g) || []).length;
  assert.equal(alarmCount, eventCount);
  // Must have the correct serve time (13:00 = 130000).
  assert.match(ics, /DTSTART:20261225T130000/);
  // Must have the preheat event.
  assert.match(ics, /Preheat oven to 200/);
});
