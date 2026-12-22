"""
load_data.py - reads every data file the graphs use, from pensions/data/
========================================================================

Each graph script asks this file for exactly the numbers it needs and gets back a table with
one row per year (and, for population and employment, one column per age).
All file names are in FILES below, so if a file is renamed, change it here once.
Where each file comes from: data/README.md.

FLEXIBLE ABOUT DOWNLOADS. Eurostat and the OECD offer the same table in slightly different
layouts depending on how it is downloaded. The readers below accept column names in upper or
lower case, with or without labels ("geo: Geopolitical entity" or "geo"), codes with labels
("BE:Belgium"), and files that hold several countries (only Belgium is kept).

WHAT IS IN HERE
---------------
  FILES                       where each dataset is, inside data/
  A. eurostat()               Eurostat CSV downloads (files named BE_<code>.csv)
  B. oecd_socx()              OECD social expenditure (SOCX)
  C. ameco()                  European Commission AMECO macro series
  D. pension_projection()     the official projection of pension spending, % of GDP:
       planning_bureau()        one line of the Study Committee on Ageing workbook (xlsx)
  E. population_by_age()      population on 1 January by single age, 1960-2100 (past + projection)
     employment_rate_by_age() share of people in work, by single age, 1995 onwards
     exit_age()               OECD: average age at which people leave the labour market
     age_drawing_pension_be() the age at which Belgians start drawing a pension, 2006-2025
     statutory_pension_age()  legal pension ages (Belgium, Germany, Denmark), for graph 3

Eurostat flags (letters next to a number): b = break in series, p = provisional, e = estimate.
"""

import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

PENSIONS = Path(__file__).resolve().parent.parent     # the pensions/ folder (this file is in pensions/code/)
DATA_DIR = PENSIONS / "data"           # if you move the data, put the full path here instead

FILES = {
    # Eurostat
    "gov_10a_exp":  "BE_gov_10a_exp.csv",       # government spending by function (COFOG)
    "spr_exp_pens": "BE_spr_exp_pens.csv",      # pension spending (ESSPROS)
    "demo_pjan":    "BE_demo_pjan.csv",         # population on 1 January by age, 1960-2025
    "proj_25np":    "BE_proj_25np.csv",         # population projection EUROPOP2025, 2025-2100
    "lfsa_ergan":   "BE_lfsa_ergan.csv",        # employment rates by age group (Labour Force Survey)
    # Other sources
    "oecd_socx":    "BE_oecd_socx.csv",         # OECD social expenditure: old-age + survivors cash
    "oecd_pag":     "BE_oecd_pensions_at_a_glance.csv",     # OECD Pensions at a Glance (exit age)
    "ameco":        "BE_ameco.csv",             # European Commission macro database
    # Graph 3: legal pension ages (Belgium, Germany, Denmark), from the laws
    "statutory_pension_ages": "ALL_statutory_pension_ages.csv",
    # Pensioners by age group, Federal Pension Service yearbooks 2006-2025
    # (made by code/data_prep/read_sfp_statistics.py)
    "sfp_beneficiaries":     "BE_sfp_beneficiaries_by_age.csv",
    # Pensioners in all three schemes (civil servants too), each person counted once, January
    # 2019-2025, from PensionStat.be (made by code/data_prep/read_pensionstat.py)
    "pensionstat":           "BE_pensionstat_pensioners.csv",
    # People with a civil-service retirement pension by age group, 31 December 2005-2019, from the
    # social security Datawarehouse (queried by hand: CAPTCHA)
    "bcss_civil":            "BE_bcss_civil_service_pensioners.csv",
    # The official population projection by single age, 1992-2081 (Federal Planning Bureau and
    # Statbel, February 2026), as downloaded from plan.be
    "fpb_population":        "DATA_FOR_Demo_Pop_popbel_FR.xlsx",
    # Projection of pension spending and employment: Study Committee on Ageing (July 2026)
    "projection":            "DATA_FOR_VERG_FR.xlsx",
    # Public pension spending 1960-1980 (Planning Bureau + National Bank), for its path before 1980
    "pensions_1960_1980":    "BE_pensions_1960_1980.csv",
}


