# Recipe check, 13 December 2026

Claude Code opened all 36 recipe pages (39 versions) in `data/recipes.csv` and the 5 pages in `data/recipes_latam.csv`
again and compared every ingredient and amount with our rows. Two more passes followed the same day, see below. A person
has not repeated this check yet.

Seven recipes needed a correction:

| Recipe | Was | Now | Effect on Phe per 100 g |
|---|---|---|---|
| Ashlyan-fu A1 | starch noodles **and** home-made starch jelly | noodles only: on the page the jelly replaces them | up (the old value was too low) |
| Mastava Ma2 | 1,800 g of water, assumed | 1,000 g, about 1 l is stated in the method text | up (the old value was too low) |
| Samsa S1 | no topping | sesame 18 g, one yolk 17 g | up slightly |
| Kuurdak K1 | 1 kg of lamb without bone | the same 1 kg as ribs, on the bone | down |
| Beshbarmak B3 | one onion | two onions and 9 g of garlic | down slightly |
| Lagman L4 | no tomato paste, no garlic | 16 g and 15 g | almost none |
| Shorpo Sh1 | no garlic | 9 g | almost none |

Ashlyan-fu changed most: one exchange went from 32 g to 20 g (21 g after the second pass below). After the corrections check E (protein against the
Kyrgyz table) became slightly worse: 3 of 6 dishes inside our range instead of 4. We kept the corrections.

## Second pass, the same morning

A second Claude session recalculated all 11 dishes with its own script from the
raw USDA archive (largest difference 0.04 mg per 100 g, rounding) and read the 36 pages again. Three more corrections:

| Recipe | Was | Now | Effect on Phe per 100 g |
|---|---|---|---|
| Beshbarmak B-kg | dough of 500 g flour and one egg, no water | 200 g of water, as in B1 and B4: the page says water is added but gives no amount | down: the upper value of the dish is 1,011 mg, it was 1,160 |
| Ashlyan-fu A1 | "4 cups" as 800 g, two tomatoes of medium size | 946 g (a US site, US cups), two large tomatoes as the page says | down: one exchange 21 g, it was 20 |
| Mastava Ma1 | no garlic | 12 g (4 cloves) | almost none |

The result of every check stayed the same.

## Third pass, the same afternoon

Claude Code opened the 36 Central Asian pages once more, read the ingredient list of each one and compared it with the final rows.
Every amount we enter matches the page or its stated conversion (an onion 110 g, an egg 44 g, the middle of a span).
No corrections. Amounts a page does not give are still our assumptions and are flagged in `data/recipes.csv`.

Not entered, as before: salt, spices, herbs "to taste", water whose amount the page does not give (see `data/assumptions.csv`).
