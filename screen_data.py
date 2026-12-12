"""Tab "Data & method": downloads, assumptions, where the Phe values come from, licences."""
import pandas as pd
import streamlit as st

REPO = "https://github.com/KulakovVladislav/dastorkon"


def phe_by_origin(lines, ingredients):
    """Share of all Phe in the recipes by the kind of USDA value behind it."""
    table = pd.merge(lines, ingredients[["ingredient", "phe_derivation"]], on="ingredient", how="left")
    table["origin"] = "USDA value, not marked as analysed"
    table.loc[table["phe_derivation"] == "A", "origin"] = "analysed in a laboratory (USDA code A)"
    table.loc[table["method"] == "estimated_from_protein", "origin"] = "estimated from protein"
    grams = table.groupby("origin")["phe_mg_mid"].sum()
    return grams / grams.sum()


def show_downloads():
    """The open tables."""
    for name, label in [("dastorkon_phe_table.csv", "Dish table (CSV)"),
                        ("dastorkon_lines.csv", "Every recipe line (CSV)")]:
        with open("output/" + name, "rb") as f:
            st.download_button(label, f.read(), name, "text/csv")


def show_data(lines, ingredients, factors):
    """The whole tab."""
    st.write("Units: mg of phenylalanine (Phe) per 100 g of the cooked dish; 1 exchange = 50 mg. "
             "Food values: USDA FoodData Central SR Legacy, April 2018 release.")
    show_downloads()
    st.subheader("Where the Phe values come from")
    for origin, share in phe_by_origin(lines, ingredients).items():
        st.write(f"- {share:.0%} of the Phe in our recipes: {origin}")
    st.subheader("Kitchen factors")
    st.dataframe(factors.reset_index(), hide_index=True)
    st.subheader("Our assumptions")
    for row in pd.read_csv("data/assumptions.csv").itertuples():
        st.write(f"- **{row.id}.** {row.assumption}")
    st.subheader("Limitations")
    st.write("- No dish here was measured in a laboratory by us.\n"
             "- Home recipes differ; the range covers only the recipes we used.\n"
             "- In the one laboratory check of a whole dish (raw manti) our range is below the measured value.\n"
             "- Kyrgyz dish names are a draft, not checked by a language expert.\n"
             "- Not medical advice. Portions are agreed with your dietitian.")
    st.subheader("Licences")
    st.write("Code: MIT. Our tables: CC BY 4.0. USDA data: CC0. Kyrgyz food composition table 2022: CC BY 4.0. "
             "Inter font: SIL Open Font License. Recipes: ingredient amounts only, each with a link to its page.")
    st.subheader("How to cite")
    st.code(f"IndiBros (2026). Dastorkon: phenylalanine in Central Asian home dishes. {REPO}", language=None)