def path_of(name):
    """Full path of dataset `name` (a key of FILES). Stops with a clear message if it is missing."""
    path = DATA_DIR / FILES[name]
    if not path.exists():
        raise FileNotFoundError(f"Data file for '{name}' not found:\n  {path}\n"
                                "Check DATA_DIR and FILES at the top of load_data.py; where each "
                                "file comes from is in data/README.md.")
    return path


# =============================================================================================
# A. EUROSTAT CSV DOWNLOADS
# =============================================================================================
# These files have one row per number, with one column per dimension (e.g. unit, age, sex, geo),
# then TIME_PERIOD (the year), OBS_VALUE (the number) and OBS_FLAG (Eurostat's flag).

@lru_cache(maxsize=None)          # read each file only once, even if several graphs use it
def _read_eurostat_csv(name):
    """The whole Eurostat file `name` (a key of FILES) as a long table: one column per dimension
    (codes only, lower case), then year, value and flag. If the file holds several countries,
    only Belgium's rows are kept."""
    table = pd.read_csv(path_of(name), dtype=str)
    # column names: "TIME_PERIOD" -> "time_period", "geo: Geopolitical entity" -> "geo"
    table.columns = [c.split(":")[0].strip().lower() for c in table.columns]
    table = table.drop(columns=[c for c in ("dataflow", "last update", "freq", "conf_status")
                                if c in table.columns])
    table["year"] = table.pop("time_period").str[:4].astype(int)
    table["value"] = pd.to_numeric(table.pop("obs_value"), errors="coerce")
    table["flag"] = table.pop("obs_flag").fillna("") if "obs_flag" in table.columns else ""
    for column in table.columns.drop(["year", "value", "flag"]):     # "BE:Belgium" -> "BE"
        table[column] = table[column].str.split(":").str[0].str.strip()
    if "geo" in table.columns and table["geo"].nunique() > 1:      # several countries: keep Belgium
        table = table[table["geo"] == "BE"]
    return table


def eurostat(name, columns, **filters):
    """Numbers from a Eurostat CSV, as two tables with one row per year:
    (values, flags). There is one column per value of the dimension `columns`.

    Example: old-age and survivors' pensions, % of GDP
        values, flags = eurostat("spr_exp_pens", columns="spdepb", unit="PC_GDP",
                                 spdepm="TOTAL", spdepb=["OLD", "SRV"])

    Every other dimension must be fixed by a filter (one value each); if one is not, the
    message says which, and which values it has.
    """
    table = _read_eurostat_csv(name)
    for dimension, wanted in filters.items():
        wanted = wanted if isinstance(wanted, list) else [wanted]
        missing = set(wanted) - set(table[dimension].unique())
        if missing:
            raise ValueError(f"{name}: {dimension} = {sorted(missing)} not in the file. "
                             f"It has: {sorted(table[dimension].unique())[:40]}")
        table = table[table[dimension].isin(wanted)]
    dimensions = [c for c in table.columns if c not in ("year", "value", "flag", columns)]
    for dimension in dimensions:
        if table[dimension].nunique() > 1:
            raise ValueError(f"{name}: '{dimension}' still has several values "
                             f"{sorted(table[dimension].unique())[:20]}; add a filter for it.")
    values = table.pivot(index="year", columns=columns, values="value")
    flags = table.pivot(index="year", columns=columns, values="flag").fillna("")
    # every year from first to last gets a row, so a missing year shows as a gap
    all_years = range(values.index.min(), values.index.max() + 1)
    values, flags = values.reindex(all_years), flags.reindex(all_years).fillna("")
    if isinstance(filters.get(columns), list):           # keep the order asked for
        values, flags = values[filters[columns]], flags[filters[columns]]
    values.columns.name = flags.columns.name = None
    return values, flags


