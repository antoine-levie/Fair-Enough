"""
scenarios.py - what it would take to bring the debt down
========================================================
Each year:  debt = last year's debt x (1 + average rate) / (1 + growth) - primary balance - extra effort + other
(all in % of GDP; the primary balance is revenue minus spending, interest left out)

STARTING POINT  the Federal Planning Bureau's outlook of June 2026, with no new measures, to 2031. After 2031,
                growth and the primary balance stay at their 2031 level.
RATES           "official": the Planning Bureau's average rate, then its 2031 level.
                a number: the rate on new loans. The average rate moves there in a straight line over
                YEARS_TO_REFINANCE years, because old loans are replaced little by little.
EFFORT          the same every year from FIRST_YEAR to the target year: less spending or more taxes.
NOT COUNTED     cutting spending or raising taxes also slows the economy, so the real effort would be larger.
"""
import load_data as ld

# ---- settings to play with -----------------------------------------------------------------------
FIRST_YEAR = 2027                     # first year of the extra effort
YEARS_TO_REFINANCE = 10               # the federal debt has about 10 years left on average
BELGIAN_RATE = 0.0433                 # Belgian 10-year rate on 23 December 2026 (rekening.spiri.be)
GREEK_YEAR = 2010                     # "Greek rates": the average of this year (Eurostat)
TARGET = 60                           # the EU's reference value, % of GDP


def greek_rate():
    return ld.ten_year_rates()["EL"][GREEK_YEAR] / 100


def path(rates="official", effort=0.0, last=2050, start=FIRST_YEAR):
    """Debt by year, % of GDP, from the end of 2026. The effort begins in year `start`."""
    f = ld.official_forecast()
    debt = {FIRST_YEAR - 1: f.debt[FIRST_YEAR - 1]}
    first_rate = f.rate[FIRST_YEAR - 1]
    for y in range(FIRST_YEAR, last + 1):
        known = min(y, f.index[-1])
        official = f.debt[known - 1] * (1 + f.rate[known]) / (1 + f.growth[known]) - f.balance[known]
        other = f.debt[y] - official if y in f.index else 0       # what the Planning Bureau adds besides
        if rates == "official":
            rate = f.rate[known]
        else:
            rate = first_rate + (rates - first_rate) * min((y - FIRST_YEAR + 1) / YEARS_TO_REFINANCE, 1)
        debt[y] = debt[y - 1] * (1 + rate) / (1 + f.growth[known]) - f.balance[known] - (effort if y >= start else 0) + other
    return debt


def effort_needed(target, by, rates="official", start=FIRST_YEAR):
    """The extra effort, % of GDP every year, that brings the debt to `target` in year `by`."""
    at_zero, at_one = path(rates, 0, by)[by], path(rates, 1, by, start)[by]
    return (at_zero - target) / (at_zero - at_one)                 # the debt is linear in the effort


def deficit(year, rate, effort=0.0):
    """The government deficit in `year`, interest included, % of GDP."""
    f = ld.official_forecast()
    known, first_rate = min(year, f.index[-1]), f.rate[FIRST_YEAR - 1]
    average = first_rate + (rate - first_rate) * min((year - FIRST_YEAR + 1) / YEARS_TO_REFINANCE, 1)
    interest = path(rate, effort, year - 1)[year - 1] * average / (1 + f.growth[known])
    return interest - f.balance[known] - effort


def effort_for_deficit(target, by, rate):
    """The extra effort, % of GDP every year, that brings the deficit to `target` in year `by`."""
    at_zero, at_one = deficit(by, rate, 0), deficit(by, rate, 1)
    return (at_zero - target) / (at_zero - at_one)


def euros_per_person(percent_of_gdp):
    """% of GDP -> euros per person, children included, with the GDP and population of 2025."""
    return percent_of_gdp / 100 * ld.ameco("1.0.0.0.UVGD")[2025] * 1e6 / ld.ameco("1.0.0.0.NPTD")[2025]
