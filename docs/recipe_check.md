# Recipe check, 13 December 2026

Claude Code opened all 36 recipe pages (39 versions) in `data/recipes.csv` and the 5 pages in `data/recipes_latam.csv`
again and compared every ingredient and amount with our rows. A person has not repeated this check yet.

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

Ashlyan-fu changed most: one exchange went from 32 g to 20 g. After the corrections check E (protein against the
Kyrgyz table) became slightly worse: 3 of 6 dishes inside our range instead of 4. We kept the corrections.

Not entered, as before: salt, spices, herbs "to taste", water whose amount the page does not give (see `data/assumptions.csv`).