# =============================================================================================
# B. OECD SOCIAL EXPENDITURE (SOCX)
# =============================================================================================
# OECD downloads have one row per number, with a code column per dimension (REF_AREA = country,
# MEASURE, SEX, ...), often each followed by a column with its label ("Reference area"), then
# TIME_PERIOD and OBS_VALUE.

def _read_oecd_csv(name):
    """The whole OECD file `name` (a key of FILES) as a long table, with the code columns named
    in upper case (REF_AREA, MEASURE, ...) and two added columns: year and value."""
    table = pd.read_csv(path_of(name), dtype=str)
    table.columns = [c.split(":")[0].strip() for c in table.columns]
    for code in ("REF_AREA", "MEASURE", "SEX", "TIME_PERIOD", "OBS_VALUE"):   # e.g. "ref_area" -> "REF_AREA"
        if code not in table.columns:
            same = [c for c in table.columns if c.lower() == code.lower()]
            if same:
                table = table.rename(columns={same[0]: code})
    table["year"] = table["TIME_PERIOD"].str[:4].astype(int)
    table["value"] = pd.to_numeric(table["OBS_VALUE"], errors="coerce")
    return table


def oecd_socx(**filters):
    """One OECD SOCX series (one value per year), chosen by code filters, e.g.
    oecd_socx(PROGRAMME_TYPE="TP01", EXPEND_SOURCE="ES10", SPENDING_TYPE="C", UNIT_MEASURE="PT_B1GQ")
    = public old-age + survivors cash benefits, % of GDP."""
    table = _read_oecd_csv("oecd_socx")
    table = table[table["REF_AREA"] == "BEL"]
    for column, wanted in filters.items():
        table = table[table[column] == wanted]
    series = table.dropna(subset=["value"]).set_index("year")["value"].sort_index()
    if series.index.duplicated().any():
        raise ValueError("Several SOCX numbers per year: add filters (e.g. PRICE_BASE, CURRENCY).")
    return series


# =============================================================================================
# C. AMECO (EUROPEAN COMMISSION MACRO DATABASE)
# =============================================================================================

@lru_cache(maxsize=None)
def _read_ameco():
    """The whole AMECO file: one row per series (indexed by its CODE), one column per year."""
    return pd.read_csv(path_of("ameco"), dtype=str).set_index("CODE")


def ameco(code):
    """One AMECO series (one value per year). Codes are in the file's CODE column, e.g.
    BEL.1.0.0.0.UVGD = GDP at current prices (billion euro), BEL.1.0.0.0.NETD = employment
    (thousand persons). The last three years in AMECO are forecasts."""
    row = _read_ameco().loc[code]
    years = [c for c in row.index if c.isdigit()]
    return pd.to_numeric(row[years], errors="coerce").set_axis([int(y) for y in years]).dropna()


# =============================================================================================
# D. PROJECTION OF PENSION SPENDING (STUDY COMMITTEE ON AGEING)
# =============================================================================================

def pension_projection():
    """Projected pension spending, % of GDP, one value per year, from the Study Committee on
    Ageing's July 2026 report (all pensions, 2000-2070)."""
    return planning_bureau("coût budgétaire vieillissement", "Pensions")


def planning_bureau(sheet, line, table=1):
    """One line of the Study Committee on Ageing workbook, e.g.
    planning_bureau("coût budgétaire vieillissement", "Pensions") = pensions, % of GDP, 2000-2070.
    A sheet can hold several tables (all government, then entity I, entity II): `table` picks
    which one (1 = the first). Each table starts with a row of years (2000 ... 2070)."""
    rows = pd.read_excel(path_of("projection"), sheet_name=sheet, header=None).values.tolist()
    tables_seen, years = 0, None
    for row in rows:
        if 2000 in row and 2070 in row:                    # a row of years starts a new table
            tables_seen += 1
            years = {i: int(v) for i, v in enumerate(row) if isinstance(v, (int, float)) and 1990 <= v <= 2100}
            continue
        if tables_seen == table and str(row[0]).strip() == line:
            return pd.Series({year: row[i] for i, year in years.items()}, dtype=float)
    raise ValueError(f'Line "{line}" not found in table {table} of sheet "{sheet}".')


