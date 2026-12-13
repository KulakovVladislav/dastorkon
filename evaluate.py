"""Checks A-F and the sources of uncertainty. Writes output/evaluation_*.csv."""
import pandas as pd

from phe import CLINIC_RULE, load_data, recipe_lines, recipe_total


def median_error(table):
    """Median of the absolute differences, percent."""
    return table["difference_%"].abs().median()


def check_pairs(name, factors, tolerance):
    """Kitchen factors: predicted cooked protein against the cooked USDA row.

    tolerance: a group without a range counts as a hit if it differs by no more than this, percent.
    """
    table = pd.read_csv(f"data/{name}_values.csv")
    yields = table["group"].map(factors["mid"])
    table["predicted_protein"] = table["raw_protein"] / yields
    table["difference_%"] = (table["predicted_protein"] / table["cooked_protein"] - 1) * 100
    # больший выход даёт меньше белка на 100 г
    low = table["raw_protein"] / table["group"].map(factors["high"])
    high = table["raw_protein"] / table["group"].map(factors["low"])
    table["inside_range"] = table["cooked_protein"].between(low, high)
    no_range = table["group"].map(factors["low"]) == table["group"].map(factors["high"])
    table.loc[no_range & (table["difference_%"].abs() <= tolerance), "inside_range"] = True
    result = (f"{len(table)} pairs: median difference {median_error(table):.0f}%, "
              f"worst {table['difference_%'].abs().max():.0f}%, "
              f"{table['inside_range'].sum()} of {len(table)} inside our range")
    misses = ~table["inside_range"]
    if misses.any():
        result += f"; {(misses & no_range).sum()} of the {misses.sum()} misses had a factor with no range"
    return table, result


def check_b():
    """School card 370: cooked weight and protein of one portion."""
    recipes, ingredients, factors, _ = load_data("school_card_370.csv")
    total = recipe_total(recipe_lines(recipes, ingredients, factors, "mid"))
    return (f"cooked weight {total['cooked_g']:.0f} g vs card 200 g; "
            f"protein {total['protein_g']:.1f} g vs card 13.89 g")


def check_c_and_d(ingredients, factors):
    """Published measurements: cooked rice and kymyz."""
    measured = pd.read_csv("data/measured.csv").set_index("item")
    ours = ingredients.set_index("ingredient").loc["rice_cooked", "phe_mid"]
    rice = measured.loc["rice_cooked", "phe_mg_100g"]
    result_c = f"USDA row {ours:.0f} mg vs measured {rice} mg per 100 g ({(ours / rice - 1) * 100:+.0f}%)"
    protein = measured.loc["kymyz", "protein_g_100g"]
    value = measured.loc["kymyz", "phe_mg_100g"]
    low, high = (protein * factors.loc["phe_per_protein", level] for level in ["low", "high"])
    verdict = "inside" if low <= value <= high else "outside"
    result_d = f"estimate {low:.0f}-{high:.0f} mg, measured {value:.0f} mg per 100 g: {verdict}"
    return result_c, result_d


def check_e(dishes):
    """Protein per 100 g against the 2022 Kyrgyz food composition table."""
    table = pd.merge(pd.read_csv("data/kg_table.csv"), dishes, on="dish", how="left")
    table["difference_%"] = (table["protein_mid"] / table["protein_100g"] - 1) * 100
    table["inside_range"] = table["protein_100g"].between(table["protein_low"], table["protein_high"])
    # «белок × 50»: 50 мг / (белок × 50 мг на 100 г) × 100 = 100 / белок
    table["exchange_g_protein_x50"] = 100 / table["protein_100g"]
    columns = ["dish", "kg_name", "protein_mid", "protein_low", "protein_high", "protein_100g", "difference_%",
               "inside_range", "exchange_g_cautious", "exchange_g_mid", "exchange_g_protein_x50"]
    result = (f"{len(table)} dishes: median difference {median_error(table):.0f}%, "
              f"{table['inside_range'].sum()} of {len(table)} inside our range")
    return table[columns], result


def check_f(ingredients, factors):
    """Raw Kayseri manti against a laboratory value, at the same water content."""
    recipes, _, _, _ = load_data("manti_check.csv")
    lab = pd.read_csv("data/measured.csv").set_index("item").loc["manti_kayseri_raw"]
    lines = recipe_lines(recipes, ingredients, factors, "mid")
    lines["water"] = lines["eaten_g"] * lines["water_g"].astype(float) / 100  # пустая вода — ошибка, а не 0
    rows = []
    for variant, part in lines.groupby("variant"):
        total = recipe_total(part)
        water = part["water"].sum() / part["eaten_g"].sum() * 100
        to_lab_water = (100 - lab["water_g_100g"]) / (100 - water)
        rows.append({"variant": variant, "our_water_%": water,
                     "phe_mg_100g": total["phe_per_100g"] * to_lab_water,
                     "protein_g_100g": total["protein_per_100g"] * to_lab_water})
    table = pd.DataFrame(rows)
    phe = table["phe_mg_100g"]
    protein = table["protein_g_100g"]
    result = (f"Phe {phe.min():.0f}-{phe.max():.0f} mg vs laboratory {lab['phe_mg_100g']:.0f} mg; "
              f"protein {protein.min():.1f}-{protein.max():.1f} g vs {lab['protein_g_100g']} g per 100 g")
    return table, result + ratio_note(table, lab)


