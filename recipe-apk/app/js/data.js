// Seed data. Every recipe/quantity/clock time comes from christmas-lunch-menu/MENU.md.
// Every price comes from VERIFIED-PRICES.md (real, source-linked, dated).
// No price is invented here: null means "unpriced". Step durations are estimated
// using a Home Kitchen Time Framework (WCET + active/passive task classification).

export const STORES = [
  { id: 'pnp', name: 'Pick n Pay', short: 'PnP', hours: 'Mon–Sat 06:30–20:00 · Sun 06:30–19:00', closed: ['2026-12-25-note'], note: 'Corner Masonic & Gluckman St, Port Alfred' },
  { id: 'woolworths', name: 'Woolworths', short: 'Woolies', hours: 'Online listings used — local store hours not verified', closed: [], note: 'Guzzle lists no current Port Alfred catalogue specials' },
  { id: 'spar', name: 'Spar', short: 'Spar', hours: 'Mon–Fri 07:00–19:00 · Sat 07:00–19:00 · Sun 07:30–17:00', closed: ['2026-12-25'], note: '32–36 Biscay Rd, Port Alfred — CLOSED CHRISTMAS DAY' },
];

export const SOURCES = {
  pnpCatalogue: 'https://cdnm.heyzine.com/flip-book/pdf/2e4baf279fe06cfb532f5802ec2764b23103d818.pdf',
  sparPortAlfred: 'https://www.guzzle.co.za/spar/port-alfred',
  woolChicken: 'https://www.woolworths.co.za/cat/Chicken-Portions-Other/_/N-1bisvo2',
  woolPotatoes: 'https://www.woolworths.co.za/cat/_/N-tc3vp2',
  woolCauli: 'https://www.woolworths.co.za/cat/Broccoli-Cauliflower/_/N-0Z33kgtk',
  woolCucumber: 'https://www.woolworths.co.za/cat/Foo/WCellar/Food/_/N-1z13sk5',
  woolFood: 'https://www.woolworths.co.za/browse/food',
  woolProduce: 'https://www.woolworths.co.za/cat/Fresh-fruit-vegetables/_/N-1ynze84',
  woolPantry: 'https://www.woolworths.co.za/cat/Food/Pantry/_/N-1ynze8v',
};

