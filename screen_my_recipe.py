"""Tab "My recipe": start from a recipe, change grams, see Phe per portion."""
import datetime

import streamlit as st

from kitchen_card import my_card_html
from look import answer_card, panel, readable, rule_note, show_cards, still_bars
from my_pot import PART_WORDS, add_ingredients, my_pot, odd_weight
from phe import exchange_grams, whole_grams
from texts import FOODS_RU, choose, is_russian, t


def ask_settings(recipe_name):
    """Optional inputs under the answer. The weighed pot belongs to one recipe: another recipe starts without it."""
    st.markdown(t("#### Make it yours"))
    left, right = st.columns(2)
    flour = left.number_input(t("Protein in your flour, g/100 g"), 0.0, 20.0, None, 0.1, "%g", key="flour",
                              placeholder=t("ordinary flour"))
    pot = right.number_input(t("Cooked weight, no bones, g"), 100.0, 50000.0, None, 50.0, "%g", key="pot " + recipe_name,
                             placeholder=t("our estimate"))
    portion = left.number_input(t("Portion, g"), 1.0, 2000.0, 100.0, 10.0, "%g", key="portion")
    limit = right.number_input(t("Daily Phe limit, mg"), 1.0, 5000.0, None, 10.0, "%g", key="limit",
                               placeholder=t("not set"))
    st.caption(t("Weigh the food without the pot. 50 mg is a counting unit, not a recommended amount. "
                 "Your dietitian sets the limit."))
    return flour, pot, portion, limit


def ask_recipe(recipes, ingredients, dish_names):
    """Choose a recipe, add ingredients, change grams."""
    names = dict(zip(dish_names["dish"], dish_names["ru" if is_russian() else "en"]))
    ids = list((recipes["dish"] + " " + recipes["variant"]).unique())
    labels = {recipe_id: t("{dish} · recipe {name}").format(dish=names[recipe_id.split()[0]], name=recipe_id.split()[1])
              for recipe_id in ids}
    chosen = choose(st.selectbox, t("Start from"), ids, "start", "plov P3", format_func=labels.get)
    recipe = recipes[recipes["dish"] + " " + recipes["variant"] == chosen].reset_index(drop=True)
    st.markdown(t("[Source page ↗]({link}) · change the grams to match your pot:").format(
        link=recipe["source_url"].iloc[0]))
    shown = recipe[["ingredient", "grams"]].copy()
    # «с костью» видно в таблице: иначе семья введёт чистое мясо, а мы вычтем кости ещё раз
    shown["ingredient"] = shown["ingredient"].map(readable) + recipe["part"].map(PART_WORDS).map(t)
    # key по рецепту: при смене рецепта старые правки не остаются
    edited = st.data_editor(shown, key=chosen, hide_index=True, disabled=["ingredient"],
                            column_config={"ingredient": t("ingredient"),
                                           "grams": st.column_config.NumberColumn(t("grams"), min_value=0.0, max_value=5000.0)})
    recipe["grams"] = edited["grams"].fillna(0)
    # свои продукты — отдельными полями: если менять саму таблицу, Streamlit сбросит правки в ней
    others = sorted(set(ingredients["ingredient"]) - set(recipe["ingredient"]), key=readable)
    extra = choose(st.multiselect, t("Add an ingredient that is missing here"), others, "extra " + chosen, [],
                   format_func=readable, placeholder=t("Choose options"))
    grams = {name: st.number_input(t("{food}, g").format(food=readable(name)), 0.0, 5000.0, 100.0, 10.0, "%g", key=f"grams {name}")
             for name in extra}
    return add_ingredients(recipe, grams, recipes), chosen


