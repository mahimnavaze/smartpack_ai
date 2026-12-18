-- Seed realistic food-service packaging materials for SmartPack AI.
-- Property ratings use a 1-5 scale (1 = very low / poor, 5 = very high / excellent).
-- Cost level: 1 = very economical, 5 = premium / high upfront cost.
-- Safe to re-run: updates existing rows matched by material name.

INSERT INTO public.materials (
    name,
    heat_resistance,
    grease_resistance,
    moisture_barrier,
    leak_proof,
    microwave_safe,
    freezer_safe,
    biodegradable,
    recyclable,
    cost_level,
    sustainability_score,
    fssai_food_grade,
    best_for,
    limitations
) VALUES
(
    'Kraft Paper Board',
    3, 2, 2, 2, FALSE, FALSE, TRUE, TRUE, 2, 4, TRUE,
    'Dry snacks, baked goods, sandwiches, wraps, and short-distance takeaway boxes.',
    'Softens under prolonged steam or oily/liquid gravies unless coated; not leak-proof for soups.'
),
(
    'Bagasse (Sugarcane Pulp)',
    4, 3, 3, 2, TRUE, TRUE, TRUE, FALSE, 3, 5, TRUE,
    'Hot meals, semi-solid curries with dry sides, burgers, rice bowls, and eco-focused takeaway.',
    'Clamshell lids are not airtight for thin liquids; heavy oil or steam over >2 hours can cause mild softening.'
),
(
    'PLA Bioplastic (Compostable)',
    2, 4, 4, 4, FALSE, TRUE, TRUE, FALSE, 4, 4, TRUE,
    'Cold salads, iced desserts, cold beverages, cut fruits, and chilled deli items.',
    'Deforms above ~45-50 C; unsuitable for hot foods or microwave reheating; requires industrial composting.'
),
(
    'PP (Polypropylene) Container',
    5, 5, 5, 5, TRUE, TRUE, FALSE, TRUE, 2, 2, TRUE,
    'Hot curries, biryani, soups, gravies, long-distance delivery, and microwave-reheatable meals.',
    'Petroleum-derived plastic; lower environmental perception unless collected and recycled cleanly.'
),
(
    'PET (Polyethylene Terephthalate)',
    2, 4, 5, 4, FALSE, TRUE, FALSE, TRUE, 2, 3, TRUE,
    'Chilled desserts, cold drinks, ice cream tubs (short-term), salads, and high-clarity cold displays.',
    'Warps with hot food (>60 C) and is not microwave-safe.'
),
(
    'HDPE (High-Density Polyethylene)',
    4, 5, 5, 5, FALSE, TRUE, FALSE, TRUE, 2, 3, TRUE,
    'Thick sauces, chilled dairy, frozen bulk tubs, chutneys, and heavy-duty liquid transport.',
    'Opaque appearance; generally not recommended for microwave reheating of oily foods.'
),
(
    'Aluminium Foil Container',
    5, 5, 5, 3, FALSE, TRUE, FALSE, TRUE, 2, 3, TRUE,
    'Hot biryani, baked pasta, roasted dishes, tandoori items, and oven-ready meals.',
    'Not microwave-safe (sparking hazard); bare aluminium can react with highly acidic foods (e.g., tomato/tamarind gravies) over long storage; foil-board lids leak if tilted.'
),
(
    'Corrugated Cardboard Box',
    3, 2, 2, 1, FALSE, FALSE, TRUE, TRUE, 2, 4, TRUE,
    'Pizzas, dry baked items, multi-pack snack boxes, and outer secondary insulation.',
    'Absorbs oil and condensation without a liner; unsuitable for wet, liquid, or high-moisture dishes.'
),
(
    'Borosilicate Glass Container',
    5, 5, 5, 5, TRUE, TRUE, FALSE, TRUE, 5, 4, TRUE,
    'Premium dine-in, returnable tiffin/cloud-kitchen subscription programs, acidic curries, and oven-to-table meals.',
    'High upfront cost, heavy weight, and breakage risk during third-party delivery.'
),
(
    'Wax / Grease-Proof Paper',
    2, 4, 3, 1, FALSE, TRUE, TRUE, FALSE, 1, 3, TRUE,
    'Fried snacks (samosas, fries, pakoras), burgers, rolls, and inner box liners.',
    'Provides no structural rigidity or liquid containment; wax coatings can melt under very hot (>70 C) foods.'
),
(
    'Molded Fibre Tray (Wood/Bamboo Pulp)',
    4, 3, 3, 2, TRUE, TRUE, TRUE, TRUE, 3, 5, TRUE,
    'Compartmentalized thalis, combo meals, dry-to-semi-solid platters, and event catering.',
    'Compartment dividers do not seal liquids during bumpy delivery; prolonged steam softens lids.'
),
(
    'Paper Cup / Bowl with PE Lining',
    4, 4, 4, 4, FALSE, TRUE, FALSE, FALSE, 2, 2, TRUE,
    'Hot soups, ice cream tubs, noodles, gravies, and beverages with snap-on lids.',
    'Polyethylene (PE) plastic lining makes recycling difficult in standard paper streams; avoid microwaving unless certified.'
),
(
    'Areca / Banana Leaf Plate',
    3, 3, 2, 1, TRUE, FALSE, TRUE, FALSE, 3, 5, TRUE,
    'Dine-in traditional meals, dry snacks, short-distance catering, and zero-plastic events.',
    'Porous natural edges cannot seal liquids; prolonged moisture (>1-2h) leads to seepage and warping.'
),
(
    'Stainless Steel Tiffin (Reusable)',
    5, 5, 5, 4, FALSE, TRUE, FALSE, TRUE, 5, 5, TRUE,
    'Closed-loop corporate/home meal subscriptions, hot thalis, and zero-waste delivery fleets.',
    'Not microwave-safe; requires reverse-logistics deposit/return system and high initial investment.'
)
ON CONFLICT (name) DO UPDATE SET
    heat_resistance = EXCLUDED.heat_resistance,
    grease_resistance = EXCLUDED.grease_resistance,
    moisture_barrier = EXCLUDED.moisture_barrier,
    leak_proof = EXCLUDED.leak_proof,
    microwave_safe = EXCLUDED.microwave_safe,
    freezer_safe = EXCLUDED.freezer_safe,
    biodegradable = EXCLUDED.biodegradable,
    recyclable = EXCLUDED.recyclable,
    cost_level = EXCLUDED.cost_level,
    sustainability_score = EXCLUDED.sustainability_score,
    fssai_food_grade = EXCLUDED.fssai_food_grade,
    best_for = EXCLUDED.best_for,
    limitations = EXCLUDED.limitations;

