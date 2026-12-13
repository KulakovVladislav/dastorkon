# Dastorkon

**After a PKU diagnosis: what's for dinner?** Sourced phenylalanine figures for Central Asian home dishes.

**Area:** rare disease tooling · **Your four questions:** [Importance](#importance) · [Neglectedness](#neglectedness) · [Build](#build) · [Honesty](#honesty-what-it-cant-do-yet)

<!-- Vlad: write here by hand: the hackathon phrase and the link to the 24.kg news -->

A child with phenylketonuria (PKU) counts phenylalanine (Phe), found in almost all protein, every day. With classic PKU the limit is usually 200–500 mg ([van Wegberg 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5639803/)). By our calculation one 200 g portion of plov holds 417–869 mg. Dastorkon shows how many grams of a home dish hold 50 mg of Phe (one *exchange*), which ingredient it comes from, and what changes when the child's portion is cooked without meat:

| Plov | 1 exchange (50 mg Phe) |
|---|---|
| family pot | **11 g** (range 11–23 g) |
| cooked separately without meat, egg, pulses | **37 g** (range 37–49 g) |

**Not medical advice. Calculated, not measured. Portions are agreed with the child's dietitian.**

**App and 2-minute video:** links will be added here before submission · [Run it yourself](#how-to-run) · [Dish table (CSV)](output/dastorkon_phe_table.csv) · [Full evidence and search log](docs/details.md)

<img src="docs/dishes.jpg" width="70%" alt="Dishes tab: the coloured slice of a plate shows 11 g of plov per exchange, 37 g when cooked without meat"> <img src="docs/phone.jpg" width="26%" alt="The same tab on a phone">

## Importance
**After the headlines.** In December 2023 Kyrgyzstan's news warned that PKU can cause brain damage and reported that newborn screening had begun ([24.kg](https://24.kg/english/281449_Kyrgyzstan_starts_conducting_neonatal_screening_for_phenylketonuria_/)). A test only finds the child; the diet protects the brain. Too much Phe over childhood costs IQ points even in treated children ([van Wegberg 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5639803/)).

**Here's the maths.** About 1.86 million births a year in five Central Asian countries × 1 in 22,500 to 1 in 6,980 × 18 years = **about 1,500–4,800 children under 18, if all were diagnosed**. The upper end rests on 1989–96 data, and not all of them need a strict diet. Kazakhstan registers 227 children, which supports the low end. Kyrgyzstan knows of four. [Every step and source](docs/details.md#the-maths).

We do not claim that a table lowers blood Phe. A correct number is a precondition for counting a dish. That families here need it is our hypothesis: we did not interview any.

## Neglectedness
We fixed 30 dishes and a search rule in advance, then searched in Russian, Kazakh, Kyrgyz, Uzbek and English, and later in Turkish, Chinese, Persian, Arabic and Azerbaijani: 125 queries, [logged word for word](prep/аналоги_ФКУ.md). Values do exist on pages built from users' recipes, so our finding is narrower: **we found no figure for plov, lagman or manty that a dietitian can check.** Of the 8 web-calculator pages we opened, 3 contradict their own protein figure; [one](https://health-diet.ru/table_calorie_users/603669/) gives 4 mg of Phe next to 9 g of protein (normally about 450 mg).

| Nearest miss | What it already does | What is missing |
|---|---|---|
| [Kyrgyzstan's Food Composition Table, 2022](https://figshare.com/articles/book/Kyrgyzstan_s_Food_Composition_Table/20237163) | protein for 11 traditional dishes | no Phe for any dish |
| [PheLena](https://apps.apple.com/app/id6769055425), [PKU Diet](https://apps.apple.com/app/id1534022932) | Phe diary, your own recipes | no ready entries for these dishes (PKU Diet searched by us; PheLena by its store page) |
| [TürKomp](http://www.turkomp.gov.tr), Turkey's national database | lab-measured Phe, including raw Kayseri mantı | no plov, lagman or beshbarmak |

**Isn't this just protein × 50?** For the family pot, nearly: it gives about 12 g of plov per exchange. It cannot show what happens without meat, which ingredient carries the Phe, or how far recipes differ. [All the tools we looked at](docs/details.md#2-neglectedness--what-exists-and-what-is-missing).

**Would this exist if we hadn't built it?** We found no project building it. The data and recipes are public; the work is joining them for these dishes and showing where each number comes from. We eat these dishes, read the recipes in their own language, and live in the city of the national centre that follows these children.

## Build
1. **Dishes** — 11 dishes, 39 recipe versions from 36 public pages: grams per exchange drawn as a slice of a 200 g portion, a range, the share of each ingredient, every USDA row linked.
2. **My recipe** — your grams, your own ingredients, your flour, your weighed food, with or without meat.
3. **Check a number** — flags a Phe figure outside 20–65 mg per gram of protein, the range of over 97% of foods ([Kim & Boutin 2015](https://agris.fao.org/search/en/records/65df573db766d82b180145b5)).
4. **Evaluation, Data & method, kitchen card in Russian** — the card opens on the page and can be printed.

How it works: `recipes.csv` (grams) × USDA SR Legacy (Phe per 100 g) ÷ cooked weight = Phe per 100 g of the dish. A missing value is estimated from protein and marked, never counted as zero. Small Python files, no database, no keys, no AI in the product.

**Small enough for 24 hours:** one formula, 11 dishes, open data. No accounts, no food diary, no photo recognition.

**Could it help somewhere else?** Any cuisine missing from Phe tables needs only its own recipe file. We tried it: arepa, gallo pinto and tamales run through the same formulas. It is a method test; those recipes are not reviewed.

## Does it work?
| Check | Result |
|---|---|
| A. Cooked protein predicted from raw, 8 USDA pairs chosen in advance | median error 12%, worst 31%; **only 3 of 8 inside our range** |
| A2. 20 more pairs, chosen by rule before we changed anything | median error 10%, worst 40%; 16 of 20 inside (18 of the 20 are beef) |
| B. School recipe card for plov (a norm, not a lab) | a teammate first calculates the card on paper; the comparison will be added here |
| E. Protein against the Kyrgyz table, 6 dishes | median difference 32%; 3 of 6 inside; beshbarmak +67%, mastava +54%, lagman −36% |
| F. **Raw Kayseri mantı against a laboratory** | protein inside our range; **measured Phe 691 mg, above our 544–639 mg** |

**What check A taught us.** Vegetables had kept their full weight in our model, so "cautious" was not cautious enough. We added published weight yields ([Bognár 2002](https://www.fao.org/uploads/media/bognar_bfe-r-02-03.pdf)); plov went from 12 g to 11 g per exchange. We did not change the factors after A2.

**What check F means.** The lab sample has 54.7 mg of Phe per gram of protein, our USDA-based variants 45–47. That is a limit of food tables, and our range does not cover it. "Cautious" is the upper end of our recipes, not a guarantee. The common rule of 50 mg of Phe per gram of protein gives 580–709 mg for the same recipe and does cover the lab value, so the app now shows that second number next to ours: 9 g for plov, 36 g for its child's version. For shorpo without meat the gap is wider, 120 g against our 152 g.

**What re-reading every recipe taught us.** On Sunday morning Claude Code compared all 41 recipe pages with our rows again, then a second session repeated it for the 36 Central Asian pages: ten corrections in all. Two errors had made Phe too low: one exchange of ashlyan-fu went from 32 g to 21 g. The corrections made check E slightly worse (it was 4 of 6), and we kept them. [The list](docs/recipe_check.md).

## Honesty: what it can't do yet
- No lab has measured these dishes for us, and no dietitian or family has used the tool.
- "Without meat" still contains Phe: rice, flour and vegetables count. It means a separate pot, not a portion picked out of the shared one.
- Of 49 ingredients, 11 have a lab-analysed Phe value in USDA. Some kitchen factors are our own assumptions; the app lists every one.
- The figure is the average of the whole pot; a bowl with more meat holds more.
- The interface is in English and Russian; the detailed check tables and USDA names stay in English. Kyrgyz, Kazakh and Uzbek are not done yet. Kyrgyz dish names have not been checked by a language expert.
- Recipes were transcribed and re-checked against their pages by an AI assistant; a person has not repeated the whole check.

**Next:** ask a metabolic dietitian at the national centre in Bishkek to review ten dishes; have the five widest ranges measured in a lab (about €1,800, [Measurlabs](https://measurlabs.com/products/total-amino-acid-profile-food-feed-supplement/)). [More limits](docs/details.md#5-honesty--what-it-cant-do-yet).

## How to run
```bash
git clone https://github.com/KulakovVladislav/dastorkon.git
cd dastorkon
python3 -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
`python tests.py` runs the tests, `python phe.py` recalculates the tables, `python evaluate.py` reruns the checks. Tested on Python 3.12.

## Credits declaration: data, licences, prior work, AI tools

| Component | Used for | Licence |
|---|---|---|
| USDA FoodData Central SR Legacy (U.S. Department of Agriculture, Agricultural Research Service) | nutrient values | CC0 1.0 / public domain ([FDC](https://fdc.nal.usda.gov/api-guide)) |
| [USDA Table of Cooking Yields for Meat and Poultry](https://www.ars.usda.gov/ARSUserFiles/80400525/Data/retn/USDA_CookingYields_MeatPoultry.pdf) (2012) | meat weight-change factors | US federal government work, public domain in the US |
| [School recipe card № 370](https://sh-spck-nazarovskaya-r04.gosweb.gosuslugi.ru/netcat_files/33/46/TK_NAZAROVO_2021_NOVYE.pdf) (Perevalov, 2013) | one reference check; edible share of meat; low rice yield | no licence granted; we cite figures and link |
| Recipe websites (URL per row in `data/recipes.csv`) | ingredient gram weights only | no licence granted; we copy no text or images, only quantities with a link |
| [Kyrgyzstan's Food Composition Table](https://figshare.com/articles/book/Kyrgyzstan_s_Food_Composition_Table/20237163) (Smanalieva et al., 2022) | dish protein values for check E; Kyrgyz dish names | CC BY 4.0 (as the figshare record states) |
| [Kyrgyz Wikipedia](https://ky.wikipedia.org) | Kyrgyz dish names (titles only) | CC BY-SA 4.0 |
| Published values: Kim & Boutin 2015 (Phe per protein), Pimentel 2014 (rice), Saukenova 2022 (kymyz) | the estimate rule; checks C and D | facts cited with a link; no text copied |
| health-diet.ru pages, app listings | cited as findings, not used as data; short screenshots in the video for comment | no licence granted |
| Python · pandas · Streamlit · Altair · requests (USDA download only) | code, app, charts | PSF-2.0 · BSD-3-Clause · Apache-2.0 · BSD-3-Clause · Apache-2.0; versions pinned in `requirements.txt` |
| Inter font | app | SIL OFL 1.1 |
| Claude Code (Anthropic) | AI assistant, see below | Anthropic terms |

**Our own licence.** Code: MIT ([LICENSE](LICENSE)). Our tables in `output/` and `data/`: CC BY 4.0. USDA values inside them stay public domain.

**Prepared before kickoff (no project code).** Declared to the organizers by email and approved by them (rules §6.1): research notes and search logs (`prep/`, in Russian), a list of public recipes with gram weights and URLs (`prep/рецептуры.md`), our choice of USDA rows (`prep/ингредиенты_USDA.md`) and text drafts (README, video script, project description) with every result left blank. Also written before kickoff, and declared here because that email did not list them: a technical specification in Russian (formulas, kitchen assumptions, rules for reading each recipe, test examples, screens), the prompts we planned to give Claude Code (`prep/ТЗ.md`, `prep/ПРОМПТЫ_ДНЯ.md`), the screen and style rules, and a draft table of Kyrgyz dish names (`prep/названия_KY.md`). After kickoff, code reads the official USDA download and writes `data/*.csv`; the CSVs, calculations, app, tests, evaluation and video were made during the event (see commit history).

**Research is half the work.** Ramis is responsible for researching the problem (sources, local dish names, outreach to a dietitian or parent, video). Vlad is responsible for the code.<!-- Ramis: one clause on what you actually checked or collected --> AI help is declared below.

**AI tools and how we used them:** Claude Code (Anthropic), models Claude Opus 5.5 and Claude Sonnet 5.5; smaller Claude models for some searches. Before kickoff: searching and summarising sources and drafting planning notes and these text templates. During the event: Claude Code wrote the first version of the code in an overnight session, step by step from the specification and prompts in `prep/`; those commits carry a "Co-Authored-By: Claude" line. On Sunday morning it re-checked the recipes against their pages (ten corrections), recalculated every dish with a separate script and reviewed the app.<!-- add: the walkthrough and our own changes, only what really happened --> It also drafted README and video text. One source-finding pass on 12 December used an Arena.ai agent (it does not disclose its model); we opened the sources we kept ourselves. No AI model inside the product.

---
Team IndiBros: Vlad (captain; code), Ramis (research, data, video) — both Grade 10 students at School No. 17, Bishkek, Kyrgyzstan; both under 18, not yet at university. #BlindSpot2026
