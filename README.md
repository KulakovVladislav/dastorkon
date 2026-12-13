# Dastorkon

**After a PKU diagnosis: what's for dinner?** Phenylalanine figures for Central Asian home dishes, with every source shown.

> **After the headlines.** *"Build for a problem that left the news but never got solved."*
>
> In December 2023 Kyrgyzstan's news warned that phenylketonuria (PKU) can damage the brain and reported that newborn screening had begun ([24.kg](https://24.kg/english/281449_Kyrgyzstan_starts_conducting_neonatal_screening_for_phenylketonuria_/)). A test only finds the child; what protects the brain is the diet, every day, at dinner.

A child with PKU has to count phenylalanine (Phe), which is in almost all protein. With classic PKU the limit is usually 200–500 mg a day ([van Wegberg 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5639803/)). By our calculation, one 200 g plate of plov holds 417–869 mg. Dastorkon shows how many grams of a dish hold 50 mg (one *exchange*), and what changes without meat:

| Plov | One exchange (50 mg Phe) |
|---|---|
| from the family pot | **11 g** (range 11–23 g) |
| cooked separately without meat, egg, cheese, pulses | **37 g** (range 37–49 g) |

<img src="docs/dishes.jpg" width="70%" alt="Dishes tab: the coloured slice of a plate shows 11 g of plov per exchange, 37 g when cooked without meat"> <img src="docs/phone.jpg" width="26%" alt="The same tab on a phone">

