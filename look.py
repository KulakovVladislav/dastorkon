"""Looks only: a little CSS, the answer card and the source line."""
import streamlit as st

CSS = """
<style>
.big-number { font-size: 2.8rem; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; }
.muted { color: #5E5A52; font-size: 0.85rem; }
</style>
"""


def add_style():
    """Add the CSS once per page."""
    st.markdown(CSS, unsafe_allow_html=True)


def answer_card(heading, value, notes):
    """A bordered card: heading, one big answer, small notes under it."""
    with st.container(border=True):
        st.markdown(f"**{heading}**")
        st.markdown(f"<div class='big-number'>{value}</div>", unsafe_allow_html=True)
        for note in notes:
            st.markdown(f"<div class='muted'>{note}</div>", unsafe_allow_html=True)


def source_line(n_recipes):
    """Say where the numbers come from."""
    st.caption(f"Source: [USDA FoodData Central SR Legacy](https://fdc.nal.usda.gov/) (CC0, April 2018 release) · "
               f"{n_recipes} public recipes, linked line by line below · all values calculated, not measured.")
