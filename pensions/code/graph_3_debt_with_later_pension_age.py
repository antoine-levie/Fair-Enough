"""
graph_3_debt_with_later_pension_age.py
======================================
FT chart: "France's debt to GDP ratio would be far lower if its pension age had followed peer
          countries" (government debt, % of GDP: actual vs if following other countries' pension ages)

Belgian version: Belgian government debt since 1983, actual and if Belgium had followed French,
German or Danish pension ages (Germany and Denmark are the FT's two peers for France).

METHOD (the FT's)
  1. Start from who actually draws a pension: everyone above the age at which Belgians start
     drawing one (pension_model.pension_age: 62.1 in 2006, 63.3 in 2025, from the Federal
     Pension Service's counts of pensioners by age).
  2. Move that age up by x years. The youngest x years of pensioners drop out, so fewer people
     draw a pension. Pension spending falls by the same share as the number of pensioners
     (every pensioner is assumed to cost the same).
  3. Each year's saving lowers the debt. A lower debt also means less interest to pay, so the
     savings grow over time: gap(t) = gap(t-1) x (1 + interest rate) + saving(t).
  4. Debt in the "what if" = actual debt - gap, divided by actual GDP.
  As in the FT, nothing else changes: GDP, taxes and other spending stay as they were. (In
  reality people working longer would also pay more taxes, so this understates the effect; but
  some would draw other benefits instead, which overstates it.)

WHICH "LATER" (SETTINGS)
  Each line in SCENARIOS is either a number of years (e.g. 2 = always two years later than the
  Belgian age), or an OECD country code (e.g. "DEU" = German pension ages, as in the FT): then
  x = that country's age minus Belgium's, year by year (negative = the pension starts earlier,
  as with France's lower legal age). Which age is set by
  AGE_MEASURE: "statutory" = the legal pension age (data/ALL_statutory_pension_ages.csv: Belgium,
  France, Germany, Denmark) or "exit_age" = the OECD effective labour market exit age (what people
  actually do; data/BE_oecd_pensions_at_a_glance.csv, which would need the other countries added).
  SHARE_OF_THE_GAP applies only part of that gap (1 = all of it).
  The FT's recipe: legal ages and about a third of the gap. Run for France, the same model comes
  closest to both of the FT's French lines with 0.34 of the gap (on average 3.1 points of GDP from
  its German line and 1.5 from its Danish line; with the full gap, 30 and 65 points).

DATA     AMECO: GDP, government debt, implicit interest rate (from 1996; before that the
         10-year bond rate); pension spending, population and pension age as in pension_model.py
OUTPUT   output/graph_3_debt_with_later_pension_age/
RUN      python3 code/graph_3_debt_with_later_pension_age.py
"""

import textwrap

import pandas as pd

import chart_style as style
import load_data as ld
import pension_model as pm

# =============================================================================================
# SETTINGS
# =============================================================================================

OUT = style.OUTPUT_DIR / "graph_3_debt_with_later_pension_age"
START_YEAR = 1983           # first year with a later pension age (the FT starts in 1983)
END_YEAR = 2025             # last year shown (in the AMECO file of November 2026, 2025 is actual)

# name of the line -> years later (a number) or an OECD country code (see the top of this file)
SCENARIOS = {"With French pension ages": "FRA",           # the FT's recipe, with the FT's peers and France
             "With German pension ages": "DEU",
             "With Danish pension ages": "DNK"}

# For a country code in SCENARIOS: which age to compare, and how much of the gap to apply.
# The FT's recipe: legal ages (data/ALL_statutory_pension_ages.csv, with sources) and 0.34 of the
# gap, the one share that brings both French lines of the same model closest to the FT's.
AGE_MEASURE = "statutory"       # "statutory" (the law, as the FT) or "exit_age" (OECD, what people do)
SHARE_OF_THE_GAP = 0.34         # 1.0 = the full gap in ages

# AMECO codes (general government of Belgium)
GDP_CODE = "BEL.1.0.0.0.UVGD"             # GDP at current prices, billion euro
DEBT_CODE = "BEL.1.0.0.0.UDGGL"           # gross debt, billion euro (linked series)
INTEREST_CODE = "BEL.1.0.0.0.AYIGD"       # interest paid, % of last year's debt (from 1996)
BOND_RATE_CODE = "BEL.1.1.0.0.ILN"        # 10-year government bond rate, used before 1996

COLOURS = {"Actual": style.RED, "Pension 2 years later": style.BLUE, "Pension 4 years later": style.BLUE_LIGHT,
           "With French pension ages": style.BLUE_DARK, "With German pension ages": style.BLUE,
           "With Danish pension ages": style.BLUE_LIGHT}

TITLE = ("With Denmark's pension ages, Belgium's debt would be 82% of GDP\n"
         "instead of 108%; with France's, it would be 131%")
