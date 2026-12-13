"""Which ingredient the phenylalanine of a dish comes from: a sentence and short bars."""
import altair as alt
import pandas as pd
import streamlit as st

from look import readable, show_chart_wide, show_keys
from texts import t

MEAT = ["lamb", "lamb_ground", "lamb_heart", "lamb_liver", "lamb_kidney", "beef", "beef_ground",
        "salted_beef", "horse", "chicken_cooked"]
GRAIN_WORDS = ["rice", "flour", "noodles"]
COLOURS = {"meat": "#A8481F", "rice or flour": "#E0A526", "other food": "#4C7420"}
REST_COLOUR = "#8A857C"  # «остальное» подписано на самом графике, в ключ его не выносим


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


def show_shares(lines):
    """One sentence from the data and the bars under it."""
    percents = phe_shares(lines)
    st.markdown(t("#### Where the phenylalanine comes from"))
    st.write(t("The biggest source is {food}: {percent}% of the phenylalanine.").format(
        food=readable(percents.index[0]), percent=percents.iloc[0]))
    table = pd.DataFrame({
        "ingredient": [readable(name) for name in percents.index],
        "percent": percents.values,
        "label": [f"{value}%" for value in percents.values],
        "group": ["rest" if name == "other" else t(food_group(name)) for name in percents.index]})
    base = alt.Chart(table, height=alt.Step(30)).encode(
        # порядок задаём списком: иначе при смене блюда график держит порядок прошлого
        y=alt.Y("ingredient:N", sort=list(table["ingredient"]), title=None),
        x=alt.X("percent:Q", axis=None, scale=alt.Scale(domain=[0, 112])))
    keys = {t(name): colour for name, colour in COLOURS.items()}
    show_keys(keys)
    colour = alt.Color("group:N", legend=None, scale=alt.Scale(domain=list(keys) + ["rest"],
                                                               range=list(keys.values()) + [REST_COLOUR]))
    bars = base.mark_bar(height=18, cornerRadiusEnd=4).encode(color=colour)
    labels = base.mark_text(align="left", dx=6, fontSize=14, color="#22201C").encode(text="label:N")
    show_chart_wide(bars + labels)
    st.caption(t("Share in each recipe, averaged over the recipes of this dish."))
