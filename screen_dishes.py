"""Tab "Dishes": pick a dish, get grams per exchange, see every line behind it."""
import datetime

import altair as alt
import pandas as pd
import streamlit as st

from kitchen_card import card_html
from look import PLATE_G, answer_card, panel, range_note, readable, rule_note, show_cards, show_chart_wide, source_line, span
from phe import CLINIC_RULE, whole_grams
from share_chart import show_shares
from texts import SEPARATOR, choose, is_russian, t, tenths

USDA_PAGE = "https://fdc.nal.usda.gov/fdc-app.html#/food-details/{}/nutrients"


def dish_name(row):
    """One name in the language of the page; Latin American dishes have only the English one."""
    return row["ru"] if is_russian() and pd.notna(row["ru"]) and row["ru"] else row["en"]


def dish_label(row):
    """Name in the languages we have."""
    return " · ".join(str(row[key]) for key in ["en", "ru", "ky"] if pd.notna(row[key]) and row[key] != "")


def show_title(dish):
    """The dish in three languages and what the numbers are made of."""
    others = SEPARATOR.join(name for name in dict.fromkeys(dish_label(dish).split(" · ")) if name != dish_name(dish))
    facts = [t("1 recipe" if dish["n_recipes"] == 1 else "{n} recipes").format(n=dish["n_recipes"]),
             t("{span} mg Phe per 100 g · calculated, not measured").format(span=span(dish["phe_low"], dish["phe_high"]))]
    if dish["n_recipes"] == 1:
        facts.append(t("one recipe only — the range does not cover other recipes"))
    if dish["share_estimated"] > 0:
        facts.append(t("≈ {share:.0%} of its Phe is estimated from protein").format(share=dish["share_estimated"]))
    st.markdown(f"<h2 class='dish-name'>{dish_name(dish)} <i>{others}</i></h2>{SEPARATOR.join(facts)}",
                unsafe_allow_html=True)


def show_answers(dish, removed_food):
    """Two cards: the family dish and the child's version."""
    under = t("holds 50 mg of&nbsp;Phe:<br>one <b>exchange</b>")
    family, child = dish["exchange_g_cautious"], dish["child_exchange_g_cautious"]
    left = answer_card(t("From the family pot"), t("≈ {n} g").format(n=whole_grams(family)), under,
                       [range_note(family, dish["exchange_g_max"]), rule_note(dish["protein_high"])], grams=family)
    heading = t("Cooked separately without meat, egg, cheese, pulses")
    if "mostly_meat" in str(dish["flags"]):
        right = answer_card(heading, t("mostly {food}").format(food=t(removed_food)),
                            t("no child's version: over 40% of the raw weight would be removed"), [], "word")
    else:
        if child == family:  # у боорсока убирать нечего
            notes = [t("no meat, egg, cheese or pulses in these recipes: the number is the same")]
        else:
            notes = [t("<b>{n} times more food</b> for the same 50 mg").format(n=tenths(child / family)),
                     range_note(child, dish["child_exchange_g_max"]), rule_note(dish["child_protein_high"]),
                     t("a separate pot — not a portion picked out of the shared one")]
        right = answer_card(heading, t("≈ {n} g").format(n=whole_grams(child)), under, notes, "child", child)
    show_cards(left, right)
    st.caption(t("The coloured slice is that many grams of a {plate} g portion. 50 mg is a counting unit, "
                 "not a recommended amount.").format(plate=PLATE_G))


