"""Tab "Dishes": pick a dish, get grams per exchange, see every line behind it."""
import datetime

import altair as alt
import pandas as pd
import streamlit as st

from kitchen_card import card_html
from look import answer_card, readable, rule_note, source_line
from phe import CLINIC_RULE, whole_grams
from share_chart import show_shares
from texts import choose, is_russian, t

USDA_PAGE = "https://fdc.nal.usda.gov/fdc-app.html#/food-details/{}/nutrients"


def dish_name(row):
    """One name in the language of the page; Latin American dishes have only the English one."""
    return row["ru"] if is_russian() and pd.notna(row["ru"]) and row["ru"] else row["en"]


def dish_label(row):
    """Name in the languages we have."""
    return " · ".join(str(row[key]) for key in ["en", "ru", "ky"] if pd.notna(row[key]) and row[key] != "")


def show_answers(dish, removed_food):
    """Two cards: the family dish and the child's version."""
    left, right = st.columns(2)
    notes = [t("cautious end of our range: {low}–{high} g").format(
                 low=whole_grams(dish["exchange_g_cautious"]), high=whole_grams(dish["exchange_g_max"])),
             t("{low:.0f}–{high:.0f} mg Phe per 100 g · calculated, not measured").format(
                 low=dish["phe_low"], high=dish["phe_high"]),
             t("1 recipe" if dish["n_recipes"] == 1 else "{n} recipes").format(n=dish["n_recipes"]),
             rule_note(dish["protein_high"])]
    if dish["n_recipes"] == 1:
        notes.append(t("one recipe only — the range does not cover other recipes"))
    if dish["share_estimated"] > 0:
        notes.append(t("≈ {share:.0%} of its Phe is estimated from protein").format(share=dish["share_estimated"]))
    with left:
        answer_card(t("1 exchange (50 mg Phe) of the family dish"),
                    t("≈ {n} g").format(n=whole_grams(dish["exchange_g_cautious"])), notes)
    with right:
        heading = t("Cooked separately without meat, egg, pulses")
        if "mostly_meat" in str(dish["flags"]):
            answer_card(heading, t("mostly {food}").format(food=t(removed_food)),
                        [t("no child's version: over 40% of the raw weight would be removed")])
        else:
            answer_card(heading, t("≈ {n} g").format(n=whole_grams(dish["child_exchange_g_cautious"])),
                        [t("range: {low}–{high} g per 1 exchange").format(
                            low=whole_grams(dish["child_exchange_g_cautious"]),
                            high=whole_grams(dish["child_exchange_g_max"])),
                         rule_note(dish["child_protein_high"]),
                         t("a separate pot — not a portion picked out of the shared one")], "child")


def show_caveat():
    """Right next to the answer: "cautious" is not a guarantee. Numbers come from the check files."""
    check = pd.read_csv("output/evaluation_manti.csv")
    ours = check["phe_mg_100g"].max()
    rule = check["protein_g_100g"].max() * CLINIC_RULE
    lab = pd.read_csv("data/measured.csv").set_index("item").loc["manti_kayseri_raw", "phe_mg_100g"]
    st.markdown(t("**“Cautious” means the upper end of our recipes, not a guarantee.** In our only laboratory check "
                  "of a whole dish (raw Kayseri manti) the measured Phe was {lab:.0f} mg per 100 g; our upper value "
                  "was {ours:.0f}, the protein × 50 rule gave {rule:.0f}. So we show both: take them to your dietitian."
                  ).format(lab=lab, ours=ours, rule=rule))


