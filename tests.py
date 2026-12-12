"""Tests for the data checks and the calculation: python tests.py"""
from checks import DataError, check_data, read_text_csv
from phe import load_data, recipe_lines, recipe_total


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
    other_foods_g = 65 * 0.60 + 20 + 8 + 3 + 4
    _, _, factors, _ = load_data()
    assert round((200 - other_foods_g) / 54, 2) == factors.loc["rice", "low"]


if __name__ == "__main__":
    tests = [value for name, value in list(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
    print(f"OK: {len(tests)} tests")