-- 1. Tag all existing rows as 'restaurant' and set reusable/fragile flags
UPDATE materials
SET sector = 'restaurant'
WHERE sector IS NULL;

UPDATE materials
SET reusable = true
WHERE name ILIKE '%steel%' OR name ILIKE '%glass%';

UPDATE materials
SET fragile = true
WHERE name ILIKE '%glass%';

-- 2. Farmer & Fresh Produce (A–Z: millets, grains, fruits, vegetables)
INSERT INTO materials
(name, sector, moisture_barrier, biodegradable, recyclable, cost_level, sustainability_score, fssai_food_grade,
 ventilation, cushioning, stack_strength, pest_resistance, bulk_capacity_kg, best_for, limitations)
VALUES
('Ventilated Corrugated Box (CFB)', 'farmer', 2, true, true, 2, 4, true,
 4, 4, 5, 2, 15, 'Tomatoes, mangoes, guavas, grapes, apples', 'Weak if soaked in rain or high humidity'),
('HDPE Reusable Crate (Ventilated)', 'farmer', 1, false, true, 3, 4, true,
 5, 2, 5, 2, 25, 'Bulk farm-to-mandi vegetables, potatoes, onions', 'High upfront cost; needs return logistics'),
('Jute / Gunny Sack', 'farmer', 1, true, true, 1, 5, true,
 5, 2, 2, 2, 50, 'Millets (bajra, jowar, ragi), rice, wheat, potatoes, onions', 'No moisture or rodent barrier; not for soft fruits'),
('PP Woven Sack (with PE Liner)', 'farmer', 4, false, true, 1, 2, true,
 1, 2, 3, 4, 50, 'Millets, grains, pulses, flour for long storage', 'Not breathable; unsuitable for fresh vegetables/fruits'),
