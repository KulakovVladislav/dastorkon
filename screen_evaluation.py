"""Tab "Evaluation": shows the files written by evaluate.py, including the results we do not like."""
import pandas as pd
import streamlit as st

from look import still_bars
from texts import is_russian, t


def read(name):
    """Read one evaluation file."""
    return pd.read_csv(f"output/evaluation_{name}.csv")


def show_summary():
    """The three results a reader needs first, counted from the files."""
    first, second, kg, manti = (read(name) for name in ["pairs", "pairs_second", "kg", "manti"])
    lab = pd.read_csv("data/measured.csv").set_index("item").loc["manti_kayseri_raw", "phe_mg_100g"]
    st.markdown(t("- **Cooking arithmetic:** {a} of {b} foods inside our range in the first set, {c} of {d} in the second.\n"
                  "- **Against the Kyrgyz food table (protein):** {e} of {f} dishes inside.\n"
                  "- **The only laboratory value for a whole dish:** {lab:.0f} mg of Phe, above our {low:.0f}–{high:.0f} mg. "
                  "So our cautious end is not a guarantee.").format(
                      a=first["inside_range"].sum(), b=len(first), c=second["inside_range"].sum(), d=len(second),
                      e=kg["inside_range"].sum(), f=len(kg), lab=lab,
                      low=manti["phe_mg_100g"].min(), high=manti["phe_mg_100g"].max()))


def show_evaluation(dish_names):
    """The whole tab."""
    names = dict(zip(dish_names["dish"], dish_names["ru" if is_russian() else "en"]))
    st.write(t("What we could check, what each check really tests, and what came out. "
               "No Central Asian dish has been measured in a laboratory for this project."))
    show_summary()
    if is_russian():  # подробные таблицы пишет evaluate.py, они на английском
        st.caption("Подробные таблицы ниже — на английском.")
    st.table(read("checks").set_index("check"))
    st.subheader(t("Against the Kyrgyz table 2022, protein per 100 g"))
    kg = read("kg")
    kg.insert(0, "Dish", kg.pop("dish").map(names))
    st.dataframe(kg.drop(columns="kg_name"), hide_index=True)
    st.caption(t("protein_100g is their value ([source](https://ndownloader.figshare.com/files/36169554), "
               "CC BY 4.0, pages 67–68). The last column is one multiplication, protein × 50, in grams per "
               "exchange. It cannot show the share of each ingredient, a child's version or a range."))
    st.subheader(t("Raw Kayseri manti"))
    st.dataframe(read("manti"), hide_index=True)
    st.subheader(t("Where the doubt comes from"))
    table = read("uncertainty")
    table["dish"] = table["dish"].map(names)
    st.caption(t("Width of the range, mg Phe per 100 g, when only one thing changes."))
    words = {"recipes": t("which recipe"), "usda_rows": t("which USDA row"), "kitchen": t("kitchen weight loss")}
    long = table.rename(columns=words).melt("dish", list(words.values()), "source", "width")
    still_bars(long, "dish", "width", t("mg Phe per 100 g"), "source")
    st.subheader(t("Measure these first"))
    st.write(t("Dishes whose upper value is furthest from the lower one:"))
    for row in table.head(3).itertuples():
        st.write(t("- **{dish}**: the upper value is {ratio:.1f} times the lower one").format(
            dish=row.dish, ratio=row.high_to_low))
