"""Dastorkon web app: streamlit run app.py. It shows results; the calculation lives in phe.py."""
import os

import pandas as pd
import streamlit as st

from checks import DataError
from look import add_style
from phe import load_data as load_inputs
from screen_check import show_check_number
from screen_data import show_data
from screen_dishes import show_dishes
from screen_evaluation import show_evaluation
from screen_my_recipe import show_my_recipe
from texts import ask_language, choose, t

REPO = "https://github.com/KulakovVladislav/dastorkon"
LIMIT_PAGE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC5639803/"  # 200–500 мг в день: van Wegberg 2017
PLATE_G = 200  # порция плова по школьной карте № 370


@st.cache_data
def load_data():
    """Read the ready tables once."""
    dishes = pd.read_csv("output/dastorkon_phe_table.csv")
    lines = pd.read_csv("output/dastorkon_lines.csv", keep_default_na=False)
    latam = (pd.read_csv("output/latam_phe_table.csv"),
             pd.read_csv("output/latam_lines.csv", keep_default_na=False))
    return dishes, lines, load_inputs(), latam


def show_sidebar():
    """Short facts about the project."""
    with st.sidebar:
        st.write(t("Phenylalanine in Central Asian home dishes, from public recipes and USDA data."))
        st.caption(t("USDA SR Legacy snapshot: April 2018 release."))
        st.markdown(f"[{t('Code and data')}]({REPO})")
        st.caption("IndiBros, Bishkek · #BlindSpot2026")


def show_cuisine(dishes, lines, latam):
    """The Cuisine switch above the Dishes tab."""
    cuisine = choose(st.radio, "Cuisine", ["Central Asia", "Latin America"], "cuisine", "Central Asia",
                     horizontal=True, label_visibility="collapsed", format_func=t)
    if cuisine == "Central Asia":
        show_dishes(dishes, lines, "dastorkon_phe_table.csv", True)
    else:
        st.info(t("Method test, {n} dishes: the same formulas on other recipes. Recipes not reviewed. "
                  "Our checks cover Central Asian dishes only.").format(n=len(latam[0])))
        show_dishes(latam[0], latam[1], "latam_phe_table.csv", False)


def show_stakes(dishes):
    """Why it matters: one plate of plov against the whole day."""
    plov = dishes.set_index("dish").loc["plov"]
    low, high = (plov[column] * PLATE_G / 100 for column in ["phe_low", "phe_high"])
    st.markdown(t("A child with classic PKU usually tolerates only [200–500 mg]({link}) of phenylalanine (Phe) **a day**. "
                  "One {plate} g plate of plov holds **{low:.0f}–{high:.0f} mg**, by our calculation. "
                  "See how many grams of a home dish hold 50 mg (one *exchange*), and what changes without meat.").format(
                      link=LIMIT_PAGE, plate=PLATE_G, low=low, high=high))


def main():
    """Page header and tabs."""
    st.set_page_config(page_title="Dastorkon", layout="centered", initial_sidebar_state="collapsed")
    add_style()
    ask_language()
    show_sidebar()
    st.title("Dastorkon")
    st.subheader(t("After a PKU diagnosis: what's for dinner?"))
    if not os.path.exists("output/dastorkon_phe_table.csv"):
        st.error("Data files not found. Run python phe.py first.")
        st.stop()
    try:
        dishes, lines, inputs, latam = load_data()
    except DataError as error:
        st.error(f"Data problem:\n\n{error}")
        st.stop()
    show_stakes(dishes)
    st.markdown(t("**Not medical advice. Portions are agreed with your dietitian.**"))
    dishes_tab, my_tab, check_tab, evaluation_tab, data_tab = st.tabs(
        [t(name) for name in ["Dishes", "My recipe", "Check a number", "Evaluation", "Data & method"]])
    with dishes_tab:
        show_cuisine(dishes, lines, latam)
    with my_tab:
        show_my_recipe(*inputs)
    with check_tab:
        show_check_number(inputs[2])
    with evaluation_tab:
        show_evaluation(inputs[3])
    with data_tab:
        show_data(lines, inputs[1], inputs[2])


main()
