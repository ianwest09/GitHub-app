#!/usr/bin/env python3
"""
Generate a faithful PDF of the Christmas Lunch Buffet app.
Mirrors the app's Home page, menu, recipes, shopping list and run sheet
using the warm palette from the user's PDF template.

Usage: python3 build-pdf.py
Output: christmas-lunch-buffet.pdf
"""
import os, sys, textwrap, tempfile

from fpdf import FPDF
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# Temp directory for ratio-cropped image copies (set in main())
TMP_DIR = None


def ensure_cropped(img_name, ratio):
    """Return path to a center-cropped copy of img_name at the given w/h ratio.

    Source dish photos are 1376×768 (16:9).  Placing them in boxes whose
    aspect ratio differs (square thumbnails, wide bands, …) distorts the
    image.  This pre-crops with PIL so every placement is filled exactly
    with no stretching.
    """
    global TMP_DIR
    src = os.path.join(IMG, img_name)
    if not os.path.exists(src):
        return src
    tag = f"r{ratio:.3f}".replace(".", "_")
    out = os.path.join(TMP_DIR, img_name.replace(".jpg", f"_{tag}.jpg"))
    if os.path.exists(out):
        return out
    img = Image.open(src)
    w, h = img.size
    current = w / h
    if abs(current - ratio) < 0.01:
        # already the right ratio — just re-save into tmp
        img.save(out, quality=92)
        return out
    if current > ratio:
        # too wide → trim sides
        new_w = int(round(h * ratio))
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        # too tall → trim top & bottom
        new_h = int(round(w / ratio))
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    img.save(out, quality=92)
    return out

# ── warm palette (extracted from the user's PDF template) ──────────────────
CREAM      = (235, 229, 220)   # #ebe5dc  background
CREAM_LT   = (243, 238, 230)   # lighter card background
BROWN      = (54, 24, 7)       # #361807  dark text / topbar
BROWN_MD   = (74, 31, 10)      # #4a1f0a  medium brown
BURGUNDY   = (148, 48, 24)     # #943018  accent / active
GOLD       = (177, 139, 70)    # #b18b46  highlight
OLIVE      = (86, 87, 66)      # #565742  secondary
INK        = (45, 30, 20)      # body text
MUTED      = (120, 100, 80)    # secondary text
WHITE      = (255, 255, 255)
LINE       = (205, 195, 180)   # subtle separator

# ── menu data (mirrors data.js) ────────────────────────────────────────────
COURSES = [
    ("On arrival", [
        ("r1", "Lemon–herb white bean dip", "d1.jpg"),
        ("r2", "Rosemary roasted almonds & pumpkin seeds", "d2.jpg"),
    ]),
    ("First course", [
        ("r3", "Celery, Granny Smith apple & dill salad", "d3.jpg"),
    ]),
    ("Main", [
        ("r4", "Pick n Pay chicken espetadas", "d4.jpg"),
        ("r5", "Lemon & parsley pan gravy", "d5.jpg"),
        ("r6", "Olive oil & rosemary hasselback potatoes", "d6.jpg"),
        ("r7", "Brown rice & lentil pilaf", "d7.jpg"),
        ("r8", "Silky cauliflower purée", "d8.jpg"),
        ("r9", "Roasted green beans, baby carrots & courgettes", "d9.jpg"),
        ("r10", "Mushroom, leek & celery “stuffing” bake", "d10.jpg"),
        ("r11", "Fresh tomato, roast pepper & basil relish", "d11.jpg"),

        ("r14", "Smoked gammon", "d14.jpg"),
        ("r19", "Pick n Pay beef espetadas", "d12.jpg"),
    ]),

    ("Dessert", [
        ("r15", "Cinnamon-baked pears with toasted pecans", "d16.jpg"),
        ("r16", "Strawberry & pecan coconut bombe", "d15.jpg"),
        ("r17", "Coconut rice pudding", "d17.jpg"),
        ("r18", "Alcohol-free Christmas pudding + custard", "d18.jpg"),
    ]),
]

