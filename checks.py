"""Data checks: stop loudly instead of changing a number silently."""
import pandas as pd

GROUPS = ["meat", "rice", "pasta_dry", "pulses_dry", "soup", "fried_dough", "baked_dough",
          "onion_fried", "carrot_stewed", "potato_fried", "other"]
PARTS = ["", "bone", "soupset"]
KINDS = ["high_protein", "flour", "broth", "other"]


class DataError(Exception):
    """A problem in our data files."""


def read_text_csv(path):
    """Read a CSV keeping every cell as text, so a typo stays visible."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")


def is_number(text):
    """Tell whether the text can be read as a number."""
    try:
        float(text)
    except ValueError:
        return False
    return True


def find_recipe_problems(recipes, ingredients, dish_names, file_name):
    """Yield every problem found in recipe lines, with the CSV line number."""
    known = set(ingredients["ingredient"])
    dishes = set(dish_names["dish"])
    for index, row in recipes.iterrows():
        where = f"{file_name}, line {index + 2}:"  # строка файла = индекс + 2 (есть заголовок)
        if row["ingredient"] not in known:
            yield f"{where} unknown ingredient '{row['ingredient']}'"
        if row["group"] not in GROUPS:
            yield f"{where} unknown group '{row['group']}'"
        if row["part"] not in PARTS:
            yield f"{where} unknown part '{row['part']}'"
        if row["dish"] not in dishes:
            yield f"{where} dish '{row['dish']}' is not in dish_names.csv"
        if not is_number(row["grams"]) or not 0 < float(row["grams"]) <= 5000:
            yield f"{where} grams must be a number from 0 to 5000, got '{row['grams']}'"
        if not row["source_url"]:
            yield f"{where} empty source_url"


def find_variant_problems(recipes, file_name):
    """Yield recipes whose lines disagree on the source page or the number of servings."""
    for (dish, variant), lines in recipes.groupby(["dish", "variant"]):
        for column in ["source_url", "servings"]:
            if lines[column].nunique() > 1:
                yield f"{file_name}: recipe {dish} {variant} has different values of {column}"


def find_ingredient_problems(ingredients):
    """Yield problems in the ingredient table."""
    for index, row in ingredients.iterrows():
        if row["kind"] not in KINDS:
            yield f"ingredients.csv, line {index + 2}: unknown kind '{row['kind']}'"
    for name in ingredients["ingredient"][ingredients["ingredient"].duplicated()]:
        yield f"ingredients.csv: '{name}' is listed twice"


def find_factor_problems(factors):
    """Yield kitchen factors that are not numbers or are out of order."""
    for index, row in factors.iterrows():
        values = [row["low"], row["mid"], row["high"]]
        if not all(is_number(value) for value in values):
            yield f"factors.csv, line {index + 2}: not a number in '{row['factor']}'"
        elif not 0 < float(values[0]) <= float(values[1]) <= float(values[2]):
            yield f"factors.csv, line {index + 2}: need 0 < low <= mid <= high in '{row['factor']}'"
    for name in GROUPS + ["bone", "soupset", "phe_per_protein"]:
        if name not in set(factors["factor"]):
            yield f"factors.csv: no line for '{name}'"


def find_problems(recipes, ingredients, dish_names, factors, file_name="recipes.csv"):
    """Yield all problems at once, not only the first one."""
    yield from find_recipe_problems(recipes, ingredients, dish_names, file_name)
    yield from find_variant_problems(recipes, file_name)
    yield from find_ingredient_problems(ingredients)
    yield from find_factor_problems(factors)


def check_data(recipes, ingredients, dish_names, factors, file_name="recipes.csv"):
    """Raise DataError listing every problem."""
    problems = list(find_problems(recipes, ingredients, dish_names, factors, file_name))
    if problems:
        raise DataError("\n".join(problems))


def main():
    """Check the real data files."""
    ingredients = read_text_csv("data/ingredients.csv")
    factors = read_text_csv("data/factors.csv")
    files = [("recipes.csv", "dish_names.csv"), ("school_card_370.csv", "dish_names.csv"),
             ("recipes_latam.csv", "dish_names_latam.csv")]
    for name, names_file in files:
        dish_names = read_text_csv("data/" + names_file)
        recipes = read_text_csv("data/" + name)
        check_data(recipes, ingredients, dish_names, factors, name)
        print(f"data OK: {name}: {len(recipes)} recipe lines, {recipes['dish'].nunique()} dishes")


if __name__ == "__main__":
    main()