('Molded Pulp Fruit Tray + Sleeve', 'farmer', 2, true, true, 3, 5, true,
 4, 5, 3, 1, 5, 'Delicate fruits (mango, pear, peach, tomato)', 'Low bulk capacity; higher per-unit cost'),
('Breathable Mesh / Net Bag', 'farmer', 1, false, true, 1, 3, true,
 5, 1, 1, 1, 5, 'Onions, garlic, citrus, potatoes, sweet lime', 'Zero crush protection; not for leafy greens'),
('Perforated Kraft Paper Bag / Punnet', 'farmer', 2, true, true, 2, 5, true,
 4, 2, 2, 1, 2, 'Leafy greens (spinach, coriander), mushrooms, berries', 'Short life in wet conditions');

-- 3. Packaged Food Industries (A–Z: potato wafers, soya sticks, snacks, spices, staples)
INSERT INTO materials
(name, sector, heat_resistance, grease_resistance, moisture_barrier, leak_proof, biodegradable, recyclable, cost_level, sustainability_score, fssai_food_grade,
 oxygen_barrier, light_barrier, seal_strength, shelf_life_months, best_for, limitations)
VALUES
('Metallised BOPP Film Pouch', 'packaged', 2, 4, 5, 4, false, false, 2, 1, true,
 4, 5, 4, 6, 'Potato wafers, soya sticks, kurkure, namkeen, banana chips', 'Multilayer plastic; hard to recycle'),
('PET/MET-PET/PE Laminate Pouch', 'packaged', 3, 5, 5, 5, false, false, 3, 1, true,
 5, 5, 5, 9, 'Oily fried snacks, soya sticks, bhujia, masala chips (N2 flush)', 'Higher cost; multilayer waste'),
('BOPP/PE Mono-Material Pouch', 'packaged', 2, 3, 4, 4, false, true, 2, 3, true,
 2, 2, 4, 3, 'Recyclable dry snacks, puffed rice, makhana, short-run wafers', 'Lower oxygen & light barrier for oily snacks'),
('Aluminium Foil Laminate Pouch', 'packaged', 3, 5, 5, 5, false, false, 4, 1, true,
 5, 5, 5, 12, 'Spices, instant mixes, coffee, premium snacks', 'Expensive; non-recyclable'),
('Compostable Cellulose Film Pouch', 'packaged', 2, 3, 3, 3, true, false, 4, 4, true,
 4, 2, 3, 3, 'Eco-friendly dry snacks, roasted millets, granola', 'Lower moisture barrier; higher cost'),
('Rigid Composite Can / Tin', 'packaged', 4, 5, 5, 5, false, true, 5, 3, true,
 5, 5, 5, 18, 'Stacked potato chips, premium dry fruits, gift packs', 'High cost and heavy shipping weight'),
('Glass Jar with Lug Cap', 'packaged', 5, 5, 5, 5, false, true, 4, 4, true,
 5, 3, 5, 18, 'Pickles, sauces, honey, dry fruit mixes', 'Fragile and heavy during transport');

 -- ============================================================
-- EXTRA MATERIALS BATCH (+5 Restaurant, +5 Farmer, +5 Packaged)
-- ============================================================

-- 1. Restaurant & Cooked Dishes (+5)
INSERT INTO materials
(name, sector, heat_resistance, grease_resistance, moisture_barrier, leak_proof, microwave_safe, freezer_safe,
 biodegradable, recyclable, cost_level, sustainability_score, fssai_food_grade,
 reusable, lightweight, fragile, best_for, limitations)
VALUES
('Sugarcane Bagasse Clamshell', 'restaurant', 4, 4, 3, 3, true, true,
 true, false, 2, 5, true,
 false, 4, false, 'Burgers, rolls, momos, dry meals, biryani takeaway', 'Gets soft with very watery gravies over 45 min'),
('Areca Palm Leaf Plate / Bowl', 'restaurant', 4, 4, 3, 2, true, false,
 true, false, 3, 5, true,
 false, 4, false, 'Thali, dine-in catering, dry snacks, traditional meals', 'Not leak-proof for delivery gravies'),
('CPET Tray with Heat-Seal Film', 'restaurant', 5, 5, 5, 5, true, true,
 false, true, 4, 2, true,
 false, 4, false, 'Ready-to-eat meals, curries, oven/microwaveable delivery', 'Higher unit cost; needs sealing machine'),
