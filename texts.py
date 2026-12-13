"""Interface language: every English phrase of the app and its Russian translation."""
import re

import streamlit as st

LANGUAGES = ["English", "Русский"]
NBSP, JOINER = "\u00a0", "\u2060"  # неразрывный пробел и знак «здесь не переносить»
SEPARATOR = NBSP + "· "  # точка остаётся в конце строки, а не прыгает в начало следующей

# ключ — английская фраза из кода, значение — русская; {скобки} заполняет .format()
RU = {
    # app.py
    "After a PKU diagnosis: what's for dinner?": "После диагноза ФКУ: что на ужин?",
    "Phenylalanine in Central Asian home dishes, from public recipes and USDA data.":
        "Фенилаланин в домашних блюдах Центральной Азии: открытые рецепты и данные USDA.",
    "Code and data": "Код и данные",
    "Dishes": "Блюда", "My recipe": "Мой рецепт", "Check a number": "Проверить число",
    "Evaluation": "Проверки", "Data & method": "Данные и метод",
    "Central Asia": "Центральная Азия", "Latin America": "Латинская Америка",
    "Method test, {n} dishes: the same formulas on other recipes. Recipes not reviewed. "
    "Our checks cover Central Asian dishes only.":
        "Проба метода: {n} блюда. Те же формулы на других рецептах. Рецепты никто не проверял. "
        "Наши проверки относятся только к блюдам Центральной Азии.",
    # look.py
    "by the <a href='{link}'>protein × 50 rule</a>: ≈ <b>{n} g</b>":
        "по правилу <a href='{link}'>«белок × 50»</a>: ≈ <b>{n} г</b>",
    "Source: [USDA FoodData Central SR Legacy](https://fdc.nal.usda.gov/) (CC0, April 2018 release) · "
    "public recipes: {n}, linked line by line below · all values calculated, not measured.":
        "Источник: [USDA FoodData Central SR Legacy](https://fdc.nal.usda.gov/) (CC0, выпуск апреля 2018) · "
        "открытых рецептов: {n}, ссылки построчно ниже · все значения расчётные, не измеренные.",
    # screen_dishes.py
    "Dish": "Блюдо",
    "≈ {n} g": "≈ {n} г",
    "one recipe: no range": "один рецепт, диапазона нет",
    "no meat, egg, cheese or pulses in these recipes: the number is the same":
        "в этих рецептах нет мяса, яиц, сыра и бобовых: число то же",
    "cautious end of our range: {low}–{high} g": "осторожный край диапазона: {low}–{high} г",
    "{span} mg Phe per 100 g · calculated, not measured":
        "{span} мг ФА в 100 г · расчёт, не измерение",
    "1 recipe": "Рецептов: 1", "{n} recipes": "Рецептов: {n}",
    "one recipe only — the range does not cover other recipes":
        "только один рецепт: диапазон не охватывает другие",
    "≈ {share:.0%} of its Phe is estimated from protein": "≈ {share:.0%} ФА оценено по белку",
    "Cooked separately without meat, egg, cheese, pulses": "Отдельно, без мяса, яиц, сыра и бобовых",
    "mostly {food}": "в основном {food}", "meat": "мясо", "pulses": "бобовые",
    "no child's version: over 40% of the raw weight would be removed":
        "детской версии нет: пришлось бы убрать больше 40% сырого веса",
    "a separate pot — not a portion picked out of the shared one":
        "готовится в отдельной кастрюле, а не выбирается из общего казана",
    "**“Cautious” is not a guarantee.** In our only laboratory check (raw manti) the real value was higher than "
    "ours: {lab:.0f} mg against {ours:.0f}. The protein × 50 rule gave {rule:.0f}, so we show both numbers. Take both to your dietitian; the smaller one is the more careful.":
        "**«Осторожный» — не гарантия.** В единственной лабораторной проверке (сырые манты) измеренное значение "
        "оказалось выше нашего: {lab:.0f} мг против {ours:.0f}. Правило «белок × 50» дало {rule:.0f}, поэтому "
        "показываем оба числа. Покажите диетологу оба; меньшее — осторожнее.",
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
    "no meat, g": "без мяса, г",
    "Brackets mark calculated values. Grams per exchange use the upper Phe value. "
    "A dash: mostly {food}, so there is no child's version.":
        "В скобках расчётные значения. Граммы на обмен посчитаны по верхнему значению ФА. "
        "Прочерк: в основном {food}, детской версии нет.",
    "Save or print the card": "Сохранить или распечатать памятку",
    "How this number is calculated": "Как получено это число",
    # share_chart.py
    "rice or flour": "рис или мука", "other food": "другие продукты", "other": "остальное",
    "#### Where the phenylalanine comes from": "#### Откуда фенилаланин",
    "The biggest source is {food}: {percent}% of the phenylalanine.":
        "Больше всего фенилаланина даёт {food}: {percent}%.",
    "Share in each recipe, averaged over the recipes of this dish.":
        "Доля в каждом рецепте, в среднем по рецептам блюда.",
    # screen_my_recipe.py
    "This is far from our estimate, about {n} g. Weigh only the food, without the pot.":
        "Это далеко от нашей оценки, около {n} г. Взвешивайте только еду, без посуды.",
    "#### Make it yours": "#### Под вашу кухню",
    "Portion, g": "Порция, г",
    "Weigh the food without the pot. 50 mg is a counting unit, not a recommended amount. Your dietitian sets the limit.":
        "Взвешивайте еду без посуды. 50 мг — единица счёта, а не рекомендованное количество. Лимит назначает диетолог.",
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
    "Without meat is not without phenylalanine: rice, flour and vegetables still count.":
        "Без мяса — не значит без фенилаланина: рис, мука и овощи тоже считаются.",
    "Enter at least one ingredient.": "Введите хотя бы один продукт.",
    "**Mostly meat — no child's version.** Over 40% of the raw weight would be removed.":
        "**В основном мясо: детской версии нет.** Пришлось бы убрать больше 40% сырого веса.",
    "Nothing is left in this version.": "В этой версии ничего не осталось.",
    "mg Phe in the whole pot": "мг ФА во всём казане",
    # screen_check.py
    "Phe, mg per 100 g": "ФА, мг в 100 г", "Protein, g per 100 g": "Белок, г в 100 г",
    "Enter both numbers.": "Введите оба числа.",
    "Too little protein to check this way (under 1 g per 100 g).":
        "Слишком мало белка для такой проверки (меньше 1 г в 100 г).",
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
    "Protein: our range and the Kyrgyz table": "Белок: наш диапазон и кыргызская таблица",
    "Protein in g per 100 g. “Kyrgyz table” is their value ([source](https://ndownloader.figshare.com/files/36169554), "
    "CC BY 4.0, pages 67–68). The last column is one multiplication, protein × 50, in grams per "
    "exchange. It cannot show the share of each ingredient, a child's version or a range.":
        "Белок в г на 100 г. «Кыргызская таблица» — их значение ([источник](https://ndownloader.figshare.com/files/36169554), "
        "CC BY 4.0, стр. 67–68). Последний столбец — одно умножение, белок × 50, в граммах на обмен. "
        "Оно не показывает долю каждого продукта, детскую версию и диапазон.",
    "Where the doubt comes from": "Откуда берётся неточность",
    "Width of the range, mg Phe per 100 g, when only one thing changes.":
        "Ширина диапазона, мг ФА в 100 г, если меняется только одно.",
    "which recipe": "выбор рецепта", "which USDA row": "выбор строки USDA", "kitchen weight loss": "потеря веса на кухне",
    "mg Phe per 100 g": "мг ФА в 100 г",
    "{dish} ({ratio} times)": "{dish} (в {ratio} раза)",
    "A laboratory should measure these first, their upper value is furthest from the lower one: {first}.":
        "В лаборатории первыми стоит измерить блюда, у которых верх сильнее всего отличается от низа: {first}.",
    # screen_data.py
    "Units: mg of phenylalanine (Phe) per 100 g of the cooked dish; 1 exchange = 50 mg. "
    "Food values: USDA FoodData Central SR Legacy, April 2018 release.":
        "Единицы: мг фенилаланина (ФА) в 100 г готового блюда; 1 обмен = 50 мг. "
        "Состав продуктов: USDA FoodData Central SR Legacy, выпуск апреля 2018 года.",
    "Dish table (CSV)": "Таблица блюд (CSV)", "Every recipe line (CSV)": "Все строки рецептов (CSV)",
    "Where the Phe values come from": "Откуда значения ФА",
    "USDA value, not marked as analysed": "значение USDA без пометки об анализе",
    "analysed in a laboratory (USDA code A)": "измерено в лаборатории (код A в USDA)",
    "estimated from protein": "оценено по белку",
    "Kitchen factors": "Кухонные коэффициенты",
    "Cooked weight ÷ raw weight; for bones, the edible share. Where we only assume, the source says so.":
        "Вес готового ÷ вес сырого; для костей — съедобная доля. Источники на английском; «our assumption» — наше допущение.",
    "factor": "коэффициент", "source": "источник", "mg Phe per g of protein": "мг ФА на 1 г белка", "rice": "рис",
    "dry pasta": "сухая лапша", "dry pulses": "сухие бобовые", "soup": "суп", "fried dough": "тесто жареное",
    "baked dough": "тесто печёное", "everything else": "всё остальное", "meat on the bone": "мясо на кости",
    "soup set": "суповой набор", "fried onion": "лук жареный", "stewed carrot": "морковь тушёная",
    "fried potato": "картофель жареный",
    "Our assumptions and limits": "Наши допущения и ограничения",
    "- The range covers only the recipes we used; home recipes differ.\n"
    "- Kyrgyz dish names are a draft, not checked by a language expert.":
        "- Диапазон охватывает только те рецепты, что мы взяли; домашние отличаются.\n"
        "- Кыргызские названия — черновик, языковед их не проверял.",
    "Code: MIT. Our tables: CC BY 4.0. USDA data: CC0. Kyrgyz food composition table 2022: CC BY 4.0. "
    "Inter font: SIL Open Font License. Recipes: ingredient amounts only, each with a link to its page.":
        "Код: MIT. Наши таблицы: CC BY 4.0. Данные USDA: CC0. Кыргызская таблица состава 2022: CC BY 4.0. "
        "Шрифт Inter: SIL Open Font License. Рецепты: только количества продуктов, у каждого ссылка на страницу.",
    # тарелка, карточки и шапка
    "<b>After the headlines.</b> In 2023 <a href='{link}'>the news reported</a> that Kyrgyzstan had begun "
    "testing newborns for PKU. A test does not tell a family what to cook.":
        "<b>После заголовков.</b> В 2023 году <a href='{link}'>новости сообщили</a>: Кыргызстан начал проверять "
        "новорождённых на ФКУ. Но анализ не скажет семье, что готовить.",
    "Save this recipe for your dietitian": "Сохранить рецепт для диетолога",
    "the cloth a family eats around": "скатерть, за которой ест вся семья",
    "A child with PKU has to count phenylalanine (Phe), which is in almost all protein. Pick a home dish "
    "and see how many grams hold 50 mg, and what changes when you cook it without meat.":
        "Ребёнку с ФКУ нужно считать фенилаланин (ФА), он есть почти в любом белке. Выберите домашнее блюдо "
        "и посмотрите, сколько граммов содержат 50 мг и что меняется, если готовить без мяса.",
    "Not medical advice. Portions are agreed with your dietitian.":
        "Это не медицинская рекомендация. Порции согласуйте с диетологом.",
    "mg": "мг", "{n} g": "{n} г", "{n} mg": "{n} мг", "{a} of {b}": "{a} из {b}",
    "Daily limit, classic PKU": "Лимит в день, классическая ФКУ",
    "One {n} g plate of plov": "Одна тарелка плова, {n} г",
    "Usual limit: <a href={link}>European guidelines, 2017</a>. <span class=together>Plov: our calculation.</span>":
        "Обычный лимит: <a href={link}>европейское руководство, 2017</a>. <span class=together>Плов: наш расчёт.</span>",
    "{n} g of a {plate} g portion": "{n} г из порции {plate} г",
    "holds 50 mg of&nbsp;Phe:<br>one <b>exchange</b>": "содержат 50 мг ФА:<br>один <b>обмен</b>",
    "From the family pot": "Из семейного казана",
    "<b>{n} times more food</b> for the same 50 mg": "<b>в {n} раза больше еды</b> на те же 50 мг",
    "The coloured slice is that many grams of a {plate} g portion. 50 mg is a counting unit, "
    "not a recommended amount.":
        "Закрашенный кусочек — столько граммов от порции {plate} г. 50 мг — единица счёта, "
        "а не рекомендованное количество.",
    "#### Take it to the kitchen": "#### Возьмите на кухню",
    "One page in Russian with these numbers, for the family and the dietitian.":
        "Одна страница с этими числами: для семьи и для разговора с диетологом.",
    "Read the card here": "Прочитать памятку здесь",
    "low": "низ", "middle": "середина", "high": "верх",
    "Bar: lowest to highest value over the recipes; dot: the middle. Number: grams in one 50 mg exchange, cautious end.":
        "Полоса — от низа до верха по рецептам, точка — середина. Число — граммы в одном обмене 50 мг, осторожный край.",
    # новые надписи в «Моём рецепте»
    "**Cook without meat, egg, cheese and pulses**": "**Готовить без мяса, яиц, сыра и бобовых**",
    "Protein in your flour, g/100 g": "Белок в вашей муке, г/100 г", "ordinary flour": "обычная мука",
    "Cooked weight, no bones, g": "Вес готового без костей, г", "our estimate": "наша оценка",
    "Daily Phe limit, mg": "Дневной лимит ФА, мг", "not set": "не задан",
    # новые надписи в «Проверить число»
    "Can you trust a number from the internet?": "Можно ли верить числу из интернета?",
    "Protein is made of amino acids, and phenylalanine (Phe) is one of them. So the two figures must fit "
    "each other. Type both from the same page.":
        "Белок состоит из аминокислот, и фенилаланин (ФА) — одна из них. Поэтому эти два числа должны "
        "подходить друг к другу. Введите оба с одной страницы.",
    "4 and 9 come from a real [baursak page]({link}). We opened 8 calculator pages with Central Asian "
    "dishes, and 3 of them fail this check.":
        "4 и 9 взяты с настоящей [страницы о баурсаках]({link}). Мы открыли 8 страниц калькуляторов с блюдами "
        "Центральной Азии, 3 из них не проходят эту проверку.",
    "of Phe per 1 g of protein": "ФА на 1 г белка",
    # новые надписи в «Проверках» и «Данных»
    "is the only laboratory value for a whole dish (raw manti). Ours is lower: "
    "{low:.0f}–{high:.0f} mg. So our cautious end is not a guarantee.":
        "Единственное лабораторное значение целого блюда (сырые манты). Наше ниже: "
        "{low:.0f}–{high:.0f} мг. Значит, осторожный край — не гарантия.",
    "dishes of the Kyrgyz food table fall inside our protein range":
        "блюд из кыргызской таблицы попали в наш диапазон белка",
    "cooked foods whose protein we predicted from the raw food within our range, first set":
        "готовых продуктов первого набора: белок, посчитанный по сырым, попал в наш диапазон",
    "the same for the second set, after we added vegetable weight loss":
        "то же для второго набора, когда мы учли потерю веса овощей",
    "inside our range": "внутри нашего диапазона", "outside": "вне диапазона",
    "g of protein per 100 g": "г белка в 100 г",
    "ours, low": "наш низ", "ours, high": "наш верх", "Kyrgyz table": "кыргызская таблица",
    "Bar: our range. Mark: the figure in the Kyrgyz table of 2022, which is calculated too, not measured.":
        "Полоса — наш диапазон. Метка — число из кыргызской таблицы 2022 года; оно тоже расчётное, не измеренное.",
    "Every check, with its weak side": "Все проверки и их слабые места",
    "Numbers behind these checks": "Числа этих проверок",
    "**The Kyrgyz table in numbers**": "**Кыргызская таблица в числах**",
    "**Raw Kayseri manti**": "**Сырые манты Кайсери**",
    "What it tests: {tests}": "Что проверяет: {tests}",
    "ours, middle": "наша середина", "difference, %": "разница, %", "variant": "вариант", "water, %": "вода, %",
    "exchange, cautious, g": "обмен, осторожно, г", "exchange, middle, g": "обмен, середина, г",
    "exchange, protein × 50, g": "обмен, белок × 50, г",
    "Share of all the Phe in our recipes.": "Доля всего ФА в наших рецептах.",
    # четыре ответа внизу страницы
    "Why it matters": "Почему это важно", "Who else works on it": "Кто ещё этим занимается",
    "How it works": "Как это работает", "What it can't do yet": "Чего пока не умеет",
    "Too much Phe in childhood costs IQ points. We estimate 1,500–4,800 children with PKU in Central Asia, if all "
    "were diagnosed. Kazakhstan registers 227.":
        "Избыток ФА в детстве снижает IQ. По нашей оценке, в Центральной Азии 1 500–4 800 детей с ФКУ, "
        "если бы нашли всех. В реестре Казахстана 227.",
    "The maths and sources": "Расчёт и источники",
    "PKU diaries and calculators exist, some in Russian. After 125 logged searches we found no figure for plov, "
    "lagman or manty that a dietitian can check.":
        "Дневники и калькуляторы для ФКУ есть, в том числе на русском. Мы записали 125 поисковых запросов и не нашли "
        "для плова, лагмана и мантов числа, которое диетолог может проверить.",
    "Tools and search log": "Аналоги и журнал поиска",
    "{recipes} public recipes of {dishes} dishes, multiplied line by line by open USDA data. The same formulas "
    "also ran on three Latin American dishes.":
        "Открытых рецептов: {recipes}, блюд: {dishes}. Каждая строка умножена на открытые данные USDA. Те же формулы "
        "сработали и на трёх блюдах Латинской Америки.",
    "How we checked it": "Как мы проверяли",
    "The figures are calculated, not measured. No dietitian and no family has used it yet. The one laboratory value "
    "we have for a whole dish is above our range.":
        "Числа расчётные, не измеренные. Ни диетолог, ни семья сайтом ещё не пользовались. Единственное лабораторное "
        "значение целого блюда выше нашего диапазона.",
    "All limits": "Все ограничения",
}

