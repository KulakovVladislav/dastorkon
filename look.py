"""Looks only: a little CSS, the answer card and the source line."""
import altair as alt
import streamlit as st

from phe import rule_grams, whole_grams
from texts import FOODS_RU, is_russian, t

RULE_PAGE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7329487/"  # 1 г белка считают за 50 мг Phe

CSS = """
<style>
.block-container { padding-top: 2.5rem; }
@media (max-width: 600px) { h1 { font-size: 1.9rem !important; padding-bottom: 0 !important; }
  h3 { font-size: 1.25rem !important; }
  [data-testid="stTable"] table { font-size: 0.68rem; }
  [data-testid="stTable"] th, [data-testid="stTable"] td { padding: 0.2rem 0.25rem; } }
.big-number { font-size: 2.8rem; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; }
.muted { color: #5E5A52; font-size: 0.85rem; padding-bottom: 1rem; }
.child { color: #4F6B2E; }
</style>
"""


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
    """Add the CSS once per page."""
    st.markdown(CSS, unsafe_allow_html=True)


def answer_card(heading, value, notes, colour_class=""):
    """A bordered card: heading, one big answer, small notes under it."""
    with st.container(border=True, height="stretch"):
        st.markdown(f"**{heading}**")
        st.markdown(f"<div class='big-number {colour_class}'>{value}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='muted'>{'<br>'.join(notes)}</div>", unsafe_allow_html=True)


def rule_note(protein_per_100g):
    """The second number: grams per exchange if 1 g of protein is counted as 50 mg of Phe."""
    grams = whole_grams(rule_grams(protein_per_100g))
    return t("by the <a href='{link}'>protein × 50 rule</a>: ≈ <b>{n} g</b>").format(link=RULE_PAGE, n=grams)


def source_line(n_recipes):
    """Say where the numbers come from."""
    st.caption(t("Source: [USDA FoodData Central SR Legacy](https://fdc.nal.usda.gov/) (CC0, April 2018 release) · "
                 "{n} public recipes, linked line by line below · all values calculated, not measured.").format(n=n_recipes))


def still_bars(table, name, value, title, colour=None):
    """Horizontal bars that do not move when the page is scrolled (st.bar_chart zooms with the wheel)."""
    chart = alt.Chart(table).mark_bar(color="#A8481F").encode(
        y=alt.Y(f"{name}:N", title=None, sort=None), x=alt.X(f"{value}:Q", title=title))
    if colour:
        chart = chart.encode(yOffset=f"{colour}:N", color=alt.Color(f"{colour}:N", title=None,
                                                                    legend=alt.Legend(orient="bottom")))
    st.altair_chart(chart)
