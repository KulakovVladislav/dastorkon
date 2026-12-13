"""Kitchen card: a one-page sheet in Russian that a family can print or keep on the phone."""
import pandas as pd

from phe import rule_grams, whole_grams

REPO = "https://github.com/KulakovVladislav/dastorkon"


def child_line(dish):
    """What the card says about the version without meat."""
    if pd.isna(dish["child_exchange_g_cautious"]):
        return "Это в основном мясо: варианта без мяса для этого блюда нет."
    if dish["child_exchange_g_cautious"] == dish["exchange_g_cautious"]:
        return "В этих рецептах нет мяса, яиц и бобовых: число то же."
    return (f"Приготовленный ОТДЕЛЬНО без мяса, яиц и бобовых: 1 обмен ≈ "
            f"<b>{whole_grams(dish['child_exchange_g_cautious'])} г</b>, "
            f"вторым способом ≈ <b>{whole_grams(rule_grams(dish['child_protein_high']))} г</b>.")


def card_html(dish, date):
    """Build the page for one dish."""
    lines = [
        f"<h2>{dish['ru']} ({dish['ky']})</h2>",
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
    head = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            "<title>Dastorkon</title></head>"
            '<body style="font-family: sans-serif; max-width: 32rem; margin: 1rem auto; padding: 0 1rem">'
            "<h1>После диагноза ФКУ: что на ужин?</h1>")
    return head + "\n".join(lines) + "</body></html>"