RECIPES = {
    "r1": dict(name="Lemon–herb white bean dip", course="On arrival", img="d1.jpg",
        serves=10, prep=15, cook=0,
        ingredients=["500 g cooked white beans (2 tins, drained & rinsed)", "2 lemons (zest + juice)",
            "2 garlic cloves", "~80 ml extra-virgin olive oil", "Small bunch flat-leaf parsley",
            "Sea salt & black pepper", "Soft vegetable batons (cucumber, carrot, fennel), lettuce cups",
            "Plain rice cakes / 100%-rice crackers (label-checked)"],
        method=["Blanch the garlic briefly if a raw bite is unwanted; keep the flavour gentle for both hosts.",
            "Blitz beans, garlic, lemon zest and juice, and most of the olive oil to a coarse-smooth dip. Add cold water to loosen if needed.",
            "Fold through chopped parsley; season lightly with salt and pepper. Taste and adjust lemon.",
            "Spoon into a bowl; finish with a drizzle of olive oil and parsley.",
            "Arrange batons and lettuce cups around it; keep rice crackers on the side."],
        notes="No tahini needed. No wheat, yeast or sugar in the crackers — check labels."),
    "r2": dict(name="Rosemary roasted almonds & pumpkin seeds", course="On arrival", img="d2.jpg",
        serves=10, prep=5, cook=10,
        ingredients=["200 g almonds", "150 g pumpkin seeds", "1 sprig rosemary (needles removed)",
            "1 tbsp olive oil", "Pinch of sea salt"],
        method=["Heat oven to 180 °C. Toss almonds and pumpkin seeds with olive oil, chopped rosemary and salt.",
            "Spread on a tray and roast 8–10 min until fragrant, shaking once — do not let them char.",
            "Cool, then chop or grind finely so both hosts can chew them easily."],
        notes="Swap for soft avocado and cucumber cups if preferred."),
    "r3": dict(name="Celery, Granny Smith apple & dill salad", course="First course", img="d3.jpg",
        serves=10, prep=25, cook=0,
        ingredients=["5–6 celery stalks (preferably inner stalks)", "1–2 Granny Smith apples",
            "3 cucumbers", "3 avocados", "1 bunch radish",
            "2 heads baby leaves", "1 small bunch dill",
            "¼ tsp fennel seeds (if available)",
            "100 g sunflower seeds (toasted, finely ground)", "2 lemons (juice)",
            "Extra-virgin olive oil", "Black pepper & sea salt"],
        method=["Slice the celery very thinly on the diagonal. Cut the Granny Smith apple into fine julienne strips.",
            "Lightly crush the fennel seeds and incorporate them into the lemon and olive oil dressing.",
            "Slice the cucumber paper-thin; slice the radish thin; dice the avocado.",
            "Toast sunflower seeds in a dry pan, then grind finely.",
            "Add the celery and apple to the salad with the cucumber, radish and avocado. Dress with the lemon and olive oil dressing; season.",
            "Finish with dill and ground sunflower seeds. Keep chilled until serving."],
        notes="Keep the apple slightly tart — avoid sweet red apples. Add the apple shortly before serving to preserve its colour and crispness. Keep celery refrigerated until assembly. No vinegar, mustard or honey."),
    "r4": dict(name="Pick n Pay chicken espetadas", course="Main", img="d4.jpg",
        serves=10, prep=10, cook=12,
        ingredients=["2 packs PnP Braai Chicken Espetada (~900 g each = ~1.8 kg total)",
            "~40 ml olive oil (for basting)", "2 lemons (cut into wedges for serving)",
            "2 sprigs rosemary (for garnish)", "Sea salt & black pepper"],
        method=["Check the marinade label carefully — avoid any containing alcohol, vinegar or added sugar. The Mediterranean (sundried tomato) or Moroccan (apricot) variants are suitable if the label is clean.",
            "Heat a ridged grill pan on the stove to medium-high. Brush the espetadas lightly with olive oil.",
            "Grill 10–12 min, turning every 2–3 min, until cooked through and golden — no charred edges (move to a cooler spot if browning too fast).",
            "Rest 5 min. Slide the chicken off the skewers onto a warm platter for easy serving.",
            "Garnish with rosemary sprigs and lemon wedges. Serve with the tomato relish and gravy alongside."],
        notes="Pre-marinated skewers from Pick n Pay, R119.99/kg. No butter, no sugar glaze, no wine. Check marinade label for alcohol/vinegar/sugar. Remove from skewers before serving."),
    "r5": dict(name="Lemon & parsley gravy", course="Main", img="d5.jpg",
        serves=10, prep=5, cook=10,
        ingredients=["~500 ml homemade chicken or vegetable stock",
            "1 lemon (juice + zest)", "Small bunch parsley (chopped)",
            "1–2 tbsp cornflour (Maizena)", "Cold water", "Olive oil (1 tbsp)"],
        method=["Heat a tablespoon of olive oil in a saucepan; add a squeeze of lemon juice to deglaze.",
            "Pour in hot homemade stock (no cubes); bring to a gentle simmer.",
            "Simmer and reduce by a third; add lemon juice and zest.",
            "Slake cornflour with cold water; whisk in slowly until thickened to coating consistency.",
            "Finish with chopped parsley; pour into a labelled jug. Serve alongside the espetadas."],
        notes="No pan juices needed — espetadas are grilled, not roasted. Stock-based gravy. No flour, yeast extract, wine or cream."),
    "r6": dict(name="Olive oil & rosemary hasselback potatoes", course="Main", img="d6.jpg",
        serves=10, prep=15, cook=45,
        ingredients=["1.5 kg medium potatoes", "3 sprigs rosemary", "~50 ml olive oil",
            "Sea salt & black pepper"],
        method=["Heat oven to 200 °C. Rest each potato between two chopsticks or wooden-spoon handles and slice crosswise at ~3 mm intervals, cutting almost — but not quite — through so the slices fan open.",
            "Brush with olive oil; tuck chopped rosemary into the cuts and season with sea salt and black pepper.",
            "Roast on the lower shelf ~45 min, basting once halfway, until the edges fan out and crisp golden while the centres stay soft."],
        notes="No butter, no duck fat. Verified cost: R26.25 (PnP bundle) / R29.99 (Woolworths). Hasselback needs medium potatoes — baby potatoes are too small to slice."),
    "r7": dict(name="Brown rice & lentil pilaf", course="Main", img="d7.jpg",
        serves=10, prep=10, cook=35,
        ingredients=["400 g brown rice", "200 g brown or red lentils", "1 onion (finely chopped)",
            "2 garlic cloves", "~500 ml homemade vegetable stock", "2 spring onions",
            "Lemon zest", "Small bunch parsley", "Olive oil"],
        method=["Rinse rice and lentils. Sweat the onion and garlic in olive oil until soft (no browning).",
            "Add rice and lentils; stir to coat. Pour in hot homemade stock (no cubes).",
            "Cover and simmer until liquid is absorbed and grains are tender (~30–35 min).",
            "Fluff; fold through chopped spring onion, lemon zest and parsley. Reheat gently on the day."],
        notes="Quinoa 300 g + wild rice 200 g if available."),
    "r8": dict(name="Silky cauliflower purée", course="Main", img="d8.jpg",
        serves=10, prep=10, cook=20,
        ingredients=["2 large cauliflower heads", "4 garlic cloves", "~40 ml olive oil",
            "Pinch of nutmeg", "Sea salt"],
        method=["Cut cauliflower into florets; simmer in lightly salted water (or steam) with the garlic until very tender.",
            "Drain well; transfer to a blender with the olive oil and a pinch of nutmeg.",
            "Blend until completely smooth and silky; season lightly. Reheat gently; do not let it catch."],
        notes="No cream, butter or cheese."),
    "r9": dict(name="Roasted green beans, baby carrots & courgettes", course="Main", img="d9.jpg",
        serves=10, prep=10, cook=25,
        ingredients=["400 g green beans", "400 g baby carrots", "400 g courgettes",
            "3 sprigs thyme", "1 lemon (zest)", "Olive oil", "Sea salt & black pepper"],
        method=["Heat oven to 200 °C. Trim beans; halve carrots lengthways if large; slice courgettes on the diagonal.",
            "Toss all with olive oil, thyme, salt and pepper.",
            "Roast ~20–25 min until tender (not al dente — soft for both hosts). Finish with lemon zest."],
        notes="Cook until tender, not al dente."),
    "r10": dict(name="Mushroom, leek & celery “stuffing” bake", course="Main", img="d10.jpg",
        serves=10, prep=15, cook=25,
        ingredients=["400 g mushrooms", "3 leeks", "1 head celery", "1 onion", "3 garlic cloves",
            "~150 g cooked brown rice (from the pilaf batch)", "Small bunch parsley",
            "Olive oil", "Sea salt & black pepper"],
        method=["Finely chop mushrooms, leeks, celery, onion and garlic.",
            "Sweat in olive oil until soft and any mushroom liquid has evaporated.",
            "Fold in cooked brown rice and chopped parsley; season.",
            "Press into a baking dish; bake at 200 °C ~25 min until hot through with a light crust on top."],
        notes="No bread, yeast, sausage, bacon or suet."),
    "r11": dict(name="Fresh tomato, roast pepper & basil relish", course="Main", img="d11.jpg",
        serves=10, prep=20, cook=30,
        ingredients=["600 g tomatoes", "3 red peppers", "1 bunch basil", "1 onion",
            "2 garlic cloves", "Olive oil", "Sea salt & black pepper"],
        method=["Roast the red peppers at 200 °C until skins blister; steam in a covered bowl, peel, and slice.",
            "Blanch, peel and dice the tomatoes. Sweat onion and garlic in olive oil until soft.",
            "Add tomatoes; simmer gently ~20 min until jammy but unsweetened. Fold in roasted peppers.",
            "Tear in basil; season. Serve at room temperature as the sugar-free, vinegar-free stand-in for cranberry sauce."],
        notes="No sugar, no vinegar."),
    "r14": dict(name="Smoked gammon", course="Separate platter", img="d14.jpg",
        serves=9, prep=15, cook=90,
        ingredients=["1 smoked gammon joint (~2 kg, boneless)", "1 onion, halved", "10 cloves",
            "Water for simmering", "~100 g brown sugar or honey (for glaze)",
            "1 tbsp wholegrain mustard (optional, for glaze)"],
        method=["Place the gammon in a deep pot with the onion halves, cloves, and enough water to cover. Bring to a gentle simmer.",
            "Simmer for ~75 min (about 35–40 min per kg) until tender. Do not boil — gentle simmer only.",
            "Remove from the liquid; peel off the rind and score the fat in a diamond pattern.",
            "Mix brown sugar (or honey) with a little mustard. Brush over the scored fat.",
            "Bake at 200 °C for ~15 min until the glaze is sticky and caramelised. Do not let it char.",
            "Rest 10 min, then slice on its own board with its own knife. Serve on its own labelled platter with its own tongs."],
        notes="Cured/processed pork — not for Host A or Guest B. Prepare last, after all shared dishes. Separate board, knife and tongs. Wash hands and change utensils before returning to shared dishes. Spar Port Alfred R89.99/kg."),
    "r15": dict(name="Cinnamon-baked pears with toasted pecans", course="Dessert (shared-safe)", img="d16.jpg",
        serves=10, prep=10, cook=35,
        ingredients=["10 small pears", "1 tsp ground cinnamon", "150 g pecans (toasted, finely chopped)",
            "Water or a little rooibos to moisten the dish"],
        method=["Heat oven to 180 °C. Halve and core the pears; leave stems on if you like.",
            "Place cut-side up in a baking dish; dust with cinnamon; add a splash of water or rooibos.",
            "Cover with foil; bake ~30–35 min until very soft. Uncover for the last 5–10 min for colour.",
            "Toast pecans in a dry pan; chop finely for both hosts. Scatter over the pears before serving."],
        notes="Sweetened only by the fruit itself — no sugar, honey or syrup. Documented shared-safe dessert."),
    "r16": dict(name="Strawberry & pecan coconut bombe", course="Dessert", img="d15.jpg",
        serves=10, prep=25, cook=60,
        ingredients=["600 ml full-fat coconut cream (refrigerated overnight)",
            "500–600 g homemade condensed coconut milk (made from 3 tins coconut milk + sugar)",
            "3 tins (1200 ml) full-fat coconut milk (for the condensed coconut milk)",
            "150 g white sugar (for the condensed coconut milk)",
            "300 g frozen strawberries (chopped)", "100 g pecans (toasted, finely chopped)",
            "1 tsp alcohol-free vanilla", "Pinch of salt"],
        method=["First, make the condensed coconut milk: pour 3 tins (1200 ml) coconut milk into a wide pot. Add 150 g white sugar and a pinch of salt.",
            "Bring to a gentle simmer over medium heat, stirring until the sugar dissolves completely.",
            "Reduce heat to low and simmer gently for 45–60 minutes, stirring occasionally, until reduced by about half and thick enough to coat a spoon. Cool completely.",
            "Refrigerate the coconut cream overnight so it thickens. Chill your mixing bowl.",
            "Whip the thick coconut cream until fluffy.",
            "Gradually fold in the cooled condensed coconut milk.",
            "Add the vanilla and a pinch of salt.",
            "Fold through the chopped strawberries and pecans.",
            "Transfer into a cling-film-lined bowl.",
            "Freeze overnight (at least 6 hours).",
            "To serve, invert onto a plate, peel off the cling film, and decorate with strawberries and toasted pecans."],
        notes="Dairy-free — suitable for Host A. Condensed coconut milk is made at home by simmering coconut milk with sugar until reduced by half (45–60 min). Make the day before and cool completely. Check labels for milk cross-contamination if diagnosed allergy. Alcohol-free."),
    "r17": dict(name="Coconut rice pudding", course="Dessert", img="d17.jpg",
        serves=10, prep=10, cook=30,
        ingredients=["2 × 400 ml coconut milk (800 ml total)", "150 g dessert rice (or arborio rice)",
            "1 vanilla pod (split, scraped — not extract)", "1 tsp ground cinnamon",
            "500 g mixed berries (fresh or frozen)", "100 g toasted desiccated coconut"],
        method=["Combine the coconut milk, dessert rice, cinnamon and the split vanilla pod (seeds scraped in) in a heavy-based pot.",
            "Bring to a gentle simmer, then reduce heat to low. Cook uncovered, stirring frequently, until the rice is soft and the mixture is creamy (~25–30 min).",
            "Remove the vanilla pod. If too thick, add a splash of water or coconut milk.",
            "Spoon into individual bowls or a large serving dish.",
            "Top with fresh berries and a generous sprinkle of toasted coconut.",
            "Serve warm or at room temperature."],
        notes="No added sugar, dairy, wheat or gelatine. Sweetened only by the coconut milk and berries. Suitable for Host A if berries and coconut milk labels are checked for no added sugar."),
    "r18": dict(name="Alcohol-free Christmas pudding + custard", course="Extras sideboard", img="d18.jpg",
        serves=9, prep=5, cook=15,
        ingredients=["1 alcohol-free Christmas pudding (PnP Fruit Cake Alcohol Free 350 g, R59.99)",
            "Custard to serve"],
        method=["Confirm the label for alcohol. Warm gently and serve with custard.",
            "Keep on the sideboard at the far end. Contains sugar/wheat/dairy — not for Host A."],
        notes="If homemade: replace all alcohol with strong rooibos or orange juice, use butter (not suet)."),
    "r19": dict(name="Pick n Pay beef espetadas", course="Main", img="d12.jpg",
        serves=9, prep=5, cook=10,
        ingredients=["1 pack PnP Beef Espetada (~1 kg, plain or Pepper & Garlic — NOT Tequila & Lemon)",
            "~30 ml olive oil (for basting)", "Sea salt & black pepper",
            "Lemon wedges for serving"],
        method=["Check the label — avoid the Tequila & Lemon marinade (contains alcohol). Plain beef espetada or Pepper & Garlic are alcohol-free.",
            "Heat a ridged grill pan on the stove to medium-high. Brush the espetadas with olive oil and season.",
            "Grill 8–10 min for medium, turning every 2 min, until done to preference — do not char.",
            "Rest 5 min. Slide the beef off the skewers onto a warm platter; slice thinly if the pieces are large.",
            "Serve with lemon wedges, the tomato relish, and the same sides as the chicken espetadas."],
        notes="PnP Beef Espetada R179.99/kg. Red meat — not for Guest B (chicken only). Avoid Tequila & Lemon marinade (alcohol). Separate tongs from the chicken espetadas."),
}

