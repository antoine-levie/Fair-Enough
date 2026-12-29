"""
make_extracts.py - cuts the full downloads down to the small files in data/
===========================================================================
Only needed when a source is updated. The charts themselves read data/ and need nothing else.

RUN      python3 public_debt/code/data_prep/make_extracts.py "<folder with the full downloads>"
"""
import csv
import shutil
import sys
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
AMECO_CODES = ("UDGGL", "UVGD", "UVGDH", "UYIG", "UBLGI", "URTG", "NPTD", "NETD", "PCPH", "UBLG", "UIGG0")


def write(name, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    print(f"  {name}: {len(rows) - 1} rows")


def main(downloads):
    spending = downloads / "public spending"
    rows = list(csv.reader(open(downloads / "macro (AMECO)/BE_ameco.csv", encoding="utf-8-sig")))
    write("BE_ameco.csv", [rows[0]] + [r for r in rows[1:] if r[0].split(".")[-1] in AMECO_CODES])

    old = []
    with zipfile.ZipFile(downloads / "macro (AMECO)/spring 2014 edition/ameco_spring2014.zip") as z:
        for name in z.namelist():
            lines = z.read(name).decode("latin-1").splitlines()
            head = [c.strip() for c in lines[0].split(";")]
            for line in lines[1:]:
                cells = [c.strip() for c in line.split(";")]
                if cells[0].startswith("BEL.") and cells[0].split(".")[-1] in ("UDGGL", "UVGDH", "UYIG", "UBLGI"):
                    old.append(cells[:len([h for h in head if h])])
                    header = [h for h in head if h]
    write("BE_ameco_spring2014.csv", [header] + sorted(old))

    rows = list(csv.reader(open(spending / "government debt (IMF long run)/BE_imf_datamapper.csv", encoding="utf-8-sig")))
    i, k = rows[0].index("imf_dataset"), rows[0].index("indicator")
    write("BE_imf_public_finances.csv", [rows[0]] + [r for r in rows[1:] if r[i] == "FPP" and r[k] in ("d", "rev", "ie")])

    nbb = spending / "government debt by government and holder (NBB)"
    rows = list(csv.reader(open(nbb / "BE_nbb_DF_CGD.csv", encoding="utf-8")))
    f, n = rows[0].index("FREQ"), rows[0].index("INSTRUMENT")
    write("BE_nbb_debt_by_level.csv", [rows[0]] + [r for r in rows[1:] if r[f][0] == "A" and r[n].startswith("F:")])
    for table, name in {"DF_CGDS1312": "BE_nbb_debt_communities_regions.csv", "DF_CGDHCM": "BE_nbb_debt_holders.csv"}.items():
        shutil.copy(nbb / f"BE_nbb_{table}.csv", DATA / name)
    rows = list(csv.reader(open(nbb / "BE_nbb_DF_REGPOP.csv", encoding="utf-8")))
    n = rows[0].index("NUTS")
    write("BE_nbb_population_regions.csv", [rows[0]] + [r for r in rows[1:] if r[n].split(":")[0] in ("000", "100", "200", "300")])

    rows = list(csv.reader(open(next(downloads.rglob("BE_gov_10a_exp.csv")), encoding="utf-8")))
    f, keep = rows[0].index("cofog99"), {"unit": "MIO_EUR", "sector": "S13", "na_item": "TE", "geo": "BE"}
    write("BE_gov_10a_exp.csv", [rows[0]] + [r for r in rows[1:] if r[f] in ("TOTAL", "GF02", "GF03", "GF09")
                                             and all(r[rows[0].index(c)] == v for c, v in keep.items())])

    others = spending / "government debt (other countries)"
    for source, name in {"ALL_gov_10dd_edpt1_debt.csv": "ALL_gov_10dd_edpt1.csv", "ALL_irt_lt_mcby_a.csv": "ALL_irt_lt_mcby_a.csv",
                         "ALL_gov_10a_main_interest.csv": "ALL_gov_10a_main_interest.csv", "EL_nama_10_gdp.csv": "EL_nama_10_gdp.csv"}.items():
        shutil.copy(others / source, DATA / name)
    shutil.copy(next((downloads / "macro (Planning Bureau forecasts)").glob("*.xlsx")), DATA / "DATA_FOR_MLT_NL.xlsx")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