def show_caveat():
    """Right next to the answer: "cautious" is not a guarantee. Numbers come from the check files."""
    check = pd.read_csv("output/evaluation_manti.csv")
    ours = check["phe_mg_100g"].max()
    rule = check["protein_g_100g"].max() * CLINIC_RULE
    lab = pd.read_csv("data/measured.csv").set_index("item").loc["manti_kayseri_raw", "phe_mg_100g"]
    with st.container(key="caveat"):
        st.markdown(t("**“Cautious” is not a guarantee.** In our only laboratory check (raw manti) the real value was higher than "
                      "ours: {lab:.0f} mg against {ours:.0f}. The protein × 50 rule gave {rule:.0f}, so we show both numbers. "
                      "Take both to your dietitian; the smaller one is the more careful."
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
    """Range bar, middle point and grams per exchange for every dish."""
    dishes = dishes.assign(name=[dish_name(row) for _, row in dishes.iterrows()],
                           grams=[t("{n} g").format(n=whole_grams(value)) for value in dishes["exchange_g_cautious"]])
    tooltip = [alt.Tooltip("name", title=t("dish")), alt.Tooltip("phe_low", title=t("low"), format=".0f"),
               alt.Tooltip("phe_mid", title=t("middle"), format=".0f"), alt.Tooltip("phe_high", title=t("high"), format=".0f")]
    base = alt.Chart(dishes, height=alt.Step(34)).encode(
        y=alt.Y("name:N", sort=alt.SortField("phe_mid"), title=None), tooltip=tooltip)
    bars = base.mark_bar(height=12, cornerRadius=4, color="#E0A526").encode(
        x=alt.X("phe_low:Q", title=t("mg phenylalanine per 100 g"), axis=alt.Axis(format="d"),
                # справа оставляем место для подписи с граммами
                scale=alt.Scale(domain=[0, dishes["phe_high"].max() * 1.2], nice=False)), x2="phe_high:Q")
    points = base.mark_point(filled=True, size=110, color="#A8481F", opacity=1, stroke="#FFFFFF", strokeWidth=2).encode(
        x="phe_mid:Q")
    grams = base.mark_text(align="left", dx=8, fontSize=14, fontWeight=700, color="#22201C").encode(
        x="phe_high:Q", text="grams:N")
    show_chart_wide(bars + points + grams)
    st.caption(t("Bar: lowest to highest value over the recipes; dot: the middle. Number: grams in one 50 mg exchange, cautious end."))


def show_all_dishes(dishes, removed_food):
    """Table or chart of all dishes."""
    st.subheader(t("All dishes"))
    view = choose(st.segmented_control, t("View"), ["Chart", "Table"], "view", "Chart", required=True,
                  label_visibility="collapsed", format_func=t)
    if view == "Chart":
        show_chart(dishes)
    else:
        rows = []
        for _, dish in dishes.iterrows():
            child = dish["child_exchange_g_cautious"]
            rows.append({"dish": dish_name(dish), "Phe/100 g": f"({dish['phe_mid']:.0f})",
                         "range": span(dish["phe_low"], dish["phe_high"]),
                         "g / exch.": f"{whole_grams(dish['exchange_g_cautious'])}",
                         "no meat, g": "—" if pd.isna(child) else f"{whole_grams(child)}"})
        st.table(pd.DataFrame(rows).rename(columns=t).set_index(t("dish")))  # st.table переносит строки: видны все колонки
        st.caption(t("Brackets mark calculated values. Grams per exchange use the upper Phe value. "
                     "A dash: mostly {food}, so there is no child's version.").format(food=t(removed_food)))


def show_kitchen_card(dish):
    """The page a family takes home, in Russian."""
    card = card_html(dish, datetime.date.today().isoformat())
    st.markdown(t("#### Take it to the kitchen"))
    st.write(t("One page in Russian with these numbers, for the family and the dietitian."))
    st.download_button(t("Save or print the card"), card, f"dastorkon_{dish['en'].lower()}.html", "text/html", type="primary")
    with st.expander(t("Read the card here")):
        st.html(card)


def show_dishes(dishes, lines, table_file, central_asia):
    """The whole tab."""
    names = {row["dish"]: dish_name(row) for _, row in dishes.iterrows()}
    ids = sorted(names, key=lambda dish_id: dish_id != "plov")  # плов первым, остальные как в таблице
    chosen = choose(st.pills, t("Dish"), ids, "dish " + table_file, ids[0], format_func=names.get, required=True,
                    label_visibility="collapsed")
    dish = dishes.set_index("dish").loc[chosen]
    removed_food = "meat" if central_asia else "pulses"  # в gallo pinto убирают бобы, не мясо
    show_title(dish)
    show_answers(dish, removed_food)
    show_caveat()
    if central_asia:  # памятка на русском есть только для блюд Центральной Азии
        chart, card_place = st.columns([3, 2])
        with card_place, panel("kitchen"):
            show_kitchen_card(dish)
    else:
        chart = st.container()
    with chart, panel("shares"):
        show_shares(lines[lines["dish"] == chosen])
    source_line(dish["n_recipes"])
    with st.expander(t("How this number is calculated")):
        dish_lines = lines[lines["dish"] == chosen].copy()
        dish_lines["fdc_id_link"] = dish_lines["fdc_mid"].map(USDA_PAGE.format)
        show_lines(dish_lines)
    with panel("all dishes"):
        show_all_dishes(dishes, removed_food)