SHOPPING = [
    ("Meat & poultry", [
        ("PnP Braai Chicken Espetada (2 packs)", "1.8 kg"),
        ("PnP Beef Espetada (~1 kg)", "1 kg"),
        ("Smoked gammon joint (~2 kg)", "2 kg"),
    ]),
    ("Fruit & veg", [
        ("Medium potatoes", "1.5 kg"), ("Cauliflower", "2 heads"),
        ("Green beans", "0.4 kg"), ("Baby carrots", "0.4 kg"),
        ("Courgettes", "0.4 kg"), ("Mushrooms", "0.4 kg"),
        ("Leeks", "3"), ("Celery (2 heads)", "2 heads"),
        ("Salad leaves", "2 heads"), ("Cucumber", "3"),
        ("Granny Smith apples (tart)", "4 each"), ("Avocado", "3"),
        ("Radish", "1 bunch"), ("Tomatoes", "0.6 kg"),
        ("Red peppers", "3"), ("Pears (small)", "10"),
        ("Lemons", "10"), ("Garlic", "2 heads"),
        ("Frozen strawberries", "0.3 kg"), ("Mixed berries", "0.5 kg"),
    ]),
    ("Pantry", [
        ("Brown rice", "0.4 kg"), ("Brown / red lentils", "0.2 kg"),
        ("Cornflour (Maizena)", "0.1 kg"), ("Cooked white beans", "0.5 kg"),
        ("Rice cakes / rice crackers", "2 packs"),
        ("Coconut milk", "0.8 L"), ("Dessert rice", "0.15 kg"),
        ("Toasted desiccated coconut", "0.1 kg"),
        ("Brown sugar (gammon glaze)", "0.1 kg"), ("Whole cloves", "1 jar"),
        ("Olive oil, cinnamon, nutmeg, pepper, sea salt", "1 set"),
    ]),
    ("Nuts & seeds", [
        ("Almonds (finely chopped)", "0.2 kg"),
        ("Pumpkin seeds (finely chopped)", "0.15 kg"),
        ("Sunflower seeds (ground)", "0.1 kg"),
        ("Pecans (finely chopped — pears + bombe)", "0.25 kg"),
    ]),
    ("Herbs", [
        ("Basil", "1 bunch"),
        ("Fresh herbs (rosemary, thyme, parsley, dill, mint)", "1 bundle"),
    ]),
    ("Dairy", [
        ("Full-fat coconut cream (2 tins)", "2 tins"),
        ("Coconut milk (3 tins, for condensed coconut milk)", "1.2 L"),
        ("White sugar (for condensed coconut milk)", "0.2 kg"),
    ]),
    ("Drinks", [
        ("Rooibos, mint, decaf coffee, sparkling water, granadilla & lime", "1 set"),
    ]),
    ("Kit (bring from home)", [
        ("Cooler + ice packs, large-print labels, separate boards/knives/tongs", "1 set"),
        ("Bowl + cling wrap (coconut bombe equipment)", "1 set"),
    ]),
]

