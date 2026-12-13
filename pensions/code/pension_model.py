"""
pension_model.py - the building blocks shared by graphs 2 and 3
================================================================

Graphs 2 and 3 both need the same four tables, built here once, for Belgium:

  pension_spending()     How much Belgium spends on pensions, % of GDP, every year 1960-2110
  pension_age()          The age at which people start drawing a pension, every year 1960-2110
  pensioners_by_age()    How many people of each age draw a pension, every year
  workers_by_age()       How many people of each age are in work, every year

The model is deliberately simple, like the FT's: no pension rules, no individual careers.
Each year, pension spending is a share of GDP; everyone above the pension age counts as one
pensioner; everyone in work counts as one worker.

All the choices are in SETTINGS below, each with the reason for it.
"""

import numpy as np
import pandas as pd

import load_data as ld

# =============================================================================================
# SETTINGS
# =============================================================================================

FIRST_YEAR, LAST_YEAR = 1960, 2110   # the model runs over these years
LAST_DATA_YEAR = 2100                # projections stop here; later years copy this year

# Pension spending, % of GDP, glued together from three sources:
FIRST_EUROSTAT_YEAR = 1995           # OECD SOCX before this year, Eurostat ESSPROS from it
FIRST_PROJECTION_YEAR = 2025         # official projection from this year to 2070 (Study Committee
                                     # on Ageing, July 2026)
# Before 1980 (the first OECD year): the path of all public pensions 1960-1980 (Planning Bureau and
# National Bank: 4.45% of GDP in 1960, 8.61% in 1980), scaled to meet the OECD's 1980 value (9.07%),
# i.e. every year x 1.054. The two sources differ in 1980 because the OECD counts more benefits and
# divides by today's, larger GDP; scaling keeps the path without a false step in 1980.
# After 2070 (the last projected year): the 2070 value.
USE_1960_1980_PATH = True            # False: hold spending before 1980 at its 1980 level

# Pension age, before the national statistics start (see below) = the OECD "effective labour
# market exit age" (men and women averaged): the age at which people actually stop working, on
# average. Known for 1970-2024. Before 1970: the 1970 value.
# After the last known year it rises as much as the legal pension age, step by step: the numbers
# are years added to the last known age, in the years given; the years in between are on the
# straight line between them. The legal age goes from 65 to 66 in 2025 and 67 in 2030 (law of
# 10 August 2015).
FUTURE_PENSION_AGE_RISE = {2024: 0.0, 2030: 2.0}

# Employment: Eurostat gives employment rates by age from 1995. Before 1995 we keep the 1995 rates
# but scale the total so that it follows total employment in the national accounts (AMECO).
# After the last survey year we keep the last rates, but at ages 50+ the whole age profile moves
# up by the same number of years as the pension age (people work longer when they retire later).
EMPLOYMENT_TOTAL_CODE = "BEL.1.0.0.0.NETD"     # AMECO: employment, persons, thousands
OLDER_WORKERS_FROM_AGE = 50

# THE AGE AT WHICH BELGIANS START DRAWING A PENSION, as the FT uses national pension statistics
# (for France, the COR's). From 2006 to 2025 it replaces the OECD exit age: the age at which people
# start DRAWING a retirement pension, all schemes, worked out from the count of pensioners by age
# (load_data.age_drawing_pension_be): PensionStat 2019-2025; before, the Federal Pension Service's
# yearbooks plus the civil servants from the social security Datawarehouse: 62.1 in 2006, 63.3 in
# 2025. Held at its 2006 value back to 1983 (when France's minimum pension age became 60; the FT's
# graph 3 starts then). After 2025 it rises with the legal pension age (FUTURE_PENSION_AGE_RISE:
# 66 in 2025, 67 in 2030). Before 1983: the OECD exit age.
# Why not the exit age everywhere? People who left work at 58-59 but cannot draw a pension yet
# would count as pensioners, giving too few workers per pensioner (the France test of the FT's
# model showed this).
NATIONAL_AGE_HELD_BACK_TO = 1983

