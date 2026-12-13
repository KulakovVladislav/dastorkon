"""Tab "Evaluation": shows the files written by evaluate.py, including the results we do not like."""
import pandas as pd
import streamlit as st

from look import still_bars


def read(name):
    """Read one evaluation file."""
    return pd.read_csv(f"output/evaluation_{name}.csv")


def show_summary():
    """The three results a reader needs first, counted from the files."""
    first, second, kg, manti = (read(name) for name in ["pairs", "pairs_second", "kg", "manti"])
    lab = pd.read_csv("data/measured.csv").set_index("item").loc["manti_kayseri_raw", "phe_mg_100g"]
    st.markdown(f"- **Cooking arithmetic:** {first['inside_range'].sum()} of {len(first)} foods inside our range in "
                f"the first set, {second['inside_range'].sum()} of {len(second)} in the second.\n"
                f"- **Against the Kyrgyz food table (protein):** {kg['inside_range'].sum()} of {len(kg)} dishes inside.\n"
                f"- **The only laboratory value for a whole dish:** {lab:.0f} mg of Phe, above our "
                f"{manti['phe_mg_100g'].min():.0f}–{manti['phe_mg_100g'].max():.0f} mg. "
                "So our cautious end is not a guarantee.")


def show_evaluation(dish_names):
    """The whole tab."""
    names = dict(zip(dish_names["dish"], dish_names["en"]))
    st.write("What we could check, what each check really tests, and what came out. "
             "No Central Asian dish has been measured in a laboratory for this project.")
    show_summary()
    st.table(read("checks").set_index("check"))
    st.subheader("Against the Kyrgyz table 2022, protein per 100 g")
    kg = read("kg")
    kg.insert(0, "Dish", kg.pop("dish").map(names))
    st.dataframe(kg.drop(columns="kg_name"), hide_index=True)
    st.caption("protein_100g is their value ([source](https://ndownloader.figshare.com/files/36169554), "
               "CC BY 4.0, pages 67–68). The last column is one multiplication, protein × 50, in grams per "
               "exchange. It cannot show the share of each ingredient, a child's version or a range.")
    st.subheader("Raw Kayseri manti")
    st.dataframe(read("manti"), hide_index=True)
    st.subheader("Where the doubt comes from")
    table = read("uncertainty")
    table["dish"] = table["dish"].map(names)
    st.caption("Width of the range, mg Phe per 100 g, when only one thing changes.")
    words = {"recipes": "which recipe", "usda_rows": "which USDA row", "kitchen": "kitchen weight loss"}
    long = table.rename(columns=words).melt("dish", list(words.values()), "source", "width")
    still_bars(long, "dish", "width", "mg Phe per 100 g", "source")
    st.subheader("Measure these first")
    st.write("Dishes whose upper value is furthest from the lower one:")
    for row in table.head(3).itertuples():
        st.write(f"- **{row.dish}**: the upper value is {row.high_to_low:.1f} times the lower one")
