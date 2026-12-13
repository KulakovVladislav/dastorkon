"""Tab "Data & method": downloads, assumptions, where the Phe values come from, licences."""
import pandas as pd
import streamlit as st

from look import show_stats
from texts import is_russian, t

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
    with st.container(horizontal=True):
        for name, label in [("dastorkon_phe_table.csv", "Dish table (CSV)"),
                            ("dastorkon_lines.csv", "Every recipe line (CSV)")]:
            with open("output/" + name, "rb") as f:
                st.download_button(t(label), f.read(), name, "text/csv")


def show_data(lines, ingredients, factors):
    """The whole tab."""
    st.write(t("Units: mg of phenylalanine (Phe) per 100 g of the cooked dish; 1 exchange = 50 mg. "
             "Food values: USDA FoodData Central SR Legacy, April 2018 release."))
    show_downloads()
    st.subheader(t("Where the Phe values come from"))
    show_stats([(f"{share:.0%}", t(origin)) for origin, share in phe_by_origin(lines, ingredients).items()])
    st.caption(t("Share of all the Phe in our recipes."))
    st.subheader(t("Kitchen factors"))
    st.dataframe(factors.reset_index(), hide_index=True)
    st.subheader(t("Our assumptions"))
    for row in pd.read_csv("data/assumptions.csv").itertuples():
        st.write(f"- **{row.id}.** {row.assumption_ru if is_russian() else row.assumption}")
    st.subheader(t("Limitations"))
    st.write(t("- No dish here was measured in a laboratory by us.\n"
             "- Home recipes differ; the range covers only the recipes we used.\n"
             "- In the one laboratory check of a whole dish (raw manti) our range is below the measured value.\n"
             "- Kyrgyz dish names are a draft, not checked by a language expert.\n"
             "- Not medical advice. Portions are agreed with your dietitian."))
    st.subheader(t("Licences"))
    st.write(t("Code: MIT. Our tables: CC BY 4.0. USDA data: CC0. Kyrgyz food composition table 2022: CC BY 4.0. "
             "Inter font: SIL Open Font License. Recipes: ingredient amounts only, each with a link to its page."))
    st.subheader(t("How to cite"))
    st.code(f"IndiBros (2026). Dastorkon: phenylalanine in Central Asian home dishes. {REPO}", language=None)