# =============================================================================================
# E. PEOPLE BY AGE: POPULATION, EMPLOYMENT, EXIT AGE
# =============================================================================================

def _age_number(code):
    """Eurostat age code -> number: "Y42" -> 42, "Y_LT1" -> 0, "Y_OPEN" / "Y_GE100" -> 100.
    Anything else (totals, age groups such as "Y15-64" or "Y_GE65" = 65 and over) -> None, and is
    dropped: those groups repeat people already counted at their single age."""
    if code in ("Y_LT1",):
        return 0
    if code in ("Y_OPEN", "Y_GE100"):
        return 100
    if code.startswith("Y") and code[1:].isdigit():
        return int(code[1:])
    return None


def population_by_age(max_age=99):
    """Population on 1 January: one row per year (1960-2100), one column per age (0 ... 99).
    Age 99 means "99 or older" (before 1988 Eurostat's oldest group is 99+). Up to 2024 the counts
    are Eurostat's (demo_pjan); 2025 is Eurostat's baseline projection EUROPOP2025 (proj_25np),
    both sexes together; from 2026 the national projection replaces Eurostat's (see
    with_national_projection() below)."""
    parts = []
    projection_from = 2025
    for name in ["demo_pjan", "proj_25np"]:
        table = _read_eurostat_csv(name).copy()
        table["age_number"] = table["age"].map(_age_number)
        table = table.dropna(subset=["age_number"])
        table["age_number"] = table["age_number"].clip(upper=max_age).astype(int)
        wide = table.pivot_table(index="year", columns="age_number", values="value", aggfunc="sum")
        if name == "demo_pjan":
            wide = wide[wide.index < projection_from]      # the projection takes over (2025)
        parts.append(wide)
    population = pd.concat(parts).sort_index()
    population.columns.name = "age"
    population = with_national_projection(population, max_age)
    all_years = range(population.index.min(), population.index.max() + 1)
    population = population.reindex(all_years).interpolate()
    if population.isna().any().any():
        raise ValueError("Population table has gaps: check the demo_pjan and proj_25np files.")
    return population


def fpb_population_by_age(max_age=99):
    """Population on 1 January by single age, 1992-2081, both sexes, from the Federal
    Planning Bureau's file "Population de la Belgique par âge" (sheet "Belgique", first table =
    men and women together): Statbel's observations up to 2025, the projection from 2026."""
    sheet = pd.read_excel(path_of("fpb_population"), sheet_name="Belgique", header=None)
    years_row = sheet.index[sheet.iloc[:, 1] == 1992][0]                 # the row of years
    years = sheet.loc[years_row, 1:].dropna().astype(int)
    rows = sheet.loc[years_row + 1:, :]
    ages = rows[0].astype(str).str.extract(r"^(\d+) ans")[0]              # "0 ans" ... "110 ans et plus"
    first_table = rows[ages.notna()].index
    first_table = first_table[first_table < first_table[0] + 111]        # ages 0-110+: one table
    table = sheet.loc[first_table, years.index].astype(float)
    table.index = ages[first_table].astype(int).clip(upper=max_age)
    table.columns = years.values
    table = table.groupby(level=0).sum().T                               # rows = years, columns = ages
    table.columns.name = "age"
    return table


