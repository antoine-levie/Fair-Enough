"""
check_graphs.py - checks the numbers behind the charts against other sources
============================================================================
RUN      python3 public_debt/code/check_graphs.py     (make_all_graphs.py also runs it)
If you change a setting or update the data, a check may fail: read it, then correct the expected number.
"""
import graph_3_why_the_debt_changed as g3
import graph_4_what_it_would_take as g4
import load_data as ld
import scenarios as sc


def main():
    results = []

    def check(what, value, expected, tolerance):
        ok = abs(value - expected) <= tolerance
        results.append(ok)
        print(f"  {'OK ' if ok else 'NOT OK'} {what}: {value:,.2f} (expected {expected:,.2f}, ± {tolerance:g})")

    debt, people = ld.debt_and_interest(), ld.debt_per_person()["Debt per person"]
    check("debt 2025, AMECO against Eurostat", debt.Debt[2025], ld.other_countries_debt()["BE"][2025], 0.1)
    check("debt 2025, AMECO against the National Bank", debt.Debt[2025], ld.debt_by_level()["Total"][2025], 0.1)
    levels = ld.debt_by_level()
    check("levels of government add up to the total", levels.drop(columns="Total").sum(axis=1)[2025], levels.Total[2025], 0.01)
    check("interest 1995, new against old AMECO", debt.Interest[1995], ld.ameco("1.0.319.0.UYIG", True)[1995], 0.3)
    check("interest 1980, AMECO against the IMF", debt.Interest[1980], ld.imf("ie")[1980], 0.3)
    check("debt per person 2025, euros", people[2025], 58209, 5)
    check("debt per person 1974, euros of 2025", people[1974], 14477, 5)
    why = ld.why_debt_changed()
    for year, deficit, snowball in ((1981, 7.38, 4.69), (1993, -3.29, 7.04), (2008, -2.93, 2.01), (2025, 2.95, -1.22)):
        check(f"{year}, deficit before interest, against rekening.spiri.be", why.iloc[:, 0][year], deficit, 0.02)
        check(f"{year}, interest against growth, against rekening.spiri.be", why.iloc[:, 1][year], snowball, 0.02)
    check("1985-1993, total change", g3.by_period()["Total"].iloc[1], 23.65, 0.1)
    start = ld.official_forecast().debt[2026]
    check("debt 2036 with official rates, against rekening.spiri.be", sc.path(last=2036)[2036], 137.3, 0.1)
    check("effort to keep the debt stable to 2036, against rekening.spiri.be", sc.effort_needed(start, 2036), 2.74, 0.01)
    check("effort for 10 points less by 2036, against rekening.spiri.be", sc.effort_needed(start - 10, 2036), 3.73, 0.01)
    check("variants: rate Greece paid, highest of 2010-2012", ld.greek_rate_paid().loc[2010:2012].max(), 4.74, 0.01)
    check("variants: interest per person 2025, euros", ld.interest_per_person()[2025], 1219, 1)
    check("variants: interest at ages 20 to 39, born 1965, euros", ld.interest_while_young()[1965], 66796, 5)
    budget = ld.deficit_and_investment()
    check("variants: deficit 2025, against deficit before interest + interest", budget.Deficit[2025], why.iloc[:, 0][2025] + debt.Interest[2025], 0.02)
    spending = ld.interest_and_other_spending()
    check("variants: education 2024, % of spending, against pensions chart 1", spending.Education[2024], 11.716, 0.01)
    check("variants: interest 2024, % of spending, against AMECO's total spending", spending.Interest[2024], 100 * 2.19629 / 54.14059, 0.05)
    late = sc.effort_needed(60, 2050, sc.BELGIAN_RATE, 2037)
    check("variants: starting in 2037 still reaches the target", sc.path(sc.BELGIAN_RATE, late, 2050, 2037)[2050], 60, 0.01)
    effort = sc.effort_for_deficit(3, 2030, sc.BELGIAN_RATE)
    check("variants: the effort brings the deficit to 3%", sc.deficit(2030, sc.BELGIAN_RATE, effort), 3, 0.01)
    for goal, (target, by) in g4.goals().items():
        for name, rate in g4.rates().items():
            check(f"target reached: {goal.split(chr(10))[0]}, {name}", sc.path(rate, sc.effort_needed(target, by, rate), by)[by], target, 0.01)
    print(f"{sum(results)}/{len(results)} checks OK")


if __name__ == "__main__":
    main()
