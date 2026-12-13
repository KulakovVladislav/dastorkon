"""The family's own pot: their grams, their flour, their weighed weight. Same formulas as phe.py."""
import pandas as pd

from phe import LEVELS, child_version, recipe_lines, recipe_total, removed_share


PART_WORDS = {"": "", "bone": " (with bone)", "soupset": " (soup set, with bones)"}


def add_ingredients(recipe, grams, recipes):
    """Add the family's own ingredients {name: grams}; the cooking group is taken from our recipes."""
    if not grams:
        return recipe
    if "soup" in set(recipe["group"]):  # в супе всё варится в одной воде
        groups = {}
        usual = "soup"
    else:
        groups = recipes[recipes["group"] != "soup"].groupby("ingredient")["group"].agg(lambda g: g.mode().iloc[0])
        usual = "other"
    rows = [{"ingredient": name, "grams": weight, "part": "", "group": groups.get(name, usual)}
            for name, weight in grams.items()]
    return pd.concat([recipe, pd.DataFrame(rows)], ignore_index=True)


def odd_weight(pot_weight, estimate):
    """Does the weighed food differ from our estimate more than 1.5 times? Often the pot was weighed too."""
    return pot_weight > estimate * 1.5 or pot_weight < estimate / 1.5


def with_flour(lines, protein_per_100g, mg_per_g_protein):
    """Replace ordinary flour by the family's low-protein flour (protein from the package)."""
    lines = lines.copy()
    is_flour = lines["kind"] == "flour"
    protein_g = lines.loc[is_flour, "eaten_g"] * protein_per_100g / 100
    lines.loc[is_flour, "protein_g"] = protein_g
    lines.loc[is_flour, "phe_mg"] = protein_g * mg_per_g_protein
    return lines


def my_pot(recipe, ingredients, factors, without_meat, flour_protein, pot_weight):
    """Totals of one pot at every level, plus the middle lines and the share that was removed."""
    totals = {}
    lines_by_level = {}
    for level in LEVELS:
        lines = recipe_lines(recipe, ingredients, factors, level)
        if level == "mid":
            removed = removed_share(lines)
        if without_meat:
            lines = child_version(lines)
        if flour_protein is not None:
            lines = with_flour(lines, flour_protein, factors.loc["phe_per_protein", level])
        total = recipe_total(lines)
        if pot_weight:  # семья взвесила казан — оценка выхода не нужна
            total["phe_per_100g"] = total["phe_mg"] / pot_weight * 100
            total["protein_per_100g"] = total["protein_g"] / pot_weight * 100
        totals[level] = total
        lines_by_level[level] = lines
    return totals, lines_by_level["mid"], removed
