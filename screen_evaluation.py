"""Tab "Evaluation": shows the files written by evaluate.py, including the results we do not like."""
import altair as alt
import pandas as pd
import streamlit as st

from look import panel, show_chart_wide, show_keys, show_stats, still_bars
from texts import is_russian, t, tenths, translate_check


KG_HEADINGS = {"Dish": "dish", "protein_mid": "ours, middle", "protein_low": "ours, low", "protein_high": "ours, high",
               "protein_100g": "Kyrgyz table", "difference_%": "difference, %", "inside_range": "inside our range",
               "exchange_g_cautious": "exchange, cautious, g", "exchange_g_mid": "exchange, middle, g",
               "exchange_g_protein_x50": "exchange, protein × 50, g"}
MANTI_HEADINGS = {"variant": "variant", "our_water_%": "water, %", "phe_mg_100g": "Phe, mg per 100 g",
                  "protein_g_100g": "Protein, g per 100 g"}


def show_table(table, headings):
    """A table with headings people can read instead of the column names of the file."""
    st.dataframe(table[list(headings)].rename(columns={name: t(words) for name, words in headings.items()}), hide_index=True)


def read(name):
    """Read one evaluation file."""
    return pd.read_csv(f"output/evaluation_{name}.csv")


def show_summary():
    """The results a reader needs first, counted from the files."""
    first, second, kg, manti = (read(name) for name in ["pairs", "pairs_second", "kg", "manti"])
    lab = pd.read_csv("data/measured.csv").set_index("item").loc["manti_kayseri_raw", "phe_mg_100g"]
    of = t("{a} of {b}")
    show_stats([
        (t("{n:.0f} mg").format(n=lab), t("is the only laboratory value for a whole dish (raw manti). Ours is lower: "
                                          "{low:.0f}–{high:.0f} mg. So our cautious end is not a guarantee.").format(
                                              low=manti["phe_mg_100g"].min(), high=manti["phe_mg_100g"].max())),
        (of.format(a=kg["inside_range"].sum(), b=len(kg)), t("dishes of the Kyrgyz food table fall inside our protein range")),
        (of.format(a=first["inside_range"].sum(), b=len(first)), t("cooked foods whose protein we predicted from the raw food within our range, first set")),
        (of.format(a=second["inside_range"].sum(), b=len(second)), t("the same for the second set, after we added vegetable weight loss"))])


def show_kg_chart(kg):
    """Our protein range for six dishes against the figure of the Kyrgyz table."""
    colours = {t("inside our range"): "#4C7420", t("outside"): "#A8481F"}
    kg = kg.assign(answer=kg["inside_range"].map({True: t("inside our range"), False: t("outside")}))
    base = alt.Chart(kg, height=alt.Step(36)).encode(y=alt.Y("Dish:N", sort=list(kg["Dish"]), title=None), tooltip=[
        alt.Tooltip("Dish", title=t("dish")), alt.Tooltip("protein_low", title=t("ours, low")),
        alt.Tooltip("protein_high", title=t("ours, high")), alt.Tooltip("protein_100g", title=t("Kyrgyz table"))])
    bars = base.mark_bar(height=12, cornerRadius=4, color="#E0A526").encode(
        x=alt.X("protein_low:Q", title=t("g of protein per 100 g")), x2="protein_high:Q")
    points = base.mark_point(filled=True, size=130, opacity=1, stroke="#FFFFFF", strokeWidth=2).encode(
        x="protein_100g:Q",
        shape=alt.Shape("answer:N", legend=None, scale=alt.Scale(domain=list(colours), range=["circle", "diamond"])),
        color=alt.Color("answer:N", legend=None, scale=alt.Scale(domain=list(colours), range=list(colours.values()))))
    show_keys(colours)
    show_chart_wide(bars + points)
    st.caption(t("Bar: our range. Mark: the figure in the Kyrgyz table of 2022, which is calculated too, not measured."))


def show_doubt(names):
    """Which of the three sources of doubt makes the range wide, and what a laboratory should measure first."""
    table = read("uncertainty")
    table["dish"] = table["dish"].map(names)
    st.caption(t("Width of the range, mg Phe per 100 g, when only one thing changes."))
    words = {"recipes": t("which recipe"), "usda_rows": t("which USDA row"), "kitchen": t("kitchen weight loss")}
    colours = dict(zip(words.values(), ["#A8481F", "#E0A526", "#4C7420"]))
    long = table.rename(columns=words).melt("dish", list(words.values()), "source", "width")
    still_bars(long, "dish", "width", t("mg Phe per 100 g"), "source", colours)
    first = ", ".join(t("{dish} ({ratio} times)").format(dish=row.dish, ratio=tenths(row.high_to_low))
                      for row in table.head(3).itertuples())
    st.write(t("A laboratory should measure these first, their upper value is furthest from the lower one: {first}.").format(first=first))


def show_evaluation(dish_names):
    """The whole tab."""
    names = dict(zip(dish_names["dish"], dish_names["ru" if is_russian() else "en"]))
    st.write(t("What we could check, what each check really tests, and what came out. "
               "No Central Asian dish has been measured in a laboratory for this project."))
    show_summary()
    kg = read("kg")
    kg.insert(0, "Dish", kg.pop("dish").map(names))
    with panel("kg"):
        st.subheader(t("Protein: our range and the Kyrgyz table"))
        show_kg_chart(kg)
    with st.expander(t("Every check, with its weak side")):
        for name, tests, result in read("checks").itertuples(index=False):
            st.markdown(f"**{translate_check(name)}**  \n{translate_check(result)}")
            st.caption(t("What it tests: {tests}").format(tests=translate_check(tests)))
    with st.expander(t("Numbers behind these checks")):
        st.markdown(t("**The Kyrgyz table in numbers**"))
        show_table(kg, KG_HEADINGS)
        st.caption(t("Protein in g per 100 g. “Kyrgyz table” is their value ([source](https://ndownloader.figshare.com/files/36169554), "
                   "CC BY 4.0, pages 67–68). The last column is one multiplication, protein × 50, in grams per "
                   "exchange. It cannot show the share of each ingredient, a child's version or a range."))
        st.markdown(t("**Raw Kayseri manti**"))
        show_table(read("manti"), MANTI_HEADINGS)
    with st.expander(t("Where the doubt comes from")):
        show_doubt(names)
