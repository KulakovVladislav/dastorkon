"""Looks only: the answer card with a plate, the source line and the bars. Colours and sizes are in style.css."""
from pathlib import Path

import altair as alt
import streamlit as st

from phe import rule_grams, whole_grams
from texts import FOODS_RU, is_russian, keep_together, t

RULE_PAGE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7329487/"  # 1 г белка считают за 50 мг Phe

PLATE_G = 200  # порция плова по школьной карте № 370
FAMILY, CHILD, REST = "#A8481F", "#4C7420", "#EBD6AE"  # кусочек семейного блюда, кусочек без мяса, остальная еда


# слова в конце имени, которые на экране пишем через запятую: rice_dry -> "rice, dry"
STATES = ["dry", "cooked", "ground", "red", "green", "whole", "lowfat", "lean"]


def readable(ingredient):
    """Show an ingredient id from data/ as words."""
    if is_russian() and ingredient in FOODS_RU:
        return FOODS_RU[ingredient]
    words = ingredient.split("_")
    states = []
    while len(words) > 1 and words[-1] in STATES:
        states.insert(0, words.pop())
    return ", ".join([" ".join(words)] + states)


def add_style():
    """Add our CSS file to the page."""
    st.html(Path("style.css"))


def panel(name):
    """A white box, the same as the answer cards: one box for one question."""
    return st.container(border=True, key="panel " + name, height="stretch")


def show_keys(colours):
    """What each colour of a chart means: {words: colour}."""
    keys = "".join(f"<span><i style='background:{colour}'></i>{words}</span>" for words, colour in colours.items())
    st.markdown(f"<div class='keys'>{keys}</div>", unsafe_allow_html=True)


def show_chart_wide(chart):
    """Show a chart with labels large enough for a phone and a video."""
    st.altair_chart(chart.properties(background="transparent").configure_axis(tickCount=6, labelBound=True, labelFontSize=14, titleFontSize=13, labelLimit=200, labelColor="#22201C")
                    .configure_legend(labelFontSize=13, labelLimit=300))


def plate(grams, colour):
    """A plate seen from above: the coloured slice is `grams` out of PLATE_G grams of food."""
    angle = min(grams / PLATE_G, 1) * 360  # доля порции -> угол кусочка
    label = t("{n} g of a {plate} g portion").format(n=whole_grams(grams), plate=PLATE_G)
    return (f"<div class='plate' role='img' aria-label='{label}'><div style='background:"
            f"conic-gradient({colour} {angle:.0f}deg, {REST} {angle:.0f}deg)'></div></div>")


def answer_card(heading, value, under, notes, colour_class="", grams=None):
    """One answer as HTML: a plate (if we know the grams), one big value, small notes under it."""
    picture = plate(grams, CHILD if colour_class == "child" else FAMILY) if grams else ""
    return (f"<div class='card {colour_class}'><h4>{heading}</h4><div class='card-row'>{picture}"
            f"<div><div class='big-number'>{value}</div><div class='under'>{under}</div></div></div>"
            f"<div class='muted'>{'<br>'.join(notes)}</div></div>")


def show_cards(*cards):
    """Put answer cards side by side; on a phone they go one under another."""
    st.markdown(f"<div class='cards'>{''.join(cards)}</div>", unsafe_allow_html=True)


def span(low, high):
    """A range as text; one number when both ends are the same."""
    low, high = f"{low:.0f}", f"{high:.0f}"
    return low if low == high else keep_together(f"{low}–{high}")


def range_note(grams_low, grams_high):
    """Which end of the range the big number is."""
    low, high = whole_grams(grams_low), whole_grams(grams_high)
    if low == high:
        return t("one recipe: no range")
    return t("cautious end of our range: {low}–{high} g").format(low=low, high=high)


def rule_note(protein_per_100g):
    """The second number: grams per exchange if 1 g of protein is counted as 50 mg of Phe."""
    grams = whole_grams(rule_grams(protein_per_100g))
    return t("by the <a href='{link}'>protein × 50 rule</a>: ≈ <b>{n} g</b>").format(link=RULE_PAGE, n=grams)


def show_stats(stats):
    """A row of results: a big value and one sentence under each."""
    tiles = "".join(f"<div><b>{value}</b>{words}</div>" for value, words in stats)
    st.markdown(f"<div class='stats'>{tiles}</div>", unsafe_allow_html=True)


def source_line(n_recipes):
    """Say where the numbers come from."""
    st.caption(t("Source: [USDA FoodData Central SR Legacy](https://fdc.nal.usda.gov/) (CC0, April 2018 release) · "
                 "public recipes: {n}, linked line by line below · all values calculated, not measured.").format(n=n_recipes))


def still_bars(table, name, value, title, group=None, colours=None):
    """Horizontal bars that do not move when the page is scrolled (st.bar_chart zooms with the wheel)."""
    chart = alt.Chart(table, height=alt.Step(26)).mark_bar(color="#A8481F", cornerRadiusEnd=4).encode(
        y=alt.Y(f"{name}:N", title=None, sort=list(table[name].unique())), x=alt.X(f"{value}:Q", title=title, axis=alt.Axis(format="d")))
    if group:  # несколько полос на строку: у каждой группы свой цвет
        show_keys(colours)
        scale = alt.Scale(domain=list(colours), range=list(colours.values()))
        chart = chart.encode(yOffset=alt.YOffset(f"{group}:N", sort=list(colours)),
                             color=alt.Color(f"{group}:N", legend=None, scale=scale))
    show_chart_wide(chart)
