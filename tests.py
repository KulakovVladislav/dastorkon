"""Tests for the data checks and the calculation: python tests.py"""
import logging
import re

from check_number import judge_number
from checks import DataError, check_data, read_text_csv
from kitchen_card import my_card_html
from look import readable
from my_pot import add_ingredients, my_pot, odd_weight
from share_chart import phe_shares
from texts import FOODS_RU, RU, keep_together, russian_check
from phe import (child_version, dish_table, exchange_grams, line_table, load_data, recipe_lines, recipe_total,
                 rule_grams, whole_grams)


def load_inputs():
    """Read the real input tables as text."""
    names = ["recipes", "ingredients", "dish_names", "factors"]
    return [read_text_csv(f"data/{name}.csv") for name in names]


def assert_data_error(recipes, ingredients, dish_names, factors, expected_text):
    """The check must stop with a message that contains expected_text."""
    try:
        check_data(recipes, ingredients, dish_names, factors)
    except DataError as error:
        assert expected_text in str(error)
    else:
        raise AssertionError("check_data() accepted bad data")


def test_typo_in_ingredient_stops():
    """A misspelled ingredient must not be dropped silently."""
    recipes, ingredients, dish_names, factors = load_inputs()
    recipes.loc[0, "ingredient"] = "lmab"
    assert_data_error(recipes, ingredients, dish_names, factors, "line 2: unknown ingredient 'lmab'")


def test_comma_in_grams_stops():
    """'1,5' is not a number."""
    recipes, ingredients, dish_names, factors = load_inputs()
    recipes.loc[1, "grams"] = "1,5"
    assert_data_error(recipes, ingredients, dish_names, factors, "line 3: grams")


def test_all_problems_reported_at_once():
    """Three typos give three messages in one error."""
    recipes, ingredients, dish_names, factors = load_inputs()
    recipes.loc[0, "ingredient"] = "lmab"
    recipes.loc[1, "grams"] = "1,5"
    recipes.loc[2, "group"] = "ricee"
    for expected in ["line 2:", "line 3:", "line 4: unknown group 'ricee'"]:
        assert_data_error(recipes, ingredients, dish_names, factors, expected)


def test_school_card_370():
    """One portion of the school plov card, written out by hand from USDA values."""
    # Ожидание: граммы из карты × значение USDA на 100 г / 100.
    # Сверка с расчётом на бумаге ещё впереди.
    expected_phe_mg = (65 * 670 + 54 * 381 + 20 * 61 + 8 * 25 + 3 * 41 + 4 * 0) / 100
    expected_protein_g = (65 * 17.17 + 54 * 7.13 + 20 * 0.93 + 8 * 1.10 + 3 * 0.85 + 4 * 0) / 100
    recipes, ingredients, factors, _ = load_data("school_card_370.csv")
    total = recipe_total(recipe_lines(recipes, ingredients, factors, "mid"))
    assert abs(total["phe_mg"] - expected_phe_mg) <= 0.01 * expected_phe_mg
    assert abs(total["protein_g"] - expected_protein_g) <= 0.01 * expected_protein_g


def test_rice_low_comes_from_card_370():
    """The low rice factor is the card's 200 g minus the other foods, per gram of rice."""
    other_foods_g = 65 * 0.60 + 20 * 0.92 + 8 * 0.83 + 3 + 4
    _, _, factors, _ = load_data()
    assert round((200 - other_foods_g) / 54, 2) == factors.loc["rice", "low"]


def test_dish_ranges_are_ordered():
    """low <= mid <= high for every dish."""
    recipes, ingredients, factors, dish_names = load_data()
    for _, dish in dish_table(recipes, ingredients, factors, dish_names).iterrows():
        assert dish["phe_low"] <= dish["phe_mid"] <= dish["phe_high"]


def test_child_version_keeps_the_family_recipe():
    """Removing meat must not change the original table."""
    recipes, ingredients, factors, _ = load_data()
    lines = recipe_lines(recipes, ingredients, factors, "mid")
    before = lines.copy()
    child = child_version(lines)
    assert lines.equals(before)
    assert "high_protein" not in set(child["kind"])


def test_kefir_and_rice_from_protein_and_usda():
    """100 g of kefir is estimated from protein; 100 g of raw rice is a USDA value."""
    table = read_text_csv("data/ingredients.csv").set_index("ingredient")
    assert [round(float(table.loc["kefir", "phe_" + level])) for level in ["low", "mid", "high"]] == [76, 190, 246]
    assert float(table.loc["rice_dry", "phe_mid"]) == 381


def test_exchange_grams():
    """60 mg per 100 g: one 50 mg exchange is 83 g, a 200 mg limit is 333 g."""
    assert round(exchange_grams(60)) == 83
    assert round(200 / 60 * 100) == 333
    assert exchange_grams(0) is None


def test_my_recipe_matches_dishes_and_drops_meat():
    """Without edits the pot equals the recipe; without meat it has no high-protein lines."""
    recipes, ingredients, factors, _ = load_data()
    plov = recipes[(recipes["dish"] == "plov") & (recipes["variant"] == "P3")]
    totals, _, _ = my_pot(plov, ingredients, factors, False, None, None)
    assert totals["mid"] == recipe_total(recipe_lines(plov, ingredients, factors, "mid"))
    child, lines, _ = my_pot(plov, ingredients, factors, True, None, None)
    assert "high_protein" not in set(lines["kind"])
    assert child["mid"]["phe_per_100g"] < totals["mid"]["phe_per_100g"]


