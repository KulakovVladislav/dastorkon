"""Check a number: does a Phe value from any website agree with its own protein figure?"""


def judge_number(phe_mg, protein_g, lowest_ratio, highest_ratio):
    """Return 'outside', 'consistent' or 'too_little_protein' for values per 100 g."""
    if protein_g == 0 and phe_mg > 0:
        return "outside"
    if protein_g < 1:  # у овощей и фруктов отношение слишком шумное
        return "too_little_protein"
    if lowest_ratio <= phe_mg / protein_g <= highest_ratio:
        return "consistent"
    return "outside"