RUN_SHEET = [
    ("A week ahead", "Buy specialty items. Host A/dietitian clearance supplied — all menu items confirmed, including smoked gammon and coconut rice pudding. Check both hosts' diets & the alcohol-free plan.", "prep"),
    ("Two days ahead", "Check every label (pudding, mustard, rice cakes, vanilla, cream, condensed milk, pecans, coconut rice pudding labels, gammon packaging); write large-print cards; pack kit.", "prep"),
    ("Day before", "Make stocks; dip & relish; chop nuts; bake pears; make alcohol-free pudding; make coconut rice pudding (simmer rice in coconut milk with vanilla & cinnamon 25–30 min, cool overnight); make condensed coconut milk (simmer 3 tins coconut milk + 150g sugar 45–60 min, cool); assemble coconut bombe (whip coconut cream, fold in condensed coconut milk, strawberries & pecans, freeze overnight); wash salad leaves; chill drinks.", "prep"),
        ("09:30", "Preheat oven to 200 °C. Slice the hasselback potatoes and put them in (oven batch 1). Set a ridged grill pan on the stove ready for the espetadas.", "day"),
    ("10:15", "Potatoes out. Vegetables + stuffing bake in (oven batch 2). Reheat pilaf & cauliflower purée.", "day"),
    ("10:45", "Make the stock-based lemon & parsley gravy. Keep warm.", "day"),
    ("11:30", "Vegetables out; warm the pears briefly if you like. Prepare/slice gammon last on its own board/knife/tongs.", "day"),
    ("12:15", "Grill chicken espetadas (10–12 min), then beef espetadas (8–10 min) — turn every 2–3 min, no char. Rest 5 min, slide off skewers onto warm platters. Dress salad with lemon. Put out platters, labels, separate tongs for chicken and beef. Set the gammon platter apart; extras sideboard at the far end.", "day"),
    ("12:45", "Slice chicken, pour gravy into a labelled jug, fill the drinks jugs.", "day"),
    ("13:00", "Serve: salad, then main platters, then desserts. Serve dairy-free coconut bombe and coconut rice pudding to all (Host A/dietitian cleared). Set gammon platter apart.", "day"),
]

