"""The calculation: phenylalanine per recipe and per dish, with low / mid / high values."""
import math
import os

import pandas as pd

from checks import check_data, read_text_csv

LEVELS = ["low", "mid", "high"]
# «низ» Phe в 100 г получается при БОЛЬШОМ выходе (больше воды), поэтому выход берём наоборот
YIELD_LEVEL = {"low": "high", "mid": "mid", "high": "low"}
CLINIC_RULE = 50  # мг Phe на 1 г белка: PKU dietary handbook, PMC7329487
NUMBER_COLUMNS = ["phe_low", "phe_mid", "phe_high", "protein_low", "protein_mid", "protein_high"]


def load_data(recipe_file="recipes.csv", names_file="dish_names.csv"):
    """Read, check and convert the input tables."""
    recipes = read_text_csv("data/" + recipe_file)
    ingredients = read_text_csv("data/ingredients.csv")
    dish_names = read_text_csv("data/" + names_file)
    factors = read_text_csv("data/factors.csv")
    check_data(recipes, ingredients, dish_names, factors, recipe_file)
    recipes["grams"] = recipes["grams"].astype(float)
    ingredients[NUMBER_COLUMNS] = ingredients[NUMBER_COLUMNS].astype(float)
    factors = factors.set_index("factor")
    factors[LEVELS] = factors[LEVELS].astype(float)
    return recipes, ingredients, factors, dish_names


def recipe_lines(recipes, ingredients, factors, level, kitchen_level=None):
    """Add eaten grams, Phe, protein and cooked weight to every recipe line."""
    # kitchen_level нужен только в evaluate.py: менять кухню отдельно от продуктов
    kitchen_level = kitchen_level or level
    # how="left": ни одна строка рецепта не пропадёт
    lines = pd.merge(recipes, ingredients, on="ingredient", how="left")
    shares = {"": 1.0, "bone": factors.loc["bone", kitchen_level], "soupset": factors.loc["soupset", kitchen_level]}
    lines["eaten_g"] = lines["grams"] * lines["part"].map(shares)
    lines["phe_mg"] = lines["eaten_g"] * lines["phe_" + level] / 100
    lines["protein_g"] = lines["eaten_g"] * lines["protein_" + level] / 100
    yields = factors[YIELD_LEVEL[kitchen_level]]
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


def exchange_grams(phe_per_100g):
    """Grams of cooked food that hold one exchange (50 mg Phe)."""
    if phe_per_100g == 0:
        return None
    return 50 / phe_per_100g * 100


def rule_grams(protein_per_100g):
    """Grams per exchange by the rule of clinics: 1 g of protein counts as 50 mg of Phe."""
    return exchange_grams(protein_per_100g * CLINIC_RULE)


def whole_grams(grams):
    """Grams for the screen, always rounded DOWN: 12.8 g shown as 13 would be more than one exchange."""
    return math.floor(grams)


def child_version(lines):
    """The same recipe cooked separately without meat, egg, cheese, pulses; broth counted as water."""
    lines = lines.copy()  # копия: таблицу семейного рецепта менять нельзя
    lines = lines[lines["kind"] != "high_protein"]
    lines.loc[lines["kind"] == "broth", ["phe_mg", "protein_g"]] = 0.0
    return lines


def removed_share(lines):
    """Share of the raw mass that the child's version takes out."""
    removed = lines.loc[lines["kind"] == "high_protein", "grams"].sum()
    return removed / lines["grams"].sum()


def variant_table(recipes, ingredients, factors):
    """One row per recipe: family and child's values at every level."""
    all_lines = {level: recipe_lines(recipes, ingredients, factors, level) for level in LEVELS}
    rows = []
    for (dish, variant), mid_lines in all_lines["mid"].groupby(["dish", "variant"]):
        row = {"dish": dish, "variant": variant, "source_url": mid_lines["source_url"].iloc[0]}
        estimated = mid_lines.loc[mid_lines["method"] == "estimated_from_protein", "phe_mg"].sum()
        row["share_estimated"] = estimated / mid_lines["phe_mg"].sum()
        row["removed_share"] = removed_share(mid_lines)
        for level in LEVELS:
            lines = all_lines[level]
            lines = lines[(lines["dish"] == dish) & (lines["variant"] == variant)]
            total = recipe_total(lines)
            row["phe_" + level] = total["phe_per_100g"]
            row["protein_" + level] = total["protein_per_100g"]
            child = recipe_total(child_version(lines))
            row["child_phe_" + level] = child["phe_per_100g"]
            row["child_protein_" + level] = child["protein_per_100g"]
        rows.append(row)
    return pd.DataFrame(rows)


def summarise(variants, column):
    """Dish range from its recipes: lowest low, median mid, highest high."""
    return {
        column + "_low": variants[column + "_low"].min(),
        column + "_mid": variants[column + "_mid"].median(),
        column + "_high": variants[column + "_high"].max(),
    }


