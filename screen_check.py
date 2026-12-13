"""Tab "Check a number": two fields and an answer."""
import streamlit as st

from check_number import judge_number
from texts import t

EXAMPLE_PAGE = "https://health-diet.ru/table_calorie_users/603669/"


def show_check_number(factors):
    """The whole tab."""
    lowest = factors.loc["phe_per_protein", "low"]
    highest = factors.loc["phe_per_protein", "high"]
    st.write(t("Found a phenylalanine (Phe) figure on a website? Compare it with the protein on the same page."))
    st.markdown(t("Try 4 and 9: a [baursak page]({link}) gives 4 mg of Phe next to 9 g of protein. "
                  "We opened 8 calculator pages with Central Asian dishes, and 3 of them fail this check."
                  ).format(link=EXAMPLE_PAGE))
    phe = st.number_input(t("Phe, mg per 100 g"), 0.0, 5000.0, None, 1.0, placeholder=t("for example 4"), key="phe")
    protein = st.number_input(t("Protein, g per 100 g"), 0.0, 100.0, None, 0.1, placeholder=t("for example 9"), key="protein")
    if phe is None or protein is None:
        st.caption(t("Enter both numbers."))
        return
    answer = judge_number(phe, protein, lowest, highest)
    if answer == "too_little_protein":
        st.info(t("Too little protein to check this way (under 1 g per 100 g)."))
        return
    if protein > 0:
        st.write(t("That is {ratio:.0f} mg of Phe per 1 g of protein.").format(ratio=phe / protein))
    if answer == "outside":
        st.warning(t("⚠ Outside the {low:.0f}–{high:.0f} mg per g range that covers over 97% of foods — "
                     "check before using.").format(low=lowest, high=highest))
    else:
        st.success(t("✓ Consistent with protein — this does not prove it is correct."))
    st.caption(t("Range: [Kim & Boutin 2015](https://doi.org/10.1016/j.jfca.2015.03.001)."))
