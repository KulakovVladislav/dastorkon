"""Interface language: every English phrase of the app and its Russian translation."""
import streamlit as st

LANGUAGES = ["English", "Русский"]

# ключ — английская фраза из кода, значение — русская; {скобки} заполняет .format()
RU = {
    # app.py
    "After a PKU diagnosis: what's for dinner?": "После диагноза ФКУ: что на ужин?",
    "A child with classic PKU usually tolerates only [200–500 mg]({link}) of phenylalanine (Phe) **a day**. "
    "One {plate} g plate of plov holds **{low:.0f}–{high:.0f} mg**, by our calculation. "
    "See how many grams of a home dish hold 50 mg (one *exchange*), and what changes without meat.":
        "Ребёнку с классической ФКУ обычно можно только [200–500 мг]({link}) фенилаланина (ФА) **в день**. "
        "В одной порции плова, {plate} г, по нашему расчёту **{low:.0f}–{high:.0f} мг**. "
        "Здесь видно, сколько граммов домашнего блюда содержат 50 мг (один *обмен*) и что меняется без мяса.",
    "**Not medical advice. Portions are agreed with your dietitian.**":
        "**Это не медицинская рекомендация. Порции согласуйте с диетологом.**",
    "Phenylalanine in Central Asian home dishes, from public recipes and USDA data.":
        "Фенилаланин в домашних блюдах Центральной Азии: открытые рецепты и данные USDA.",
    "USDA SR Legacy snapshot: April 2018 release.": "Данные USDA SR Legacy: выпуск апреля 2018 года.",
    "Code and data": "Код и данные",
    "Dishes": "Блюда", "My recipe": "Мой рецепт", "Check a number": "Проверить число",
    "Evaluation": "Проверки", "Data & method": "Данные и метод",
    "Central Asia": "Центральная Азия", "Latin America": "Латинская Америка",
    "Method test, {n} dishes: the same formulas on other recipes. Recipes not reviewed. "
    "Our checks cover Central Asian dishes only.":
        "Проба метода, блюд: {n}. Те же формулы на других рецептах. Рецепты никто не проверял. "
        "Наши проверки относятся только к блюдам Центральной Азии.",
    # look.py
    "by the <a href='{link}'>protein × 50 rule</a>: ≈ <b>{n} g</b>":
        "по правилу <a href='{link}'>«белок × 50»</a>: ≈ <b>{n} г</b>",
    "Source: [USDA FoodData Central SR Legacy](https://fdc.nal.usda.gov/) (CC0, April 2018 release) · "
    "{n} public recipes, linked line by line below · all values calculated, not measured.":
        "Источник: [USDA FoodData Central SR Legacy](https://fdc.nal.usda.gov/) (CC0, выпуск апреля 2018) · "
        "открытых рецептов: {n}, ссылки построчно ниже · все значения расчётные, не измеренные.",
    # screen_dishes.py
    "Dish": "Блюдо",
    "≈ {n} g": "≈ {n} г",
    "1 exchange (50 mg Phe) of the family dish": "1 обмен (50 мг ФА) семейного блюда",
    "cautious end of our range: {low}–{high} g": "осторожный край диапазона: {low}–{high} г",
    "{low:.0f}–{high:.0f} mg Phe per 100 g · calculated, not measured":
        "{low:.0f}–{high:.0f} мг ФА в 100 г · расчёт, не измерение",
    "1 recipe": "рецептов: 1", "{n} recipes": "рецептов: {n}",
    "one recipe only — the range does not cover other recipes":
        "только один рецепт: диапазон не охватывает другие",
    "≈ {share:.0%} of its Phe is estimated from protein": "≈ {share:.0%} ФА оценено по белку",
    "Cooked separately without meat, egg, pulses": "Отдельно, без мяса, яиц и бобовых",
    "mostly {food}": "в основном {food}", "meat": "мясо", "pulses": "бобовые",
    "no child's version: over 40% of the raw weight would be removed":
        "детской версии нет: пришлось бы убрать больше 40% сырого веса",
    "range: {low}–{high} g per 1 exchange": "диапазон: {low}–{high} г на 1 обмен",
    "a separate pot — not a portion picked out of the shared one":
        "готовится в отдельной кастрюле, а не выбирается из общего казана",
    "**“Cautious” means the upper end of our recipes, not a guarantee.** In our only laboratory check "
    "of a whole dish (raw Kayseri manti) the measured Phe was {lab:.0f} mg per 100 g; our upper value "
    "was {ours:.0f}, the protein × 50 rule gave {rule:.0f}. So we show both: take them to your dietitian.":
        "**«Осторожный» — это верх наших рецептов, а не гарантия.** В единственной лабораторной проверке "
        "целого блюда (сырые манты Кайсери) измерили {lab:.0f} мг ФА в 100 г; наше верхнее значение "
        "{ours:.0f}, правило «белок × 50» дало {rule:.0f}. Поэтому показываем оба числа: обсудите их с диетологом.",
    "Phe per 100 g = (sum of Phe from all ingredients) ÷ (cooked weight) × 100. "
    "Below: the middle values. The dish figure is the median of its recipes.":
        "ФА в 100 г = (сумма ФА всех продуктов) ÷ (вес готового блюда) × 100. "
        "Ниже средние значения. Число блюда — медиана его рецептов.",
    "**Recipe {name}** · [source page ↗]({link}) · "
    "{phe:.0f} mg ÷ {cooked:.0f} g × 100 = **{result:.0f} mg per 100 g**":
        "**Рецепт {name}** · [страница ↗]({link}) · "
        "{phe:.0f} мг ÷ {cooked:.0f} г × 100 = **{result:.0f} мг в 100 г**",
    "ingredient": "продукт", "grams": "граммы", "Phe, mg": "ФА, мг", "share, %": "доля, %", "USDA row": "строка USDA",
    "mg phenylalanine per 100 g": "мг фенилаланина в 100 г",
    "All dishes": "Все блюда", "View": "Вид", "Table": "Таблица", "Chart": "График",
    "dish": "блюдо", "Phe/100 g": "ФА/100 г", "range": "диапазон", "g / exch.": "г / обмен",
    "no meat, g": "без мяса, г", "recipes": "рецепты",
    "Brackets mark calculated values. Grams per exchange use the upper Phe value.":
        "В скобках расчётные значения. Граммы на обмен посчитаны по верхнему значению ФА.",
    "Download data (CSV)": "Скачать данные (CSV)",
    "Kitchen card for the family, in Russian · Памятка на кухню": "Памятка на кухню",
    "Save or print the card": "Сохранить или распечатать памятку",
    "How this number is calculated": "Как получено это число",
    # share_chart.py
    "rice or flour": "рис или мука", "other food": "другие продукты", "all the rest": "остальное", "other": "остальное",
    "**Where the phenylalanine comes from**": "**Откуда фенилаланин**",
    "In {dish}, {percent}% of the phenylalanine comes from {food}.":
        "В блюде «{dish}» {percent}% фенилаланина даёт продукт «{food}».",
    "Share in each recipe, averaged over the recipes of this dish.":
        "Доля в каждом рецепте, в среднем по рецептам блюда.",
    # screen_my_recipe.py
    "**Make it yours**": "**Под вашу кухню**",
    "Protein in your flour, g/100 g (empty = ordinary flour)": "Белок в вашей муке, г/100 г (пусто = обычная мука)",
    "Weight of the cooked food, g, without the pot and without bones (empty = our estimate)":
        "Вес готовой еды, г, без посуды и без костей (пусто = наша оценка)",
    "Portion, g": "Порция, г",
    "Daily Phe limit from your dietitian, mg (optional)": "Дневной лимит ФА от диетолога, мг (по желанию)",
    "50 mg is a counting unit, not a recommended amount. Your dietitian sets the limit.":
        "50 мг — единица счёта, а не рекомендованное количество. Лимит назначает диетолог.",
    "{dish} · recipe {name}": "{dish} · рецепт {name}",
    "Start from": "Взять за основу",
    "[Source page ↗]({link}) · change the grams to match your pot:":
        "[Страница рецепта ↗]({link}) · поставьте свои граммы:",
    " (with bone)": " (с костью)", " (soup set, with bones)": " (суповой набор, с костями)",
    "Add an ingredient that is missing here": "Добавить продукт, которого здесь нет",
    "Choose options": "Выберите", "{food}, g": "{food}, г",
    "cautious end of the range": "осторожный край диапазона",
    "cooked separately — not a portion picked out of the shared pot":
        "готовится отдельно, а не выбирается из общего казана",
    "the family pot": "семейный казан",
    "1 exchange (50 mg Phe)": "1 обмен (50 мг ФА)", "no Phe": "нет ФА",
    "middle value; up to <b>{high:.0f} mg</b> at the cautious end":
        "среднее значение; осторожный край — до <b>{high:.0f} мг</b>",
    "range {low:.0f}–{high:.0f} mg · calculated, not measured":
        "диапазон {low:.0f}–{high:.0f} мг · расчёт, не измерение",
    "<b>{share:.0%}</b> of the daily limit, counted at the upper end":
        "<b>{share:.0%}</b> дневного лимита, если считать по верхнему краю",
    "Phe in {n:.0f} g": "ФА в {n:.0f} г", "{n:.0f} mg": "{n:.0f} мг",
    "Not medical advice. A number here does not make a dish allowed — ask your dietitian.":
        "Это не медицинская рекомендация. Число не значит, что блюдо разрешено: спросите диетолога.",
    "Cook without meat, egg and pulses": "Готовить без мяса, яиц и бобовых",
    "Without meat is not without phenylalanine: rice, flour and vegetables still count.":
        "Без мяса — не значит без фенилаланина: рис, мука и овощи тоже считаются.",
    "Enter at least one ingredient.": "Введите хотя бы один продукт.",
    "**Mostly meat — no child's version.** Over 40% of the raw weight would be removed.":
        "**В основном мясо: детской версии нет.** Пришлось бы убрать больше 40% сырого веса.",
    "Nothing is left in this version.": "В этой версии ничего не осталось.",
    "mg Phe in the whole pot": "мг ФА во всём казане",
    # screen_check.py
    "Found a phenylalanine (Phe) figure on a website? Compare it with the protein on the same page.":
        "Нашли в интернете число фенилаланина (ФА)? Сравните его с белком на той же странице.",
    "Try 4 and 9: a [baursak page]({link}) gives 4 mg of Phe next to 9 g of protein. "
    "We opened 8 calculator pages with Central Asian dishes, and 3 of them fail this check.":
        "Попробуйте 4 и 9: на [странице о баурсаках]({link}) указаны 4 мг ФА при 9 г белка. "
        "Мы открыли 8 страниц калькуляторов с блюдами Центральной Азии, 3 из них не проходят эту проверку.",
    "Phe, mg per 100 g": "ФА, мг в 100 г", "Protein, g per 100 g": "Белок, г в 100 г",
    "for example 4": "например, 4", "for example 9": "например, 9",
    "Enter both numbers.": "Введите оба числа.",
    "Too little protein to check this way (under 1 g per 100 g).":
        "Слишком мало белка для такой проверки (меньше 1 г в 100 г).",
    "That is {ratio:.0f} mg of Phe per 1 g of protein.": "Это {ratio:.0f} мг ФА на 1 г белка.",
    "⚠ Outside the {low:.0f}–{high:.0f} mg per g range that covers over 97% of foods — check before using.":
        "⚠ Вне диапазона {low:.0f}–{high:.0f} мг на 1 г, в который попадают более 97% продуктов. "
        "Проверьте, прежде чем использовать.",
    "✓ Consistent with protein — this does not prove it is correct.":
        "✓ Согласуется с белком. Это ещё не доказывает, что число верное.",
    "Range: [Kim & Boutin 2015](https://doi.org/10.1016/j.jfca.2015.03.001).":
        "Диапазон: [Kim & Boutin 2015](https://doi.org/10.1016/j.jfca.2015.03.001).",
    # screen_evaluation.py
    "What we could check, what each check really tests, and what came out. "
    "No Central Asian dish has been measured in a laboratory for this project.":
        "Что мы смогли проверить и что получилось. "
        "Ни одно блюдо Центральной Азии для этого проекта в лаборатории не измеряли.",
    "- **Cooking arithmetic:** {a} of {b} foods inside our range in the first set, {c} of {d} in the second.\n"
    "- **Against the Kyrgyz food table (protein):** {e} of {f} dishes inside.\n"
    "- **The only laboratory value for a whole dish:** {lab:.0f} mg of Phe, above our {low:.0f}–{high:.0f} mg. "
    "So our cautious end is not a guarantee.":
        "- **Изменение веса при готовке:** в первом наборе в диапазон попали {a} продукта из {b}, во втором {c} из {d}.\n"
        "- **Сравнение с кыргызской таблицей (белок):** в диапазоне {e} блюда из {f}.\n"
        "- **Единственное лабораторное значение целого блюда:** {lab:.0f} мг ФА, выше наших {low:.0f}–{high:.0f} мг. "
        "Значит, осторожный край — не гарантия.",
    "Against the Kyrgyz table 2022, protein per 100 g": "Сравнение с кыргызской таблицей 2022 года, белок в 100 г",
    "protein_100g is their value ([source](https://ndownloader.figshare.com/files/36169554), "
    "CC BY 4.0, pages 67–68). The last column is one multiplication, protein × 50, in grams per "
    "exchange. It cannot show the share of each ingredient, a child's version or a range.":
        "protein_100g — их значение ([источник](https://ndownloader.figshare.com/files/36169554), "
        "CC BY 4.0, стр. 67–68). Последний столбец — одно умножение, белок × 50, в граммах на обмен. "
        "Оно не показывает долю каждого продукта, детскую версию и диапазон.",
    "Raw Kayseri manti": "Сырые манты Кайсери",
    "Where the doubt comes from": "Откуда берётся неточность",
    "Width of the range, mg Phe per 100 g, when only one thing changes.":
        "Ширина диапазона, мг ФА в 100 г, если меняется только одно.",
    "which recipe": "выбор рецепта", "which USDA row": "выбор строки USDA", "kitchen weight loss": "потеря веса на кухне",
    "mg Phe per 100 g": "мг ФА в 100 г",
    "Measure these first": "Что измерить первым",
    "Dishes whose upper value is furthest from the lower one:": "Блюда, у которых верх сильнее всего отличается от низа:",
    "- **{dish}**: the upper value is {ratio:.1f} times the lower one": "- **{dish}**: верх больше низа в {ratio:.1f} раза",
    # screen_data.py
    "Units: mg of phenylalanine (Phe) per 100 g of the cooked dish; 1 exchange = 50 mg. "
    "Food values: USDA FoodData Central SR Legacy, April 2018 release.":
        "Единицы: мг фенилаланина (ФА) в 100 г готового блюда; 1 обмен = 50 мг. "
        "Состав продуктов: USDA FoodData Central SR Legacy, выпуск апреля 2018 года.",
    "Dish table (CSV)": "Таблица блюд (CSV)", "Every recipe line (CSV)": "Все строки рецептов (CSV)",
    "Where the Phe values come from": "Откуда значения ФА",
    "- {share:.0%} of the Phe in our recipes: {origin}": "- {share:.0%} ФА в наших рецептах: {origin}",
    "USDA value, not marked as analysed": "значение USDA без пометки об анализе",
    "analysed in a laboratory (USDA code A)": "измерено в лаборатории (код A в USDA)",
    "estimated from protein": "оценено по белку",
    "Kitchen factors": "Кухонные коэффициенты", "Our assumptions": "Наши допущения", "Limitations": "Ограничения",
    "- No dish here was measured in a laboratory by us.\n"
    "- Home recipes differ; the range covers only the recipes we used.\n"
    "- In the one laboratory check of a whole dish (raw manti) our range is below the measured value.\n"
    "- Kyrgyz dish names are a draft, not checked by a language expert.\n"
    "- Not medical advice. Portions are agreed with your dietitian.":
        "- Ни одно блюдо мы не измеряли в лаборатории.\n"
        "- Домашние рецепты разные; диапазон охватывает только те, что мы взяли.\n"
        "- В единственной лабораторной проверке целого блюда (сырые манты) наш диапазон ниже измеренного.\n"
        "- Кыргызские названия — черновик, языковед их не проверял.\n"
        "- Это не медицинская рекомендация. Порции согласуйте с диетологом.",
    "Licences": "Лицензии",
    "Code: MIT. Our tables: CC BY 4.0. USDA data: CC0. Kyrgyz food composition table 2022: CC BY 4.0. "
    "Inter font: SIL Open Font License. Recipes: ingredient amounts only, each with a link to its page.":
        "Код: MIT. Наши таблицы: CC BY 4.0. Данные USDA: CC0. Кыргызская таблица состава 2022: CC BY 4.0. "
        "Шрифт Inter: SIL Open Font License. Рецепты: только количества продуктов, у каждого ссылка на страницу.",
    "How to cite": "Как ссылаться",
}