('PLA Compostable Cup / Lid', 'restaurant', 1, 2, 4, 4, false, true,
 true, false, 3, 4, true,
 false, 4, false, 'Cold coffee, juices, lassi, falooda, cold desserts', 'Melts with hot liquids above 45°C'),
('Corrugated Kraft Pizza Box', 'restaurant', 4, 3, 2, 1, false, false,
 true, true, 2, 4, true,
 false, 4, false, 'Pizza, garlic bread, dry bakery, large flat snacks', 'Grease soaks through without parchment liner');

-- 2. Farmer & Fresh Produce (+5)
INSERT INTO materials
(name, sector, heat_resistance, grease_resistance, moisture_barrier, leak_proof, microwave_safe, freezer_safe,
 biodegradable, recyclable, cost_level, sustainability_score, fssai_food_grade,
 ventilation, cushioning, stack_strength, pest_resistance, bulk_capacity_kg, best_for, limitations)
VALUES
('EPS Foam Fruit Crate / Box', 'farmer', 2, 2, 5, 4, false, true,
 false, false, 3, 1, true,
 1, 5, 4, 3, 10, 'Grapes, berries, exotic fruits, cold-chain produce', 'Non-biodegradable; traps heat if not chilled'),
('Vacuum / Hermetic Grain Bag', 'farmer', 2, 2, 5, 5, false, true,
 false, false, 3, 2, true,
 1, 2, 3, 5, 50, 'Long-term millet (bajra, jowar, ragi), pulse, and seed storage', 'No airflow; unusable for fresh fruits/vegetables'),
('Wax-Coated Corrugated Box', 'farmer', 2, 3, 5, 4, false, true,
 false, false, 3, 2, true,
 3, 4, 5, 2, 15, 'Wet produce, iced greens, okra, cauliflower, long-haul transport', 'Wax coating makes recycling difficult'),
('Wooden Fruit Crate / Box', 'farmer', 3, 1, 1, 1, false, true,
 true, true, 3, 4, true,
 5, 3, 5, 2, 25, 'Mangoes, apples, oranges, bulk heavy produce', 'Heavy, splinters can bruise soft fruit'),
('Cotton / Muslin Cloth Sack', 'farmer', 2, 1, 1, 1, false, false,
 true, true, 2, 5, true,
 5, 2, 1, 1, 10, 'Organic millets, pulses, dry spices, local farm retail', 'No moisture or pest protection');

-- 3. Packaged Food Industries (+5)
INSERT INTO materials
(name, sector, heat_resistance, grease_resistance, moisture_barrier, leak_proof, microwave_safe, freezer_safe,
 biodegradable, recyclable, cost_level, sustainability_score, fssai_food_grade,
 oxygen_barrier, light_barrier, seal_strength, shelf_life_months, best_for, limitations)
VALUES
('Kraft Paper Stand-Up Pouch (Window)', 'packaged', 2, 2, 2, 2, false, false,
 true, true, 2, 4, true,
 2, 2, 3, 3, 'Dry roasted nuts, oats, fox nuts (makhana), dry millets', 'Low barrier for oily or humid climates'),
('Stand-Up Zipper Pouch (PET/PE)', 'packaged', 3, 4, 4, 5, false, true,
 false, false, 3, 2, true,
 4, 3, 5, 6, 'Namkeen, dry fruits, tea leaves, breakfast cereals, cookies', 'Multilayer plastic; limited recyclability'),
('Clear BOPP Film Pouch', 'packaged', 2, 3, 4, 4, false, true,
 false, true, 1, 3, true,
 2, 1, 4, 3, 'Biscuits, papad, khakhra, short-shelf-life wafers, bakery', 'No UV/light barrier; oils turn rancid faster'),
('HDPE Food-Grade Jar / Tub', 'packaged', 3, 4, 5, 5, false, true,
 false, true, 3, 3, true,
 4, 4, 5, 12, 'Protein powders, ghee, peanut butter, bulk namkeen, spices', 'Bulky to ship and store'),
('Paper-Foil-PE Laminate Pouch', 'packaged', 3, 4, 5, 5, false, true,
 false, false, 3, 2, true,
 5, 5, 5, 9, 'Instant soups, coffee, masala powders, premium wafers', 'Hard to recycle due to foil-plastic bond');