# результаты пишет evaluate.py по-английски; # — место для числа, порядок чисел в обеих строках один и тот же
CHECKS_RU = {
    "A. Raw vs cooked USDA pairs": "A. Сырое и готовое, пары USDA",
    "our cooking yields, by protein (pairs fixed beforehand); first run":
        "наши коэффициенты потери веса, по белку; пары выбраны заранее, первый запуск",
    "# pairs: median difference #%, worst #%, # of # inside our range; # of the # misses had a factor with no range":
        "# пар: медианная разница #%, худшая #%, в нашем диапазоне # из #; промахов, где у коэффициента нет диапазона: # из #",
    "A2. Second set": "A2. Второй набор",
    "added after A: vegetable yields from Bognar 2002; 20 other pairs, chosen by rule beforehand (mostly New Zealand "
    "beef); a factor with no range counts as a hit within 1%":
        "добавлено после A: потеря веса овощей по Bognar 2002; ещё 20 пар, выбраны заранее по правилу (в основном "
        "новозеландская говядина); если у коэффициента нет диапазона, попаданием считается отличие до 1%",
    "B. School card 370": "B. Школьная карта 370",
    "weight and protein of a norm, not a lab; rice low was calibrated on this card, so the yield match is not "
    "independent; only the protein per portion is independent (it does not use the kitchen factors)":
        "вес и белок по норме, а не из лаборатории; нижний коэффициент риса взят из этой же карты, поэтому совпадение "
        "веса не независимо; независим только белок порции, в нём нет кухонных коэффициентов",
    "cooked weight # g vs card # g; protein # g vs card # g": "вес готового # г, в карте # г; белок # г, в карте # г",
    "C. Cooked rice": "C. Варёный рис", "only the choice of the USDA row": "только выбор строки USDA",
    "USDA row # mg vs measured # mg per # g (-#%)": "строка USDA # мг, измерено # мг в # г (-#%)",
    "D. Kymyz": "D. Кымыз",
    "sanity check, not evidence: the 20-65 range is wide": "проверка здравого смысла, а не доказательство: диапазон 20–65 широкий",
    "estimate #-# mg, measured # mg per # g: inside": "оценка #–# мг, измерено # мг в # г: внутри диапазона",
    "E. Kyrgyz table 2022": "E. Кыргызская таблица 2022",
    "protein only; their values are calculated too, plov there has barberry":
        "только белок; значения в таблице тоже расчётные, плов там с барбарисом",
    "# dishes: median difference #%, # of # inside our range": "# блюд: медианная разница #%, в нашем диапазоне # из #",
    "F. Raw Kayseri manti": "F. Сырые манты Кайсери",
    "a whole dish against one laboratory value (sample recipe not published)":
        "целое блюдо против одного лабораторного значения; рецепт образца не опубликован",
    "Phe #-# mg vs laboratory # mg; protein #-# g vs # g per # g. Protein is inside, but the lab sample has # mg Phe per "
    "g of protein, our variants #-#: a limit of the food tables, and our range does not cover it. The clinic rule, "
    "protein x #, gives #-# mg and covers it; after this check we show that rule next to every dish":
        "ФА #–# мг, в лаборатории # мг; белок #–# г, в лаборатории # г в # г. Белок внутри диапазона, но в лабораторном "
        "образце # мг ФА на грамм белка, а у наших вариантов #–#: это предел таблиц состава, и наш диапазон его не "
        "покрывает. Правило клиник «белок × #» даёт #–# мг и покрывает; после этой проверки мы показываем его у каждого блюда",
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


def keep_together(text):
    """Forbid ugly line breaks: "200 | g", "11– | 23", a lonely dash, a Russian preposition at the end of a line."""
    text = re.sub(r"(?<=[\d}])–(?=[\d{])", JOINER + "–" + JOINER, text)
    text = re.sub(r"(?<=[\d}]) (?=(мг|г|мл|mg|g|ml)\b)", NBSP, text)
    text = re.sub(r" (?=[—·] )|(?<=≈) |(?<=:) (?=[\d{])", NBSP, text)
    text = text.replace(" = ", NBSP + "=" + NBSP).replace(" × ", NBSP + "×" + NBSP)
    if is_russian():
        text = re.sub(r"\b(в|и|с|к|о|у|а|на|из|по|до|не|но|от|за|что) (?=\S)", r"\1" + NBSP, text, flags=re.IGNORECASE)
    return text


def t(text):
    """Return the phrase in the chosen language; a phrase without a translation stays English."""
    return keep_together(RU.get(text, text) if is_russian() else text)


def russian_check(text):
    """Take the numbers out, find the Russian phrase, put the numbers back. No phrase: the English text stays."""
    if text in CHECKS_RU:
        return CHECKS_RU[text]
    number = r"\d+(?:\.\d+)?"
    russian = CHECKS_RU.get(re.sub(number, "#", text), text)
    for found in re.findall(number, text):
        russian = russian.replace("#", found.replace(".", ","), 1)
    return russian


def translate_check(text):
    """A line written by evaluate.py in the chosen language."""
    return keep_together(russian_check(text) if is_russian() else text)


def tenths(number):
    """One digit after the point; Russian writes a comma."""
    text = f"{number:.1f}"
    return text.replace(".", ",") if is_russian() else text


def ask_language():
    """The switch on top of the page. A link with ?lang=ru opens the app in Russian."""
    start = LANGUAGES[1] if st.query_params.get("lang") == "ru" else LANGUAGES[0]
    st.segmented_control("Language · Язык", LANGUAGES, default=start, required=True, label_visibility="collapsed", key="language")


def choose(widget, label, options, name, start=None, **settings):
    """A choice that survives a language switch: one widget per language, the last value is remembered."""
    key = f"{name} {'ru' if is_russian() else 'en'}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.get("last " + name, start)
    value = widget(label, options, key=key, **settings)
    st.session_state["last " + name] = value
    return value