# Workers are scaled so that their total is the Study Committee on Ageing's employment ("Emploi",
# 2000-2070; load_data.be_employment). Up to 2025 that adds a little: our count, from the Labour
# Force Survey, is 0-5% below the Committee's, which comes from administrative records (2-3% below
# in most years). After 2025 it adds more: the Committee expects employment rates to rise (70% of
# 18-66 year olds in work in 2025, 78% in 2050), which our model, keeping today's rates, does not
# (2070: 9% more workers). Outside 2000-2070 the nearest year's scaling is kept.
# Why not the official workers PER PENSIONER? Belgium's official count of pensioners (people with
# their own retirement pension, PensionStat) is lower than our count of people above the pension
# age, because some older people, mostly married women and widows, draw no pension of their own:
# they live on a household-rate or survivor's pension. In this accounting that difference cancels
# out (fewer pensioners, but each receives more), as long as it is the same for every generation;
# while the workers, which the official ratio would scale, are already right.
# load_data.be_workers_per_pensioner() works out the official ratio, to compare (not used here).
SCALE_TO_NATIONAL_EMPLOYMENT = True


# =============================================================================================
# 1. PENSION SPENDING, % OF GDP
# =============================================================================================

def pension_spending():
    """Pension spending as % of GDP, one value per year from FIRST_YEAR to LAST_YEAR.

    1980-1994   OECD SOCX: public old-age and survivors' cash benefits
    1995-2024   Eurostat ESSPROS: old-age pensions and survivors' pensions (early, "anticipated"
                old-age pensions are left out: see the comment in the code)
    2025-2070   the official projection: Study Committee on Ageing (July 2026, all pensions)
    Where the sources overlap they agree within about 0.2 points. Before 1980: the 1960-1980
    path (Planning Bureau + National Bank), joined to the 1980 value. After 2070: the 2070 value.
    2020 is kept: pensions were really paid that year."""
    oecd = ld.oecd_socx(PROGRAMME_TYPE="TP01", EXPEND_SOURCE="ES10", SPENDING_TYPE="C",
                        UNIT_MEASURE="PT_B1GQ")
    eurostat, _ = ld.eurostat("spr_exp_pens", columns="spdepb", unit="PC_GDP", spdepm="TOTAL",
                              spdepb=["OLD", "AOLD", "SRV"])
    # AOLD = anticipated (early) old-age pensions: in Belgium 0.01% of GDP in 2008-09 only. They are
    # left out (including them would change the ratios in graph 2 by at most 0.001).
    eurostat = eurostat[["OLD", "SRV"]].sum(axis=1, min_count=2).dropna()
    projection = ld.pension_projection()
    spending = pd.concat([oecd[oecd.index < FIRST_EUROSTAT_YEAR],
                          eurostat[(eurostat.index >= FIRST_EUROSTAT_YEAR) & (eurostat.index < FIRST_PROJECTION_YEAR)],
                          projection[projection.index >= FIRST_PROJECTION_YEAR]])
    years = range(FIRST_YEAR, LAST_YEAR + 1)
    spending = spending.reindex(years).interpolate().bfill().ffill()
    if USE_1960_1980_PATH:
        path = ld.be_pensions_1960_1980()
        first = oecd.index.min()                 # 1980
        early = [y for y in years if y < first and y in path.index]
        spending.loc[early] = spending[first] * path[early] / path[first]
    return spending.rename("pension spending, % of GDP")


# =============================================================================================
# 2. PENSION AGE
# =============================================================================================

def pension_age():
    """The age at which people start drawing a pension, one value per year (see SETTINGS)."""
    observed = ld.exit_age()
    last_year, last_value = observed.index.max(), observed.iloc[-1]
    rise = pd.Series(FUTURE_PENSION_AGE_RISE, dtype=float)
    future_years = range(last_year + 1, LAST_YEAR + 1)
    future = pd.Series(last_value + np.interp(future_years, rise.index, rise.values), index=future_years)
    ages = pd.concat([observed, future]).reindex(range(FIRST_YEAR, LAST_YEAR + 1)).bfill()
    # the age at which Belgians start drawing a pension (see SETTINGS)
    national = ld.age_drawing_pension_be()
    first, last = national.index.min(), national.index.max()
    ages.loc[first:last] = national.reindex(range(first, last + 1)).interpolate().values
    ages.loc[NATIONAL_AGE_HELD_BACK_TO:first - 1] = national[first]
    # after the last national year: rise with the legal pension age (FUTURE_PENSION_AGE_RISE),
    # from the last national value
    after = range(last + 1, LAST_YEAR + 1)
    rise_after = np.interp(after, rise.index, rise.values) - np.interp(last, rise.index, rise.values)
    ages.loc[last + 1:] = national[last] + rise_after
    return ages.rename("pension age")


