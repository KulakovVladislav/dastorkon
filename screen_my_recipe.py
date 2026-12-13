"""Tab "My recipe": start from a recipe, change grams, see Phe per portion."""
import streamlit as st

from look import answer_card, readable, rule_note, still_bars
from my_pot import PART_WORDS, add_ingredients, my_pot
from phe import exchange_grams, whole_grams


def ask_settings():
    """Optional inputs under the answer."""
    st.markdown("**Make it yours**")
    flour = st.number_input("Protein in your flour, g/100 g (empty = ordinary flour)", 0.0, 20.0, None, 0.1)
    pot = st.number_input("Weight of the cooked food, g, without the pot and without bones (empty = our estimate)", 100.0, 50000.0, None, 50.0)
    portion = st.number_input("Portion, g", 1.0, 2000.0, 100.0, 10.0)
    limit = st.number_input("Daily Phe limit from your dietitian, mg (optional)", 1.0, 5000.0, None, 10.0)
    st.caption("50 mg is a counting unit, not a recommended amount. Your dietitian sets the limit.")
    return flour, pot, portion, limit


def ask_recipe(recipes, ingredients, dish_names):
    """Choose a recipe, add ingredients, change grams."""
    names = dict(zip(dish_names["dish"], dish_names["en"]))
    ids = list((recipes["dish"] + " " + recipes["variant"]).unique())
    labels = {recipe_id: f"{names[recipe_id.split()[0]]} · recipe {recipe_id.split()[1]}" for recipe_id in ids}
    chosen = st.selectbox("Start from", ids, index=ids.index("plov P3"), format_func=labels.get)
    recipe = recipes[recipes["dish"] + " " + recipes["variant"] == chosen].reset_index(drop=True)
    st.markdown(f"[Source page ↗]({recipe['source_url'].iloc[0]}) · change the grams to match your pot:")
    shown = recipe[["ingredient", "grams"]].copy()
    # «с костью» видно в таблице: иначе семья введёт чистое мясо, а мы вычтем кости ещё раз
    shown["ingredient"] = shown["ingredient"].map(readable) + recipe["part"].map(PART_WORDS)
    # key по рецепту: при смене рецепта старые правки не остаются
    edited = st.data_editor(shown, key=chosen, hide_index=True, disabled=["ingredient"],
                            column_config={"grams": st.column_config.NumberColumn(min_value=0.0, max_value=5000.0)})
    recipe["grams"] = edited["grams"].fillna(0)
    # свои продукты — отдельными полями: если менять саму таблицу, Streamlit сбросит правки в ней
    others = sorted(set(ingredients["ingredient"]) - set(recipe["ingredient"]))
    extra = st.multiselect("Add an ingredient that is missing here", others, format_func=readable, key="extra " + chosen)
    grams = {name: st.number_input(f"{readable(name)}, g", 0.0, 5000.0, 100.0, 10.0, key=f"grams {name}")
             for name in extra}
    return add_ingredients(recipe, grams, recipes)


def show_result(totals, portion, limit, without_meat):
    """Two cards: grams per exchange and Phe in the portion."""
    low, mid, high = (totals[level]["phe_per_100g"] * portion / 100 for level in ["low", "mid", "high"])
    grams = exchange_grams(totals["high"]["phe_per_100g"])
    left, right = st.columns(2)
    with left:
        notes = ["cautious end of the range"]
        if totals["high"]["protein_per_100g"] > 0:
            notes.append(rule_note(totals["high"]["protein_per_100g"]))
        notes.append("cooked separately — not a portion picked out of the shared pot" if without_meat
                     else "the family pot")
        answer_card("1 exchange (50 mg Phe)", f"≈ {whole_grams(grams)} g" if grams else "no Phe",
                    notes, "child" if without_meat else "")
    with right:
        notes = [f"middle value; up to <b>{high:.0f} mg</b> at the cautious end",
                 f"range {low:.0f}–{high:.0f} mg · calculated, not measured"]
        if limit:
            notes.append(f"<b>{high / limit:.0%}</b> of the daily limit, counted at the upper end")
        answer_card(f"Phe in {portion:.0f} g", f"{mid:.0f} mg", notes)
    st.caption("Not medical advice. A number here does not make a dish allowed — ask your dietitian.")


def show_my_recipe(recipes, ingredients, factors, dish_names):
    """The whole tab."""
    recipe = ask_recipe(recipes, ingredients, dish_names)
    without_meat = st.checkbox("Cook without meat, egg and pulses")
    st.caption("Without meat is not without phenylalanine: rice, flour and vegetables still count.")
    answer = st.container()  # место для ответа: он стоит выше полей, от которых зависит
    flour, pot, portion, limit = ask_settings()
    if recipe["grams"].sum() == 0:
        answer.info("Enter at least one ingredient.")
        return
    totals, lines, removed = my_pot(recipe, ingredients, factors, without_meat, flour, pot)
    if without_meat and removed > 0.4:
        answer.warning("**Mostly meat — no child's version.** Over 40% of the raw weight would be removed.")
        return
    if totals["mid"]["cooked_g"] == 0:
        answer.info("Nothing is left in this version.")
        return
    with answer:
        show_result(totals, portion, limit, without_meat)
    pot = lines.groupby(lines["ingredient"].map(readable))["phe_mg"].sum().sort_values(ascending=False).reset_index()
    still_bars(pot, "ingredient", "phe_mg", "mg Phe in the whole pot")