def show_lines(lines):
    """Every recipe line with its USDA row and its share of the Phe."""
    st.write(t("Phe per 100 g = (sum of Phe from all ingredients) ÷ (cooked weight) × 100. "
               "Below: the middle values. The dish figure is the median of its recipes."))
    for variant, recipe in lines.groupby("variant"):
        phe = recipe["phe_mg_mid"].sum()
        cooked = recipe["cooked_g_mid"].sum()
        st.markdown(t("**Recipe {name}** · [source page ↗]({link}) · "
                      "{phe:.0f} mg ÷ {cooked:.0f} g × 100 = **{result:.0f} mg per 100 g**").format(
                          name=variant, link=recipe["source_url"].iloc[0], phe=phe, cooked=cooked,
                          result=phe / cooked * 100))
        table = pd.DataFrame({
            "ingredient": recipe["ingredient"].map(readable), "grams": recipe["grams"],
            "Phe, mg": recipe["phe_mg_mid"].round(0), "share, %": (recipe["share_of_recipe_phe"] * 100).round(0),
            "USDA row": recipe["fdc_description"], "link": recipe["fdc_id_link"]})
        table = table.rename(columns=t)
        st.dataframe(table, hide_index=True,
                     column_config={"link": st.column_config.LinkColumn("", display_text="USDA ↗")})


def show_chart(dishes):
    """Range bar and middle point for every dish."""
    dishes = dishes.assign(name=[dish_name(row) for _, row in dishes.iterrows()])
    base = alt.Chart(dishes).encode(y=alt.Y("name:N", sort=alt.SortField("phe_mid"), title=None))
    bars = base.mark_rule(strokeWidth=8, color="#E0A526").encode(
        x=alt.X("phe_low:Q", title=t("mg phenylalanine per 100 g")), x2="phe_high:Q",
        tooltip=["name", "phe_low", "phe_mid", "phe_high"])
    points = base.mark_point(filled=True, size=90, color="#A8481F", opacity=1).encode(x="phe_mid:Q")
    st.altair_chart(bars + points)


def show_all_dishes(dishes, table_file, removed_food):
    """Table or chart of all dishes, with a download button."""
    st.subheader(t("All dishes"))
    view = choose(st.radio, t("View"), ["Table", "Chart"], "view", "Table", horizontal=True,
                  label_visibility="collapsed", format_func=t)
    if view == "Chart":
        show_chart(dishes)
    else:
        rows = []
        for _, dish in dishes.iterrows():
            child = dish["child_exchange_g_cautious"]
            rows.append({"dish": dish_label(dish), "Phe/100 g": f"({dish['phe_mid']:.0f})",
                         "range": f"{dish['phe_low']:.0f}–{dish['phe_high']:.0f}",
                         "g / exch.": f"{whole_grams(dish['exchange_g_cautious'])}",
                         "no meat, g": t("mostly {food}").format(food=t(removed_food)) if pd.isna(child) else f"{whole_grams(child)}",
                         "recipes": dish["n_recipes"]})
        st.table(pd.DataFrame(rows).rename(columns=t).set_index(t("dish")))  # st.table переносит строки: видны все колонки
    st.caption(t("Brackets mark calculated values. Grams per exchange use the upper Phe value."))
    with open("output/" + table_file, "rb") as f:
        st.download_button(t("Download data (CSV)"), f.read(), table_file, "text/csv")


def show_dishes(dishes, lines, table_file, central_asia):
    """The whole tab."""
    ids = list(dishes["dish"])
    labels = {row["dish"]: dish_label(row) for _, row in dishes.iterrows()}
    chosen = st.selectbox(t("Dish"), ids, index=ids.index("plov") if central_asia else 0, format_func=labels.get,
                          key="dish " + table_file)
    dish = dishes.set_index("dish").loc[chosen]
    removed_food = "meat" if central_asia else "pulses"  # в gallo pinto убирают бобы, не мясо
    show_answers(dish, removed_food)
    show_caveat()
    show_shares(lines[lines["dish"] == chosen], dish_name(dish))
    source_line(dish["n_recipes"])
    if central_asia:  # памятка на русском есть только для блюд Центральной Азии
        card = card_html(dish, datetime.date.today().isoformat())
        with st.expander(t("Kitchen card for the family, in Russian · Памятка на кухню")):
            st.html(card)
            st.download_button(t("Save or print the card"), card, f"dastorkon_{chosen}.html", "text/html")
    with st.expander(t("How this number is calculated")):
        dish_lines = lines[lines["dish"] == chosen].copy()
        dish_lines["fdc_id_link"] = dish_lines["fdc_mid"].map(USDA_PAGE.format)
        show_lines(dish_lines)
    show_all_dishes(dishes, table_file, removed_food)
