"""Tab "My recipe": start from a recipe, change grams, see Phe per portion."""
import streamlit as st

from look import readable
from my_pot import my_pot
from phe import exchange_grams, whole_grams


def ask_settings():
    """Inputs under the recipe table."""
    without_meat = st.checkbox("Cook without meat, egg and pulses")
    st.caption("Without meat is not without phenylalanine: rice, flour and vegetables still count.")
    flour = st.number_input("Protein in your flour, g/100 g (empty = ordinary flour)", 0.0, 20.0, None, 0.1)
    pot = st.number_input("Weight of your cooked pot, g (empty = our estimate)", 100.0, 50000.0, None, 50.0)
    portion = st.number_input("Portion, g", 1.0, 2000.0, 100.0, 10.0)
    limit = st.number_input("Daily Phe limit from your dietitian, mg (optional)", 1.0, 5000.0, None, 10.0)
    st.caption("50 mg is a counting unit, not a recommended amount. Your dietitian sets the limit.")
    return without_meat, flour, pot, portion, limit


def show_result(totals, portion, limit):
    """Phe in the portion, share of the limit and grams per exchange."""
    low, mid, high = (totals[level]["phe_per_100g"] * portion / 100 for level in ["low", "mid", "high"])
    st.metric(f"Phe in {portion:.0f} g (calculated)", f"{mid:.0f} mg", help=f"range {low:.0f}–{high:.0f} mg")
    st.write(f"Range: {low:.0f}–{high:.0f} mg.")
    if limit:
        st.write(f"That is **{high / limit:.0%}** of the daily limit, counted at the upper end of the range.")
    grams = exchange_grams(totals["high"]["phe_per_100g"])
    if grams:
        st.write(f"1 exchange (50 mg Phe) ≈ **{whole_grams(grams)} g** (cautious end).")


def show_my_recipe(recipes, ingredients, factors, dish_names):
    """The whole tab."""
    names = dict(zip(dish_names["dish"], dish_names["en"]))
    ids = list((recipes["dish"] + " " + recipes["variant"]).unique())
    labels = {recipe_id: f"{names[recipe_id.split()[0]]} · recipe {recipe_id.split()[1]}" for recipe_id in ids}
    chosen = st.selectbox("Start from", ids, index=ids.index("plov P3"), format_func=labels.get)
    recipe = recipes[recipes["dish"] + " " + recipes["variant"] == chosen].reset_index(drop=True)
    st.markdown(f"[Source page ↗]({recipe['source_url'].iloc[0]}) · change the grams to match your pot:")
    # key по рецепту: при смене рецепта старые правки не остаются
    shown = recipe[["ingredient", "grams"]].copy()
    shown["ingredient"] = shown["ingredient"].map(readable)
    edited = st.data_editor(shown, key=chosen, hide_index=True,
                            disabled=["ingredient"],
                            column_config={"grams": st.column_config.NumberColumn(min_value=0.0, max_value=5000.0)})
    recipe["grams"] = edited["grams"].fillna(0)
    without_meat, flour, pot, portion, limit = ask_settings()
    if recipe["grams"].sum() == 0:
        st.info("Enter at least one ingredient.")
        return
    totals, lines, removed = my_pot(recipe, ingredients, factors, without_meat, flour, pot)
    st.warning("Not medical advice. A number here does not make a dish allowed — ask your dietitian.")
    if without_meat and removed > 0.4:
        st.write("**Mostly meat — no child's version.** Over 40% of the raw weight would be removed.")
        return
    if totals["mid"]["cooked_g"] == 0:
        st.info("Nothing is left in this version.")
        return
    if without_meat:
        st.write("This is the recipe **cooked separately** without them — not a portion picked out of the shared pot.")
    show_result(totals, portion, limit)
    st.caption("Phe by ingredient in the whole pot, mg")
    st.bar_chart(lines.groupby(lines["ingredient"].map(readable))["phe_mg"].sum(), horizontal=True)