def with_national_projection(population, max_age=99, first_year=2026):
    """Replace Eurostat's projection by the Planning Bureau's from `first_year` (2026) to
    its last year (2081). It is the projection the Study Committee on Ageing uses for its pension
    spending projection, so spending and people come from the same picture of the future.
    After 2081 each age follows Eurostat's projection: it changes by the same percentage as in
    Eurostat's EUROPOP2025 from 2081 on."""
    national = fpb_population_by_age(max_age).reindex(columns=population.columns)
    last = national.index.max()                                          # 2081
    out = population.astype(float)
    years = [y for y in national.index if y >= first_year]
    out.loc[years] = national.loc[years].values
    after = [y for y in out.index if y > last]
    out.loc[after] = population.loc[after] * (national.loc[last] / population.loc[last])
    return out


def employment_rate_by_age():
    """Share of people in work (0 to 1), one row per year (1995 onwards), one column per single
    age 15 ... 74. Eurostat gives five-year groups (15-19, 20-24, ..., 70-74). Each group's rate is
    placed at the middle of the group (17, 22, ..., 72) and the ages in between get a value on the
    straight line between two middles, so the rate changes smoothly from one age to the next
    (ages 15-16 and 73-74 take the rate of the nearest middle). Ages outside 15-74 count as not working."""
    groups = [f"Y{a}-{a + 4}" for a in range(15, 75, 5)]          # Y15-19 ... Y70-74
    rates, _ = eurostat("lfsa_ergan", columns="age", unit="PC", sex="T", citizen="TOTAL", age=groups)
    rates = rates.dropna(how="all") / 100
    # A year can miss a group (Belgium 2002 has no 70-74). The ages next to it then stay empty
    # (NaN), and the sums in the model count empty cells as nobody working.
    middles = [int(g[1:].split("-")[0]) + 2 for g in groups]       # 17, 22, ..., 72
    ages = list(range(15, 75))
    table = pd.DataFrame([np.interp(ages, middles, rates.loc[year].values) for year in rates.index],
                         index=rates.index, columns=ages)
    table.columns.name = "age"
    return table


def exit_age(oecd_code=None):
    """OECD 'effective labour market exit age': the average age at which people aged 40+ leave
    work, one value per year (1970 onwards), men and women averaged.
    `oecd_code` is the OECD code (BEL, DEU, DNK, ...); none = Belgium.
    data/BE_oecd_pensions_at_a_glance.csv holds Belgium only: to compare with another country
    (graph 3 with AGE_MEASURE = "exit_age"), download the same OECD table for it (data/README.md)."""
    oecd_code = oecd_code or "BEL"
    table = _read_oecd_csv("oecd_pag")
    table = table[(table["MEASURE"] == "ELMEA") & (table["SEX"].isin(["M", "F"]))]
    if oecd_code not in set(table["REF_AREA"]):
        raise ValueError(f"No exit age for {oecd_code} in {FILES['oecd_pag']}. It has: "
                         f"{sorted(table['REF_AREA'].unique())}. See data/README.md to add a country.")
    table = table[table["REF_AREA"] == oecd_code]
    by_sex = table.pivot_table(index="year", columns="SEX", values="value")
    return by_sex.mean(axis=1).dropna()


def age_drawing_pension_from_sfp():
    """Belgium: the age at which people start drawing a retirement pension, one value per year
    (2006-2025), worked out from the Federal Pension Service's count of pensioners by age.

    How, for one year (1 January):
      1. In each age group, the share of the population that draws a retirement pension:
         SFP pensioners (all categories except 'survivor's pension only') / Eurostat population.
      2. Divide by that share at 65-69, when (nearly) everyone who will ever draw one does. At
         65-69 the share is below 1 because the yearbooks leave out people with a civil-service
         career only, and count a couple with a household-rate pension once; dividing by it
         assumes those people start at the same ages as the others.
      3. Each year of age before 65 at which only part of the people draw a pension pushes the
         average start later: age = 65 - (sum over the age groups below 65 of share x number of
         ages in the group). If everyone started at 63, the shares would be 1 at 63 and 64 and 0
         before, and this gives 65 - 2 = 63.
    It is the same idea as France's "âge conjoncturel de départ" (COR): the average age at which
    a generation would start drawing its pension if it followed this year's pattern."""
    people = population_by_age()
    ages = {year: _age_from_profile(drawing, people.loc[year])
            for year, drawing in _sfp_retirement_by_group().items()}
    return pd.Series(ages, name="age at which pensions start").sort_index()