# =============================================================================================
# 3. POPULATION, PENSIONERS AND WORKERS BY AGE
# =============================================================================================

def population():
    """People by single age (columns 0 ... 99) and year (rows), extended to LAST_YEAR by copying
    the last projected year."""
    people = ld.population_by_age()
    return people.reindex(range(FIRST_YEAR, LAST_YEAR + 1)).ffill()


def share_drawing_pension(age_from, ages):
    """For one year: the share of people at each age who draw a pension, if everyone starts at
    `age_from` (which can be a fraction, e.g. 61.5).

    Someone "aged 61" is between 61.0 and 62.0 years old. With age_from = 61.5, half of them have
    passed 61.5, so the share at age 61 is 0.5; below 61 it is 0, from 62 on it is 1."""
    ages = np.asarray(ages, dtype=float)
    return np.clip(ages + 1 - age_from, 0, 1)


def pensioners_by_age(people, ages_from):
    """People drawing a pension, by age and year: the population times the share drawing a
    pension in that year. `ages_from` gives the pension age for every year."""
    shares = np.vstack([share_drawing_pension(ages_from[year], people.columns) for year in people.index])
    return people * shares


def workers_by_age(people, ages_from):
    """People in work, by age and year (see SETTINGS for the years without survey data)."""
    rates = ld.employment_rate_by_age().reindex(columns=people.columns, fill_value=0.0)
    first_survey, last_survey = rates.index.min(), rates.index.max()
    workers = pd.DataFrame(0.0, index=people.index, columns=people.columns)

    # survey years: rate x people
    survey_years = [y for y in people.index if first_survey <= y <= last_survey]
    workers.loc[survey_years] = people.loc[survey_years] * rates.loc[survey_years]

    # before the survey: first survey rates, scaled to follow total employment (AMECO)
    total_employment = ld.ameco(EMPLOYMENT_TOTAL_CODE)
    first_rates = rates.loc[first_survey]
    for year in [y for y in people.index if y < first_survey]:
        unscaled = people.loc[year] * first_rates
        target = workers.loc[first_survey].sum() * total_employment[year] / total_employment[first_survey]
        workers.loc[year] = unscaled * target / unscaled.sum()

    # after the survey: last rates; at older ages the profile moves up with the pension age
    last_rates = rates.loc[last_survey]
    age_numbers = np.asarray(people.columns, dtype=float)
    for year in [y for y in people.index if y > last_survey]:
        shift = ages_from[year] - ages_from[last_survey]
        shifted = np.interp(age_numbers - shift, age_numbers, last_rates.values)
        year_rates = np.where(age_numbers >= OLDER_WORKERS_FROM_AGE, shifted, last_rates.values)
        workers.loc[year] = people.loc[year] * year_rates

    # as many workers as the Study Committee on Ageing counts (see SETTINGS)
    if SCALE_TO_NATIONAL_EMPLOYMENT:
        official = ld.be_employment()
        scale = (official / workers.sum(axis=1)).reindex(workers.index).ffill().bfill()
        workers = workers.mul(scale, axis=0)
    return workers


# =============================================================================================
# 4. FOLLOWING ONE BIRTH YEAR THROUGH THE TABLES
# =============================================================================================

def follow_birth_year(table, birth_year):
    """The values of `table` (rows = years, columns = ages) for the people born in `birth_year`:
    in year t they are aged t - birth_year, so we read one cell per row along a diagonal.
    Returns a series indexed by year (only years where that age is in the table)."""
    cells = {year: table.at[year, year - birth_year] for year in table.index
             if (year - birth_year) in table.columns}
    return pd.Series(cells, dtype=float)
