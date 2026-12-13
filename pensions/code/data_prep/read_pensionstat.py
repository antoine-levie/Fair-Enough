"""
read_pensionstat.py - Belgian pensioners in all three schemes, from PensionStat.be
===================================================================================

PensionStat.be (Federal Pension Service and Sigedis) publishes, for every January from 2019 on,
everyone who gets a Belgian legal pension, in all three schemes: employees, self-employed AND
civil servants. Each person is counted once, however many pensions they have.
The file, data-2025-fr.xlsx (January 2019 to January 2025, 5 MB, not in this repository), is
downloaded from
https://www.pensionstat.be/fr/chiffres-cles/pension-legale/pensionnes ("Downloads", 2025, XLSX).

This script reads its sheet "Pensionnés" (one row per combination of year, type of pension, sex,
civil status, nationality, place of residence, age group and schemes, with the number of people)
and adds up sex, civil status and nationality, which we don't need. What it keeps:
  year         January of that year (2019 ... 2025)
  pension_type PR = retirement pension only, PS = survivor's pension only, PR_PS = both
  residence    BRU, FLA, WAL (Brussels, Flanders, Wallonia) or ETR (abroad)
  age_group    <60, 60-64, 65-69, ..., >=90 (age on 1 January)
  schemes      the scheme or schemes the person has a pension from, e.g. "Salarié" or
               "Salarié_Fonctionnaire" (employee and civil-service pension)
  number       number of people

What it leaves out (PensionStat's own note on its website): about 17,000 people who are paid only
by the local authorities' pension register ("cadastre"), not by the Federal Pension Service.

Checks: the total for January 2025 must be 2,674,520 people, the number PensionStat gives on its
page; the script stops if not.

OUTPUT   data/BE_pensionstat_pensioners.csv
You do NOT need to run this: its output file is already in data/.
RUN      pip install openpyxl pandas
         put data-2025-fr.xlsx in data/raw/ (or give its folder after the script name), then
         python3 code/data_prep/read_pensionstat.py
"""

import sys
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data"                 # data/ (this file is in code/data_prep/)
HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA / "raw"     # where the download is
SOURCE = HERE / "data-2025-fr.xlsx"
OUT = DATA / "BE_pensionstat_pensioners.csv"
TOTAL_JANUARY_2025 = 2_674_520          # pensionstat.be, page "Pensionnés", January 2025

# the columns of the sheet, as they are named in the file, and the names we give them
COLUMNS = {"Année": "year", "Type de pension": "pension_type", "Résidence": "residence",
           "Classe d'âge": "age_group", "Régime": "schemes", "Nombre": "number"}


def main():
    """Read the sheet, add up the columns we don't need, check the January 2025 total, save the CSV."""
    table = pd.read_excel(SOURCE, sheet_name="Pensionnés", usecols=list(COLUMNS))
    table = table.rename(columns=COLUMNS)
    # age groups are written "a) <60", "b) 60-64", ...: drop the letter in front
    table["age_group"] = table["age_group"].astype(str).str.split(") ", n=1, regex=False).str[-1]
    keep = ["year", "pension_type", "residence", "age_group", "schemes"]
    out = table.groupby(keep, as_index=False)["number"].sum()

    total_2025 = out.loc[out["year"] == 2025, "number"].sum()
    if total_2025 != TOTAL_JANUARY_2025:
        raise ValueError(f"January 2025: {total_2025:,} pensioners, PensionStat says {TOTAL_JANUARY_2025:,}")

    out.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(out)} rows, {out['year'].min()}-{out['year'].max()}; "
          f"January 2025: {total_2025:,} pensioners (same as PensionStat's page)")


if __name__ == "__main__":
    main()
