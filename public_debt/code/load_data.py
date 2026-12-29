"""
load_data.py - reads the files in data/ and turns them into one table per topic
===============================================================================
Every function returns a pandas table with one row per year. Sources: data/README.md.
"""
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
LAST_DATA_YEAR = 2025            # AMECO's later years are forecasts
PRICES_OF = 2025                 # euros are shown in the prices of this year


@lru_cache(None)
def _ameco(file):
    t = pd.read_csv(DATA / file)
    years = [c for c in t.columns if c.isdigit()]
    t = t.set_index("CODE")[years].apply(pd.to_numeric, errors="coerce")
    t.columns = t.columns.astype(int)
    return t


def ameco(code, spring_2014=False):
    """One Belgian AMECO series. spring_2014: the older edition, which has balances before 1995."""
    return _ameco("BE_ameco_spring2014.csv" if spring_2014 else "BE_ameco.csv").loc["BEL." + code].dropna()


def imf(indicator):
    t = pd.read_csv(DATA / "BE_imf_public_finances.csv")
    return t[t.indicator == indicator].set_index("year")["value"]


def _sdmx(file, column, **keep):
    """A National Bank or Eurostat table: rows = years, one column per code in `column`."""
    t = pd.read_csv(DATA / file)
    for c in t.columns:
        if c not in ("OBS_VALUE", "TIME_PERIOD") and t[c].dtype == object:
            t[c] = t[c].str.split(":").str[0]                    # "WLR: Walloon Region" -> "WLR"
    for c, value in keep.items():
        t = t[t[c] == value]
    t = t.assign(year=t.TIME_PERIOD.astype(int), value=pd.to_numeric(t.OBS_VALUE, errors="coerce"))
    return t.pivot(index="year", columns=column, values="value")


def debt_per_person():
    """Debt in % of GDP, and in euros per person and per person in work (prices of 2025).
    Before 1969 the IMF's series is scaled to meet AMECO's in 1969: a rough estimate."""
    official, long = ameco("1.0.319.0.UDGGL"), imf("d")
    debt = pd.concat([long.loc[1960:1968] * official[1969] / long[1969], official])
    gdp, price = ameco("1.0.0.0.UVGD"), ameco("3.1.0.0.PCPH")
    euros = debt / 100 * gdp * 1e6 * price[PRICES_OF] / price                 # GDP in bn, people in thousands
    return pd.DataFrame({"Debt, % of GDP": debt, "Debt per person": euros / ameco("1.0.0.0.NPTD"),
                         "Debt per person in work": euros / ameco("1.0.0.0.NETD")}).dropna(how="all")


def debt_and_interest():
    """Debt and interest since 1970, % of GDP; interest in % of revenue; average rate on the debt."""
    debt, gdp = ameco("1.0.319.0.UDGGL"), ameco("1.0.0.0.UVGD")
    new, old = ameco("1.0.319.0.UYIG"), ameco("1.0.319.0.UYIG", spring_2014=True)
    interest = pd.concat([old.loc[1970:new.index[0] - 1], new])
    rev_new = ameco("1.0.319.0.URTG")
    revenue = pd.concat([imf("rev").loc[1970:rev_new.index[0] - 1], rev_new])
    rate = 100 * interest * gdp / (debt * gdp).shift(1)
    return pd.DataFrame({"Debt": debt, "Interest": interest, "Interest, % of revenue": 100 * interest / revenue,
                         "Average rate on the debt": rate}).loc[1970:]


def why_debt_changed():
    """Yearly change in the debt ratio (points of GDP) split in three: the deficit before interest,
    interest against growth (the "snowball"), and everything else (bank rescues, share purchases...).
    1970-1994 from AMECO's spring 2014 edition, 1995-2025 from the current one."""
    out = []
    for old, first, last in ((True, 1970, 1994), (False, 1995, LAST_DATA_YEAR)):
        debt, gdp = ameco("1.0.0.0.UDGGL", old), ameco("1.0.0.0.UVGDH", old)
        interest, balance = ameco("1.0.0.0.UYIG", old), ameco("1.0.0.0.UBLGI", old)
        ratio = 100 * debt / gdp
        t = pd.DataFrame({"Deficit before interest": -100 * balance / gdp,
                          "Interest against growth": 100 * (interest + debt.shift(1)) / gdp - ratio.shift(1),
                          "Total": ratio.diff()})
        t.insert(2, "Other", t["Total"] - t.iloc[:, 0] - t.iloc[:, 1])
        out.append(t.loc[first:last])
    return pd.concat(out)


def debt_by_level():
    """Debt of each level of government, % of GDP, 1998-2025. "Owed to each other" is taken off."""
    names = {"S1311": "Federal", "S1312": "Communities and regions", "S1313": "Local", "S1314": "Social security",
             "ISC": "Owed to each other", "S1300": "Total"}
    t = _sdmx("BE_nbb_debt_by_level.csv", "GSECTOR")[list(names)].rename(columns=names)
    return (t / 10).div(ameco("1.0.0.0.UVGD"), axis=0).dropna()


