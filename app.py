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

REPO = "https://github.com/KulakovVladislav/dastorkon"


@st.cache_data
def load_data():
    """Read the ready tables once."""
    dishes = pd.read_csv("output/dastorkon_phe_table.csv")
    lines = pd.read_csv("output/dastorkon_lines.csv", keep_default_na=False)
    return dishes, lines, load_inputs()


def show_sidebar():
    """Short facts about the project."""
    with st.sidebar:
        st.write("Phenylalanine in Central Asian home dishes, from public recipes and USDA data.")
        st.caption("USDA SR Legacy snapshot: April 2018 release.")
        st.markdown(f"[Code and data]({REPO})")
        st.caption("IndiBros, Bishkek · #BlindSpot2026")


def main():
    """Page header and tabs."""
    st.set_page_config(page_title="Dastorkon", layout="centered", initial_sidebar_state="collapsed")
    add_style()
    show_sidebar()
    st.title("Dastorkon")
    st.subheader("After a PKU diagnosis: what's for dinner?")
    st.write("How much of a home dish fits one 50 mg phenylalanine (Phe) exchange — calculated from "
             "public recipes and USDA data, with every source shown.")
    st.markdown("**Not medical advice. Portions are agreed with your dietitian.**")
    if not os.path.exists("output/dastorkon_phe_table.csv"):
        st.error("Data files not found. Run python phe.py first.")
        st.stop()
    try:
        dishes, lines, inputs = load_data()
    except DataError as error:
        st.error(f"Data problem:\n\n{error}")
        st.stop()
    dishes_tab, my_tab, check_tab, evaluation_tab, data_tab = st.tabs(
        ["Dishes", "My recipe", "Check a number", "Evaluation", "Data & method"])
    with dishes_tab:
        show_dishes(dishes, lines)
    with my_tab:
        show_my_recipe(*inputs)
    with check_tab:
        show_check_number(inputs[2])
    with evaluation_tab:
        show_evaluation(inputs[3])
    with data_tab:
        show_data(lines, inputs[1], inputs[2])


main()