# ── cooking itinerary (computed backward from 13:00 by the app's engine) ────
# One cook (hands-on tasks serialised), oven capacity 2, stovetop capacity 2.
# Tuple: (start, end, title, resource, handsOn, temp_or_None)
ITINERARY_DAY = [
    ("10:45", "11:00", "Slice hasselback potatoes accordion-style", "COUNTER", True, None),
    ("11:00", "11:45", "Roast hasselback potatoes (oven batch 1)", "OVEN", False, 200),
    ("11:00", "11:20", "FREE — reheat pilaf & cauliflower purée (made ahead), set the table, heat the grill pan", "FREE", None, None),
    ("11:20", "11:35", "Chop & sweat mushrooms, leeks, celery; fold in rice & press into dish", "STOVETOP", True, None),
    ("11:35", "11:45", "Trim & slice green beans, carrots & courgettes", "COUNTER", True, None),
    ("11:45", "12:20", "Mushroom, leek & celery stuffing bake (oven batch 2)", "OVEN", False, 200),
    ("11:45", "11:50", "Prep gravy — warm stock, make cornflour slurry, chop parsley", "COUNTER", True, None),
    ("11:50", "12:00", "Check espetada labels; brush with olive oil & season", "COUNTER", True, None),
    ("11:55", "12:20", "Roast green beans, carrots & courgettes (oven batch 2)", "OVEN", False, 200),
    ("12:00", "12:10", "Lemon & parsley stock-based gravy", "STOVETOP", True, None),
    ("12:10", "12:25", "Slice celery & apple; prep cucumber & radish", "COUNTER", True, None),
    ("12:15", "12:20", "Rest espetadas; slide off skewers onto platters", "COUNTER", False, None),
    ("12:25", "12:40", "Grill chicken & beef espetadas in a ridged grill pan", "STOVETOP", True, None),
    ("12:40", "12:45", "Dress salad with lemon juice & olive oil", "COUNTER", True, None),
    ("12:45", "12:55", "Plate & present — arrange platters, garnish, labels, fill drinks", "COUNTER", True, None),
]

OVEN_SCHEDULE = [
    ("10:20", "Preheat oven to 200 °C"),
]

ITINERARY_PREP = [
    ("15 min", "Lemon–herb white bean dip", "COUNTER", True),
    ("10 min", "Finely chop roasted almonds & pumpkin seeds", "COUNTER", True),
    ("5 min", "Chill the unsweetened rooibos & drinks", "FRIDGE", False),
    ("35 min", "Brown rice & lentil pilaf (reheat on the day)", "STOVETOP", True),
    ("20 min", "Silky cauliflower purée (reheat on the day)", "STOVETOP", True),
    ("40 min", "Tomato, roast pepper & basil relish", "COUNTER", True),
    ("30 min", "Coconut rice pudding — simmer rice in coconut milk, cool", "STOVETOP", True),
    ("35 min", "Bake pears with cinnamon until very soft", "OVEN", False),
]

# ── PDF class ───────────────────────────────────────────────────────────────
class AppPDF(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=False)
        self.add_font("Serif", "", os.path.join(FONT_DIR, "DejaVuSerif.ttf"))
        self.add_font("Serif", "B", os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf"))
        self.add_font("Sans", "", os.path.join(FONT_DIR, "DejaVuSans.ttf"))
        self.add_font("Sans", "B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"))

    def header(self):
        pass

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-14)
        self.set_font("Sans", "", 7.5)
        self.set_text_color(*MUTED)
        self.cell(0, 6,
            f"Christmas Lunch Buffet  ·  Port Alfred  ·  Alcohol-free grazing table  ·  Page {self.page_no()}",
            align="C")

    def paint_bg(self, color=CREAM):
        self.set_fill_color(*color)
        self.rect(0, 0, 210, 297, style="F")

    def chip(self, x, y, w, h, text, fg, bg, font=("Sans", "B", 8)):
        self.set_fill_color(*bg)
        self.set_xy(x, y)
        self.cell(w, h, "", border=0, fill=True)
        self.set_font(*font)
        self.set_text_color(*fg)
        self.set_xy(x, y)
        self.cell(w, h, text, border=0, align="C", fill=True)

    def wrap_text(self, text, font, size, max_w):
        """Wrap text into lines that fit within max_w using current font metrics."""
        self.set_font(font[0], font[1] if len(font) > 1 else "", size)
        words = text.split()
        if not words:
            return [""]
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.get_string_width(trial) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def fmt_time(prep, cook):
    parts = []
    if prep:
        parts.append(f"Prep {prep} min")
    if cook:
        parts.append(f"Cook {cook} min")
    return "  ·  ".join(parts) if parts else "No-cook"


