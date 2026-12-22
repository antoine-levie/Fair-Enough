"""
what_if_legal_age_followed_exactly.py
=====================================
Not one of the charts: an extra question about graph 3. What would Belgian debt be today if every
Belgian had started their pension exactly at the legal age since 1983? Our own legal age, or the
French, German or Danish one.

METHOD   The same calculation as graph 3 (graph_3_debt_with_later_pension_age.py), with one
         difference. Graph 3 moves the age at which Belgians really start their pension by about a
         third of the gap between two legal ages. Here, that age is replaced by the legal age itself.
DATA     As in graph 3
OUTPUT   None: it prints the numbers quoted in README.md
RUN      python3 code/what_if_legal_age_followed_exactly.py
"""

import graph_3_debt_with_later_pension_age as graph_3
import load_data as ld
import pension_model as pm

COUNTRIES = {"Belgium": None, "France": "FRA", "Germany": "DEU", "Denmark": "DNK"}


def debt_if_followed(country_code):
    """Debt in the last year (% of GDP) and how much lower it is (billion euro), if every Belgian had
    started their pension exactly at that country's legal age (None = Belgium's own)."""
    legal = ld.statutory_pension_age(country_code) if country_code else ld.statutory_pension_age()
    years = range(graph_3.START_YEAR, graph_3.END_YEAR + 1)
    shift = (legal - pm.pension_age()).reindex(years).interpolate().bfill().ffill()

    normal = graph_3.SCENARIOS, graph_3.years_later
    graph_3.SCENARIOS, graph_3.years_later = {"followed": "followed"}, lambda *args, **kwargs: shift
    try:
        table = graph_3.get_data()
    finally:
        graph_3.SCENARIOS, graph_3.years_later = normal          # put graph 3's own settings back
    last = table.loc[graph_3.END_YEAR]
    return last["Actual"], last["followed"], last["followed: debt lower by (bn euro)"]


if __name__ == "__main__":
    print(f"Belgian debt in {graph_3.END_YEAR} if everyone had started their pension exactly at the legal age of:")
    for name, code in COUNTRIES.items():
        actual, followed, lower = debt_if_followed(code)
        print(f"  {name:8} {followed:6.1f}% of GDP (actual: {actual:.1f}%), {lower:5.0f} billion euro lower")