// priceInCents / normalisedUnitPriceInCents are cents (ZAR).
// normalised unit = per kg for weight, per litre for volume, per item otherwise.
export const PRICE_ENTRIES = [
  { id: 'pnp-chicken-breast', store: 'pnp', matchKey: 'chicken-boneless', product: 'PnP Fresh Skinless Chicken Breast Fillets 4s or 12s', packQty: 1, packUnit: 'kg', priceCents: 7999, unitCents: 7999, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: true, loyalty: false, likeForLike: true, note: 'Per kg. Catalogue valid 16–22 Nov 2026. Prices include VAT.' },
  { id: 'pnp-chicken-drumstick', store: 'pnp', matchKey: 'chicken-boneless', product: 'PnP Fresh Chicken 4 Drumsticks & 4 Thighs', packQty: 1, packUnit: 'kg', priceCents: 7699, unitCents: 7699, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: true, loyalty: false, likeForLike: false, note: 'Bone-in — NOT like-for-like with the boneless requirement for both hosts in their 80s, including Host A.' },
  { id: 'pnp-potatoes-bundle', store: 'pnp', matchKey: 'potatoes', product: 'PnP All Purpose Potatoes 2 kg (or Tomatoes 1.5 kg / Gem Squash / Carrots bag / Green Peppers 800 g)', packQty: 2, packUnit: 'kg', priceCents: 3500, unitCents: 1750, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: true, loyalty: false, likeForLike: true, bundle: 'BUY ANY 4 qualifying items (bundle)', bundleMinItems: 4, bundleQualifyingKeys: ['potatoes', 'tomatoes'], note: 'Bundle-derived price per 2 kg; applies ONLY with 4 qualifying items in the basket.' },
  { id: 'pnp-blueberries', store: 'pnp', matchKey: 'berries', product: 'PnP Blueberries on the Run', packQty: null, packUnit: 'pack', priceCents: 4500, unitCents: null, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: true, loyalty: false, likeForLike: false, bundle: 'Two-item bundle (base pack size not stated)', note: 'Pack size not stated — no usable unit price.' },
  { id: 'pnp-mushrooms', store: 'pnp', matchKey: 'mushrooms', product: 'PnP Chopped Mixed Mushrooms 400 g', packQty: 0.4, packUnit: 'kg', priceCents: null, unitCents: null, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: true, loyalty: true, likeForLike: false, bundle: 'Two-item saving (no base price listed)', note: 'No base price in the catalogue — no usable price.' },
  { id: 'pnp-fruitcake-alcfree', store: 'pnp', matchKey: 'extras-pudding', product: 'PnP Fruit Cake Alcohol Free 350 g', packQty: 0.35, packUnit: 'kg', priceCents: 5999, unitCents: null, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: false, loyalty: false, likeForLike: true, dietary: ['SUGAR', 'WHEAT', 'DAIRY'], note: 'Alcohol-free option for the extras sideboard; not for Host A (one of the hosts).' },
  { id: 'pnp-brandy-pudding', store: 'pnp', matchKey: 'extras-pudding', product: 'PnP Brandy Pudding 450 g', packQty: 0.45, packUnit: 'kg', priceCents: 14999, unitCents: null, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: false, loyalty: false, likeForLike: false, excluded: 'ALCOHOL_FREE', note: 'EXCLUDED — contains alcohol.' },
  { id: 'pnp-brandy-cake', store: 'pnp', matchKey: 'extras-pudding', product: 'PnP Brandy Christmas Fruit Cake 350 g', packQty: 0.35, packUnit: 'kg', priceCents: 7999, unitCents: null, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: false, loyalty: false, likeForLike: false, excluded: 'ALCOHOL_FREE', note: 'EXCLUDED — contains alcohol.' },
  { id: 'spar-chicken-frozen', store: 'spar', matchKey: 'chicken-boneless', product: 'SPAR IQF Mixed Chicken Portions 2 kg', packQty: 2, packUnit: 'kg', priceCents: 7999, unitCents: 4000, validFrom: '2026-11-09', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'Cheapest per kg but FROZEN, bone-in, mixed portions — not like-for-like.' },
  { id: 'spar-rice-parboiled', store: 'spar', matchKey: 'brown-rice', product: 'Spekko Long Grain Parboiled White Rice 2 kg', packQty: 2, packUnit: 'kg', priceCents: 3299, unitCents: 1650, validFrom: '2026-11-09', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'Different product — menu needs brown rice. Not like-for-like.' },
  { id: 'spar-oil-blend', store: 'spar', matchKey: 'olive-oil', product: 'B-Well Omega 3 Cooking Oil 2 L', packQty: 2, packUnit: 'L', priceCents: 5999, unitCents: 3000, validFrom: '2026-11-09', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'Different product — menu needs olive oil. Not like-for-like.' },
  { id: 'spar-mixed-veg-expired', store: 'spar', matchKey: 'frozen-veg', product: 'Harvestime Frozen Mixed Vegetables 1 kg', packQty: 1, packUnit: 'kg', priceCents: 4699, unitCents: 4699, validFrom: '2026-10-07', validTo: '2026-10-18', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'EXPIRED catalogue (07–18 Oct 2026) — kept only to demonstrate auto-expiry.' },
  { id: 'wool-chicken-breast-15', store: 'woolworths', matchKey: 'chicken-boneless', product: 'Skinless Chicken Breast Fillets Avg 1.5 kg', packQty: 1.5, packUnit: 'kg', priceCents: 18749, unitCents: 12499, validFrom: '2026-11-19', validTo: '2026-11-22', source: 'STORE_LISTING', url: SOURCES.woolChicken, promotion: false, loyalty: false, likeForLike: true, note: 'Online listing, retrieved 19 Nov 2026. Promotions in store and online may vary.' },
  { id: 'wool-chicken-thigh', store: 'woolworths', matchKey: 'chicken-boneless', product: 'Skinless Chicken Thigh Fillets Avg 700 g', packQty: 0.7, packUnit: 'kg', priceCents: 16559, unitCents: 23999, validFrom: '2026-11-19', validTo: '2026-11-22', source: 'STORE_LISTING', url: SOURCES.woolChicken, promotion: false, loyalty: false, likeForLike: true, note: 'Online listing, retrieved 19 Nov 2026.' },
  { id: 'wool-chicken-breast-450', store: 'woolworths', matchKey: 'chicken-boneless', product: 'Skinless Chicken Breast Avg 450 g', packQty: 0.45, packUnit: 'kg', priceCents: 7799, unitCents: 12999, validFrom: '2026-11-19', validTo: '2026-11-22', source: 'STORE_LISTING', url: SOURCES.woolChicken, promotion: false, loyalty: false, likeForLike: true, note: 'Online listing, retrieved 19 Nov 2026.' },
  { id: 'wool-chicken-portions', store: 'woolworths', matchKey: 'chicken-boneless', product: 'Chicken Portions Avg 1.5 kg', packQty: 1.5, packUnit: 'kg', priceCents: 17249, unitCents: 11499, validFrom: '2026-11-19', validTo: '2026-11-22', source: 'STORE_LISTING', url: SOURCES.woolChicken, promotion: false, loyalty: false, likeForLike: false, note: 'Bone-in — not like-for-like with boneless.' },
  { id: 'wool-potatoes', store: 'woolworths', matchKey: 'potatoes', product: 'Medium Potatoes 2 kg', packQty: 2, packUnit: 'kg', priceCents: 3999, unitCents: 2000, validFrom: '2026-11-19', validTo: '2026-11-22', source: 'STORE_LISTING', url: SOURCES.woolPotatoes, promotion: false, loyalty: false, likeForLike: true, note: 'Online listing; pack price and per-kg equivalent are derived from the price records.' },
  { id: 'wool-cauliflower', store: 'woolworths', matchKey: 'cauliflower', product: 'Whole Cauliflower Avg 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 3504, unitCents: 7300, validFrom: '2026-11-19', validTo: '2026-11-22', source: 'STORE_LISTING', url: SOURCES.woolCauli, promotion: false, loyalty: false, likeForLike: true, note: 'Single source — no price at PnP or Spar.' },
  { id: 'wool-cucumber', store: 'woolworths', matchKey: 'cucumber', product: 'English Cucumber', packQty: 1, packUnit: 'each', priceCents: 1999, unitCents: 1999, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolCucumber, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online listing, retrieved 28 Nov 2026. Per cucumber.' },

  // Woolworths online store-listing prices, retrieved 28 Nov 2026 from woolworths.co.za.
  // These are current retail prices (not catalogue specials), valid through Christmas shopping.
  { id: 'wool-chicken-breast-28', store: 'woolworths', matchKey: 'chicken-boneless', product: 'Skinless Chicken Breast Fillets 1.5 kg', packQty: 1.5, packUnit: 'kg', priceCents: 18749, unitCents: 12499, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolChicken, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R124.99/kg.' },
  { id: 'wool-potatoes-28', store: 'woolworths', matchKey: 'potatoes', product: 'Baby Potatoes 2 kg', packQty: 2, packUnit: 'kg', priceCents: 5499, unitCents: 2750, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPotatoes, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R54.99 per 2 kg = R27.50/kg.' },
  { id: 'wool-cauliflower-28', store: 'woolworths', matchKey: 'cauliflower', product: 'Whole Cauliflower Avg 500 g', packQty: 1, packUnit: 'head', priceCents: 3504, unitCents: 3504, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolCauli, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. ~R35.04 per head (R73/kg, avg 500 g).' },
  { id: 'wool-brown-rice', store: 'woolworths', matchKey: 'brown-rice', product: 'Brown Rice 2 kg', packQty: 2, packUnit: 'kg', priceCents: 8899, unitCents: 4450, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R88.99 per 2 kg = R44.50/kg.' },
  { id: 'wool-lentils', store: 'woolworths', matchKey: 'lentils', product: 'Brown/Red Lentils 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 5699, unitCents: 11400, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R56.99 per 500 g = R114/kg.' },
  { id: 'wool-cornflour', store: 'woolworths', matchKey: 'cornflour', product: 'Maizena Cornflour 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 3999, unitCents: 8000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R39.99 per 500 g = R80/kg.' },
  { id: 'wool-green-beans', store: 'woolworths', matchKey: 'green-beans', product: 'Green Beans 350 g', packQty: 0.35, packUnit: 'kg', priceCents: 2799, unitCents: 8000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R27.99 per 350 g = R80/kg.' },
  { id: 'wool-carrots', store: 'woolworths', matchKey: 'carrots', product: 'Baby Carrots 1 kg', packQty: 1, packUnit: 'kg', priceCents: 1999, unitCents: 2000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R19.99 per 1 kg = R20/kg.' },
  { id: 'wool-courgettes', store: 'woolworths', matchKey: 'courgettes', product: 'Baby Marrows / Courgettes 350 g', packQty: 0.35, packUnit: 'kg', priceCents: 2199, unitCents: 6300, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R21.99 per 350 g = R63/kg.' },
  { id: 'wool-mushrooms', store: 'woolworths', matchKey: 'mushrooms', product: 'Mixed Mushrooms 250 g', packQty: 0.25, packUnit: 'kg', priceCents: 3999, unitCents: 16000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R39.99 per 250 g = R160/kg.' },
  { id: 'wool-leeks', store: 'woolworths', matchKey: 'leeks', product: 'Baby Leeks 2-pack', packQty: 2, packUnit: 'each', priceCents: 2699, unitCents: 1350, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. Baby bag R26.99 for 2.' },
  { id: 'wool-celery', store: 'woolworths', matchKey: 'celery', product: 'Celery 1 head', packQty: 1, packUnit: 'head', priceCents: 2699, unitCents: 2699, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. Baby bag R26.99 each.' },
  { id: 'wool-iceberg', store: 'woolworths', matchKey: 'salad-leaves', product: 'Iceberg Lettuce each', packQty: 1, packUnit: 'head', priceCents: 2199, unitCents: 2199, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R21.99 each.' },
  { id: 'wool-granny-smith-apples', store: 'woolworths', matchKey: 'granny-smith-apples', product: 'Granny Smith Apples 4-pack', packQty: 4, packUnit: 'each', priceCents: 3099, unitCents: 775, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R30.99 for 4-pack. Also 1.5 kg bag R44.99. Tart green apples — avoid sweet red varieties.' },
  { id: 'wool-avocado', store: 'woolworths', matchKey: 'avocado', product: 'Loose Avocado each', packQty: 1, packUnit: 'each', priceCents: 1799, unitCents: 1799, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. ~R17.99 each.' },
  { id: 'wool-radish', store: 'woolworths', matchKey: 'radish', product: 'Celery/Radish Mix baby bag', packQty: 1, packUnit: 'bunch', priceCents: 1500, unitCents: 1500, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. Baby bag ~R26.99 mixed; estimated R15 for radish portion.' },
  { id: 'wool-tomatoes', store: 'woolworths', matchKey: 'tomatoes', product: 'Salad Tomatoes 1.5 kg', packQty: 1.5, packUnit: 'kg', priceCents: 4899, unitCents: 3300, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R48.99 per 1.5 kg = R33/kg (bulk salad tomatoes).' },
  { id: 'wool-peppers', store: 'woolworths', matchKey: 'peppers', product: '3 Colour Peppers pack', packQty: 3, packUnit: 'each', priceCents: 4699, unitCents: 1566, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R46.99 for 3 peppers.' },
  { id: 'wool-basil', store: 'woolworths', matchKey: 'basil', product: 'Fresh Basil 30 g', packQty: 1, packUnit: 'bunch', priceCents: 1399, unitCents: 1399, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R13.99 per 30 g bunch.' },
  { id: 'wool-white-beans', store: 'woolworths', matchKey: 'white-beans', product: 'Butter Beans in Brine 400 g (buy 2 for R45)', packQty: 0.8, packUnit: 'kg', priceCents: 4500, unitCents: 5625, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: true, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R28.99 each; buy 2 for R45 (800 g total).' },
  { id: 'wool-rice-cakes', store: 'woolworths', matchKey: 'rice-cakes', product: 'Plain Rice Cakes 100 g', packQty: 1, packUnit: 'pack', priceCents: 2799, unitCents: 2799, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R27.99 per 100 g pack.' },
  { id: 'wool-almonds', store: 'woolworths', matchKey: 'almonds', product: 'Raw Almonds 100 g', packQty: 0.1, packUnit: 'kg', priceCents: 4299, unitCents: 43000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R42.99 per 100 g = R430/kg.' },
  { id: 'wool-pumpkin-seeds', store: 'woolworths', matchKey: 'pumpkin-seeds', product: 'Pumpkin Seeds 250 g', packQty: 0.25, packUnit: 'kg', priceCents: 8999, unitCents: 36000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R89.99 per 250 g = R360/kg.' },
  { id: 'wool-sunflower-seeds', store: 'woolworths', matchKey: 'sunflower-seeds', product: 'Sunflower Seeds 250 g', packQty: 0.25, packUnit: 'kg', priceCents: 4499, unitCents: 18000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R44.99 per 250 g = R180/kg.' },
  { id: 'wool-pecans', store: 'woolworths', matchKey: 'pecans', product: 'Raw Pecan Nuts 200 g', packQty: 0.2, packUnit: 'kg', priceCents: 13499, unitCents: 67500, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R134.99 per 200 g = R675/kg.' },
  { id: 'wool-pears', store: 'woolworths', matchKey: 'pears', product: 'Forelle Pears 1 kg (~10 small)', packQty: 10, packUnit: 'each', priceCents: 3999, unitCents: 400, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R39.99 per 1 kg bag (~10 small pears).' },
  { id: 'wool-lemons', store: 'woolworths', matchKey: 'lemons', product: 'Lemons 850 g bag (~10 lemons)', packQty: 10, packUnit: 'each', priceCents: 3799, unitCents: 380, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R37.99 per 850 g bag (~10 lemons).' },
  { id: 'wool-garlic', store: 'woolworths', matchKey: 'garlic', product: 'Garlic 120 g (2 heads)', packQty: 2, packUnit: 'head', priceCents: 4899, unitCents: 2450, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R48.99 per 120 g pack (2 heads).' },
  { id: 'wool-herbs', store: 'woolworths', matchKey: 'herbs', product: 'Fresh herbs 30 g each × 5 varieties', packQty: 5, packUnit: 'bunch', priceCents: 6995, unitCents: 1399, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R13.99 each × 5 (rosemary, thyme, parsley, dill, mint). Bundle of 5.' },
  { id: 'wool-olive-oil', store: 'woolworths', matchKey: 'olive-oil', product: 'Delicate EV Olive Oil 250 ml', packQty: 1, packUnit: 'set', priceCents: 12999, unitCents: 12999, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R129.99 per 250 ml bottle. Pantry set line includes oil, cinnamon, nutmeg, pepper, salt.' },

  // Gammon, coconut bombe and coconut rice pudding ingredients — added per user request.
  { id: 'spar-gammon', store: 'spar', matchKey: 'gammon', product: 'Spar Boneless Smoked Gammon per kg', packQty: 1, packUnit: 'kg', priceCents: 8999, unitCents: 8999, validFrom: '2026-11-23', validTo: '2026-12-06', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: true, note: 'Spar Port Alfred specials, 23 Nov–6 Dec 2026. R89.99/kg. Cured/processed pork — not for Host A or Guest B.' },
  { id: 'pnp-gammon', store: 'pnp', matchKey: 'gammon', product: 'PnP Smoked Boneless Gammon (avg 1.8 kg)', packQty: 1, packUnit: 'kg', priceCents: 8999, unitCents: 8999, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/pnpstorefront/pnp/en/All-Products/Meat,-Poultry-&-Seafood/Meat-&-Poultry/Pork/PnP-Smoked-Boneless-Gammon---Avg-Weight-1-8kg/p/000000000000715995_EA', promotion: false, loyalty: true, likeForLike: true, note: 'Pick n Pay online listing. PnP Smoked Boneless Gammon, avg weight 1.8 kg. R89.99/kg (R161.98 per joint). Retrieved 19 Nov 2026 from pnp.co.za. Cured/processed pork — not for Host A or Guest B.' },
  { id: 'wool-coconut-cream', store: 'woolworths', matchKey: 'coconut-cream', product: 'Coconut Cream 400 ml tin', packQty: 1, packUnit: 'tin', priceCents: 3999, unitCents: 3999, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R39.99 per 400 ml tin. Need 600 ml — buy 2 tins (R79.98 total). Full-fat coconut cream, not lite. Dairy-free.' },

  { id: 'wool-frozen-strawberries', store: 'woolworths', matchKey: 'frozen-strawberries', product: 'Frozen Strawberries 350 g', packQty: 0.35, packUnit: 'kg', priceCents: 7999, unitCents: 22854, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolFood, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R79.99 per 350 g = R228.57/kg. Need 300 g — buy 1 pack.' },
  { id: 'wool-coconut-milk', store: 'woolworths', matchKey: 'coconut-milk', product: 'Coconut Milk 400 ml tin', packQty: 0.4, packUnit: 'L', priceCents: 1699, unitCents: 4248, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R16.99 per 400 ml tin. Need 800 ml — buy 2 tins. Check label for no added sugar.' },
  { id: 'wool-dessert-rice', store: 'woolworths', matchKey: 'dessert-rice', product: 'Arborio / Dessert Rice 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 2999, unitCents: 5998, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R29.99 per 500 g = R59.98/kg. Need 150 g.' },
  { id: 'wool-vanilla-pod', store: 'woolworths', matchKey: 'vanilla-pod', product: 'Vanilla Pods 2-pack', packQty: 2, packUnit: 'each', priceCents: 3999, unitCents: 2000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R39.99 for 2 pods. Use pod, not extract — alcohol-free table.' },
  { id: 'wool-berries', store: 'woolworths', matchKey: 'berries', product: 'Mixed Berries 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 6999, unitCents: 13998, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolProduce, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R69.99 per 500 g punnet. Fresh or frozen mixed berries.' },
  { id: 'wool-toasted-coconut', store: 'woolworths', matchKey: 'toasted-coconut', product: 'Desiccated Coconut 200 g', packQty: 0.2, packUnit: 'kg', priceCents: 2499, unitCents: 12500, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R24.99 per 200 g = R125/kg. Need 100 g. Toast in a dry pan before serving.' },
  { id: 'wool-brown-sugar', store: 'woolworths', matchKey: 'brown-sugar', product: 'Light Brown Sugar 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 1999, unitCents: 4000, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R19.99 per 500 g. For gammon glaze.' },
  { id: 'wool-white-sugar', store: 'woolworths', matchKey: 'white-sugar', product: 'White Granulated Sugar 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 1799, unitCents: 3600, validFrom: '2026-11-28', validTo: '2026-12-31', source: 'STORE_LISTING', url: SOURCES.woolPantry, promotion: false, loyalty: false, likeForLike: true, note: 'Woolworths online, 28 Nov 2026. R17.99 per 500 g. For making condensed coconut milk for the bombe.' },

  // Pick n Pay online store-listing prices, retrieved 19 Nov 2026 from pnp.co.za.
  // Source: PnP online store product pages and catalogue specials (cataloguespecials.co.za).
  { id: 'pnp-brown-rice', store: 'pnp', matchKey: 'brown-rice', product: 'Tastic Wholegrain Long Grain Brown Rice 2 kg', packQty: 2, packUnit: 'kg', priceCents: 6499, unitCents: 3250, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/brown-rice-746884408', promotion: false, loyalty: false, likeForLike: true, note: 'PnP online, 19 Nov 2026. R64.99 per 2 kg = R32.50/kg. Also PnP Live Well Brown Rice 2kg R66.99.' },
  { id: 'pnp-lentils', store: 'pnp', matchKey: 'lentils', product: 'Imbo Brown Lentils 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 3899, unitCents: 7800, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/brown-rice-746884408', promotion: false, loyalty: false, likeForLike: true, note: 'PnP online, 19 Nov 2026. Imbo Brown Lentils 500g R38.99 = R78/kg.' },
  { id: 'pnp-mushrooms', store: 'pnp', matchKey: 'mushrooms', product: 'PnP White Mushrooms 250 g', packQty: 0.25, packUnit: 'kg', priceCents: 3499, unitCents: 14000, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/fresh-fruit-and-vegetables-423144840', promotion: true, loyalty: false, likeForLike: true, note: 'PnP online, 19 Nov 2026. R34.99 per 250g (2 for R55). = R140/kg. White button mushrooms.' },
  { id: 'pnp-cucumber', store: 'pnp', matchKey: 'cucumber', product: 'PnP English Cucumber each', packQty: 1, packUnit: 'each', priceCents: 1699, unitCents: 1699, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/fresh-fruit-and-vegetables-423144840', promotion: true, loyalty: true, likeForLike: true, note: 'PnP online, 19 Nov 2026. R16.99 each (2 for R30). English cucumber.' },
  { id: 'pnp-tomatoes', store: 'pnp', matchKey: 'tomatoes', product: 'PnP Tomatoes 1.5 kg', packQty: 1.5, packUnit: 'kg', priceCents: 4999, unitCents: 3333, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/fresh-fruit-and-vegetables-423144840', promotion: false, loyalty: true, likeForLike: true, note: 'PnP online, 19 Nov 2026. R49.99 per 1.5 kg = R33.33/kg. Also Salad Tomatoes 750g R26.99.' },
  { id: 'pnp-celery', store: 'pnp', matchKey: 'celery', product: 'PnP Table Celery Bunch', packQty: 1, packUnit: 'head', priceCents: 2999, unitCents: 2999, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/fresh-fruit-and-vegetables-423144840', promotion: false, loyalty: true, likeForLike: true, note: 'PnP online, 19 Nov 2026. R29.99 per bunch.' },
  { id: 'pnp-granny-smith-apples', store: 'pnp', matchKey: 'granny-smith-apples', product: 'PnP Granny Smith Apples 1.5 kg', packQty: 1.5, packUnit: 'kg', priceCents: 3499, unitCents: 2333, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/fresh-fruit-and-vegetables-423144840', promotion: false, loyalty: true, likeForLike: true, note: 'PnP online, 19 Nov 2026. R34.99 per 1.5 kg = R23.33/kg. Cheaper than Woolworths.' },
  { id: 'pnp-peppers', store: 'pnp', matchKey: 'peppers', product: 'PnP Robot Pepper 3 Pack (3 colour)', packQty: 3, packUnit: 'each', priceCents: 4499, unitCents: 1500, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/fresh-fruit-and-vegetables-423144840', promotion: false, loyalty: true, likeForLike: true, note: 'PnP online, 19 Nov 2026. R44.99 for 3 colour peppers. Also Green Peppers 800g R39.99.' },
  { id: 'pnp-frozen-strawberries', store: 'pnp', matchKey: 'frozen-strawberries', product: 'PnP Live Well Frozen Strawberries 500 g', packQty: 0.5, packUnit: 'kg', priceCents: 5999, unitCents: 11998, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/frozen-fruit-556619069', promotion: false, loyalty: false, likeForLike: true, note: 'PnP online, 19 Nov 2026. R59.99 per 500 g = R119.98/kg. Need 300 g — 1 pack is plenty.' },
  { id: 'pnp-coconut-milk', store: 'pnp', matchKey: 'coconut-milk', product: 'Mayfair Coconut Milk 400 ml', packQty: 0.4, packUnit: 'L', priceCents: 2199, unitCents: 5498, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.cataloguespecials.co.za/specials/milk/pick-n-pay', promotion: false, loyalty: false, likeForLike: true, note: 'PnP, 19 Nov 2026. R21.99 per 400ml tin. Need 800ml — buy 2 tins.' },
  { id: 'pnp-olive-oil', store: 'pnp', matchKey: 'olive-oil', product: 'PnP Live Well Extra Virgin Olive Oil 500 ml', packQty: 1, packUnit: 'set', priceCents: 12699, unitCents: 12699, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/c/grocery', promotion: false, loyalty: false, likeForLike: true, note: 'PnP online, 19 Nov 2026. R126.99 per 500ml. EV olive oil. Also 1L R199.99 on promo.' },

  { id: 'pnp-chicken-breast', store: 'pnp', matchKey: 'chicken-boneless', product: 'PnP Fresh Skinless Chicken Breast Fillets per kg', packQty: 1, packUnit: 'kg', priceCents: 7999, unitCents: 7999, validFrom: '2026-11-16', validTo: '2026-11-22', source: 'CATALOGUE', url: SOURCES.pnpCatalogue, promotion: true, loyalty: false, likeForLike: true, note: 'PnP Eastern Cape catalogue, 16–22 Nov 2026. R79.99/kg. EXPIRED — re-verify at till. Was the cheapest boneless option.' },
  { id: 'pnp-chicken-espetada', store: 'pnp', matchKey: 'chicken-espetada', product: 'PnP Braai Chicken Espetada (Moroccan or Mediterranean marinade)', packQty: 0.9, packUnit: 'kg', priceCents: 10799, unitCents: 11999, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/pnp-beef-espetada-p-kg/p/000000000000714323_EA', promotion: false, loyalty: false, likeForLike: true, note: 'PnP online, 19 Nov 2026. R107.99 per pack (avg 900 g) = R119.99/kg. Pre-marinated skewers. Check label for alcohol/vinegar/sugar.' },
  { id: 'pnp-beef-espetada', store: 'pnp', matchKey: 'beef-espetada', product: 'PnP Beef Espetada (plain, avg 1 kg)', packQty: 1, packUnit: 'kg', priceCents: 17999, unitCents: 17999, validFrom: '2026-11-19', validTo: '2026-12-31', source: 'STORE_LISTING', url: 'https://www.pnp.co.za/pnp-beef-espetada-p-kg/p/000000000000714323_EA', promotion: false, loyalty: false, likeForLike: true, note: 'PnP online, 19 Nov 2026. R179.99/kg, avg weight 1.0 kg. Plain beef skewers. Also available: Beef Rump Espetada Pepper & Garlic (check label). Avoid Tequila & Lemon marinade (contains alcohol).' },

  // Spar Eastern Cape specials, 23 Nov – 6 Dec 2026. Source: guzzle.co.za/spar.
  // Many Spar items are NOT like-for-like (bone-in chicken, white rice, sunflower oil).
  { id: 'spar-gammon-ec', store: 'spar', matchKey: 'gammon', product: 'SPAR Tender & Tasty Boneless Gammon (uncooked) per kg', packQty: 1, packUnit: 'kg', priceCents: 8999, unitCents: 8999, validFrom: '2026-11-23', validTo: '2026-12-06', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: true, note: 'Spar Eastern Cape specials, 23 Nov–6 Dec 2026. R89.99/kg. Boneless gammon, uncooked.' },
  { id: 'spar-chicken-whole', store: 'spar', matchKey: 'chicken-boneless', product: 'Farmer Brown Fresh Whole Chicken with Giblets per kg', packQty: 1, packUnit: 'kg', priceCents: 4999, unitCents: 4999, validFrom: '2026-11-23', validTo: '2026-12-06', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'Spar EC, 23 Nov–6 Dec 2026. R49.99/kg. WHOLE chicken with giblets — bone-in, not boneless. Cheapest but not like-for-like.' },
  { id: 'spar-chicken-star', store: 'spar', matchKey: 'chicken-boneless', product: 'Homegrown Free-Range Fresh Chicken Star Pack 4 Drums & 4 Thighs', packQty: 1, packUnit: 'pack', priceCents: 8999, unitCents: 8999, validFrom: '2026-11-23', validTo: '2026-12-06', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'Spar EC, 23 Nov–6 Dec 2026. R89.99 per pack. Bone-in drums & thighs — not boneless fillets.' },
  { id: 'spar-rice-white', store: 'spar', matchKey: 'brown-rice', product: 'Tastic Parboiled Rice 2 kg', packQty: 2, packUnit: 'kg', priceCents: 3299, unitCents: 1650, validFrom: '2026-11-23', validTo: '2026-12-06', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'Spar EC, 23 Nov–6 Dec 2026. R32.99 per 2kg. WHITE parboiled rice — menu needs BROWN rice. Not like-for-like.' },
  { id: 'spar-sunflower-oil', store: 'spar', matchKey: 'olive-oil', product: 'SPAR Sunflower Oil 4 litre', packQty: 4, packUnit: 'L', priceCents: 13499, unitCents: 3375, validFrom: '2026-11-23', validTo: '2026-12-06', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: false, note: 'Spar EC, 23 Nov–6 Dec 2026. R134.99 per 4L. Sunflower oil — menu needs OLIVE oil. Not like-for-like.' },
  { id: 'spar-potatoes', store: 'spar', matchKey: 'potatoes', product: 'SPAR freshline Potatoes 3 kg', packQty: 3, packUnit: 'kg', priceCents: 4999, unitCents: 1667, validFrom: '2026-11-23', validTo: '2026-12-06', source: 'CATALOGUE', url: SOURCES.sparPortAlfred, promotion: true, loyalty: false, likeForLike: true, note: 'Spar EC, 23 Nov–6 Dec 2026. R49.99 per 3kg = R16.67/kg. Freshline potatoes.' },
];

// Line IDs and step IDs retired with the former rice-based dessert. store.js uses these
// to migrate saved version-1 state without discarding user settings or other local data.
export const RETIRED_SHOPPING_LINE_IDS = ['l28', 'l29', 'l30', 'l31', 'l32'];
export const RETIRED_PRICE_MATCH_KEYS = ['cream', 'condensed-milk', 'fresh-cherries', 'fennel', 'condensed-coconut-milk', 'chicken-espetada', 'beef-espetada'];
export const RETIRED_STEP_IDS = ['s18'];

// Maps each cooking step to the recipe whose method applies.
// null = no recipe method (e.g. plating, chilling drinks).
export const STEP_RECIPE_MAP = {
  s1: 'r1',   // white bean dip
  s2: 'r2',   // almonds & pumpkin seeds
  s3: null,   // chill drinks — no recipe
  s4: 'r3',   // salad slice
  s5: 'r3',   // salad dress
  s6: 'r6',   // roast hasselback potatoes
  s7: 'r4',   // bake honey harissa chicken
  s8: 'r4',   // harissa-honey sauce + toss
  s9: 'r5',   // gravy
  s10: 'r7',  // pilaf
  s11: 'r8',  // cauliflower purée
  s12: 'r9',  // roast veg
  s13: 'r10', // stuffing bake
  s14: 'r11', // relish
  s15: 'r6',  // slice hasselback potatoes
  s16: 'r4',  // cube + coat chicken
  s17: 'r5',  // prep gravy
  s19: 'r15', // bake pears
  s20: 'r9',  // trim veg
  s21: 'r10', // chop & sweat stuffing
  s22: null,  // plate & present — no recipe
  s23: 'r14', // simmer gammon
  s24: 'r14', // gammon glaze + bake
  s25: 'r14', // gammon rest + slice
  s26: 'r17', // coconut rice pudding
  s27: 'r4',  // tahini ranch (served with chicken)
};

// Explicit held menu items: a preparation placeholder, a recipe-supplied ice-cream
// bombe (now dairy-free), and an optional candidate for Host A review.
export const MENU_PLACEHOLDERS = [];

// matchKey links a shopping line to comparable price entries. null = no verified price anywhere.
// qty: null marks held lines with no numeric quantity; recipeSupplied/dietClearancePending
// lines show source details in notes but stay held from shopping and price entry.
// clearancePending lines show previous quantities for review but stay held too.
export const SHOPPING_LINES = [
  { id: 'l01', name: 'Boneless chicken breasts or thighs, cubed', qty: 1.5, unit: 'kg', category: 'Meat & poultry', matchKey: 'chicken-boneless', flags: ['CHICKEN_ONLY'] },
  { id: 'l03', name: 'Medium potatoes', qty: 1.5, unit: 'kg', category: 'Fruit & veg', matchKey: 'potatoes', bundleQ: true },
  { id: 'l04', name: 'Brown rice', qty: 0.4, unit: 'kg', category: 'Pantry', matchKey: 'brown-rice' },
  { id: 'l05', name: 'Brown / red lentils', qty: 0.2, unit: 'kg', category: 'Pantry', matchKey: 'lentils' },
  { id: 'l06', name: 'Cornflour (Maizena)', qty: 0.1, unit: 'kg', category: 'Pantry', matchKey: 'cornflour' },
  { id: 'l07', name: 'Cauliflower', qty: 2, unit: 'head', category: 'Fruit & veg', matchKey: 'cauliflower' },
  { id: 'l08', name: 'Green beans', qty: 0.4, unit: 'kg', category: 'Fruit & veg', matchKey: 'green-beans' },
  { id: 'l09', name: 'Baby carrots', qty: 0.4, unit: 'kg', category: 'Fruit & veg', matchKey: 'carrots' },
  { id: 'l10', name: 'Courgettes', qty: 0.4, unit: 'kg', category: 'Fruit & veg', matchKey: 'courgettes' },
  { id: 'l11', name: 'Mushrooms', qty: 0.4, unit: 'kg', category: 'Fruit & veg', matchKey: 'mushrooms' },
  { id: 'l12', name: 'Leeks', qty: 3, unit: 'each', category: 'Fruit & veg', matchKey: 'leeks' },
  { id: 'l13', name: 'Celery (2 heads — salad + stuffing bake)', qty: 2, unit: 'head', category: 'Fruit & veg', matchKey: 'celery' },
  { id: 'l14', name: 'Salad leaves', qty: 2, unit: 'head', category: 'Fruit & veg', matchKey: 'salad-leaves' },
  { id: 'l15', name: 'Cucumber', qty: 3, unit: 'each', category: 'Fruit & veg', matchKey: 'cucumber' },
  { id: 'l16', name: 'Granny Smith apples (tart, not sweet red)', qty: 4, unit: 'each', category: 'Fruit & veg', matchKey: 'granny-smith-apples', note: 'Woolworths 4-pack R30.99 or PnP 1.5kg R34.99. Keep refrigerated; add to salad shortly before serving.' },
  { id: 'l17', name: 'Avocado', qty: 3, unit: 'each', category: 'Fruit & veg', matchKey: 'avocado' },
  { id: 'l18', name: 'Radish', qty: 1, unit: 'bunch', category: 'Fruit & veg', matchKey: 'radish' },
  { id: 'l19', name: 'Tomatoes', qty: 0.6, unit: 'kg', category: 'Fruit & veg', matchKey: 'tomatoes', bundleQ: true },
  { id: 'l20', name: 'Red peppers', qty: 3, unit: 'each', category: 'Fruit & veg', matchKey: 'peppers' },
  { id: 'l21', name: 'Basil', qty: 1, unit: 'bunch', category: 'Herbs', matchKey: 'basil' },
  { id: 'l22', name: 'Cooked white beans', qty: 0.5, unit: 'kg', category: 'Pantry', matchKey: 'white-beans' },
  { id: 'l23', name: 'Rice cakes / rice crackers', qty: 2, unit: 'pack', category: 'Pantry', matchKey: 'rice-cakes' },
  { id: 'l24', name: 'Almonds (finely chopped)', qty: 0.2, unit: 'kg', category: 'Nuts & seeds', matchKey: 'almonds' },
  { id: 'l25', name: 'Pumpkin seeds (finely chopped)', qty: 0.15, unit: 'kg', category: 'Nuts & seeds', matchKey: 'pumpkin-seeds' },
  { id: 'l26', name: 'Sunflower seeds (ground)', qty: 0.1, unit: 'kg', category: 'Nuts & seeds', matchKey: 'sunflower-seeds' },
  { id: 'l27', name: 'Pecans (finely chopped — for pears + bombe)', qty: 0.25, unit: 'kg', category: 'Nuts & seeds', matchKey: 'pecans' },
  { id: 'l33', name: 'Pears (small)', qty: 10, unit: 'each', category: 'Fruit & veg', matchKey: 'pears' },
  { id: 'l34', name: 'Lemons', qty: 10, unit: 'each', category: 'Fruit & veg', matchKey: 'lemons', note: 'Merged from 3 recipes (dip, salad, drinks).' },
  { id: 'l35', name: 'Garlic', qty: 2, unit: 'head', category: 'Fruit & veg', matchKey: 'garlic' },
  { id: 'l36', name: 'Fresh herbs (rosemary, thyme, parsley, dill, mint)', qty: 1, unit: 'bundle', category: 'Herbs', matchKey: 'herbs' },
  { id: 'l37', name: 'Rooibos, mint, decaf coffee, sparkling water, granadilla & lime', qty: 1, unit: 'set', category: 'Drinks', matchKey: 'drinks' },
  { id: 'l38', name: 'Olive oil, cinnamon, nutmeg, pepper, sea salt', qty: 1, unit: 'set', category: 'Pantry', matchKey: 'olive-oil' },
  { id: 'l39', name: 'Cooler + ice packs, large-print labels, separate boards/knives/tongs', qty: 1, unit: 'set', category: 'Kit (bring from home)', matchKey: 'kit', note: 'Separate boards, knives and tongs for the smoked gammon platter.' },
  { id: 'l40', name: 'Smoked gammon joint (~2 kg)', qty: 2, unit: 'kg', category: 'Meat & poultry', matchKey: 'gammon', flags: ['SEPARATE_PLATTER', 'NOT_HOST_A_GUEST_B'], note: 'Spar Port Alfred R89.99/kg (23 Nov–6 Dec). Not for Host A or Guest B. Separate platter, board, knife and tongs.' },
  { id: 'l41', name: 'Full-fat coconut cream (2 tins × 400ml, for coconut bombe)', qty: 2, unit: 'tin', category: 'Pantry', matchKey: 'coconut-cream', note: 'Woolworths R39.99 per 400ml tin. Refrigerate overnight before whipping. Dairy-free.' },
  { id: 'l42', name: 'Coconut milk (for coconut rice pudding)', qty: 0.8, unit: 'L', category: 'Pantry', matchKey: 'coconut-milk' },
  { id: 'l43', name: 'Dessert rice (for coconut rice pudding)', qty: 0.15, unit: 'kg', category: 'Pantry', matchKey: 'dessert-rice' },
  { id: 'l44', name: 'Vanilla pod (for coconut rice pudding)', qty: 1, unit: 'each', category: 'Pantry', matchKey: 'vanilla-pod', note: 'Use pod, not extract — alcohol-free table.' },
  { id: 'l45', name: 'Mixed berries (for coconut rice pudding)', qty: 0.5, unit: 'kg', category: 'Fruit & veg', matchKey: 'berries' },
  { id: 'l46', name: 'Toasted desiccated coconut (for coconut rice pudding)', qty: 0.1, unit: 'kg', category: 'Pantry', matchKey: 'toasted-coconut' },
  { id: 'l47', name: 'Coconut milk (3 tins, to make condensed coconut milk for bombe)', qty: 1.2, unit: 'L', category: 'Pantry', matchKey: 'coconut-milk', note: 'Woolworths R16.99/400ml or PnP R21.99/400ml. Simmer with sugar to make condensed coconut milk — see recipe. Full-fat, not lite.' },
  { id: 'l48', name: 'Frozen strawberries (for coconut bombe)', qty: 0.3, unit: 'kg', category: 'Fruit & veg', matchKey: 'frozen-strawberries', note: 'Woolworths 350g R79.99 or PnP 500g R59.99. Thaw slightly, chop before folding in.' },
  { id: 'l49', name: 'Bowl + cling wrap (coconut bombe equipment)', qty: 1, unit: 'set', category: 'Kit (bring from home)', matchKey: 'kit', note: 'Medium round glass/stainless-steel bowl, cling wrap. Bring from home.' },
  { id: 'l50', name: 'Brown sugar (for gammon glaze)', qty: 0.1, unit: 'kg', category: 'Pantry', matchKey: 'brown-sugar', note: 'For gammon glaze only.' },
  { id: 'l51', name: 'Whole cloves (for gammon)', qty: 1, unit: 'jar', category: 'Pantry', matchKey: 'cloves' },
  { id: 'l53', name: 'White sugar (for homemade condensed coconut milk)', qty: 0.2, unit: 'kg', category: 'Pantry', matchKey: 'white-sugar', note: 'For making condensed coconut milk for the bombe. About 150 g needed.' },
];

// Steps: durationMin is estimated using a Home Kitchen Time Framework combining
// WCET (Worst-Case Execution Time) with active/passive task classification.
// Each step's duration = total wall-clock time (active + passive within the step),
// using the upper end of standard time ranges for a single home cook at 10-portion scale.
//
// FRAMEWORK — standard task benchmarks (10 portions, home kitchen):
//   Active tasks (hands-on):    chopping veg 5-15 min | blitzing/blending 5-10 min |
//                               making dressing 5 min | grilling/turning 10-15 min |
//                               making gravy 10 min | resting meat 5 min
//   Passive tasks (unattended): oven roasting 20-35 min | simmering 20-30 min |
//                               baking 25-35 min | parboiling 8-10 min
//   Mixed steps: total = active + passive, minus overlap where passive time
//   (e.g. oven roasting) can be used for active prep of the next sub-task.
export const DISHES = [
  { id: 'd1', title: 'On arrival', dietary: ['NO_SUGAR', 'NO_YEAST', 'NO_WHEAT', 'NO_DAIRY', 'NO_VINEGAR', 'ALCOHOL_FREE'], steps: [
    { id: 's1', title: 'Lemon–herb white bean dip', resource: 'COUNTER', durationMin: 15, handsOn: true, phase: 'prep', deps: [], img: 'd1.jpg' },
    { id: 's2', title: 'Finely chop roasted almonds & pumpkin seeds', resource: 'COUNTER', durationMin: 10, handsOn: true, phase: 'prep', deps: [], img: 'd2.jpg' },
    { id: 's3', title: 'Chill the unsweetened rooibos & drinks', resource: 'FRIDGE', durationMin: 5, handsOn: false, phase: 'prep', deps: [], img: 'd21.jpg' },
  ]},
  { id: 'd2', title: 'First course — chilled salad', dietary: ['NO_SUGAR', 'NO_YEAST', 'NO_WHEAT', 'NO_DAIRY', 'NO_VINEGAR', 'ALCOHOL_FREE'], steps: [
    { id: 's4', title: 'Slice celery & apple thin, prep cucumber & radish', resource: 'COUNTER', durationMin: 15, handsOn: true, phase: 'day', deps: [], img: 'd3.jpg' },
    { id: 's5', title: 'Dress with lemon juice & olive oil', resource: 'COUNTER', durationMin: 5, handsOn: true, phase: 'day', deps: ['s4'], img: 'd3.jpg' },
  ]},
  { id: 'd3', title: 'Honey harissa chicken & gravy', dietary: ['NO_YEAST', 'NO_WHEAT', 'NO_DAIRY', 'ALCOHOL_FREE', 'CHICKEN_ONLY'], steps: [
    { id: 's6', title: 'Roast hasselback potatoes in oven at 200 °C', resource: 'OVEN', temp: 200, durationMin: 45, handsOn: false, phase: 'day', deps: ['s15'], img: 'd6.jpg' },
    { id: 's7', title: 'Bake honey harissa chicken in oven at 200 °C', resource: 'OVEN', temp: 200, durationMin: 20, handsOn: false, phase: 'day', deps: ['s16', 's12'], img: 'd4.jpg' },
    { id: 's8', title: 'Make harissa-honey sauce on stovetop; toss baked chicken in sauce', resource: 'STOVETOP', durationMin: 10, handsOn: true, phase: 'day', deps: ['s7'], img: 'd4.jpg' },
    { id: 's9', title: 'Lemon & parsley stock-based gravy with cornflour slurry', resource: 'STOVETOP', durationMin: 10, handsOn: true, phase: 'day', deps: ['s17'], img: 'd5.jpg' },
  ]},
  { id: 'd4', title: 'Sides', dietary: ['NO_SUGAR', 'NO_YEAST', 'NO_WHEAT', 'NO_DAIRY', 'NO_VINEGAR', 'ALCOHOL_FREE'], steps: [
    { id: 's10', title: 'Brown rice & lentil pilaf', resource: 'STOVETOP', durationMin: 35, handsOn: true, phase: 'prep', deps: [], img: 'd7.jpg' },
    { id: 's11', title: 'Silky cauliflower purée', resource: 'STOVETOP', durationMin: 20, handsOn: true, phase: 'prep', deps: [], img: 'd8.jpg' },
    { id: 's12', title: 'Roast green beans, carrots & courgettes (batch 2)', resource: 'OVEN', temp: 200, durationMin: 25, handsOn: false, phase: 'day', deps: ['s6', 's20'], img: 'd9.jpg' },
    { id: 's13', title: 'Mushroom, leek & celery stuffing bake (batch 2)', resource: 'OVEN', temp: 200, durationMin: 35, handsOn: false, phase: 'day', deps: ['s6', 's21'], img: 'd10.jpg' },
    { id: 's14', title: 'Tomato, roast pepper & basil relish', resource: 'COUNTER', durationMin: 40, handsOn: true, phase: 'prep', deps: [], img: 'd11.jpg' },
  ]},

  { id: 'd5', title: 'Smoked gammon (separate platter)', dietary: ['SEPARATE_PLATTER', 'NOT_HOST_A_GUEST_B'], steps: [
    { id: 's23', title: 'Simmer gammon with onion & cloves (75 min)', resource: 'STOVETOP', durationMin: 75, handsOn: false, phase: 'day', deps: [], img: 'd14.jpg' },
    { id: 's24', title: 'Peel rind, score fat, glaze & bake 15 min', resource: 'OVEN', temp: 200, durationMin: 20, handsOn: true, phase: 'day', deps: ['s23', 's12', 's7'], img: 'd14.jpg' },
    { id: 's25', title: 'Rest 10 min; slice on own board with own knife', resource: 'COUNTER', durationMin: 10, handsOn: true, phase: 'day', deps: ['s24'], img: 'd14.jpg' },
  ] },
  { id: 'd6', title: 'Dessert — cinnamon-baked pears (shared-safe)', dietary: ['NO_SUGAR', 'NO_YEAST', 'NO_WHEAT', 'NO_DAIRY', 'NO_VINEGAR', 'ALCOHOL_FREE'], steps: [
    { id: 's15', title: 'Slice hasselback potatoes accordion-style', resource: 'COUNTER', durationMin: 15, handsOn: true, phase: 'day', deps: [], img: 'd20.jpg' },
    { id: 's16', title: 'Cube chicken; toss with smoked paprika, garlic powder, onion powder & GF flour', resource: 'COUNTER', durationMin: 10, handsOn: true, phase: 'day', deps: [], img: 'd4.jpg' },
    { id: 's17', title: 'Prep gravy — warm stock, make cornflour slurry, chop parsley', resource: 'COUNTER', durationMin: 5, handsOn: true, phase: 'day', deps: [], img: 'd5.jpg' },
    { id: 's20', title: 'Trim & slice green beans, carrots & courgettes', resource: 'COUNTER', durationMin: 10, handsOn: true, phase: 'day', deps: [], img: 'd9.jpg' },
    { id: 's21', title: 'Chop & sweat mushrooms, leeks, celery; fold in rice & press into dish', resource: 'STOVETOP', durationMin: 15, handsOn: true, phase: 'day', deps: [], img: 'd10.jpg' },
    { id: 's22', title: 'Plate & present — arrange platters, garnish, large-print labels, fill drinks jugs', resource: 'COUNTER', durationMin: 10, handsOn: true, phase: 'day', deps: ['s5', 's6', 's8', 's9', 's12', 's13'], img: 'd19.jpg' },
    { id: 's27', title: 'Make tahini ranch dressing (tahini, lemon, herbs) — keep chilled', resource: 'COUNTER', durationMin: 10, handsOn: true, phase: 'prep', deps: [], img: 'd4.jpg' },
    { id: 's26', title: 'Coconut rice pudding — simmer rice in coconut milk, cool', resource: 'STOVETOP', durationMin: 30, handsOn: true, phase: 'prep', deps: [], img: 'd17.jpg' },
    { id: 's19', title: 'Bake pears with cinnamon until very soft', resource: 'OVEN', temp: 180, durationMin: 35, handsOn: false, phase: 'prep', deps: [], note: 'Shared-safe desserts: cinnamon-baked pears, strawberry & pecan coconut bombe (dairy-free, suitable for Host A), and coconut rice pudding (Host A/dietitian cleared).', img: 'd16.jpg' },
  ]},
];

// Explicit clock times from MENU.md's one-cook schedule. No invented durations.
export const RUN_SHEET = [
  { time: 'A week ahead', task: 'Buy specialty items. Host A/dietitian clearance supplied — all menu items confirmed, including the smoked gammon and coconut rice pudding. Check both hosts’ diets & the alcohol-free plan. The coconut bombe is dairy-free; the coconut rice pudding is sugar-free and dairy-free.', phase: 'prep' },
  { time: 'Two days ahead', task: 'Check every label (pudding, mustard, rice cakes, vanilla flavouring, mixers, ice-cream base and mix-ins, especially fruit mince, glacé cherries, cream, condensed milk and pecans, coconut rice pudding labels, gammon packaging); write large-print cards for the smoked gammon and coconut rice pudding; check bombe labels for milk cross-contamination; pack kit.', phase: 'prep' },
  { time: 'Day before', task: 'Make stocks; dip & relish; chop nuts; bake pears; make alcohol-free suet-free pudding; make coconut rice pudding (simmer rice in coconut milk with vanilla & cinnamon 25–30 min, cool overnight); Make the condensed coconut milk: simmer 3 tins coconut milk with 150g sugar and a pinch of salt for 45–60 min until reduced by half, then cool completely. Assemble the dairy-free coconut bombe: whip chilled coconut cream, fold in cooled condensed coconut milk, strawberries and pecans, pack lined bowl, cover and freeze overnight. Wash salad leaves; chill drinks.', phase: 'prep' },
  { time: '09:30', task: 'Preheat oven to 200 °C. Slice the hasselback potatoes and put them in (oven batch 1). Cube and coat the chicken for baking later.', phase: 'day' },
  { time: '10:15', task: 'Potatoes out. Vegetables + stuffing bake in (oven batch 2). Reheat pilaf & cauliflower purée.', phase: 'day' },
  { time: '10:45', task: 'Make the stock-based lemon & parsley gravy. Keep warm.', phase: 'day' },
  { time: '11:30', task: 'Vegetables out; warm the pears briefly if you like. Slice the rested gammon on its own board/knife/tongs. Wash hands, change utensils before returning to shared dishes.', phase: 'day' },
  { time: '12:15', task: 'Bake honey harissa chicken 15–20 min at 200 °C. While it bakes, simmer the harissa-honey sauce on the stovetop. Toss the hot chicken in the sauce. Dress salad with lemon. Put out platters with large-print labels. Set the smoked gammon platter apart; extras sideboard at the far end.', phase: 'day' },
  { time: '12:45', task: 'Arrange honey harissa chicken on a warm platter with sesame seeds and sliced spring onions. Pour gravy into a labelled jug, fill the drinks jugs. Drizzle tahini ranch alongside.', phase: 'day' },
  { time: '13:00', task: 'Serve: salad, then honey harissa chicken with pilaf, then desserts. Serve the dairy-free coconut bombe and coconut rice pudding to all (Host A/dietitian cleared). Set the smoked gammon platter apart. You do the clearing.', phase: 'day' },
];

// Ingredient-level dietary safety matrix for Host A.
// Each entry maps a keyword (matched case-insensitively in ingredient text) to
// the Host A restrictions it violates, plus a mitigation note.
// null restriction = safe (green). 'check' = verify label (amber).
export const INGREDIENT_MATRIX = {
  honey: { restrictions: ['NO_SUGAR'], mitigation: 'Omit honey for Host A portion — sweeten with a little extra harissa or lemon.' },
  sugar: { restrictions: ['NO_SUGAR'], mitigation: 'No added sugar for Host A. Use fruit sweetness instead.' },
  'brown sugar': { restrictions: ['NO_SUGAR'], mitigation: 'Gammon glaze only — not for Host A.' },
  'balsamic vinegar': { restrictions: ['NO_VINEGAR'], mitigation: 'Replace with lemon juice for Host A portion.' },
  vinegar: { restrictions: ['NO_VINEGAR'], mitigation: 'Replace with lemon juice for Host A.' },
  harissa: { restrictions: ['check'], mitigation: 'Check label for added vinegar or alcohol.' },
  'vanilla extract': { restrictions: ['ALCOHOL_FREE'], mitigation: 'Use vanilla pod, not extract (alcohol).' },
  brandy: { restrictions: ['ALCOHOL_FREE'], mitigation: 'Excluded — contains alcohol. Use rooibos or orange juice.' },
  wine: { restrictions: ['ALCOHOL_FREE'], mitigation: 'No wine anywhere in the menu.' },
  butter: { restrictions: ['NO_DAIRY'], mitigation: 'Use coconut cream or olive oil instead (dairy-free).' },
  cream: { restrictions: ['NO_DAIRY'], mitigation: 'Use full-fat coconut cream instead.' },
  milk: { restrictions: ['NO_DAIRY'], mitigation: 'Use coconut milk instead.' },
  'condensed milk': { restrictions: ['NO_DAIRY', 'NO_SUGAR'], mitigation: 'Use homemade condensed coconut milk (coconut milk + sugar, or omit sugar for Host A).' },
  'wheat flour': { restrictions: ['NO_WHEAT', 'NO_YEAST'], mitigation: 'Use gluten-free flour.' },
  flour: { restrictions: ['NO_WHEAT', 'NO_YEAST'], mitigation: 'Use gluten-free flour (already done for harissa chicken).' },
  bread: { restrictions: ['NO_WHEAT', 'NO_YEAST'], mitigation: 'Use rice cakes / rice crackers instead.' },
  'glacé cherries': { restrictions: ['NO_SUGAR'], mitigation: 'Contains added sugar — not for Host A.' },
  'fruit mince': { restrictions: ['check'], mitigation: 'Check label for alcohol, suet and sugar.' },
  suet: { restrictions: ['NO_WHEAT', 'NO_DAIRY'], mitigation: 'Use butter-free, wheat-free alternative.' },
  mustard: { restrictions: ['NO_VINEGAR'], mitigation: 'Most mustard contains vinegar — check label or omit for Host A.' },
};

// Host A's active dietary restrictions (what the safety matrix checks against).
export const HOST_A_RESTRICTIONS = ['NO_SUGAR', 'NO_YEAST', 'NO_WHEAT', 'NO_DAIRY', 'NO_VINEGAR', 'ALCOHOL_FREE'];

export const DIETARY_FLAGS = {
  NO_SUGAR: 'No sugar', NO_YEAST: 'No yeast', NO_WHEAT: 'No wheat', NO_DAIRY: 'No dairy',
  NO_VINEGAR: 'No vinegar', ALCOHOL_FREE: 'Alcohol-free', CHICKEN_ONLY: 'Chicken only',
  TONGUE_FOR_THREE: 'Tongue — for 3', RED_MEAT_OK: 'Red meat at table is fine',
  SEPARATE_PLATTER: 'Separate labelled platter', NOT_HOST_A_GUEST_B: 'Not for Host A or Guest B',
  RECIPE_PENDING: 'Recipe / preparation pending', PREPARATION_PENDING: 'Preparation pending',
  RECIPE_SUPPLIED: 'Recipe supplied — clearance pending', DIETARY_CLEARANCE_PENDING: 'Dietary clearance pending',
  HOST_A_CLEARANCE_PENDING: 'Host A clearance pending',
};

export const STORE_CLOSURES = [
  { store: 'spar', date: '2026-12-25', label: 'Spar Port Alfred is closed on Christmas Day' },
];

// Full recipes — ingredients, method, prep and cook times.
// Times are in minutes; null means the recipe doesn't specify or it's a no-cook dish.
export const RECIPES = [
  {
    id: 'r1', name: 'Lemon–herb white bean dip', course: 'On arrival', img: 'd1.jpg',
    serves: 10, prepMin: 15, cookMin: 0,
    ingredients: [
      '500 g cooked white beans (2 tins, drained & rinsed)', '2 lemons (zest + juice)',
      '2 garlic cloves', '~80 ml extra-virgin olive oil',
      'Small bunch flat-leaf parsley', 'Sea salt & black pepper',
      'Soft vegetable batons (cucumber, carrot, celery), lettuce cups',
      'Plain rice cakes / 100%-rice crackers (label-checked)',
    ],
    method: [
      'Blanch the garlic briefly if a raw bite is unwanted; keep the flavour gentle for both hosts.',
      'Blitz beans, garlic, lemon zest and juice, and most of the olive oil to a coarse-smooth dip. Add cold water to loosen if needed.',
      'Fold through chopped parsley; season lightly with salt and pepper. Taste and adjust lemon.',
      'Spoon into a bowl; finish with a drizzle of olive oil and parsley.',
      'Arrange batons and lettuce cups around it; keep rice crackers on the side.',
    ],
    notes: 'No tahini needed. No wheat, yeast or sugar in the crackers — check labels.',
  },
  {
    id: 'r2', name: 'Rosemary roasted almonds & pumpkin seeds', course: 'On arrival', img: 'd2.jpg',
    serves: 10, prepMin: 5, cookMin: 10,
    ingredients: [
      '200 g almonds', '150 g pumpkin seeds', '1 sprig rosemary (needles removed)',
      '1 tbsp olive oil', 'Pinch of sea salt',
    ],
    method: [
      'Heat oven to 180 °C. Toss almonds and pumpkin seeds with olive oil, chopped rosemary and salt.',
      'Spread on a tray and roast 8–10 min until fragrant, shaking once — do not let them char.',
      'Cool, then chop or grind finely so both hosts can chew them easily.',
    ],
    notes: 'Swap for soft avocado and cucumber cups if preferred.',
  },
  {
    id: 'r3', name: 'Celery, Granny Smith apple & dill salad', course: 'First course', img: 'd3.jpg',
    serves: 10, prepMin: 25, cookMin: 0,
    ingredients: [
      '5–6 celery stalks (preferably inner stalks)', '1–2 Granny Smith apples',
      '3 cucumbers', '3 avocados', '1 bunch radish',
      '2 heads baby leaves', '1 small bunch dill',
      '¼ tsp fennel seeds (if available)',
      '100 g sunflower seeds (toasted, finely ground)', '2 lemons (juice)',
      'Extra-virgin olive oil', 'Black pepper & sea salt',
    ],
    method: [
      'Slice the celery very thinly on the diagonal. Cut the Granny Smith apple into fine julienne strips.',
      'Lightly crush the fennel seeds and incorporate them into the lemon and olive oil dressing.',
      'Slice the cucumber paper-thin; slice the radish thin; dice the avocado.',
      'Toast sunflower seeds in a dry pan, then grind finely.',
      'Add the celery and apple to the salad with the cucumber, radish and avocado. Dress with the lemon and olive oil dressing; season.',
      'Finish with dill and ground sunflower seeds. Keep chilled until serving.',
    ],
    notes: 'Keep the apple slightly tart — avoid sweet red apples. Add the apple shortly before serving to preserve its colour and crispness. Keep celery refrigerated until assembly. No vinegar, mustard or honey.',
  },
  {
    id: 'r4', name: 'Sticky honey harissa chicken', course: 'Main', img: 'd4.jpg',
    serves: 10, prepMin: 20, cookMin: 20,
    ingredients: [
      '1.5 kg boneless chicken breasts or thighs, cut into cubes',
      '2 tsp smoked paprika', '2 tsp onion powder', '2 tsp garlic powder',
      'Sea salt & black pepper', '~50 g gluten-free flour', '~30 ml olive oil',
      '4 cloves garlic, chopped', '~70 ml harissa sauce or paste',
      '15 ml balsamic vinegar (use lemon juice for Host A portion)',
      '50 ml honey (omit for Host A portion — NO_SUGAR)',
      'Sesame seeds & sliced spring onions (garnish)',
      'Tahini ranch: 70 ml tahini, 2 tbsp lemon juice, 2 tsp dried chives, 2 tsp dried parsley, 1 tsp dried dill, ¼ tsp garlic powder, ¼ tsp onion powder, salt, pepper, 60–120 ml water',
    ],
    method: [
      'Preheat the oven to 200 °C. Toss the cubed chicken with smoked paprika, onion powder, garlic powder, salt and pepper. Add the GF flour and toss to coat. Drizzle with olive oil and toss again.',
      'Spread the chicken evenly on a lined baking sheet. Bake 15–20 min until crisp and cooked through.',
      'While the chicken bakes, heat olive oil in a skillet. Add the chopped garlic and cook 1 min. Stir in the harissa, balsamic vinegar (or lemon juice for Host A) and honey (omit for Host A). Simmer 2–3 min until glossy and slightly thickened. Season with salt.',
      'As soon as the chicken comes out, pour the warm sauce over it and toss to coat.',
      'Transfer to a warm platter. Scatter with sesame seeds and sliced spring onions. Serve with the brown rice pilaf and tahini ranch alongside.',
      'Tahini ranch: whisk tahini, lemon juice, dried chives, parsley, dill, garlic powder and onion powder. Thin with water until pourable. Season with salt and pepper. Keep chilled until serving.',
    ],
    notes: 'Adapted from Half Baked Harvest. Dairy-free (olive oil instead of butter) and wheat-free (GF flour). NOTE: contains honey (sugar) and balsamic vinegar — not for Host A as-is. Make a separate Host A portion: omit honey, replace balsamic vinegar with lemon juice. Check harissa label for vinegar/alcohol. Alcohol-free.',
  },
  {
    id: 'r5', name: 'Lemon & parsley gravy', course: 'Main', img: 'd5.jpg',
    serves: 10, prepMin: 5, cookMin: 10,
    ingredients: [
      '~500 ml homemade chicken or vegetable stock',
      '1 lemon (juice + zest)', 'Small bunch parsley (chopped)',
      '1–2 tbsp cornflour (Maizena)', 'Cold water',
      'Olive oil (1 tbsp)',
    ],
    method: [
      'Heat a tablespoon of olive oil in a saucepan; add a squeeze of lemon juice to deglaze.',
      'Pour in hot homemade stock (no cubes); bring to a gentle simmer.',
      'Simmer and reduce by a third; add lemon juice and zest.',
      'Slake cornflour with cold water; whisk in slowly until thickened to coating consistency.',
      'Finish with chopped parsley; pour into a labelled jug. Serve alongside the honey harissa chicken.',
    ],
    notes: 'No pan juices needed — the chicken is baked, not roasted. Stock-based gravy. No flour, yeast extract, wine or cream.',
  },
  {
    id: 'r6', name: 'Olive oil & rosemary hasselback potatoes', course: 'Main', img: 'd6.jpg',
    serves: 10, prepMin: 15, cookMin: 45,
    ingredients: [
      '1.5 kg medium potatoes', '3 sprigs rosemary', '~50 ml olive oil',
      'Sea salt & black pepper',
    ],
    method: [
      'Heat oven to 200 °C. Rest each potato between two chopsticks or wooden-spoon handles and slice crosswise at ~3 mm intervals, cutting almost — but not quite — through so the slices fan open.',
      'Brush with olive oil; tuck chopped rosemary into the cuts and season with sea salt and black pepper.',
      'Roast on the lower shelf ~45 min, basting once halfway, until the edges fan out and crisp golden while the centres stay soft.',
    ],
    notes: 'No butter, no duck fat. Verified cost: R26.25 (PnP bundle) / R29.99 (Woolworths). Hasselback needs medium potatoes — baby potatoes are too small to slice.',
  },
  {
    id: 'r7', name: 'Brown rice & lentil pilaf', course: 'Main', img: 'd7.jpg',
    serves: 10, prepMin: 10, cookMin: 35,
    ingredients: [
      '400 g brown rice', '200 g brown or red lentils', '1 onion (finely chopped)',
      '2 garlic cloves', '~500 ml homemade vegetable stock', '2 spring onions',
      'Lemon zest', 'Small bunch parsley', 'Olive oil',
    ],
    method: [
      'Rinse rice and lentils. Sweat the onion and garlic in olive oil until soft (no browning).',
      'Add rice and lentils; stir to coat. Pour in hot homemade stock (no cubes).',
      'Cover and simmer until liquid is absorbed and grains are tender (~30–35 min).',
      'Fluff; fold through chopped spring onion, lemon zest and parsley. Reheat gently on the day.',
    ],
    notes: 'Quinoa 300 g + wild rice 200 g if available.',
  },
  {
    id: 'r8', name: 'Silky cauliflower purée', course: 'Main', img: 'd8.jpg',
    serves: 10, prepMin: 10, cookMin: 20,
    ingredients: [
      '2 large cauliflower heads', '4 garlic cloves', '~40 ml olive oil',
      'Pinch of nutmeg', 'Sea salt',
    ],
    method: [
      'Cut cauliflower into florets; simmer in lightly salted water (or steam) with the garlic until very tender.',
      'Drain well; transfer to a blender with the olive oil and a pinch of nutmeg.',
      'Blend until completely smooth and silky; season lightly. Reheat gently; do not let it catch.',
    ],
    notes: 'No cream, butter or cheese.',
  },
  {
    id: 'r9', name: 'Roasted green beans, baby carrots & courgettes', course: 'Main', img: 'd9.jpg',
    serves: 10, prepMin: 10, cookMin: 25,
    ingredients: [
      '400 g green beans', '400 g baby carrots', '400 g courgettes',
      '3 sprigs thyme', '1 lemon (zest)', 'Olive oil', 'Sea salt & black pepper',
    ],
    method: [
      'Heat oven to 200 °C. Trim beans; halve carrots lengthways if large; slice courgettes on the diagonal.',
      'Toss all with olive oil, thyme, salt and pepper.',
      'Roast ~20–25 min until tender (not al dente — soft for both hosts). Finish with lemon zest.',
    ],
    notes: 'Cook until tender, not al dente.',
  },
  {
    id: 'r10', name: 'Mushroom, leek & celery "stuffing" bake', course: 'Main', img: 'd10.jpg',
    serves: 10, prepMin: 15, cookMin: 25,
    ingredients: [
      '400 g mushrooms', '3 leeks', '1 head celery', '1 onion', '3 garlic cloves',
      '~150 g cooked brown rice (from the pilaf batch)', 'Small bunch parsley',
      'Olive oil', 'Sea salt & black pepper',
    ],
    method: [
      'Finely chop mushrooms, leeks, celery, onion and garlic.',
      'Sweat in olive oil until soft and any mushroom liquid has evaporated.',
      'Fold in cooked brown rice and chopped parsley; season.',
      'Press into a baking dish; bake at 200 °C ~25 min until hot through with a light crust on top.',
    ],
    notes: 'No bread, yeast, sausage, bacon or suet.',
  },
  {
    id: 'r11', name: 'Fresh tomato, roast pepper & basil relish', course: 'Main', img: 'd11.jpg',
    serves: 10, prepMin: 20, cookMin: 30,
    ingredients: [
      '600 g tomatoes', '3 red peppers', '1 bunch basil', '1 onion',
      '2 garlic cloves', 'Olive oil', 'Sea salt & black pepper',
    ],
    method: [
      'Roast the red peppers at 200 °C until skins blister; steam in a covered bowl, peel, and slice.',
      'Blanch, peel and dice the tomatoes. Sweat onion and garlic in olive oil until soft.',
      'Add tomatoes; simmer gently ~20 min until jammy but unsweetened. Fold in roasted peppers.',
      'Tear in basil; season. Serve at room temperature as the sugar-free, vinegar-free stand-in for cranberry sauce.',
    ],
    notes: 'No sugar, no vinegar.',
  },
  {
    id: 'r14', name: 'Smoked gammon', course: 'Separate platter', img: 'd14.jpg',
    serves: 9, prepMin: 15, cookMin: 90,
    ingredients: [
      '1 smoked gammon joint (~2 kg, boneless)',
      '1 onion, halved', '10 cloves', 'Water for simmering',
      '~100 g brown sugar or honey (for glaze)', '1 tbsp wholegrain mustard (optional, for glaze)',
    ],
    method: [
      'Place the gammon in a deep pot with the onion halves, cloves, and enough water to cover. Bring to a gentle simmer.',
      'Simmer for ~75 min (about 35–40 min per kg) until tender. Do not boil — gentle simmer only.',
      'Remove from the liquid; peel off the rind and score the fat in a diamond pattern.',
      'Mix brown sugar (or honey) with a little mustard. Brush over the scored fat.',
      'Bake at 200 °C for ~15 min until the glaze is sticky and caramelised. Do not let it char.',
      'Rest 10 min, then slice on its own board with its own knife. Serve on its own labelled platter with its own tongs.',
    ],
    notes: 'Cured/processed pork — not for Host A or Guest B. Prepare last, after all shared dishes. Separate board, knife and tongs. Wash hands and change utensils before returning to shared dishes. Spar Port Alfred R89.99/kg.',
  },
  {
    id: 'r15', name: 'Cinnamon-baked pears with toasted pecans', course: 'Dessert (shared-safe)', img: 'd16.jpg',
    serves: 10, prepMin: 10, cookMin: 35,
    ingredients: [
      '10 small pears', '1 tsp ground cinnamon', '150 g pecans (toasted, finely chopped)',
      'Water or a little rooibos to moisten the dish',
    ],
    method: [
      'Heat oven to 180 °C. Halve and core the pears; leave stems on if you like.',
      'Place cut-side up in a baking dish; dust with cinnamon; add a splash of water or rooibos.',
      'Cover with foil; bake ~30–35 min until very soft. Uncover for the last 5–10 min for colour.',
      'Toast pecans in a dry pan; chop finely for both hosts. Scatter over the pears before serving.',
    ],
    notes: 'Sweetened only by the fruit itself — no sugar, honey or syrup. Documented shared-safe dessert.',
  },
  {
    id: 'r16', name: 'Strawberry & pecan coconut bombe', course: 'Dessert', img: 'd15.jpg',
    serves: 10, prepMin: 25, cookMin: 60,
    ingredients: [
      '600 ml full-fat coconut cream (refrigerated overnight)',
      '500–600 g homemade condensed coconut milk (made from 3 tins coconut milk + sugar — see method)',
      '3 tins (1200 ml) full-fat coconut milk (for making the condensed coconut milk)',
      '150 g white sugar (for the condensed coconut milk)',
      '300 g frozen strawberries (chopped)',
      '100 g pecans (toasted, finely chopped)',
      '1 tsp alcohol-free vanilla',
      'Pinch of salt',
    ],
    method: [
      'First, make the condensed coconut milk: pour 3 tins (1200 ml) coconut milk into a wide pot. Add 150 g white sugar and a pinch of salt.',
      'Bring to a gentle simmer over medium heat, stirring until the sugar dissolves completely.',
      'Reduce heat to low and simmer gently for 45–60 minutes, stirring occasionally, until reduced by about half and thick enough to coat a spoon. It will thicken further as it cools. Makes about 600 ml. Cool completely before using.',
      'Refrigerate the coconut cream overnight so it thickens. Chill your mixing bowl.',
      'Whip the thick coconut cream until fluffy.',
      'Gradually fold in the cooled condensed coconut milk.',
      'Add the vanilla and a pinch of salt.',
      'Fold through the chopped strawberries and pecans.',
      'Transfer into a cling-film-lined bowl.',
      'Freeze overnight (at least 6 hours).',
      'To serve, invert onto a plate, peel off the cling film, and decorate with strawberries and toasted pecans.',
    ],
    notes: 'Dairy-free — suitable for Host A. The condensed coconut milk is made at home by simmering coconut milk with sugar until reduced by half (about 45–60 min). Make it the day before and cool completely before folding into the bombe. If anyone has a diagnosed milk allergy, check every ingredient label for milk derivatives and cross-contamination. Alcohol-free — use alcohol-free vanilla.',
  },
  {
    id: 'r17', name: 'Coconut rice pudding', course: 'Dessert', img: 'd17.jpg',
    serves: 10, prepMin: 10, cookMin: 30,
    ingredients: [
      '2 × 400 ml coconut milk (800 ml total)',
      '150 g dessert rice (or arborio rice)',
      '1 vanilla pod (split, scraped — not extract)',
      '1 tsp ground cinnamon',
      '500 g mixed berries (fresh or frozen)',
      '100 g toasted desiccated coconut',
    ],
    method: [
      'Combine the coconut milk, dessert rice, cinnamon and the split vanilla pod (seeds scraped in) in a heavy-based pot.',
      'Bring to a gentle simmer, then reduce heat to low. Cook uncovered, stirring frequently, until the rice is soft and the mixture is creamy (~25–30 min).',
      'Remove the vanilla pod. If too thick, add a splash of water or coconut milk.',
      'Spoon into individual bowls or a large serving dish.',
      'Top with fresh berries and a generous sprinkle of toasted coconut.',
      'Serve warm or at room temperature.',
    ],
    notes: 'No added sugar, dairy, wheat or gelatine. Sweetened only by the coconut milk and berries. Suitable for Host A if berries and coconut milk labels are checked for no added sugar.',
  },
  {
    id: 'r18', name: 'Alcohol-free Christmas pudding + custard', course: 'Extras sideboard', img: 'd18.jpg',
    serves: 9, prepMin: 5, cookMin: 15,
    ingredients: [
      '1 alcohol-free Christmas pudding (PnP Fruit Cake Alcohol Free 350 g, R59.99)',
      'Custard to serve',
    ],
    method: [
      'Confirm the label for alcohol. Warm gently and serve with custard.',
      'Keep on the sideboard at the far end. Contains sugar/wheat/dairy — not for Host A.',
    ],
    notes: 'If homemade: replace all alcohol with strong rooibos or orange juice, use butter (not suet).',
  },

];