# ── PAGE 1: cover / home ─────────────────────────────────────────────────────
def cover_page(pdf):
    pdf.add_page()
    pdf.paint_bg(CREAM)

    # hero banner — dark brown gradient block
    pdf.set_fill_color(*BROWN)
    pdf.rect(0, 0, 210, 62, style="F")
    # gold diamond accent
    dw, dh = 5, 5
    dx, dy = 22, 17
    pdf.set_fill_color(*GOLD)
    pdf.rect(dx, dy, dw, dh, style="F", round_corners=True, corner_radius=1)
    # title
    pdf.set_text_color(*CREAM)
    pdf.set_font("Serif", "B", 34)
    pdf.set_xy(18, 14)
    pdf.cell(0, 16, "Christmas Lunch")
    # subtitle
    pdf.set_font("Sans", "", 12)
    pdf.set_text_color(*GOLD)
    pdf.set_xy(18, 34)
    pdf.cell(0, 7, "Port Alfred  ·  10 at the table")
    # tag
    pdf.set_font("Sans", "", 9.5)
    pdf.set_text_color(220, 210, 195)
    pdf.set_xy(18, 44)
    pdf.cell(0, 6, "Alcohol-free grazing table")
    # right-side decorative line
    pdf.set_draw_color(*BURGUNDY)
    pdf.set_line_width(0.8)
    pdf.line(18, 55, 192, 55)

    # stats row — three cards
    stats = [("17", "Recipes"), ("46", "Shopping items"), ("R 2 000+", "Est. cost")]
    cw, gap = 56, 8
    sx = (210 - (cw * 3 + gap * 2)) / 2
    for i, (big, small) in enumerate(stats):
        x = sx + i * (cw + gap)
        pdf.set_fill_color(*CREAM_LT)
        pdf.set_draw_color(*LINE)
        pdf.set_line_width(0.3)
        pdf.rect(x, 72, cw, 26, style="DF", round_corners=True, corner_radius=3)
        pdf.set_font("Serif", "B", 20)
        pdf.set_text_color(*BURGUNDY)
        pdf.set_xy(x, 76)
        pdf.cell(cw, 12, big, align="C")
        pdf.set_font("Sans", "", 8)
        pdf.set_text_color(*MUTED)
        pdf.set_xy(x, 88)
        pdf.cell(cw, 6, small.upper(), align="C")

    # section heading
    pdf.set_font("Serif", "B", 15)
    pdf.set_text_color(*BROWN)
    pdf.set_xy(18, 108)
    pdf.cell(0, 8, "The Menu")
    pdf.set_draw_color(*GOLD)
    pdf.set_line_width(0.6)
    pdf.line(18, 118, 50, 118)

    # menu by course — compact rows with small thumbnails
    y = 124
    col_w = 87
    col_gap = 10
    left_x = 18
    right_x = left_x + col_w + col_gap
    items = []
    for course, dishes in COURSES:
        items.append(("course", course, None))
        for rid, title, img in dishes:
            items.append(("dish", title, img))

    left_col = items[:(len(items) + 1) // 2]
    right_col = items[(len(items) + 1) // 2:]

    def draw_col(col, x, y0):
        y = y0
        for kind, text, img in col:
            if kind == "course":
                if y > 270:
                    return y
                pdf.set_font("Sans", "B", 7.5)
                pdf.set_text_color(*BURGUNDY)
                pdf.set_xy(x, y)
                pdf.cell(col_w, 5, text.upper(), align="L")
                pdf.set_draw_color(*GOLD)
                pdf.set_line_width(0.3)
                pdf.line(x, y + 5.5, x + col_w, y + 5.5)
                y += 9
            else:
                if y > 272:
                    return y
                # thumbnail — square crop so the 16:9 photo isn't distorted
                thumb = 11
                if img:
                    try:
                        pdf.image(ensure_cropped(img, 1.0), x=x, y=y, w=thumb, h=thumb)
                    except Exception:
                        pass
                # title
                pdf.set_font("Serif", "", 9.5)
                pdf.set_text_color(*INK)
                tx = x + thumb + 3
                pdf.set_xy(tx, y)
                lines = pdf.wrap_text(text, ("Serif", ""), 9.5, col_w - thumb - 3)
                for j, ln_txt in enumerate(lines[:2]):
                    pdf.set_xy(tx, y + j * 4.3)
                    pdf.cell(col_w - thumb - 3, 4.3, ln_txt)
                y += max(thumb + 2, len(lines[:2]) * 4.3 + 1)
        return y

    draw_col(left_col, left_x, y)
    draw_col(right_col, right_x, y)

    # footer note on cover
    pdf.set_draw_color(*LINE)
    pdf.set_line_width(0.3)
    pdf.line(18, 282, 192, 282)
    pdf.set_font("Sans", "", 7.5)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(18, 285)
    pdf.multi_cell(174, 4, "10 diners  ·  alcohol-free  ·  10 place settings (5 each long side)  ·  "
        "Spar Port Alfred closed Christmas Day  ·  Generated from the Android app")


# ── PAGE 2: menu overview with larger thumbnails ────────────────────────────
def menu_page(pdf):
    pdf.add_page()
    pdf.paint_bg(CREAM)
    # heading bar
    pdf.set_fill_color(*BROWN)
    pdf.rect(0, 0, 210, 16, style="F")
    pdf.set_font("Serif", "B", 13)
    pdf.set_text_color(*CREAM)
    pdf.set_xy(12, 4)
    pdf.cell(0, 8, "The Menu — 18 dishes by course", align="L")

    y = 24
    for course, dishes in COURSES:
        if y > 282:
            pdf.add_page()
            pdf.paint_bg(CREAM)
            pdf.set_fill_color(*BROWN)
            pdf.rect(0, 0, 210, 16, style="F")
            y = 24
        # course label
        pdf.set_font("Sans", "B", 8)
        pdf.set_text_color(*BURGUNDY)
        pdf.set_xy(12, y)
        pdf.cell(0, 5, course.upper())
        pdf.set_draw_color(*GOLD)
        pdf.set_line_width(0.3)
        pdf.line(12, y + 5.5, 198, y + 5.5)
        y += 9
        for rid, title, img in dishes:
            if y > 285:
                pdf.add_page()
                pdf.paint_bg(CREAM)
                pdf.set_fill_color(*BROWN)
                pdf.rect(0, 0, 210, 16, style="F")
                y = 24
            thumb = 14
            if img:
                try:
                    pdf.image(ensure_cropped(img, 1.0), x=12, y=y, w=thumb, h=thumb)
                except Exception:
                    pass
            pdf.set_font("Serif", "", 10)
            pdf.set_text_color(*INK)
            tx = 12 + thumb + 4
            pdf.set_xy(tx, y + 1)
            lines = pdf.wrap_text(title, ("Serif", ""), 10, 182 - thumb)
            for j, ln_txt in enumerate(lines[:2]):
                pdf.set_xy(tx, y + 1 + j * 4.6)
                pdf.cell(182 - thumb, 4.6, ln_txt)
            # course badge on right
            pdf.set_font("Sans", "", 7)
            pdf.set_text_color(*MUTED)
            r = RECIPES.get(rid, {})
            if r:
                pdf.set_xy(150, y + 2)
                pdf.cell(48, 4, fmt_time(r.get("prep"), r.get("cook")), align="R")
            y += max(thumb + 3, 11)
        y += 3


# ── recipe pages ─────────────────────────────────────────────────────────────
def recipe_pages(pdf):
    order = []
    for course, dishes in COURSES:
        for rid, title, img in dishes:
            order.append(rid)

    for rid in order:
        r = RECIPES[rid]
        pdf.add_page()
        pdf.paint_bg(CREAM)
        draw_recipe(pdf, r)


def draw_recipe(pdf, r):
    margin = 12
    inner_w = 186

    # ── full-width 16:9 photo (no distortion) ───────────────────────────
    img_h = 104                      # 186 / 104 ≈ 1.79 ≈ source 16:9
    img_ratio = inner_w / img_h
    img_path = ensure_cropped(r["img"], img_ratio)
    y = 14
    if os.path.exists(img_path):
        try:
            pdf.image(img_path, x=margin, y=y, w=inner_w, h=img_h)
        except Exception:
            pdf.set_fill_color(*BROWN_MD)
            pdf.rect(margin, y, inner_w, img_h, style="F")
    else:
        pdf.set_fill_color(*BROWN_MD)
        pdf.rect(margin, y, inner_w, img_h, style="F")

    # ── burgundy title strip below the photo ───────────────────────────
    strip_y = y + img_h + 2
    strip_h = 15
    pdf.set_fill_color(*BURGUNDY)
    pdf.rect(margin, strip_y, inner_w, strip_h, style="F")
    # recipe name (auto-shrink so it fits on one line)
    name = r["name"]
    name_w = inner_w - 105
    ts = 15
    for try_sz in (15, 13, 12, 11, 10):
        pdf.set_font("Serif", "B", try_sz)
        if pdf.get_string_width(name) <= name_w:
            ts = try_sz
            break
        ts = try_sz
    pdf.set_font("Serif", "B", ts)
    pdf.set_text_color(*CREAM)
    pdf.set_xy(margin + 6, strip_y + (strip_h - ts * 0.4) / 2)
    pdf.cell(name_w, strip_h, name)
    # serves + time on the right of the strip
    pdf.set_font("Sans", "", 9)
    pdf.set_xy(margin + inner_w - 100, strip_y + 4)
    meta = f"Serves {r['serves']}   {fmt_time(r['prep'], r['cook'])}"
    pdf.cell(94, 7, meta, align="R")

    # ── two-column body: ingredients | method ──────────────────────────
    by = strip_y + strip_h + 8
    col_gap = 8
    ing_w = 92
    met_w = inner_w - ing_w - col_gap
    bottom_limit = 262

    # ingredients
    pdf.set_font("Sans", "B", 9.5)
    pdf.set_text_color(*BURGUNDY)
    pdf.set_xy(margin, by)
    pdf.cell(ing_w, 6, "INGREDIENTS")
    pdf.set_draw_color(*GOLD)
    pdf.set_line_width(0.3)
    pdf.line(margin, by + 6.5, margin + ing_w, by + 6.5)
    iy = by + 9
    for ing in r["ingredients"]:
        wrapped = pdf.wrap_text(f"•  {ing}", ("Serif", ""), 10, ing_w)
        for wl in wrapped:
            if iy > bottom_limit:
                break
            pdf.set_xy(margin, iy)
            pdf.cell(ing_w, 5, wl)
            iy += 5
        iy += 1

    # method
    mx = margin + ing_w + col_gap
    pdf.set_font("Sans", "B", 9.5)
    pdf.set_text_color(*BURGUNDY)
    pdf.set_xy(mx, by)
    pdf.cell(met_w, 6, "METHOD")
    pdf.set_draw_color(*GOLD)
    pdf.set_line_width(0.3)
    pdf.line(mx, by + 6.5, mx + met_w, by + 6.5)
    my = by + 9
    for i, step in enumerate(r["method"], 1):
        wrapped = pdf.wrap_text(f"{i}. {step}", ("Serif", ""), 10, met_w)
        for wl in wrapped:
            if my > bottom_limit:
                break
            pdf.set_xy(mx, my)
            pdf.cell(met_w, 5, wl)
            my += 5
        my += 2.5

    # ── notes at the bottom ────────────────────────────────────────────
    if r.get("notes"):
        ny = 266
        pdf.set_draw_color(*GOLD)
        pdf.set_line_width(0.4)
        pdf.line(margin, ny, margin + inner_w, ny)
        pdf.set_font("Sans", "", 9)
        pdf.set_text_color(*OLIVE)
        ny += 3
        note_lines = pdf.wrap_text(f"Note: {r['notes']}", ("Sans", ""), 9, inner_w)
        for nl in note_lines[:3]:
            pdf.set_xy(margin, ny)
            pdf.cell(inner_w, 4.5, nl)
            ny += 4.5


# ── shopping list page ───────────────────────────────────────────────────────
def shopping_page(pdf):
    pdf.add_page()
    pdf.paint_bg(CREAM)
    pdf.set_fill_color(*BROWN)
    pdf.rect(0, 0, 210, 16, style="F")
    pdf.set_font("Serif", "B", 13)
    pdf.set_text_color(*CREAM)
    pdf.set_xy(12, 4)
    pdf.cell(0, 8, "Shopping List", align="L")

    # stores note
    pdf.set_font("Sans", "", 8)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(12, 20)
    pdf.cell(0, 5, "Prices compared: Woolworths  ·  Pick n Pay  ·  Spar Port Alfred")

    y = 28
    for cat, items in SHOPPING:
        if y > 282:
            pdf.add_page()
            pdf.paint_bg(CREAM)
            pdf.set_fill_color(*BROWN)
            pdf.rect(0, 0, 210, 16, style="F")
            y = 24
        # category header
        pdf.set_fill_color(*CREAM_LT)
        pdf.set_draw_color(*LINE)
        pdf.set_line_width(0.3)
        pdf.rect(12, y, 186, 7, style="DF")
        pdf.set_font("Sans", "B", 8)
        pdf.set_text_color(*BURGUNDY)
        pdf.set_xy(14, y + 1)
        pdf.cell(0, 5, cat.upper())
        y += 9
        for name, qty in items:
            if y > 286:
                pdf.add_page()
                pdf.paint_bg(CREAM)
                pdf.set_fill_color(*BROWN)
                pdf.rect(0, 0, 210, 16, style="F")
                y = 24
            pdf.set_font("Serif", "", 9)
            pdf.set_text_color(*INK)
            pdf.set_xy(18, y)
            pdf.cell(140, 5, name)
            pdf.set_font("Sans", "", 8.5)
            pdf.set_text_color(*MUTED)
            pdf.set_xy(160, y)
            pdf.cell(36, 5, qty, align="R")
            y += 5.2
        y += 2


# ── run sheet page ───────────────────────────────────────────────────────────
def itinerary_page(pdf):
    pdf.add_page()
    pdf.paint_bg(CREAM)
    pdf.set_fill_color(*BROWN)
    pdf.rect(0, 0, 210, 16, style="F")
    pdf.set_font("Serif", "B", 13)
    pdf.set_text_color(*CREAM)
    pdf.set_xy(12, 4)
    pdf.cell(0, 8, "Cooking Itinerary — ready by 13:00", align="L")

    y = 24
    # Subtitle
    pdf.set_font("Sans", "", 8.5)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(12, y)
    pdf.multi_cell(186, 4.2, "Backward-planned from 13:00. One cook — hands-on tasks are serialised so you're never doing two things at once. Oven holds 2 shelves, stove 2 burners. Start cooking at 10:05.", align="L")
    y += 14

    # Stats row
    stats = [("10:45", "START"), ("110", "MIN HANDS-ON"), ("5", "MIN BUFFER"), ("0", "CONFLICTS")]
    sw = 44
    for i, (val, label) in enumerate(stats):
        sx = 12 + i * (sw + 3)
        pdf.set_fill_color(*OLIVE)
        pdf.rect(sx, y, sw, 12, style="F", round_corners=True, corner_radius=2)
        pdf.set_font("Serif", "B", 12)
        pdf.set_text_color(*CREAM)
        pdf.set_xy(sx, y + 1)
        pdf.cell(sw, 6, val, align="C")
        pdf.set_font("Sans", "", 6.5)
        pdf.set_xy(sx, y + 7)
        pdf.cell(sw, 4, label, align="C")
    y += 18

    # Day-before prep
    pdf.set_font("Serif", "B", 11)
    pdf.set_text_color(*INK)
    pdf.set_xy(12, y)
    pdf.cell(0, 6, "Day before — make ahead", align="L")
    y += 8
    for dur, title, res, active in ITINERARY_PREP:
        if y > 280:
            pdf.add_page(); pdf.paint_bg(CREAM); y = 26
        pdf.set_fill_color(*OLIVE)
        pdf.rect(12, y, 22, 6, style="F", round_corners=True, corner_radius=1.5)
        pdf.set_font("Sans", "B", 7)
        pdf.set_text_color(*CREAM)
        pdf.set_xy(12, y + 0.5)
        pdf.cell(22, 5, dur, align="C")
        pdf.set_font("Serif", "", 9)
        pdf.set_text_color(*INK)
        pdf.set_xy(38, y)
        pdf.multi_cell(160, 4.5, f"{title}  [{res}, {'hands-on' if active else 'unattended'}]", align="L")
        y += 7.5

    y += 6
    # Cooking day timeline
    pdf.set_font("Serif", "B", 11)
    pdf.set_text_color(*INK)
    pdf.set_xy(12, y)
    pdf.cell(0, 6, "Cooking day — 10:05 to 13:00", align="L")
    y += 8

    # Oven temperature schedule
    y += 4
    pdf.set_font("Serif", "B", 10)
    pdf.set_text_color(*INK)
    pdf.set_xy(12, y)
    pdf.cell(0, 5, "Oven temperature schedule", align="L")
    y += 6
    for otime, onote in OVEN_SCHEDULE:
        if y > 282:
            pdf.add_page(); pdf.paint_bg(CREAM); y = 26
        pdf.set_fill_color(*GREEN if 'GREEN' in dir() else OLIVE)
        pdf.set_fill_color(*OLIVE)
        pdf.rect(12, y, 34, 6, style="F", round_corners=True, corner_radius=1.5)
        pdf.set_font("Sans", "B", 7)
        pdf.set_text_color(*CREAM)
        pdf.set_xy(12, y + 0.7)
        pdf.cell(34, 5, otime, align="C")
        pdf.set_font("Serif", "", 9)
        pdf.set_text_color(*INK)
        pdf.set_xy(50, y)
        pdf.cell(150, 5, onote)
        y += 7

    y += 6
    for start, end, title, res, active, temp in ITINERARY_DAY:
        if y > 282:
            pdf.add_page(); pdf.paint_bg(CREAM); y = 26
        is_free = res == "FREE"
        pill_w = 46
        pill_bg = GOLD if is_free else (BURGUNDY if active else OLIVE)
        pdf.set_fill_color(*pill_bg)
        pdf.rect(12, y, pill_w, 6.5, style="F", round_corners=True, corner_radius=1.5)
        pdf.set_font("Sans", "B", 7)
        pdf.set_text_color(*CREAM)
        pdf.set_xy(12, y + 0.7)
        pdf.cell(pill_w, 5, f"{start}–{end}", align="C")
        # badge
        badge = "FREE" if is_free else ("COOK" if active else "AUTO")
        bw = 16
        pdf.set_fill_color(*BURGUNDY if active else (GOLD if is_free else MUTED))
        pdf.rect(12 + pill_w + 3, y, bw, 6.5, style="F", round_corners=True, corner_radius=1.5)
        pdf.set_font("Sans", "B", 6)
        pdf.set_text_color(*CREAM)
        pdf.set_xy(12 + pill_w + 3, y + 0.7)
        pdf.cell(bw, 5, badge, align="C")
        # title
        pdf.set_font("Serif", "" if not is_free else "B", 9)
        pdf.set_text_color(*INK if not is_free else OLIVE)
        tx = 12 + pill_w + 3 + bw + 4
        tw = 210 - tx - 10
        full_title = title + (f"  [{temp} \u00b0C]" if temp else "")
        wrapped = pdf.wrap_text(full_title, ("Serif", ""), 9, tw)
        for wl in wrapped:
            pdf.set_xy(tx, y)
            pdf.cell(tw, 4.5, wl)
            y += 4.5
        y += 4


def runsheet_page(pdf):
    pdf.add_page()
    pdf.paint_bg(CREAM)
    pdf.set_fill_color(*BROWN)
    pdf.rect(0, 0, 210, 16, style="F")
    pdf.set_font("Serif", "B", 13)
    pdf.set_text_color(*CREAM)
    pdf.set_xy(12, 4)
    pdf.cell(0, 8, "Run Sheet — the day", align="L")

    y = 26
    for time, task, phase in RUN_SHEET:
        if y > 284:
            pdf.add_page()
            pdf.paint_bg(CREAM)
            pdf.set_fill_color(*BROWN)
            pdf.rect(0, 0, 210, 16, style="F")
            y = 26
        # time pill
        pill_w = 34
        pill_bg = BURGUNDY if phase == "day" else OLIVE
        pdf.set_fill_color(*pill_bg)
        pdf.rect(12, y, pill_w, 7, style="F", round_corners=True, corner_radius=1.5)
        pdf.set_font("Sans", "B", 8)
        pdf.set_text_color(*CREAM)
        pdf.set_xy(12, y + 1)
        pdf.cell(pill_w, 5, time, align="C")
        # task
        pdf.set_font("Serif", "", 9)
        pdf.set_text_color(*INK)
        tx = 12 + pill_w + 4
        wrapped = pdf.wrap_text(task, ("Serif", ""), 9, 210 - tx - 12)
        for wl in wrapped:
            pdf.set_xy(tx, y)
            pdf.cell(210 - tx - 12, 4.4, wl)
            y += 4.4
        y += 4


def main():
    global TMP_DIR
    TMP_DIR = tempfile.mkdtemp(prefix="pdfimg_")

    pdf = AppPDF()
    pdf.set_title("Christmas Lunch Buffet — Port Alfred")
    pdf.set_author("Christmas Lunch Buffet App")
    pdf.set_subject("Menu, recipes, shopping list and run sheet")

    cover_page(pdf)
    menu_page(pdf)
    recipe_pages(pdf)
    shopping_page(pdf)
    itinerary_page(pdf)
    runsheet_page(pdf)

    out = os.path.join(HERE, "christmas-lunch-buffet.pdf")
    pdf.output(out)
    size = os.path.getsize(out)
    print(f"✓ Wrote {out} ({size/1024:.0f} KB, {pdf.page_no()} pages)")


if __name__ == "__main__":
    main()
