import test from 'node:test';
import assert from 'node:assert/strict';
import { reconcileLines, migrateState, freshState } from '../js/store.js';
import {
  SHOPPING_LINES, RETIRED_SHOPPING_LINE_IDS, RETIRED_PRICE_MATCH_KEYS, RETIRED_STEP_IDS,
} from '../js/data.js';

test('fresh seed contains gammon, ice-cream bombe and coconut rice as active lines', () => {
  const state = freshState(SHOPPING_LINES);
  // No held/pending lines remain.
  assert.equal(state.lines.filter((l) => l.qty === null).length, 0);
  assert.equal(state.lines.filter((l) => l.dietClearancePending === true).length, 0);
  assert.equal(state.lines.filter((l) => l.recipeSupplied === true).length, 0);
  assert.equal(state.lines.filter((l) => l.preparationPending === true).length, 0);
  assert.equal(state.lines.filter((l) => l.clearancePending === true).length, 0);
  // Gammon is now an active line with a quantity.
  const gammon = state.lines.find((l) => l.id === 'l40');
  assert.ok(gammon && gammon.qty === 2 && /gammon/i.test(gammon.name));
  // Coconut bombe ingredients are active (dairy-free, homemade condensed coconut milk).
  const coconutCream = state.lines.find((l) => l.id === 'l41');
  assert.ok(coconutCream && coconutCream.qty === 2 && /coconut cream/i.test(coconutCream.name));
  const bombeMilk = state.lines.find((l) => l.id === 'l47');
  assert.ok(bombeMilk && bombeMilk.qty === 1.2 && /coconut milk/i.test(bombeMilk.name));
  const strawberries = state.lines.find((l) => l.id === 'l48');
  assert.ok(strawberries && strawberries.qty === 0.3 && /strawberries/i.test(strawberries.name));
  // Coconut rice pudding ingredients are active.
  const cocoMilk = state.lines.find((l) => l.id === 'l42');
  assert.ok(cocoMilk && cocoMilk.qty === 0.8 && /coconut/i.test(cocoMilk.name));
  for (const id of RETIRED_SHOPPING_LINE_IDS) assert.ok(!state.lines.some((l) => l.id === id));
});

test('reconcileLines removes retired IDs but preserves other user state', () => {
  const saved = [
    { id: 'l01', name: 'Boneless chicken', qty: 1.8, unit: 'kg', ticked: true, pantry: false },
    { id: 'l28', name: 'Retired dessert ingredient', qty: 0.8, unit: 'L', ticked: true },
  ];
  const lines = reconcileLines(saved, SHOPPING_LINES);
  assert.equal(lines.find((l) => l.id === 'l01').ticked, true);
  for (const id of RETIRED_SHOPPING_LINE_IDS) assert.ok(!lines.some((l) => l.id === id));
  // Gammon is now an active line.
  const gammon = lines.find((l) => l.id === 'l40');
  assert.ok(gammon && gammon.qty === 2);
  // No held/pending lines.
  assert.equal(lines.filter((l) => l.clearancePending === true).length, 0);
  assert.equal(lines.filter((l) => l.dietClearancePending === true).length, 0);
  assert.equal(lines.filter((l) => l.recipeSupplied === true).length, 0);
});

test('migrateState removes retired prices and step durations', () => {
  const parsed = {
    version: 1,
    lines: [{ id: 'l01', name: 'Boneless chicken', qty: 1.8, unit: 'kg', ticked: true, pantry: false }],
    customPrices: [
      { id: 'keep', matchKey: 'chicken-boneless' },
    ],
    durations: { s19: 20 },
    timers: [],
  };
  const state = migrateState(parsed, SHOPPING_LINES);
  assert.deepEqual(state.customPrices.map((p) => p.id), ['keep']);
  assert.equal(state.durations.s19, 20);
  assert.ok(state.lines.every((l) => !RETIRED_SHOPPING_LINE_IDS.includes(l.id)));
  // No held/pending lines in migrated state.
  assert.equal(state.lines.filter((l) => l.clearancePending === true).length, 0);
  assert.equal(state.lines.filter((l) => l.dietClearancePending === true).length, 0);
  assert.equal(state.lines.filter((l) => l.recipeSupplied === true).length, 0);
  assert.equal(state.lines.filter((l) => l.preparationPending === true).length, 0);
});
