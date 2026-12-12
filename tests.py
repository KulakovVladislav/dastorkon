"""Tests for the data checks and the calculation: python tests.py"""
from checks import DataError, check_data, read_text_csv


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


if __name__ == "__main__":
    tests = [value for name, value in list(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
    print(f"OK: {len(tests)} tests")
