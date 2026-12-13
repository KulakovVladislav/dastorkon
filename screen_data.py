"""Tab "Data & method": downloads, assumptions, where the Phe values come from, licences."""
import pandas as pd
import streamlit as st

from look import panel, show_stats
from share_chart import whole_percents
from texts import is_russian, keep_together, t


FACTOR_HEADINGS = {"factor": "factor", "low": "low", "mid": "middle", "high": "high", "source": "source"}
FACTOR_NAMES = {"phe_per_protein": "mg Phe per g of protein", "meat": "meat", "rice": "rice", "pasta_dry": "dry pasta",
                "pulses_dry": "dry pulses", "soup": "soup", "fried_dough": "fried dough", "baked_dough": "baked dough",
                "other": "everything else", "bone": "meat on the bone", "soupset": "soup set",
                "onion_fried": "fried onion", "carrot_stewed": "stewed carrot", "potato_fried": "fried potato"}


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
    with panel("origin"):
        st.subheader(t("Where the Phe values come from"))
        show_stats([(f"{share}%", t(origin)) for origin, share in whole_percents(phe_by_origin(lines, ingredients)).items()])
        st.caption(t("Share of all the Phe in our recipes."))
    with st.expander(t("Kitchen factors")):
        st.caption(t("Cooked weight ÷ raw weight; for bones, the edible share. Where we only assume, the source says so."))
        table = factors.reset_index()
        table["factor"] = table["factor"].map(FACTOR_NAMES).map(t)
        st.dataframe(table.rename(columns=lambda name: t(FACTOR_HEADINGS[name])), hide_index=True)
    with st.expander(t("Our assumptions and limits")):
        for row in pd.read_csv("data/assumptions.csv").itertuples():
            st.write(f"- **{row.id}.** {keep_together(row.assumption_ru if is_russian() else row.assumption)}")
        st.write(t("- The range covers only the recipes we used; home recipes differ.\n"
                   "- Kyrgyz dish names are a draft, not checked by a language expert."))
    st.caption(t("Code: MIT. Our tables: CC BY 4.0. USDA data: CC0. Kyrgyz food composition table 2022: CC BY 4.0. "
                 "Inter font: SIL Open Font License. Recipes: ingredient amounts only, each with a link to its page."))