SUBTITLE = "Belgian government debt as a % of GDP: actual vs if following other countries' pension ages"
# As little text on the chart as the FT's; the details (the ages, each country's legal ages, what
# is held fixed) are in README.md
NOTE = ("The 'what if' lines move the age at which Belgians start drawing a pension by "
        + ("about a third of" if abs(SHARE_OF_THE_GAP - 1 / 3) < 0.05 else
           "the whole" if SHARE_OF_THE_GAP == 1 else f"{SHARE_OF_THE_GAP:g} times")
        + " the gap in "
        + ("legal pension ages" if AGE_MEASURE == "statutory" else "the ages at which people stop working")
        + " since 1983 (the FT's method). Interest payments change too.")
SOURCE = "Sources: AMECO, Eurostat, Federal Pension Service, pension laws. After the FT graphic by John Burn-Murdoch"


# =============================================================================================
# DATA
# =============================================================================================

def years_later(setting, years, age_measure=AGE_MEASURE, share=SHARE_OF_THE_GAP):
    """How many years later the pension starts, for each year: a number gives that number every
    year; a country code gives share x (that country's age - Belgium's), with the age measured as
    set by age_measure ("exit_age" or "statutory"). Below 0 = the pension starts earlier."""
    if isinstance(setting, (int, float)):
        return pd.Series(float(setting), index=years)
    age = {"exit_age": ld.exit_age, "statutory": ld.statutory_pension_age}[age_measure]
    gap = share * (age(setting) - age())
    return gap.reindex(years).interpolate().bfill().ffill()


def interest_rate(years):
    """Average interest rate paid on the debt (as a fraction, e.g. 0.05), each year.
    From 1996: AMECO's implicit rate (interest paid / debt at the end of the year before).
    Before 1996: the 10-year bond rate (in 1996 the two were 6.6% and 6.5%)."""
    implicit = ld.ameco(INTEREST_CODE)
    bonds = ld.ameco(BOND_RATE_CODE)
    rate = pd.concat([bonds[bonds.index < implicit.index.min()], implicit])
    return rate.reindex(years) / 100


def get_data(age_measure=AGE_MEASURE, share=SHARE_OF_THE_GAP):
    """One row per year: actual debt (% of GDP) and debt in each scenario, plus the parts.
    age_measure and share: see SETTINGS."""
    years = range(START_YEAR, END_YEAR + 1)
    gdp = ld.ameco(GDP_CODE).reindex(years)
    debt = ld.ameco(DEBT_CODE).reindex(years)
    rate = interest_rate(years)
    pension_spending = pm.pension_spending().reindex(years) / 100 * gdp      # billion euro
    people = pm.population()
    age_from = pm.pension_age()
    pensioners = pm.pensioners_by_age(people, age_from).sum(axis=1).reindex(years)

    table = pd.DataFrame({"Actual": debt / gdp * 100})
    for name, setting in SCENARIOS.items():
        later = age_from.copy()
        x = years_later(setting, years, age_measure, share)
        later.loc[list(years)] += x
        fewer = 1 - pm.pensioners_by_age(people, later).sum(axis=1).reindex(years) / pensioners
        saving = pension_spending * fewer                                     # billion euro
        gap, gaps = 0.0, {}
        for year in years:
            gap = gap * (1 + rate[year]) + saving[year]                      # savings + interest saved
            gaps[year] = gap
        gaps = pd.Series(gaps)
        table[name] = (debt - gaps) / gdp * 100
        table[f"{name}: pensioners fewer by (%)"] = fewer * 100
        table[f"{name}: debt lower by (bn euro)"] = gaps
        if isinstance(setting, str):                                         # another country's ages
            table[f"{name}: pension starts later by (years)"] = x
    table["Interest rate used (%)"] = rate * 100
    table["Pension spending (bn euro)"] = pension_spending
    return table


# =============================================================================================
# DRAW
# =============================================================================================

def main():
    """Make graph 3: save its numbers as CSV, then draw it and save it as PNG and PDF."""
    print("Graph 3: debt if the pension had started later")
    data = get_data()
    style.save_table(data, OUT, "debt_with_later_pension_age")

    # labels at the line ends on two lines if long ("Pension 2 years later" -> "Pension 2" / "years later")
    labels = {name: textwrap.fill(name, 12) for name in ["Actual"] + list(SCENARIOS)}
    lines = data[list(labels)].rename(columns=labels)
    colours = {labels[name]: COLOURS[name] for name in labels}
    fig, ax = style.line_chart(lines, colours, TITLE, SUBTITLE, NOTE, SOURCE, y_step=20,
                               y_range=(0, 160), x_range=(START_YEAR, END_YEAR))
    for name in lines.columns:                       # a dot at the end of each line, as in the FT
        ax.plot([END_YEAR], [lines.at[END_YEAR, name]], "o", color=colours[name], markersize=5, zorder=4)
    style.save(fig, OUT, "debt_with_later_pension_age")


if __name__ == "__main__":
    main()
