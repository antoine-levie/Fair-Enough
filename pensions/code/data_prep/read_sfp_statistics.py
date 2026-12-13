"""
read_sfp_statistics.py - Belgian pensioners by age, from the Federal Pension Service's yearbooks
================================================================================================

The Federal Pension Service (SFP, before 2016 the Office national des pensions) publishes every
year a "Statistique annuelle des bénéficiaires de prestations": everyone it pays a pension to on
1 January, counted by age group. The PDFs (fr_statistique_2006.pdf ... fr_statistique_2025.pdf,
and statistique-annuelle-2017.pdf; about 70 MB, so not in this repository) are
downloaded from
https://www.sfpd.fgov.be/fr/centre-de-connaissances/statistiques/statistiques-salaries
("Statistiques annuelles").

This script reads one table from each yearbook: "Toutes carrières ~ Hommes et femmes", the number
of beneficiaries by age group (age in completed years on 1 January) and by category:
  total               all beneficiaries
  menage              married, retirement pension at the household rate
  isole_marie         married, retirement pension at the single rate
  isole_non_marie     not married, retirement pension at the single rate
  retraite_et_survie  retirement and survivor's pension together
  survie              survivor's pension (or transition allowance) only
Someone who draws a RETIREMENT pension is in one of the first four categories after "total";
"survie" is people who draw only a survivor's pension.

What the yearbooks cover: pensions of the employees' and self-employed schemes (the old ONP),
including people who also have a civil-service pension, and pensions paid abroad. People with a
civil-service career only are not in them.

Years: the table has the same layout from the 2006 edition to the 2025 edition (one person counted
once). The 2002-2005 editions count by scheme instead (someone with two schemes is counted twice),
so they are not used.

Check: in every row, total = the sum of the five categories. The script stops if not.

OUTPUT   data/BE_sfp_beneficiaries_by_age.csv: one row per year and age group
You do NOT need to run this: its output file is already in data/.
RUN      pip install pymupdf
         put the PDFs in data/raw/ (or give their folder after the script name), then
         python3 code/data_prep/read_sfp_statistics.py
"""

import re
import sys
from pathlib import Path

import pandas as pd
import pymupdf

DATA = Path(__file__).resolve().parents[2] / "data"                 # data/ (this file is in code/data_prep/)
HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA / "raw"     # where the PDFs are
OUT = DATA / "BE_sfp_beneficiaries_by_age.csv"
FIRST_EDITION = 2006            # same table layout from this edition on (see above)
CATEGORIES = ["total", "menage", "isole_marie", "isole_non_marie", "retraite_et_survie", "survie"]
AGE_LABEL = r"(moins de \d+ ans|\d+ à \d+ ans|\d+ ans|\d+ ans et plus|Total)"


def find_table_page(doc):
    """The page of the age table for all careers, men and women together."""
    for i, page in enumerate(doc):
        text = page.get_text()
        if (i > 15 and "Toutes carri" in text and "Hommes et femmes" in text
                and "Groupe d'âge" in text and "Nombre de bénéficiaires" in text):
            return page
    raise ValueError("table 'Toutes carrières ~ Hommes et femmes' not found")


def read_table(page):
    """{(age group, category): number}. The page has two blocks of three 'Nombre' columns:
    top: total, household rate, single rate (married); bottom: single rate (not married),
    retirement + survivor, survivor only. Each number is matched to the row label at the same
    height and to the 'Nombre' heading above it."""
    words = page.get_text("words")                       # (x0, y0, x1, y1, text, ...)
    heads = [w for w in words if w[4] == "Nombre" and w[0] > 150]
    head_rows = sorted({round(w[1]) for w in heads})
    assert len(head_rows) == 2, "expected two blocks of columns"
    split = min(w[0] for w in heads) - 15                # left of this: row labels; right: numbers
    numbers = {}
    for block, head_y in enumerate(head_rows):
        end = head_rows[1] - 40 if block == 0 else 10_000
        columns = sorted(w[0] for w in heads if round(w[1]) == head_y)
        inside = [w for w in words if head_y + 5 < (w[1] + w[3]) / 2 < end]
        lines = {}
        for w in inside:
            if w[0] < split:
                lines.setdefault(round((w[1] + w[3]) / 2), []).append(w)
        labels = [(y, " ".join(w[4] for w in sorted(ws, key=lambda w: w[0])).strip()) for y, ws in lines.items()]
        labels = [(y, text) for y, text in labels if re.fullmatch(AGE_LABEL, text)]
        for w in inside:
            if w[0] < split or not re.fullmatch(r"[\d.]+", w[4]):     # counts only (amounts have a comma)
                continue
            y = (w[1] + w[3]) / 2
            row_y, label = min(labels, key=lambda lab: abs(lab[0] - y))
            if abs(row_y - y) > 6:
                continue
            column = min(range(3), key=lambda j: abs((w[0] + w[2]) / 2 - (columns[j] + 15)))
            key = (label, CATEGORIES[3 * block + column])
            numbers[key] = numbers.get(key, "") + w[4]               # "1." + "042.884" = "1.042.884"
    return {key: int(text.replace(".", "")) for key, text in numbers.items()}


def main():
    """Read the age table from every yearbook in the folder, check that each row adds up, save the CSV."""
    rows = []
    for path in sorted(HERE.glob("*statistique*20*.pdf")):
        edition = int(re.search(r"(20\d\d)", path.name).group(1))
        if edition < FIRST_EDITION:
            continue
        table = read_table(find_table_page(pymupdf.open(path)))
        for label in sorted({label for label, _ in table}):
            row = {"year": edition, "age_group": label}
            row.update({c: table.get((label, c), 0) for c in CATEGORIES})
            parts = sum(row[c] for c in CATEGORIES[1:])
            if row["total"] != parts:
                raise ValueError(f"{path.name}, {label}: total {row['total']} but the categories add up to {parts}")
            rows.append(row)
        print(f"  {path.name}: {len({label for label, _ in table})} rows, all add up")
    out = pd.DataFrame(rows)
    out["retirement"] = out["total"] - out["survie"]          # people drawing a retirement pension
    out.to_csv(OUT, index=False)
    print(f"saved {OUT.name}: {out['year'].min()}-{out['year'].max()}, {len(out)} rows")


if __name__ == "__main__":
    main()