def show_result(totals, portion, limit, without_meat):
    """Two cards: grams per exchange and Phe in the portion."""
    low, mid, high = (totals[level]["phe_per_100g"] * portion / 100 for level in ["low", "mid", "high"])
    grams = exchange_grams(totals["high"]["phe_per_100g"])
    notes = [t("cautious end of the range")]
    if totals["high"]["protein_per_100g"] > 0:
        notes.append(rule_note(totals["high"]["protein_per_100g"]))
    notes.append(t("cooked separately — not a portion picked out of the shared pot" if without_meat else "the family pot"))
    exchange = answer_card(t("1 exchange (50 mg Phe)"), t("≈ {n} g").format(n=whole_grams(grams)) if grams else t("no Phe"),
                           t("holds 50 mg of&nbsp;Phe:<br>one <b>exchange</b>") if grams else "",
                           notes, "child" if without_meat else "", grams)
    notes = [t("range {low:.0f}–{high:.0f} mg · calculated, not measured").format(low=low, high=high)]
    if limit:
        notes.append(t("<b>{share:.0%}</b> of the daily limit, counted at the upper end").format(share=high / limit))
    portion_card = answer_card(t("Phe in {n:.0f} g").format(n=portion), t("{n:.0f} mg").format(n=mid),
                               t("middle value; up to <b>{high:.0f} mg</b> at the cautious end").format(high=high), notes, "word")
    show_cards(exchange, portion_card)
    st.caption(t("Not medical advice. A number here does not make a dish allowed — ask your dietitian."))


def show_my_card(lines, totals, settings, without_meat):
    """The same result as a page in Russian that the family can take to the dietitian."""
    foods = [(FOODS_RU.get(line.ingredient, line.ingredient), line.grams) for line in lines.itertuples() if line.grams > 0]
    card = my_card_html(foods, totals, settings, without_meat, datetime.date.today().isoformat())
    st.download_button(t("Save this recipe for your dietitian"), card, "dastorkon_my_recipe.html", "text/html", type="primary")


def show_my_recipe(recipes, ingredients, factors, dish_names):
    """The whole tab."""
    left, right = st.columns(2)
    with left, panel("recipe"):
        recipe, chosen = ask_recipe(recipes, ingredients, dish_names)
    with right:
        without_meat = st.toggle(t("**Cook without meat, egg, cheese and pulses**"), key="without meat")
        st.caption(t("Without meat is not without phenylalanine: rice, flour and vegetables still count."))
        answer = st.container()  # место для ответа: он стоит выше полей, от которых зависит
    settings_place, chart_place = st.columns(2)
    with settings_place, panel("settings"):
        flour, pot, portion, limit = ask_settings(chosen)
        save = st.container()  # кнопка стоит после полей, а считается в самом конце
    if recipe["grams"].sum() == 0:
        answer.info(t("Enter at least one ingredient."))
        return
    totals, lines, removed = my_pot(recipe, ingredients, factors, without_meat, flour, pot)
    if without_meat and removed > 0.4:
        answer.warning(t("**Mostly meat — no child's version.** Over 40% of the raw weight would be removed."))
        return
    if totals["mid"]["cooked_g"] == 0:
        answer.info(t("Nothing is left in this version."))
        return
    with answer:
        show_result(totals, portion, limit, without_meat)
    with save:
        estimate = totals["mid"]["cooked_g"]  # наша оценка веса, до подстановки веса семьи
        if pot and odd_weight(pot, estimate):
            st.warning(t("This is far from our estimate, about {n} g. Weigh only the food, without the pot.").format(
                n=f"{round(estimate, -2):.0f}"))  # до сотни: точнее мы не знаем
        show_my_card(lines, totals, (flour, pot, portion, limit), without_meat)
    pot = lines.groupby(lines["ingredient"].map(readable))["phe_mg"].sum().sort_values(ascending=False).reset_index()
    pot = pot[pot["phe_mg"] >= 1]  # вода и масло на графике только мешают
    with chart_place, panel("pot"):
        st.markdown(t("#### Where the phenylalanine comes from"))
        still_bars(pot, "ingredient", "phe_mg", t("mg Phe in the whole pot"))