def _sfp_retirement_by_group():
    """The yearbooks' retirement pensioners on 1 January, {year: {(first age, last age): number}},
    5-year age groups only ("60 à 64 ans" -> (60, 64); "moins de 20 ans" -> (15, 19))."""
    table = pd.read_csv(path_of("sfp_beneficiaries"))

    def ages_in(group):
        """A yearbook age group as (first age, last age); the open groups are taken as 15-... and ...-99."""
        n = [int(x) for x in re.findall(r"\d+", group)]
        if group.startswith("moins de"):
            return 15, n[0] - 1
        if "et plus" in group:
            return n[0], 99
        return (n[0], n[1]) if " à " in group else (n[0], n[0])

    by_year = {}
    for year, rows in table.groupby("year"):
        groups = rows[rows["age_group"].str.contains(" à |moins de|et plus")]   # 5-year groups only
        by_year[year] = {ages_in(row["age_group"]): row["retirement"] for _, row in groups.iterrows()}
    return by_year


def _age_from_profile(drawing, people):
    """Steps 1-3 above for one year. drawing = {(first age, last age): people in that age group who
    draw a retirement pension}; people = the population by single age that year."""
    share = {(first, last): number / people.loc[first:last].sum()
             for (first, last), number in drawing.items() if last <= 69}   # ages up to 65-69 are enough
    full = share[(65, 69)]
    before_65 = sum(s * (last - first + 1) for (first, last), s in share.items() if last <= 64)
    return 65 - before_65 / full


def pensionstat_pensioners():
    """Belgium: people with a legal pension in January 2019-2025, all three schemes, each person
    counted once (code/data_prep/read_pensionstat.py). Columns: year, pension_type (PR = retirement pension,
    PS = survivor's pension only, PR_PS = both), residence (BRU, FLA, WAL; ETR = abroad),
    age_group, schemes, number."""
    return pd.read_csv(path_of("pensionstat"))


def age_drawing_pension_all_schemes():
    """Belgium: the same age as age_drawing_pension_from_sfp(), but counting civil servants too
    (PensionStat, January 2019-2025). Only people living in Belgium, like the population.
    The youngest group, "<60", is taken as ages 15-59, like the yearbooks' "moins de ..." groups."""
    table = pensionstat_pensioners()
    table = table[(table["pension_type"] != "PS") & (table["residence"] != "ETR")]
    people = population_by_age()
    group_ages = {"<60": (15, 59), "60-64": (60, 64), "65-69": (65, 69)}
    ages = {}
    for year, rows in table.groupby("year"):
        counts = rows.groupby("age_group")["number"].sum()
        drawing = {group_ages[g]: counts[g] for g in group_ages}
        ages[year] = _age_from_profile(drawing, people.loc[year])
    return pd.Series(ages, name="age at which pensions start, all schemes").sort_index()


def bcss_civil_service_pensioners():
    """Belgium: people with a civil-service retirement pension on 31 December (Q4), by 5-year age
    group, 2005-2019, from the social security Datawarehouse ("Chiffres globaux",
    https://sami.ksz-bcss.fgov.be/samigc/; queried by hand, the site has a CAPTCHA).
    Columns: year_Q4, pensioners ("any" = with a civil-service retirement pension, maybe also an
    employee or self-employed one; "only" = with no employee or self-employed retirement pension,
    2018 only), age_group ("20-24" ... ">=80", "unknown", "TOTAL"), persons (the app hides counts of
    1 to 3: written "1-3"), note."""
    return pd.read_csv(path_of("bcss_civil"), dtype={"persons": str})