**[Open the app](https://dastorkon-pku.streamlit.app)** (if it is asleep, press the button to wake it) · **[Watch the 2-minute demo](https://youtu.be/M_R1ovrRD-w)** · [Run it yourself](#how-to-run) · [All the evidence](docs/details.md)

**Not medical advice. Calculated, not measured. Portions are agreed with the child's dietitian.**

## Importance
**The harm.** In treated children, each extra 100 µmol/L of Phe in the blood over childhood predicted a difference of 1.3–3.1 IQ points, at levels of 423–750 µmol/L ([van Wegberg 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5639803/)). To keep it low, a family has to know how much Phe is in what it cooks.

**Here's the maths.** 1.86 million births a year in five Central Asian countries × 1 in 22,500 to 1 in 6,980 × 18 years = **about 1,500–4,800 children, if all were diagnosed**. Kazakhstan registers 227, which points to the low end; Kyrgyzstan knows of four. [Every step and source](docs/details.md#the-maths).

## Neglectedness
We made 125 searches in ten languages ([log](prep/аналоги_ФКУ.md)) and **found no figure for plov, lagman or manty that a dietitian can check**. Websites do publish numbers, but 3 of the 8 pages we opened (not a random sample) contradict their own protein figure. [One](https://health-diet.ru/table_calorie_users/603669/) gives 4 mg of Phe next to 9 g of protein; about 450 mg would be normal.

| Nearest miss | What it does | What is missing |
|---|---|---|
| [Kyrgyzstan's Food Composition Table](https://figshare.com/articles/book/Kyrgyzstan_s_Food_Composition_Table/20237163) (2022) | protein for 11 traditional dishes | Phe for any dish |
| [PheLena](https://apps.apple.com/app/id6769055425), [PKU Diet](https://apps.apple.com/app/id1534022932) | Phe diaries, your own recipes | ready entries for these dishes: none when we searched inside PKU Diet, none named on PheLena's store page (we did not install it) |
| [TürKomp](https://web.archive.org/web/20190719063910/http://www.turkomp.gov.tr:80/component_result-fenilalanin-101) (archived copy), Turkey's food database | Phe measured in a lab | plov, lagman, beshbarmak |

**Isn't this just protein × 50?** For the family pot, nearly: with our own protein figure that rule gives 9 g of plov per exchange, we give 11 g, and the app shows both. But that rule cannot show what happens without meat, which ingredient carries the Phe, or how far recipes differ. The version without meat is the main thing we add, and it is calculated too: no lab has tested it.

**Would this exist if we hadn't built it?** We found no project building it. The data and recipes are public; the work is joining them for these dishes and showing where each number comes from. [All the tools we looked at](docs/details.md#2-neglectedness--what-exists-and-what-is-missing).

## Build
- **Dishes:** 11 dishes from 36 public recipes (39 versions: three lagman and ashlyan-fu recipes are counted with fresh and with dry noodles). Grams per exchange, the range, the share of each ingredient, a kitchen card in Russian to print.
- **My recipe:** your grams, your ingredients, with or without meat, and a page with the result to take to the dietitian.
- **Check a number:** does a figure from the internet fit its own protein?
- **Evaluation, Data & method:** our checks, the good and the bad, and open tables.

Recipe grams × USDA food data ÷ cooked weight = Phe per 100 g. No accounts, no keys, no AI inside: one formula, small enough for 24 hours.

**Plain on purpose.** We pictured a tired parent holding a phone in the kitchen. So the answer for plov is there before any click, the details stay folded, and we added no animations. US guidance for health websites points the same way: animated graphics distract, and reading the web is harder when people are sick, stressed or tired ([Health Literacy Online](https://odphp.health.gov/healthliteracyonline/full/), sections 1 and 3). The app also leaves out the hackathon and this pitch: a family needs the tool, the case for it is here. Families have not tested it yet.

**Could it help somewhere else?** Yes, where a cuisine is missing from Phe tables: it needs its own recipe file. Arepa, gallo pinto and tamales already run through the same formulas, as a method test.

**Next step:** a metabolic dietitian at the national centre in Bishkek reviews ten dishes; then a lab measures the five widest ranges. We have not contacted either yet.

## Does it work?
| Check | Result |
|---|---|
| Cooked protein predicted from raw, 8 USDA pairs chosen in advance | median error 12%; **only 3 of 8 inside our range** |
| 20 more pairs, after we added vegetable weight loss | median error 10%; 16 of 20 inside |
| Protein against the Kyrgyz table, 6 dishes | median difference 32%; 3 of 6 inside |
| School recipe card for plov | tests recipe arithmetic, not Phe; the result is in the app, *Evaluation*, check B |
| **Raw Kayseri mantı against a laboratory** | **measured 691 mg of Phe, above our 544–639 mg** |

The last line matters most: our cautious end (the smaller number of grams) is not a guarantee. The common rule of 50 mg of Phe per gram of protein does cover that lab value, so the app shows it next to our number. [What each check tests and what we changed](docs/details.md#4-does-it-work).

## Honesty: what it can't do yet
- No lab has measured these dishes for us. No dietitian and no family has used the tool; that families need it is our hypothesis.
- Only 11 of the 49 ingredients in our recipes have a lab-analysed Phe value in USDA, and some kitchen factors are our own assumptions. The app lists them.
- "Without meat" still contains Phe, and it means a separate pot, not a portion picked out of the shared one.
- Recipes were copied and re-checked by an AI assistant, which found and fixed ten errors; a third pass found none ([list](docs/recipe_check.md)). A person has not repeated the whole check.
- The app is in English and Russian, not yet in Kyrgyz, Kazakh or Uzbek.

[All limits](docs/details.md#5-honesty--what-it-cant-do-yet)

## How to run
```bash
git clone https://github.com/KulakovVladislav/dastorkon.git
cd dastorkon
python3 -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Tested on Python 3.12. `python tests.py` runs the tests, `python phe.py` and `python evaluate.py` recalculate every table.

## Credits declaration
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
| [Photo of plov](https://commons.wikimedia.org/wiki/File:%D0%9F%D0%BB%D0%BE%D0%B2_%D0%BD%D0%B0_%D1%80%D1%8B%D0%BD%D0%BA%D0%B5_%D0%9A%D1%83%D0%B9%D0%BB%D1%8E%D0%BA_%D0%B2_%D0%A2%D0%B0%D1%88%D0%BA%D0%B5%D0%BD%D1%82%D0%B5,_2026-05-03.jpg) (Bestalex, Wikimedia Commons) | demo video and its cover | CC0 1.0 |
| Inter font | app, demo video | SIL OFL 1.1 |
| Streamlit Community Cloud | hosting the app | [terms of use](https://streamlit.io/terms-of-use) |
| ffmpeg · Pillow | cutting the demo video, title cards (not part of the app) | GPL-3.0-or-later (our build) · MIT-CMU |
| Claude Code (Anthropic) | AI assistant, see below | Anthropic terms |

Our code is MIT ([LICENSE](LICENSE)); our tables in `output/` and `data/` are CC BY 4.0.

**Prepared before kickoff, no project code.** Declared to the organizers and approved (rules §6.1): research notes, search logs, recipe list and choice of USDA rows in [`prep/`](prep/), and text drafts with results left blank. Also prepared, but not named in that email, so we declare it here: the specification, the prompts for Claude Code, the screen and style rules, and draft Kyrgyz dish names. The code, data files, calculations, app, tests and video were made during the event.

**AI tools and how we used them.** Claude Code (Anthropic; Claude Opus 5.5 and Sonnet 5.5, smaller Claude models for some searches). Before kickoff: searching, summarising sources, drafting notes and texts. During the event: it wrote the first version of the code overnight from our specification, re-checked the recipes, reviewed the app and designed its look. It also drafted this README and the video text. One search on 12 December used an Arena.ai agent, which does not name its model. Claude Code also put the demo video together from screenshots of the working app, with a drawn cursor; the voice is Vlad's own, and speech recognition built into macOS timed the captions. No AI model runs inside the product.

**Who did what.** Ramis: research, sources, dish names. Vlad: product and design decisions, the code together with Claude Code, publishing the app, the voice in the video.

---
Team IndiBros: Vlad (captain; code, video), Ramis (research, data) — both Grade 10 students at School No. 17, Bishkek, Kyrgyzstan; both under 18, not yet at university. #BlindSpot2026