def dish_row(dish, variants):
    """All published values of one dish."""
    row = {"dish": dish}
    for column in ["phe", "child_phe", "protein", "child_protein"]:
        row.update(summarise(variants, column))
    row["n_recipes"] = variants["source_url"].nunique()
    row["share_estimated"] = variants["share_estimated"].median()
    flags = []
    if row["n_recipes"] == 1:
        flags.append("single_source")
    # если убрали больше 40 % сырой массы, это уже другое блюдо
    mostly_meat = variants["removed_share"].median() > 0.4
    if mostly_meat:
        flags.append("mostly_meat")
        for level in LEVELS:
            row["child_phe_" + level] = None
            row["child_protein_" + level] = None
    row["flags"] = ";".join(flags)
    # осторожный край: чем больше Phe, тем меньше граммов на обмен
    for prefix in ["", "child_"]:
        for level, name in [("high", "cautious"), ("mid", "mid"), ("low", "max")]:
            phe = row[prefix + "phe_" + level]
            row[f"{prefix}exchange_g_{name}"] = None if phe is None else exchange_grams(phe)
    return row


def dish_table(recipes, ingredients, factors, dish_names):
    """The open table: one row per dish."""
    variants = variant_table(recipes, ingredients, factors)
    rows = [dish_row(dish, group) for dish, group in variants.groupby("dish")]
    table = pd.merge(pd.DataFrame(rows), dish_names, on="dish", how="left")
    columns = ["dish", "en", "ru", "ky", "phe_low", "phe_mid", "phe_high",
               "exchange_g_cautious", "exchange_g_mid", "exchange_g_max",
               "child_phe_low", "child_phe_mid", "child_phe_high",
               "child_exchange_g_cautious", "child_exchange_g_mid", "child_exchange_g_max",
               "protein_low", "protein_mid", "protein_high",
               "child_protein_low", "child_protein_mid", "child_protein_high",
               "n_recipes", "share_estimated", "flags"]
    return table[columns]


def line_table(recipes, ingredients, factors):
    """Every recipe line with its contribution, so any number can be re-added by hand."""
    table = recipe_lines(recipes, ingredients, factors, "mid")
    table = table.rename(columns={"eaten_g": "eaten_g_mid", "phe_mg": "phe_mg_mid", "cooked_g": "cooked_g_mid"})
    for level in ["low", "high"]:
        lines = recipe_lines(recipes, ingredients, factors, level)
        table["phe_mg_" + level] = lines["phe_mg"]
        table["cooked_g_" + level] = lines["cooked_g"]
    total = table.groupby(["dish", "variant"])["phe_mg_mid"].transform("sum")
    table["share_of_recipe_phe"] = table["phe_mg_mid"] / total
    columns = ["dish", "variant", "ingredient", "grams", "part", "group", "kind", "fdc_mid", "fdc_description",
               "method", "phe_low", "phe_mid", "phe_high", "eaten_g_mid", "phe_mg_low", "phe_mg_mid",
               "phe_mg_high", "cooked_g_low", "cooked_g_mid", "cooked_g_high", "share_of_recipe_phe",
               "source_url", "flags"]
    return table[columns].sort_values(["dish", "variant", "ingredient"], kind="stable")


def lab_share(recipes, ingredients):
    """Count the used ingredients whose Phe value USDA marks as analytical (code A)."""
    used = ingredients[ingredients["ingredient"].isin(recipes["ingredient"])]
    with_phe = used[used["method"] == "usda"]
    return (with_phe["phe_derivation"] == "A").sum(), len(used)


def write_tables(recipes, ingredients, factors, dish_names, dishes_file, lines_file):
    """Calculate one cuisine and write its two tables."""
    dishes = dish_table(recipes, ingredients, factors, dish_names)
    dishes.round(3).to_csv("output/" + dishes_file, index=False, encoding="utf-8-sig")
    lines = line_table(recipes, ingredients, factors)
    lines.round(3).to_csv("output/" + lines_file, index=False, encoding="utf-8-sig")
    print(f"wrote output/{dishes_file}: {len(dishes)} dishes, {len(lines)} recipe lines")


def main():
    """Write the open tables into output/."""
    recipes, ingredients, factors, dish_names = load_data()
    os.makedirs("output", exist_ok=True)
    write_tables(recipes, ingredients, factors, dish_names, "dastorkon_phe_table.csv", "dastorkon_lines.csv")
    lab, used = lab_share(recipes, ingredients)
    print(f"Phe analysed in a lab (USDA code A): {lab} of {used} ingredients used")
    # вторая кухня: те же формулы, другой файл рецептов
    latam = load_data("recipes_latam.csv", "dish_names_latam.csv")
    write_tables(*latam, "latam_phe_table.csv", "latam_lines.csv")


if __name__ == "__main__":
    main()
