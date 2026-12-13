"""Dastorkon web app: streamlit run app.py. It shows results; the calculation lives in phe.py."""
import os

import pandas as pd
import streamlit as st

from checks import DataError
from look import PLATE_G, add_style
from phe import load_data as load_inputs
from screen_check import show_check_number
from screen_data import show_data
from screen_dishes import show_dishes
from screen_evaluation import show_evaluation
from screen_my_recipe import show_my_recipe
from texts import ask_language, choose, t

REPO = "https://github.com/KulakovVladislav/dastorkon"
DETAILS = REPO + "/blob/main/docs/details.md"
NEWS_PAGE = "https://24.kg/english/281449_Kyrgyzstan_starts_conducting_neonatal_screening_for_phenylketonuria_/"
LIMIT_PAGE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC5639803/"  # 200–500 мг в день: van Wegberg 2017


@st.cache_data
def load_data():
    """Read the ready tables once."""
    dishes = pd.read_csv("output/dastorkon_phe_table.csv")
    lines = pd.read_csv("output/dastorkon_lines.csv", keep_default_na=False)
    latam = (pd.read_csv("output/latam_phe_table.csv"),
             pd.read_csv("output/latam_lines.csv", keep_default_na=False))
    return dishes, lines, load_inputs(), latam


def show_cuisine(dishes, lines, latam):
    """The Cuisine switch above the Dishes tab."""
    cuisine = choose(st.segmented_control, "Cuisine", ["Central Asia", "Latin America"], "cuisine", "Central Asia",
                     required=True, label_visibility="collapsed", format_func=t)
    if cuisine == "Central Asia":
        show_dishes(dishes, lines, "dastorkon_phe_table.csv", True)
    else:
        st.write(t("Method test, {n} dishes: the same formulas on other recipes. Recipes not reviewed. "
                   "Our checks cover Central Asian dishes only.").format(n=len(latam[0])))
        show_dishes(latam[0], latam[1], "latam_phe_table.csv", False)


def day_bar(name, low, high, colour, end):
    """One bar from low to high on a scale from 0 to end."""
    return (f"<div>{name}<b>{low:.0f}–{high:.0f} {t('mg')}</b><div class='track'><i style='left:{low / end:.1%};"
            f"width:{(high - low) / end:.1%};background:{colour}'></i></div></div>")


def show_top(dishes):
    """The header: the question, and one plate of plov against the whole day."""
    plov = dishes.set_index("dish").loc["plov"]
    low, high = (plov[column] * PLATE_G / 100 for column in ["phe_low", "phe_high"])
    words, bars = st.columns([3, 2], gap="large", vertical_alignment="center")
    with words:
        question = t("After a PKU diagnosis: what's for dinner?")
        lead = t("A child with PKU has to count phenylalanine (Phe), which is in almost all protein. Pick a home dish "
                 "and see how many grams hold 50 mg, and what changes when you cook it without meat.")
        warning = t("Not medical advice. Portions are agreed with your dietitian.")
        news = t("<b>After the headlines.</b> In 2023 <a href='{link}'>the news reported</a> that Kyrgyzstan had begun "
                 "testing newborns for PKU. A test does not tell a family what to cook.").format(link=NEWS_PAGE)
        st.markdown(f"<h1 class='question'>{question}</h1><p class='lead'>{news}</p><p class='lead about'>{lead}</p>"
                    f"<p class='lead'><b>{warning}</b></p>", unsafe_allow_html=True)
    with bars:
        limit = t("Daily limit, classic PKU")
        plate_name = t("One {n} g plate of plov").format(n=PLATE_G)
        st.markdown("<div class='day'>" + day_bar(limit, 200, 500, "#FBF3E4", high) + day_bar(plate_name, low, high, "#E0A526", high)
                    + f"<div class='small'>{t('Usual limit: <a href={link}>European guidelines, 2017</a>. <span class=together>Plov: our calculation.</span>').format(link=LIMIT_PAGE)}</div></div>",
                    unsafe_allow_html=True)


def show_reasons(dishes):
    """Four short answers for a reader who wants to know why this page exists and how far to trust it."""
    answers = [
        (t("Why it matters"),
         t("Too much Phe in childhood costs IQ points. We estimate 1,500–4,800 children with PKU in Central Asia, if all "
           "were diagnosed. Kazakhstan registers 227."), "#the-maths", t("The maths and sources")),
        (t("Who else works on it"),
         t("PKU diaries and calculators exist, some in Russian. After 125 logged searches we found no figure for plov, "
           "lagman or manty that a dietitian can check."), "#2-neglectedness--what-exists-and-what-is-missing",
         t("Tools and search log")),
        (t("How it works"),
         t("{recipes} public recipes of {dishes} dishes, multiplied line by line by open USDA data. The same formulas "
           "also ran on three Latin American dishes.").format(recipes=dishes["n_recipes"].sum(), dishes=len(dishes)),
         "#4-does-it-work", t("How we checked it")),
        (t("What it can't do yet"),
         t("The figures are calculated, not measured. No dietitian and no family has used it yet. The one laboratory value "
           "we have for a whole dish is above our range."), "#5-honesty--what-it-cant-do-yet", t("All limits"))]
    tiles = "".join(f"<div><h3>{question}</h3>{answer} <a href='{DETAILS}{place}'>{link}</a></div>"
                    for question, answer, place, link in answers)
    st.markdown(f"<div class='stats reasons'>{tiles}</div>", unsafe_allow_html=True)


def show_foot():
    """Short facts about the project."""
    st.markdown(f"<div class='foot'>{t('Phenylalanine in Central Asian home dishes, from public recipes and USDA data.')} "
                f"<a href='{REPO}'>{t('Code and data')}</a> · IndiBros, Bishkek · #BlindSpot2026</div>", unsafe_allow_html=True)


def main():
    """Page header and tabs."""
    st.set_page_config(page_title="Dastorkon", layout="wide")
    add_style()
    hero = st.container(key="hero")
    with hero:
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            brand = st.empty()  # надпись зависит от языка, поэтому заполняем её после переключателя
            ask_language()
        brand.markdown(f"<div class='brand'>Dastorkon <span>{t('the cloth a family eats around')}</span></div>",
                       unsafe_allow_html=True)
    if not os.path.exists("output/dastorkon_phe_table.csv"):
        st.error("Data files not found. Run python phe.py first.")
        st.stop()
    try:
        dishes, lines, inputs, latam = load_data()
    except DataError as error:
        st.error(f"Data problem:\n\n{error}")
        st.stop()
    with hero:
        show_top(dishes)
    dishes_tab, my_tab, check_tab, evaluation_tab, data_tab = st.tabs(
        [t(name) for name in ["Dishes", "My recipe", "Check a number", "Evaluation", "Data & method"]])
    with dishes_tab:
        show_cuisine(dishes, lines, latam)
        show_reasons(dishes)
    with my_tab:
        show_my_recipe(*inputs)
    with check_tab:
        show_check_number(inputs[2])
    with evaluation_tab:
        show_evaluation(inputs[3])
    with data_tab:
        show_data(lines, inputs[1], inputs[2])
    show_foot()


main()