def age_drawing_pension_with_civil_servants():
    """Belgium: the same age as age_drawing_pension_from_sfp(), but counting the people with a
    civil-service pension only, whom the yearbooks leave out: 2006-2020 (1 January).
    Pensioners in each age group = the yearbooks' count + the Datawarehouse's civil-service
    pensioners on 31 December of the year before x the share of them with that pension only (in
    each age group at the end of 2018: everyone below 60, 66% at 60-64, 31% at 65-69). Hidden counts
    of 1 to 3 are taken as 2. Its level is 0.07 years below PensionStat's in 2019, because the
    Datawarehouse counts 3-6% more civil-service pensioners (it also covers people abroad with a
    link to Belgian social security); age_drawing_pension_be() corrects for that."""
    table = bcss_civil_service_pensioners()
    table = table[~table["age_group"].isin(["TOTAL", "unknown", "18-19"])].copy()
    table["persons"] = table["persons"].replace("1-3", "2").astype(int)
    table["ages"] = table["age_group"].map(
        lambda g: (80, 99) if g == ">=80" else tuple(int(a) for a in g.split("-")))
    any_civil = table[table["pensioners"] == "any"]
    only = table[table["pensioners"] == "only"]
    only_year = only["year_Q4"].max()
    share_only = (only[only["year_Q4"] == only_year].set_index("ages")["persons"]
                  / any_civil[any_civil["year_Q4"] == only_year].set_index("ages")["persons"])
    people = population_by_age()
    yearbooks = _sfp_retirement_by_group()
    ages = {}
    for year_q4, rows in any_civil.groupby("year_Q4"):
        year = year_q4 + 1                                   # 31 December -> 1 January
        if year not in yearbooks:
            continue
        drawing = dict(yearbooks[year])
        for group, number in rows.set_index("ages")["persons"].items():
            if group in drawing:
                drawing[group] += share_only[group] * number
        ages[year] = _age_from_profile(drawing, people.loc[year])
    return pd.Series(ages, name="age at which pensions start, civil servants added").sort_index()


def age_drawing_pension_be():
    """Belgium: the age at which people start drawing a retirement pension, 2006-2025, all schemes.
      2019-2025  PensionStat (all three schemes): 63.0 in 2019, 63.3 in 2025.
      2006-2018  the Federal Pension Service yearbooks (employees and self-employed only) with the
                 people who have a civil-service pension only added from the social security
                 Datawarehouse (age_drawing_pension_with_civil_servants), shifted so that 2019
                 equals PensionStat: 62.1 in 2006, 63.0 in 2018. Civil servants start their pension
                 earlier, so this is below the yearbooks' age: by 0.94 years in 2006, falling
                 steadily to 0.65 in 2019. Check: the same sum gives PensionStat's 2020 value within
                 0.02 years (check_graphs.py).
    Partena's payroll figures (employees only) are a cross-check of the yearbooks' series, not of
    this one (check_graphs.py)."""
    yearbooks = age_drawing_pension_from_sfp()
    all_schemes = age_drawing_pension_all_schemes()
    first = all_schemes.index.min()
    with_civil = age_drawing_pension_with_civil_servants()
    with_civil = with_civil + (all_schemes[first] - with_civil[first])
    # the gap to the yearbooks; a year without a Datawarehouse count keeps the nearest year's gap
    gap = (yearbooks - with_civil).reindex(yearbooks.index).ffill().bfill()
    earlier = (yearbooks - gap)[yearbooks.index < first]
    return pd.concat([earlier, all_schemes]).rename("age at which pensions start")


def be_pensions_1960_1980():
    """All public pensions (employees, self-employed, civil servants), % of GDP, 1960-1980:
    Planning Paper 83 + the State's pensions budget (civil servants) for 1960-69, Planning Paper 31
    for 1970-80 (details in data/README.md). Used only for its path before 1980: 4.45% in 1960,
    5.61% in 1970, 8.61% in 1980 (the OECD series used from 1980 gives 9.07%)."""
    table = pd.read_csv(path_of("pensions_1960_1980"), comment="#", index_col="year")
    return table["pensions_pct_gdp"]


