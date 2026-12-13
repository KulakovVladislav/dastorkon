"""Tab "Check a number": two fields and an answer."""
import streamlit as st

from check_number import judge_number
from look import panel
from texts import t, tenths

EXAMPLE_PAGE = "https://health-diet.ru/table_calorie_users/603669/"
SCALE_END = 100  # правый край шкалы, мг Phe на 1 г белка


def show_scale(ratio, lowest, highest):
    """The usual range as a green band, the checked number as a black mark."""
    mark = min(ratio / SCALE_END, 1)  # всё, что больше края шкалы, ставим на край
    st.markdown(f"<div class='scale'><i style='left:{lowest / SCALE_END:.0%};width:{(highest - lowest) / SCALE_END:.0%}'></i>"
                f"<span style='left:{lowest / SCALE_END:.0%}'>{lowest:.0f}</span>"
                f"<span style='left:{highest / SCALE_END:.0%}'>{highest:.0f}</span>"
                f"<b style='left:{mark:.1%}'></b></div>", unsafe_allow_html=True)


def show_check_number(factors):
    """The whole tab."""
    lowest = factors.loc["phe_per_protein", "low"]
    highest = factors.loc["phe_per_protein", "high"]
    left, right = st.columns(2)
    with left, panel("question"):
        st.subheader(t("Can you trust a number from the internet?"))
        st.markdown(t("Protein is made of amino acids, and phenylalanine (Phe) is one of them. So the two figures must fit "
                      "each other. Type both from the same page."))
        phe = st.number_input(t("Phe, mg per 100 g"), 0.0, 5000.0, 4.0, 1.0, "%g", key="phe")
        protein = st.number_input(t("Protein, g per 100 g"), 0.0, 100.0, 9.0, 0.1, "%g", key="protein")
        st.caption(t("4 and 9 come from a real [baursak page]({link}). We opened 8 calculator pages with Central Asian "
                     "dishes, and 3 of them fail this check.").format(link=EXAMPLE_PAGE))
    with right, panel("verdict"):
        show_verdict(phe, protein, lowest, highest)


def show_verdict(phe, protein, lowest, highest):
    """The answer in words and on the scale."""
    if phe is None or protein is None:
        st.info(t("Enter both numbers."))
        return
    answer = judge_number(phe, protein, lowest, highest)
    if answer == "too_little_protein":
        st.info(t("Too little protein to check this way (under 1 g per 100 g)."))
        return
    if protein > 0:
        ratio = phe / protein
        st.markdown(f"<div class='big-number plain'>{t('{n} mg').format(n=tenths(ratio))}</div><div class='under'>"
                    f"{t('of Phe per 1 g of protein')}</div>", unsafe_allow_html=True)
        show_scale(ratio, lowest, highest)
    if answer == "outside":
        st.warning(t("⚠ Outside the {low:.0f}–{high:.0f} mg per g range that covers over 97% of foods — "
                     "check before using.").format(low=lowest, high=highest))
    else:
        st.success(t("✓ Consistent with protein — this does not prove it is correct."))
    st.caption(t("Range: [Kim & Boutin 2015](https://doi.org/10.1016/j.jfca.2015.03.001)."))
