"""Read USDA SR Legacy and write data/ingredients.csv: Phe and protein per 100 g."""
import os
import zipfile

import pandas as pd
import requests

from checks import DataError

URL = "https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip"
ZIP_PATH = "data/raw/sr_legacy.zip"
FOLDER = "FoodData_Central_sr_legacy_food_csv_2018-04/"
PROTEIN_ID = 1003  # номера веществ из nutrient.csv
PHE_ID = 1217
WATER_ID = 1051


def download_zip():
    """Download the official USDA archive once."""
    os.makedirs("data/raw", exist_ok=True)
    try:
        answer = requests.get(URL, timeout=60)
        answer.raise_for_status()
    except requests.RequestException as error:
        raise DataError(f"could not download {URL}: {error}")
    with open(ZIP_PATH, "wb") as f:
        f.write(answer.content)


def read_table(archive, name, columns):
    """Read only the needed columns of one CSV straight from the zip."""
    with archive.open(FOLDER + name) as f:
        return pd.read_csv(f, usecols=columns)


def read_usda():
    """Return food descriptions and one table each for protein and Phe, indexed by fdc_id."""
    with zipfile.ZipFile(ZIP_PATH) as archive:
        food = read_table(archive, "food.csv", ["fdc_id", "description"])
        amounts = read_table(archive, "food_nutrient.csv", ["fdc_id", "nutrient_id", "amount", "derivation_id"])
        codes = read_table(archive, "food_nutrient_derivation.csv", ["id", "code"])
    # к каждому значению добавляем код: A — лабораторный анализ, остальное — расчёт USDA
    amounts = amounts.merge(codes, left_on="derivation_id", right_on="id", how="left")
    amounts["code"] = amounts["code"].fillna("")
    protein = amounts[amounts["nutrient_id"] == PROTEIN_ID].set_index("fdc_id")
    phe = amounts[amounts["nutrient_id"] == PHE_ID].set_index("fdc_id")
    water = amounts[amounts["nutrient_id"] == WATER_ID].set_index("fdc_id")["amount"]
    descriptions = food.set_index("fdc_id")["description"]
    return descriptions, protein, phe, water


def ingredient_row(choice, line_no, usda, ratios):
    """Build one line of ingredients.csv from one line of ingredient_map.csv."""
    descriptions, protein, phe, water = usda
    row = {"ingredient": choice["ingredient"], "kind": choice["kind"]}
    for level in ["low", "mid", "high"]:
        fdc_id = choice["fdc_" + level]
        if fdc_id not in protein.index:
            raise DataError(f"ingredient_map.csv, line {line_no}: fdc_id {fdc_id} is not in the USDA zip")
        grams_protein = protein.loc[fdc_id, "amount"]
        row["protein_" + level] = round(grams_protein, 2)
        if fdc_id in phe.index:
            row["phe_" + level] = round(phe.loc[fdc_id, "amount"] * 1000, 1)  # в USDA граммы, нам нужны мг
        else:
            row["phe_" + level] = round(grams_protein * ratios[level], 1)  # оценка по белку
    mid = choice["fdc_mid"]
    row["fdc_mid"] = mid
    row["water_g"] = water.get(mid)  # вода нужна только для проверки мант
    row["fdc_description"] = descriptions.loc[mid]
    if mid in phe.index:
        row["method"] = "usda"
        row["phe_derivation"] = phe.loc[mid, "code"]
    else:
        row["method"] = "no_protein" if protein.loc[mid, "amount"] == 0 else "estimated_from_protein"
        row["phe_derivation"] = ""
    row["protein_derivation"] = protein.loc[mid, "code"]
    return row


def write_pair_values(usda, name):
    """Protein of the raw and cooked USDA rows of one pair list, so the check runs without the zip."""
    descriptions, protein, _, _ = usda
    pairs = pd.read_csv(f"data/{name}.csv")
    for state in ["raw", "cooked"]:
        pairs[state + "_protein"] = pairs[state + "_fdc"].map(protein["amount"])
        pairs[state + "_description"] = pairs[state + "_fdc"].map(descriptions)
    pairs.to_csv(f"data/{name}_values.csv", index=False)


def main():
    """Write data/ingredients.csv."""
    if not os.path.exists(ZIP_PATH):
        download_zip()
    usda = read_usda()
    ingredient_map = pd.read_csv("data/ingredient_map.csv")
    factors = pd.read_csv("data/factors.csv", index_col="factor")
    ratios = factors.loc["phe_per_protein"]
    rows = []
    for index, choice in ingredient_map.iterrows():
        rows.append(ingredient_row(choice, index + 2, usda, ratios))  # строка файла = индекс + 2
    columns = ["ingredient", "kind", "fdc_mid", "fdc_description", "phe_low", "phe_mid", "phe_high",
               "protein_low", "protein_mid", "protein_high", "water_g", "method", "phe_derivation", "protein_derivation"]
    table = pd.DataFrame(rows)[columns]
    table.to_csv("data/ingredients.csv", index=False)
    write_pair_values(usda, "pairs")
    write_pair_values(usda, "pairs_second")
    estimated = (table["method"] == "estimated_from_protein").sum()
    print(f"wrote data/ingredients.csv: {len(table)} ingredients, {estimated} estimated_from_protein")


if __name__ == "__main__":
    main()
