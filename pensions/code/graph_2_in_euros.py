"""
graph_2_in_euros.py
===================
Not one of the charts: graph 2 in euros. How much does one person of a generation pay in for
pensions over their life, on average, and how much do they get back?

METHOD   Graph 2 counts every amount as a share of what an average working person earns for the
         economy in that year (GDP per person working). Here, each share is multiplied by GDP per
         person working in 2025. So these are euros at today's wage level, not the euros people
         really paid in 1975 or will receive in 2060.
         Averages over everyone in the generation (counted at age 20), whether they worked or not.
         "Pays in" is all the money that pays for pensions: social contributions and taxes.
DATA     As in graph 2
OUTPUT   None: it prints the numbers quoted in README.md
RUN      python3 code/graph_2_in_euros.py
"""

import graph_2_lifetime_benefits_vs_contributions as graph_2
import load_data as ld
import pension_model as pm

BIRTH_YEARS = [1950, 1960, 1970, 1980, 1990, 2000]
GDP_CODE = "BEL.1.0.0.0.UVGD"          # AMECO: GDP at current prices, billion euro
YEAR = 2025                            # whose euros


def in_euros(birth_year, tables, one_percent):
    """What one person born in birth_year pays in and gets back on average, in euros of YEAR."""
    people_at_20 = tables["people"].at[birth_year + 20, 20]
    return [pm.follow_birth_year(tables[part], birth_year).sum() / people_at_20 * one_percent
            for part in ("paid", "received")]


if __name__ == "__main__":
    tables = graph_2.yearly_tables()
    gdp_per_worker = ld.ameco(GDP_CODE)[YEAR] * 1e9 / tables["workers"].loc[YEAR].sum()
    print(f"GDP per person working in {YEAR}: {gdp_per_worker:,.0f} euro")
    print("Born    pays in    gets back   difference")
    for birth_year in BIRTH_YEARS:
        paid, received = in_euros(birth_year, tables, gdp_per_worker / 100)
        print(f"{birth_year}  {paid:9,.0f}  {received:9,.0f}  {received - paid:+9,.0f}")
