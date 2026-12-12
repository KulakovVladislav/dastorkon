"""The calculation: phenylalanine per recipe and per dish, with low / mid / high values."""
import pandas as pd

from checks import check_data, read_text_csv

LEVELS = ["low", "mid", "high"]
# «низ» Phe в 100 г получается при БОЛЬШОМ выходе (больше воды), поэтому выход берём наоборот
YIELD_LEVEL = {"low": "high", "mid": "mid", "high": "low"}
NUMBER_COLUMNS = ["phe_low", "phe_mid", "phe_high", "protein_low", "protein_mid", "protein_high"]


def load_data(recipe_file="recipes.csv"):
    """Read, check and convert the input tables."""
    recipes = read_text_csv("data/" + recipe_file)
    ingredients = read_text_csv("data/ingredients.csv")
    dish_names = read_text_csv("data/dish_names.csv")
    factors = read_text_csv("data/factors.csv")
    check_data(recipes, ingredients, dish_names, factors, recipe_file)
    recipes["grams"] = recipes["grams"].astype(float)
    ingredients[NUMBER_COLUMNS] = ingredients[NUMBER_COLUMNS].astype(float)
    factors = factors.set_index("factor")
    factors[LEVELS] = factors[LEVELS].astype(float)
    return recipes, ingredients, factors, dish_names


def recipe_lines(recipes, ingredients, factors, level):
    """Add eaten grams, Phe, protein and cooked weight to every recipe line."""
    # how="left": ни одна строка рецепта не пропадёт
    lines = pd.merge(recipes, ingredients, on="ingredient", how="left")
    shares = {"": 1.0, "bone": factors.loc["bone", level], "soupset": factors.loc["soupset", level]}
    lines["eaten_g"] = lines["grams"] * lines["part"].map(shares)
    lines["phe_mg"] = lines["eaten_g"] * lines["phe_" + level] / 100
    lines["protein_g"] = lines["eaten_g"] * lines["protein_" + level] / 100
    yields = factors[YIELD_LEVEL[level]]
    lines["cooked_g"] = lines["eaten_g"] * lines["group"].map(yields)
    return lines


def recipe_total(lines):
    """Sum one recipe: whole pot and per 100 g of the cooked dish."""
    phe_mg = lines["phe_mg"].sum()
    protein_g = lines["protein_g"].sum()
    cooked_g = lines["cooked_g"].sum()
    return {
        "phe_mg": phe_mg,
        "protein_g": protein_g,
        "cooked_g": cooked_g,
        "phe_per_100g": phe_mg / cooked_g * 100,
        "protein_per_100g": protein_g / cooked_g * 100,
    }