def test_added_ingredient_counts():
    """An ingredient added by the family raises Phe and gets its usual cooking group."""
    recipes, ingredients, factors, _ = load_data()
    plov = recipes[(recipes["dish"] == "plov") & (recipes["variant"] == "P3")]
    more = add_ingredients(plov, {"beef": 300.0, "chickpea_dry": 100.0}, recipes)
    assert list(more["group"].tail(2)) == ["meat", "pulses_dry"]
    before, _, _ = my_pot(plov, ingredients, factors, False, None, None)
    after, _, _ = my_pot(more, ingredients, factors, False, None, None)
    assert after["mid"]["phe_mg"] > before["mid"]["phe_mg"]


def test_clinic_rule():
    """10 g of protein per 100 g is 500 mg of Phe, so one exchange is 10 g."""
    assert rule_grams(10) == 10


def test_pot_weight_changes_both_numbers():
    """A weighed pot replaces our weight in the Phe figure and in the protein rule."""
    recipes, ingredients, factors, _ = load_data()
    plov = recipes[(recipes["dish"] == "plov") & (recipes["variant"] == "P3")]
    totals, _, _ = my_pot(plov, ingredients, factors, False, None, 2000)
    assert totals["high"]["phe_per_100g"] == totals["high"]["phe_mg"] / 2000 * 100
    assert totals["high"]["protein_per_100g"] == totals["high"]["protein_g"] / 2000 * 100


def test_child_version_has_the_protein_rule_too():
    """Every dish with a child's version also has its protein, never above the family dish."""
    table = dish_table(*load_data())
    with_child = table[table["child_phe_high"].notna()]
    assert with_child["child_protein_high"].notna().all()
    assert (with_child["child_protein_high"] <= with_child["protein_high"]).all()


def test_low_protein_flour_lowers_phe():
    """Flour with 0.5 g protein has far less Phe than ordinary flour."""
    recipes, ingredients, factors, _ = load_data()
    manty = recipes[(recipes["dish"] == "manty") & (recipes["variant"] == "M1")]
    ordinary, _, _ = my_pot(manty, ingredients, factors, True, None, None)
    special, _, _ = my_pot(manty, ingredients, factors, True, 0.5, None)
    assert special["high"]["phe_mg"] < ordinary["high"]["phe_mg"] / 3


def test_check_a_number():
    """A web page value with 4 mg Phe and 9 g protein must raise a warning."""
    assert judge_number(4, 9, 20, 65) == "outside"
    assert judge_number(370, 9.4, 20, 65) == "consistent"
    assert judge_number(10, 0.5, 20, 65) == "too_little_protein"
    assert judge_number(5, 0, 20, 65) == "outside"


def test_cautious_grams_round_down():
    """12.8 g per exchange must be shown as 12: 13 g would hold more than 50 mg."""
    assert whole_grams(12.766) == 12
    assert whole_grams(11.0) == 11


def test_readable_names():
    """Screen names have no underscores."""
    assert readable("rice_dry") == "rice, dry"
    assert readable("fat_tail") == "fat tail"
    assert readable("beef_ground_lean") == "beef, ground, lean"


def test_russian_is_complete():
    """Every ingredient has a Russian name; every translation keeps the {places} for numbers."""
    for name in read_text_csv("data/ingredients.csv")["ingredient"]:
        assert name in FOODS_RU, name
    for english, russian in RU.items():
        assert sorted(re.findall(r"{\w+", english)) == sorted(re.findall(r"{\w+", russian)), english


def test_checks_are_translated():
    """Every line of the Evaluation list has a Russian phrase and keeps all its numbers."""
    for row in read_text_csv("output/evaluation_checks.csv").itertuples(index=False):
        for text in row:
            text = text.lstrip("﻿")
            assert russian_check(text) != text and "#" not in russian_check(text), text


def test_phe_shares_add_to_100():
    """The bars on the Dishes tab add up to 100 % for every dish."""
    recipes, ingredients, factors, _ = load_data()
    lines = line_table(recipes, ingredients, factors)
    for _, dish_lines in lines.groupby("dish"):
        assert phe_shares(dish_lines).sum() == 100


def test_second_cuisine_uses_the_same_calculation():
    """The Latin American recipes pass the checks and get ordered ranges."""
    recipes, ingredients, factors, dish_names = load_data("recipes_latam.csv", "dish_names_latam.csv")
    table = dish_table(recipes, ingredients, factors, dish_names)
    assert len(table) == 3
    assert (table["phe_low"] <= table["phe_mid"]).all() and (table["phe_mid"] <= table["phe_high"]).all()


def test_own_card_shows_the_family_numbers():
    """The page for the dietitian carries the grams, the portion and both ways to count."""
    level = {"phe_per_100g": 200, "protein_per_100g": 5}
    card = my_card_html([("рис, сухой", 600)], {"low": level, "mid": level, "high": level}, (None, None, 150, 300), True, "2026-12-13")
    card = card.replace("\u00a0", " ").replace("\u2060", "")  # неразрывные знаки поиску не мешают
    for words in ["рис, сухой: 600 г", "Порция 150 г: <b>300–300 мг", "≈ <b>25 г", "≈ <b>20 г", "до 100% лимита", "без мяса"]:
        assert words in card, words


def test_pot_weighed_with_the_food_is_noticed():
    """A heavy pot on the scale makes the food look safer than it is, so the app must say something."""
    assert odd_weight(6000, 3200)
    assert odd_weight(100, 3200)
    assert not odd_weight(3500, 3200)


def test_lines_do_not_break_inside_a_number():
    """A number stays on one line with its unit and its range."""
    assert keep_together("11–23 g of plov") == "11\u2060–\u206023\u00a0g of plov"


if __name__ == "__main__":
    logging.disable(logging.WARNING)  # без сайта Streamlit предупреждает, что нет выбранного языка
    tests = [value for name, value in list(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
    print(f"OK: {len(tests)} tests")
