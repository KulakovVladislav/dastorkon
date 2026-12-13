"""Kitchen card: a one-page sheet in Russian that a family can print or keep on the phone."""
import pandas as pd

from phe import exchange_grams, rule_grams, whole_grams
from texts import keep_together

REPO = "https://github.com/KulakovVladislav/dastorkon"


def page(lines):
    """Put the paragraphs into one page that opens on a phone and prints well."""
    head = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            "<title>Dastorkon</title></head>"
            '<body style="font: 18px/1.5 system-ui, sans-serif; color: #22201C; max-width: 34rem; margin: 0 auto; '
            'padding: 1.5rem 1.25rem; border-top: 10px solid #6E2413">'
            '<h1 style="color: #6E2413; font-size: 1.7rem; line-height: 1.15">После диагноза ФКУ: что на ужин?</h1>')
    return head + keep_together("\n".join(lines)) + "</body></html>"


def child_line(dish):
    """What the card says about the version without meat."""
    if pd.isna(dish["child_exchange_g_cautious"]):
        return "Это в основном мясо: варианта без мяса для этого блюда нет."
    if dish["child_exchange_g_cautious"] == dish["exchange_g_cautious"]:
        return "В этих рецептах нет мяса, яиц, сыра и бобовых: число то же."
    return (f"Приготовленный ОТДЕЛЬНО без мяса, яиц, сыра и бобовых: 1 обмен ≈ "
            f"<b>{whole_grams(dish['child_exchange_g_cautious'])} г</b>, "
            f"вторым способом ≈ <b>{whole_grams(rule_grams(dish['child_protein_high']))} г</b>.")


def card_html(dish, date):
    """Build the page for one dish."""
    name = dish["ru"] if dish["ru"] == dish["ky"] else f"{dish['ru']} ({dish['ky']})"
    lines = [
        f"<h2>{name}</h2>",
        f"<p>1 обмен (50 мг фенилаланина) ≈ <b>{whole_grams(dish['exchange_g_cautious'])} г</b> семейного блюда.</p>",
        "<p>Это осторожный край расчёта. Порции задаёт диетолог.</p>",
        f"<p>Второй способ: 1 г белка считают как 50 мг фенилаланина. Так 1 обмен ≈ "
        f"<b>{whole_grams(rule_grams(dish['protein_high']))} г</b>. Если числа разные, покажите диетологу оба.</p>",
        "<p>«Осторожный» — это верх наших рецептов, а не гарантия: в единственной лабораторной проверке "
        "(сырые манты) фенилаланина оказалось больше нашего верхнего значения.</p>",
        f"<p>{child_line(dish)}</p>",
        "<p>Без мяса — не значит без фенилаланина: рис, мука и овощи тоже считаются.</p>",
        "<p>Не для порции, выбранной из общего казана с мясом.</p>",
        f"<p>Значение расчётное, не измеренное. Рецептов в расчёте: {dish['n_recipes']}.</p>",
        "<p><b>Не медицинская рекомендация. Порции согласует диетолог.</b></p>",
        f"<p><small>Дата: {date}. Источники: рецепты и USDA SR Legacy, всё по строкам: {REPO}</small></p>",
    ]
    return page(lines)


def my_card_html(foods, totals, settings, without_meat, date):
    """The family's own recipe: what went in, two ways to count one exchange, Phe in the portion."""
    flour, pot, portion, limit = settings
    phe = {level: totals[level]["phe_per_100g"] for level in totals}
    low, high = phe["low"] * portion / 100, phe["high"] * portion / 100
    exchange = exchange_grams(phe["high"])
    protein = totals["high"]["protein_per_100g"]
    lines = [
        "<h2>Наш рецепт" + (" (без мяса, яиц, сыра и бобовых)" if without_meat else "") + "</h2>",
        "<p style='border-left: 4px solid #E0A526; padding-left: 1rem'>" + "<br>".join(f"{name}: {grams:.0f} г" for name, grams in foods) + "</p>",
        f"<p>Порция {portion:.0f} г: <b>{low:.0f}–{high:.0f} мг</b> фенилаланина.</p>"]
    if flour is not None:
        lines.insert(2, f"<p>Своя мука: {flour:g} г белка в 100 г.</p>")
    if pot:
        lines.insert(2, f"<p>Готовое блюдо взвесили: {pot:.0f} г.</p>")
    if exchange:
        lines.append(f"<p>1 обмен (50 мг фенилаланина) ≈ <b>{whole_grams(exchange)} г</b>, осторожный край расчёта.</p>")
    if protein > 0:
        lines.append(f"<p>Второй способ, 1 г белка как 50 мг фенилаланина: ≈ <b>{whole_grams(rule_grams(protein))} г</b>. "
                     "Если числа разные, покажите диетологу оба.</p>")
    if limit:
        lines.append(f"<p>Дневной лимит, который ввела семья: {limit:.0f} мг. Эта порция — до {high / limit:.0%} лимита.</p>")
    if without_meat:
        lines.append("<p>Готовится отдельно, не выбирается из общего казана. Без мяса — не значит без фенилаланина.</p>")
    lines += ["<p>Значения расчётные, не измеренные.</p>",
              "<p><b>Не медицинская рекомендация. Порции согласует диетолог.</b></p>",
              f"<p><small>Дата: {date}. Состав продуктов: USDA SR Legacy. Как считаем: {REPO}</small></p>"]
    return page(lines)
