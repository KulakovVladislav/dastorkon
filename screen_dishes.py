"""Tab "Dishes": pick a dish, get grams per exchange, see every line behind it."""
import datetime

import altair as alt
import pandas as pd
import streamlit as st

from kitchen_card import card_html
from look import answer_card, readable, source_line
from phe import CLINIC_RULE, rule_grams, whole_grams
from share_chart import show_shares

RULE_PAGE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7329487/"  # 1 г белка считают за 50 мг Phe
USDA_PAGE = "https://fdc.nal.usda.gov/fdc-app.html#/food-details/{}/nutrients"


def dish_label(row):
    """Name in the languages we have."""
    return " · ".join(str(row[key]) for key in ["en", "ru", "ky"] if pd.notna(row[key]) and row[key] != "")


def show_answers(dish, removed_food):
    """Two cards: the family dish and the child's version."""
    left, right = st.columns(2)
    notes = [f"cautious end of our range: {whole_grams(dish['exchange_g_cautious'])}–{whole_grams(dish['exchange_g_max'])} g",
             f"{dish['phe_low']:.0f}–{dish['phe_high']:.0f} mg Phe per 100 g · calculated, not measured",
             "1 recipe" if dish["n_recipes"] == 1 else f"{dish['n_recipes']} recipes",
             f"by the <a href='{RULE_PAGE}'>protein × 50 rule</a>: ≈ <b>{whole_grams(rule_grams(dish['protein_high']))} g</b>"]
    if dish["n_recipes"] == 1:
        notes.append("one recipe only — the range does not cover other recipes")
    if dish["share_estimated"] > 0:
        notes.append(f"≈ {dish['share_estimated']:.0%} of its Phe is estimated from protein")
    with left:
        answer_card("1 exchange (50 mg Phe) of the family dish", f"≈ {whole_grams(dish['exchange_g_cautious'])} g", notes)
    with right:
        heading = "Cooked separately without meat, egg, pulses"
        if "mostly_meat" in str(dish["flags"]):
            answer_card(heading, f"mostly {removed_food}", ["no child's version: over 40% of the raw weight would be removed"])
        else:
            answer_card(heading, f"≈ {whole_grams(dish['child_exchange_g_cautious'])} g",
                        [f"range: {whole_grams(dish['child_exchange_g_cautious'])}–"
                         f"{whole_grams(dish['child_exchange_g_max'])} g "
                         "per 1 exchange",
                         "a separate pot — not a portion picked out of the shared one"], "child")


def show_caveat():
    """Right next to the answer: "cautious" is not a guarantee. Numbers come from the check files."""
    check = pd.read_csv("output/evaluation_manti.csv")
    ours = check["phe_mg_100g"].max()
    rule = check["protein_g_100g"].max() * CLINIC_RULE
    lab = pd.read_csv("data/measured.csv").set_index("item").loc["manti_kayseri_raw", "phe_mg_100g"]
    st.markdown(f"**“Cautious” means the upper end of our recipes, not a guarantee.** In our only laboratory check "
                f"of a whole dish (raw Kayseri manti) the measured Phe was {lab:.0f} mg per 100 g; our upper value "
                f"was {ours:.0f}, the protein × 50 rule gave {rule:.0f}. So we show both: take them to your dietitian.")


def show_lines(lines):
    """Every recipe line with its USDA row and its share of the Phe."""
    st.write("Phe per 100 g = (sum of Phe from all ingredients) ÷ (cooked weight) × 100. "
             "Below: the middle values. The dish figure is the median of its recipes.")
    for variant, recipe in lines.groupby("variant"):
        phe = recipe["phe_mg_mid"].sum()
        cooked = recipe["cooked_g_mid"].sum()
        st.markdown(f"**Recipe {variant}** · [source page ↗]({recipe['source_url'].iloc[0]}) · "
                    f"{phe:.0f} mg ÷ {cooked:.0f} g × 100 = **{phe / cooked * 100:.0f} mg per 100 g**")
        table = pd.DataFrame({
            "ingredient": recipe["ingredient"].map(readable), "grams": recipe["grams"],
            "Phe, mg": recipe["phe_mg_mid"].round(0), "share, %": (recipe["share_of_recipe_phe"] * 100).round(0),
            "USDA row": recipe["fdc_description"], "link": recipe["fdc_id_link"]})
        st.dataframe(table, hide_index=True,
                     column_config={"link": st.column_config.LinkColumn("", display_text="USDA ↗")})


def show_chart(dishes):
    """Range bar and middle point for every dish."""
    base = alt.Chart(dishes).encode(y=alt.Y("en:N", sort=alt.SortField("phe_mid"), title=None))
    bars = base.mark_rule(strokeWidth=8, color="#E0A526").encode(
        x=alt.X("phe_low:Q", title="mg phenylalanine per 100 g"), x2="phe_high:Q",
        tooltip=["en", "phe_low", "phe_mid", "phe_high"])
    points = base.mark_point(filled=True, size=90, color="#A8481F", opacity=1).encode(x="phe_mid:Q")
    st.altair_chart(bars + points)


def show_all_dishes(dishes, table_file, removed_food):
    """Table or chart of all dishes, with a download button."""
    st.subheader("All dishes")
    view = st.radio("View", ["Table", "Chart"], horizontal=True, label_visibility="collapsed")
    if view == "Chart":
        show_chart(dishes)
    else:
        rows = []
        for _, dish in dishes.iterrows():
            child = dish["child_exchange_g_cautious"]
            rows.append({"dish": dish_label(dish), "Phe/100 g": f"({dish['phe_mid']:.0f})",
                         "range": f"{dish['phe_low']:.0f}–{dish['phe_high']:.0f}",
                         "g / exch.": f"{whole_grams(dish['exchange_g_cautious'])}",
                         "no meat, g": f"mostly {removed_food}" if pd.isna(child) else f"{whole_grams(child)}",
                         "recipes": dish["n_recipes"]})
        st.table(pd.DataFrame(rows).set_index("dish"))  # st.table переносит строки: видны все колонки
    st.caption("Brackets mark calculated values. Grams per exchange use the upper Phe value.")
    with open("output/" + table_file, "rb") as f:
        st.download_button("Download data (CSV)", f.read(), table_file, "text/csv")


def show_dishes(dishes, lines, table_file, central_asia):
    """The whole tab."""
    ids = list(dishes["dish"])
    labels = {row["dish"]: dish_label(row) for _, row in dishes.iterrows()}
    chosen = st.selectbox("Dish", ids, index=ids.index("plov") if central_asia else 0, format_func=labels.get)
    dish = dishes.set_index("dish").loc[chosen]
    removed_food = "meat" if central_asia else "pulses"  # в gallo pinto убирают бобы, не мясо
    show_answers(dish, removed_food)
    show_caveat()
    show_shares(lines[lines["dish"] == chosen], dish["en"])
    source_line(dish["n_recipes"])
    if central_asia:  # памятка на русском есть только для блюд Центральной Азии
        st.download_button("Kitchen card (in Russian)", card_html(dish, datetime.date.today().isoformat()),
                           f"dastorkon_{chosen}.html", "text/html")
    with st.expander("How this number is calculated"):
        dish_lines = lines[lines["dish"] == chosen].copy()
        dish_lines["fdc_id_link"] = dish_lines["fdc_mid"].map(USDA_PAGE.format)
        show_lines(dish_lines)
    show_all_dishes(dishes, table_file, removed_food)