def be_employment():
    """Belgium: number of people in work, 2000-2070, from the Study Committee on Ageing's file
    (sheet "marché du travail", line "Emploi", thousands -> people): observed up to 2025, then
    its projection, in which the share of 18-66 year olds in work rises from 70% (2025) to 78%
    (2050)."""
    return (planning_bureau("marché du travail", "Emploi", table=2) * 1000).rename("employment")


def be_workers_per_pensioner():
    """Workers per pensioner, 2000-2070: the Belgian counterpart of the French pension council's
    (COR) contributors per retiree. Not used by the charts or the checks: it is kept so the
    official ratio can be compared with the model's (see SCALE_TO_NATIONAL_EMPLOYMENT in
    pension_model.py for why the model does not use it).
      Workers     employment ("Emploi", sheet "marché du travail") in the Study Committee on
                  Ageing's file, thousands, 2000-2070.
      Pensioners  people with a retirement pension, each counted once. The Committee's file gives
                  the number of pensions by scheme (sheet "nombre de pensions": employees, self-
                  employed, public sector), 2000-2070. Added up, they count someone with both a
                  private-sector and a civil-service pension twice (the file's note (a)).
                  PensionStat counts each person with a retirement pension once (January 2019-2025).
                  Taken mid-year (the average of two Januaries), PensionStat's count is 85.0-85.4%
                  of the Committee's sum in each year 2019-2024. So every year's sum is multiplied
                  by the average of those years (85.2%).
    The Committee's report calls the inverse the "coefficient de dépendance socioéconomique" and
    gives 1.7 workers per pensioner in 2025 and 1.3 in 2070, counting people twice as its file does;
    without the double counting it is 2.1 in 2025 and 1.6 in 2070."""
    sheet = "nombre de pensions"
    schemes = (planning_bureau(sheet, "Régime salarié (a)") + planning_bureau(sheet, "Régime indépendant (a)")
               + planning_bureau(sheet, "Secteur public (b)")) * 1000
    workers = be_employment()
    once = pensionstat_pensioners()
    january = once[once["pension_type"] != "PS"].groupby("year")["number"].sum()
    mid_year = (january + january.shift(-1)) / 2                       # e.g. 2019 = Jan 2019 and Jan 2020
    share_counted_once = (mid_year / schemes).dropna().mean()
    return (workers / (schemes * share_counted_once)).dropna().rename("workers per pensioner")


def statutory_pension_age(oecd_code=None):
    """The legislated pension age, one value per year (the average over the year; men and women
    averaged where they differ), from data/ALL_statutory_pension_ages.csv. That file has one row
    each time the age changes; between two rows the age moves in a straight line (a reform
    raises it cohort by cohort). `oecd_code`: BEL, FRA, DEU, DNK; none = Belgium."""
    oecd_code = oecd_code or "BEL"
    table = pd.read_csv(path_of("statutory_pension_ages"), comment="#")
    table.columns = [str(c).strip().lower() for c in table.columns]
    table = table[table["country"].astype(str).str.strip().str.upper() == oecd_code]
    if table.empty:
        raise ValueError(f"No statutory pension age for {oecd_code} in {FILES['statutory_pension_ages']}: "
                         "add its rows (see the top of that file).")
    by_sex = {}
    for sex, rows in table.groupby(table["sex"].astype(str).str.strip().str.upper()):
        rows = rows.sort_values("year")
        months = np.arange(np.floor(rows["year"].min()), np.ceil(rows["year"].max()), 1 / 12)
        ages = np.interp(months, rows["year"], rows["age"])          # straight lines between rows
        by_sex[sex] = pd.Series(ages).groupby(np.floor(months + 1e-9).astype(int)).mean()
    return pd.DataFrame(by_sex).mean(axis=1)
