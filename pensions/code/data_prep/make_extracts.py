"""
make_extracts.py - how the Eurostat, OECD, AMECO and Planning Bureau files in data/ were made
=============================================================================================

You do NOT need to run this to make the graphs: the small files it writes are already in data/.
It is kept so anyone can see (and redo) exactly how they were cut from the full downloads.

Some full downloads are large (government spending by function is ~100 MB), too big for GitHub.
So this script keeps only the rows the graphs use. Columns and format are unchanged: each small
file looks exactly like the original, just shorter. Where to download each full file: data/README.md.

RUN      python3 code/data_prep/make_extracts.py <folder with the full downloads>
         (the paths in EXTRACTS below are inside that folder; default: data/raw/)
"""

import shutil
import sys
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data"                 # data/ (this file is in code/data_prep/)
FULL = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA / "raw"     # the full downloads

# file to write -> (file in the full data folder, {column: value to keep, ...})
# An empty {} means: copy the whole file.
EXTRACTS = {
    # Graph 1: government spending by function (COFOG), general government, total, million euro
    "BE_gov_10a_exp.csv": ("public spending/government spending by function/BE_gov_10a_exp.csv",
                           {"sector": "S13", "na_item": "TE", "unit": "MIO_EUR"}),
    # Graphs 2 and 3: pension spending, % of GDP (Eurostat from 1995, OECD before)
    "BE_spr_exp_pens.csv": ("public spending/pension spending/BE_spr_exp_pens.csv",
                            {"unit": "PC_GDP", "spdepm": "TOTAL"}),
    "BE_oecd_socx.csv": ("public spending/social expenditure (OECD SOCX)/BE_oecd_socx.csv",
                         {"PROGRAMME_TYPE": "TP01", "EXPEND_SOURCE": "ES10",
                          "SPENDING_TYPE": "C", "UNIT_MEASURE": "PT_B1GQ"}),
    "DATA_FOR_VERG_FR.xlsx": ("public spending/pension spending projections (Planning Bureau CEV)/"
                              "DATA_FOR_VERG_FR.xlsx", {}),
    # Graphs 2 and 3: population by single year of age (past, then projection)
    "BE_demo_pjan.csv": ("demography/population by age/BE_demo_pjan.csv", {"sex": "T", "unit": "NR"}),
    "BE_proj_25np.csv": ("demography/population by age projection (EUROPOP2025)/BE_proj_25np.csv",
                         {"sex": "T", "projection": "BSL"}),
    # Graph 2: employment rates by age group
    "BE_lfsa_ergan.csv": ("employment by age/BE_lfsa_ergan.csv",
                          {"sex": "T", "citizen": "TOTAL", "unit": "PC"}),
    # Graphs 2 and 3: GDP, employment, debt, interest (AMECO) and the age people stop working (OECD)
    "BE_ameco.csv": ("macro (AMECO)/BE_ameco.csv", {}),
    "BE_oecd_pensions_at_a_glance.csv": ("retirement age/OECD pensions at a glance/"
                                         "BE_oecd_pensions_at_a_glance.csv", {}),
}


def main():
    """Write each file in EXTRACTS to data/: the whole download, or only the rows asked for."""
    for new_name, (original, keep) in EXTRACTS.items():
        source = FULL / original
        if not keep:                                   # whole file
            shutil.copy2(source, DATA / new_name)
        else:
            table = pd.read_csv(source, dtype=str, low_memory=False)
            for column, value in keep.items():
                table = table[table[column] == value]
            table.to_csv(DATA / new_name, index=False)
        size_kb = (DATA / new_name).stat().st_size / 1000
        print(f"  {new_name:40s} {size_kb:8.0f} kB   from {original}")


if __name__ == "__main__":
    main()
