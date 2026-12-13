"""Which ingredient the phenylalanine of a dish comes from: a sentence and short bars."""
import altair as alt
import pandas as pd
import streamlit as st

from look import readable, show_chart_wide
from texts import t

MEAT = ["lamb", "lamb_ground", "lamb_heart", "lamb_liver", "lamb_kidney", "beef", "beef_ground",
        "salted_beef", "horse", "chicken_cooked"]
GRAIN_WORDS = ["rice", "flour", "noodles"]
COLOURS = {"meat": "#A8481F", "rice or flour": "#E0A526", "other food": "#4C7420", "all the rest": "#8A857C"}


def food_group(ingredient):
    """Colour group of an ingredient."""
    if ingredient in MEAT:
        return "meat"
    if any(word in ingredient for word in GRAIN_WORDS):
        return "rice or flour"
    return "other food"


def whole_percents(shares):
    """Round shares to whole percents that still add up to 100."""
    exact = shares * 100
    result = exact.astype(int)
    missing = 100 - result.sum()
    # недостающие единицы — тем, у кого самый большой отброшенный остаток
    for name in (exact - result).sort_values(ascending=False).index[:missing]:
        result[name] += 1
    return result


def phe_shares(lines):
    """Share of each ingredient: its share in every recipe, averaged over the recipes; top 4 and the rest."""
    table = lines.pivot_table(index="variant", columns="ingredient", values="share_of_recipe_phe",
                              aggfunc="sum", fill_value=0)
    shares = table.mean().sort_values(ascending=False)
    top = shares.head(4).copy()
    top["other"] = shares.iloc[4:].sum()
    return whole_percents(top[top > 0.0005])


def show_shares(lines, dish_name):
    """One sentence from the data and the bars under it."""
    percents = phe_shares(lines)
    st.markdown(t("**Where the phenylalanine comes from**"))
    st.write(t("In {dish}, {percent}% of the phenylalanine comes from {food}.").format(
        dish=dish_name.lower(), percent=percents.iloc[0], food=readable(percents.index[0])))
    table = pd.DataFrame({
        "ingredient": [readable(name) for name in percents.index],
        "percent": percents.values,
        "label": [f"{value}%" for value in percents.values],
        "group": [t("all the rest" if name == "other" else food_group(name)) for name in percents.index]})
    base = alt.Chart(table, height=alt.Step(30)).encode(
        y=alt.Y("ingredient:N", sort=None, title=None),
        x=alt.X("percent:Q", axis=None, scale=alt.Scale(domain=[0, 112])))
    colour = alt.Color("group:N", title=None, legend=alt.Legend(orient="bottom", columns=2),
                       scale=alt.Scale(domain=[t(name) for name in COLOURS], range=list(COLOURS.values())))
    bars = base.mark_bar(height=18, cornerRadiusEnd=4).encode(color=colour)
    labels = base.mark_text(align="left", dx=6, fontSize=14, color="#22201C").encode(text="label:N")
    show_chart_wide(bars + labels)
    st.caption(t("Share in each recipe, averaged over the recipes of this dish."))