FOODS_RU = {
    "lamb": "баранина", "lamb_ground": "бараний фарш", "beef": "говядина", "beef_ground": "говяжий фарш",
    "beef_ground_lean": "говяжий фарш, постный", "salted_beef": "солёная говядина", "horse": "конина",
    "lamb_heart": "баранье сердце", "lamb_liver": "баранья печень", "lamb_kidney": "бараньи почки",
    "chicken_cooked": "курица, варёная", "egg": "яйцо", "egg_yolk": "яичный желток", "chickpea_dry": "нут, сухой",
    "chickpea_cooked": "нут, варёный", "mung_bean_dry": "маш, сухой", "black_beans_cooked": "чёрная фасоль, варёная",
    "sesame_seeds": "кунжут", "mozzarella": "моцарелла", "cottage_cheese": "творог", "wheat_flour": "пшеничная мука",
    "bread_flour": "хлебопекарная мука", "egg_noodles_dry": "яичная лапша, сухая",
    "egg_noodles_cooked": "яичная лапша, варёная", "corn_masa_flour": "кукурузная мука", "beef_broth": "говяжий бульон",
    "water": "вода", "sugar": "сахар", "vinegar": "уксус", "corn_starch": "кукурузный крахмал",
    "mung_starch_noodles": "крахмальная лапша (фунчоза)", "yeast_dry": "дрожжи, сухие", "milk": "молоко",
    "sheep_milk": "овечье молоко", "goat_milk": "козье молоко", "yogurt_whole": "йогурт, цельный",
    "yogurt_lowfat": "йогурт, нежирный", "cream": "сливки", "sour_cream": "сметана", "kefir": "кефир",
    "butter": "сливочное масло", "margarine": "маргарин", "lard": "свиной жир", "beef_tallow": "говяжий жир",
    "soybean_oil": "соевое масло", "cottonseed_oil": "хлопковое масло", "sunflower_oil": "подсолнечное масло",
    "sesame_oil": "кунжутное масло", "fat_tail": "курдюк", "lamb_fat": "бараний жир", "rice_dry": "рис, сухой",
    "rice_cooked": "рис, варёный", "carrot": "морковь", "onion": "лук", "leek": "лук-порей", "potato": "картофель",
    "radish": "редис", "daikon": "дайкон", "turnip": "репа", "pumpkin": "тыква", "tomato": "помидор",
    "tomato_paste": "томатная паста", "bell_pepper_red": "сладкий перец, красный",
    "bell_pepper_green": "сладкий перец, зелёный", "garlic": "чеснок", "cabbage": "капуста",
    "chinese_cabbage": "пекинская капуста", "celery": "сельдерей", "green_beans": "стручковая фасоль",
    "eggplant": "баклажан", "parsley": "петрушка", "coriander_leaves": "кинза", "dried_apricot": "курага",
    "raisins": "изюм", "soy_sauce": "соевый соус", "other": "остальное",
}


def is_russian():
    """Tell whether the reader chose Russian."""
    return st.session_state.get("language") == "Русский"


def t(text):
    """Return the phrase in the chosen language; a phrase without a translation stays English."""
    return RU.get(text, text) if is_russian() else text


def ask_language():
    """The switch on top of the page. A link with ?lang=ru opens the app in Russian."""
    start = 1 if st.query_params.get("lang") == "ru" else 0
    st.radio("Language · Язык", LANGUAGES, index=start, horizontal=True, label_visibility="collapsed", key="language")


def choose(widget, label, options, name, start=None, **settings):
    """A choice that survives a language switch: one widget per language, the last value is remembered."""
    key = f"{name} {'ru' if is_russian() else 'en'}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.get("last " + name, start)
    value = widget(label, options, key=key, **settings)
    st.session_state["last " + name] = value
    return value