def ratio_note(table, lab):
    """Why check F misses: Phe per gram of protein in the lab sample and in our calculation."""
    phe_above = lab["phe_mg_100g"] > table["phe_mg_100g"].max()
    protein = lab["protein_g_100g"]
    if not (phe_above and table["protein_g_100g"].min() <= protein <= table["protein_g_100g"].max()):
        return ""
    ours = table["phe_mg_100g"] / table["protein_g_100g"]
    return (f". Protein is inside, but the lab sample has {lab['phe_mg_100g'] / protein:.1f} mg Phe per g of "
            f"protein, our variants {ours.min():.0f}-{ours.max():.0f}: a limit of the food tables, and our range "
            f"does not cover it. The clinic rule, protein x {CLINIC_RULE}, gives "
            f"{table['protein_g_100g'].min() * CLINIC_RULE:.0f}-{table['protein_g_100g'].max() * CLINIC_RULE:.0f} mg and covers it; "
            f"after this check we show that rule next to every dish")


def dish_medians(recipes, ingredients, factors, level, kitchen_level):
    """Median Phe per 100 g of each dish for one choice of product and kitchen levels."""
    lines = recipe_lines(recipes, ingredients, factors, level, kitchen_level)
    rows = []
    for (dish, variant), part in lines.groupby(["dish", "variant"]):
        rows.append({"dish": dish, "phe": recipe_total(part)["phe_per_100g"]})
    return pd.DataFrame(rows).groupby("dish")["phe"].median()


def uncertainty(recipes, ingredients, factors, dishes):
    """Width of each dish range when only one source of doubt changes."""
    lines = recipe_lines(recipes, ingredients, factors, "mid")
    per_recipe = []
    for (dish, variant), part in lines.groupby(["dish", "variant"]):
        per_recipe.append({"dish": dish, "phe": recipe_total(part)["phe_per_100g"]})
    spread = pd.DataFrame(per_recipe).groupby("dish")["phe"]
    table = pd.DataFrame({"recipes": spread.max() - spread.min()})
    for name, levels in [("usda_rows", [("low", "mid"), ("high", "mid")]),
                         ("kitchen", [("mid", "low"), ("mid", "high")])]:
        ends = [dish_medians(recipes, ingredients, factors, *pair) for pair in levels]
        table[name] = (ends[1] - ends[0]).abs()
    ratio = dishes.set_index("dish")
    table["high_to_low"] = ratio["phe_high"] / ratio["phe_low"]
    # первыми в лабораторию — где верх сильнее всего отличается от низа
    return table.sort_values("high_to_low", ascending=False).reset_index()


def main():
    """Run every check and write the results."""
    recipes, ingredients, factors, _ = load_data()
    dishes = pd.read_csv("output/dastorkon_phe_table.csv")
    pairs, result_a = check_pairs("pairs", factors, 0)  # первый прогон оставлен как был
    second, result_a2 = check_pairs("pairs_second", factors, 1)
    kg, result_e = check_e(dishes)
    manti, result_f = check_f(ingredients, factors)
    result_c, result_d = check_c_and_d(ingredients, factors)
    checks = pd.DataFrame([
        ["A. Raw vs cooked USDA pairs", "our cooking yields, by protein (pairs fixed beforehand); first run",
         result_a],
        ["A2. Second set", "added after A: vegetable yields from Bognar 2002; 20 other pairs, chosen by rule "
         "beforehand (mostly New Zealand beef); a factor with no range counts as a hit within 1%", result_a2],
        ["B. School card 370", "weight and protein of a norm, not a lab; rice low was calibrated on this card, "
         "so the yield match is not independent; only the protein per portion is independent "
         "(it does not use the kitchen factors)", check_b()],
        ["C. Cooked rice", "only the choice of the USDA row", result_c],
        ["D. Kymyz", "sanity check, not evidence: the 20-65 range is wide", result_d],
        ["E. Kyrgyz table 2022", "protein only; their values are calculated too, plov there has barberry", result_e],
        ["F. Raw Kayseri manti", "a whole dish against one laboratory value (sample recipe not published)", result_f],
    ], columns=["check", "what it actually tests", "result"])
    checks.to_csv("output/evaluation_checks.csv", index=False, encoding="utf-8-sig")
    for name, table in [("pairs", pairs), ("pairs_second", second), ("kg", kg), ("manti", manti),
                        ("uncertainty", uncertainty(recipes, ingredients, factors, dishes))]:
        table.round(2).to_csv(f"output/evaluation_{name}.csv", index=False, encoding="utf-8-sig")
    for row in checks.itertuples():
        if not row.check.startswith("B."):
            print(f"{row.check}: {row.result}")


if __name__ == "__main__":
    main()