def regional_debt_per_resident():
    """Each region's own debt per resident, in euros of 2025, 1998-2024."""
    debt = _sdmx("BE_nbb_debt_communities_regions.csv", "ENTITY", ITEM="CGD") * 1e6
    people = _sdmx("BE_nbb_population_regions.csv", "NUTS")
    price = ameco("3.1.0.0.PCPH")
    t = pd.DataFrame({"Brussels": debt["BCR"] / people["100"], "Wallonia": debt["WLR"] / people["300"],
                         "Flanders": debt["FLC"] / people["200"],
                         "French Community": debt["FRC"] / (people["100"] + people["300"])})
    return t.mul(price[PRICES_OF] / price, axis=0).dropna()


def debt_holders():
    """Who holds the debt, % of the total, 1995-2025."""
    t = _sdmx("BE_nbb_debt_holders.csv", "BREAKDOWN")
    return pd.DataFrame({"Abroad": 100 * t["W1"] / t["CGD"], "In Belgium": 100 * t["W2"] / t["CGD"]})


def other_countries_debt():
    return _sdmx("ALL_gov_10dd_edpt1.csv", "geo")


def ten_year_rates():
    return _sdmx("ALL_irt_lt_mcby_a.csv", "geo")


def interest_per_person():
    """Interest paid by all governments, euros of 2025 per person."""
    euros = debt_and_interest()["Interest"] / 100 * ameco("1.0.0.0.UVGD") * 1e6
    price = ameco("3.1.0.0.PCPH")
    return (euros * price[PRICES_OF] / price / ameco("1.0.0.0.NPTD")).dropna()


def interest_while_young(first_age=20, last_age=39):
    """Interest per person (euros of 2025) added up over the years each generation was 20 to 39. Index: year of birth."""
    interest = interest_per_person().loc[:LAST_DATA_YEAR]
    born = range(interest.index[0] - first_age, LAST_DATA_YEAR - last_age + 1)
    return pd.Series({b: interest.loc[b + first_age:b + last_age].sum() for b in born})


def deficit_and_investment():
    """What all governments borrow and what they invest in a year, % of GDP, 1995-2025. Below zero: a surplus."""
    return pd.DataFrame({"Deficit": -ameco("1.0.319.0.UBLG"), "Investment": ameco("1.0.319.0.UIGG0")}).loc[1995:LAST_DATA_YEAR]


def interest_and_other_spending():
    """Interest, education, police and defence, % of all government spending, 1995-2024."""
    spending = _sdmx("BE_gov_10a_exp.csv", "cofog99")                       # million euros
    interest = debt_and_interest()["Interest"] / 100 * ameco("1.0.0.0.UVGD") * 1000
    t = pd.DataFrame({"Interest": interest, "Education": spending["GF09"], "Police and justice": spending["GF03"],
                      "Defence": spending["GF02"]})
    return (100 * t.div(spending["TOTAL"], axis=0)).dropna()


def greek_rate_paid():
    """Average rate Greece paid on its whole debt, %: interest divided by the debt a year earlier."""
    interest = _sdmx("ALL_gov_10a_main_interest.csv", "geo")["EL"]
    gdp = _sdmx("EL_nama_10_gdp.csv", "geo")["EL"]
    debt = other_countries_debt()["EL"] * gdp
    return (100 * interest * gdp / debt.shift(1)).dropna()


def official_forecast():
    """The Federal Planning Bureau's outlook of June 2026, 2025-2031: debt and primary balance (% of GDP),
    growth of GDP in euros and average rate on the debt (both as fractions)."""
    def line(sheet, starts):
        t = pd.read_excel(DATA / "DATA_FOR_MLT_NL.xlsx", sheet_name=sheet, header=None)
        years = t.iloc[2]
        for _, row in t.iterrows():
            if any(isinstance(c, str) and c.strip().lower().startswith(starts) for c in row[:3]):
                return pd.Series({int(y): float(v) for y, v in zip(years, row) if isinstance(y, (int, float)) and y == y})
        raise KeyError(starts)
    debt = line("T01", "overheidsschuld (in %")
    try:
        gdp = line("T03", "bbp")
    except KeyError:
        gdp = line("T03", "bruto binnenlands product")
    interest, balance = line("T17", "b. rentelasten"), line("T17", "4. primair saldo")
    t = pd.DataFrame({"debt": debt, "balance": 100 * balance / gdp, "growth": gdp / gdp.shift(1) - 1,
                      "rate": interest / (debt / 100 * gdp).shift(1)})
    return t.loc[2025:2031]
