"""
check_graphs.py - checks the numbers behind the three graphs
============================================================
RUN      python3 code/check_graphs.py        (after making the graphs; make_all_graphs.py runs it)

Each check prints PASS or FAIL. The checks read the CSVs the graphs saved and compare them with
numbers rebuilt in a different way (plain pandas on the raw files, a second source, or a rule the
model must obey). The titles quote numbers, so each title has a check: if you change a setting
and a title stops being true, its check fails; then change the title.
"""

import pandas as pd

import chart_style as style
import graph_1_pensions_vs_other_spending as graph_1_settings
import load_data as ld
import pension_model as pm

DATA = ld.DATA_DIR      # pensions/data/
results = []            # True / False for every check run, for the count at the end


def check(description, ok):
    """Record one check and print it as PASS or FAIL with its description."""
    results.append(ok)
    print(f"  {'PASS' if ok else 'FAIL'}  {description}")


def saved(folder, name):
    """The CSV a graph saved, or None if that graph was not made (e.g. its data is missing)."""
    path = style.OUTPUT_DIR / folder / f"{name}.csv"
    if not path.exists():
        print(f"  (skipped: {path.name} not made yet)")
        return None
    return pd.read_csv(path, index_col=0, encoding="utf-8-sig")


def graph_1():
    """Graph 1: its shares rebuilt straight from the Eurostat file, and the numbers in its title."""
    print("Graph 1: pensions vs other spending")
    table = saved("graph_1_pensions_vs_other_spending", "pensions_vs_other_spending")
    if table is None:
        return
    red = table.columns[0]                                  # "Old age" (or "Old age & survivors")
    codes = ["GF1002", "GF1003"] if "survivors" in red else ["GF1002"]
    # rebuild the numbers straight from the raw file, without load_data.py
    raw = pd.read_csv(DATA / "BE_gov_10a_exp.csv", dtype=str)
    raw["OBS_VALUE"] = raw["OBS_VALUE"].astype(float)
    by_year = raw.pivot(index="TIME_PERIOD", columns="cofog99", values="OBS_VALUE")
    old_age = by_year[codes].sum(axis=1) / by_year["TOTAL"] * 100
    other_codes = [code for codes in graph_1_settings.OTHERS.values() for code in codes]   # the graph's own codes
    others = by_year[other_codes].sum(axis=1) / by_year["TOTAL"] * 100
    check(f"2024 {red.lower()} = {old_age['2024']:.2f}% of spending (graph: {table.at[2024, red]:.2f})",
          abs(old_age["2024"] - table.at[2024, red]) < 0.01)
    check(f"2024 the five others together = {others['2024']:.2f}% (graph: {table.at[2024, 'All five combined']:.2f})",
          abs(others["2024"] - table.at[2024, "All five combined"]) < 0.01)
    if red == "Old age":
        check(f"Title '19%, up from 14% in 2001, against 23%': {old_age['2024']:.1f}, {old_age['2001']:.1f}, "
              f"{others['2024']:.1f}", [round(old_age["2024"]), round(old_age["2001"]), round(others["2024"])] == [19, 14, 23])


def graph_2():
    """Graph 2: the pay-as-you-go rule, the data read from the yearbooks, PensionStat and the
    Datawarehouse, the pension age, the workers, spending before 1980, and the title's numbers."""
    print("Graph 2: lifetime benefits vs contributions")
    table = saved("graph_2_lifetime_benefits_vs_contributions", "lifetime_benefits_vs_contributions")
    if table is None:
        return
    ratio = table["benefits / contributions"]
    # pay-as-you-go rule: every year, all pensioners together receive what all workers pay in
    people, age = pm.population(), pm.pension_age()
    pensioners, workers = pm.pensioners_by_age(people, age), pm.workers_by_age(people, age)
    spending = pm.pension_spending()
    paid = workers.sum(axis=1) * spending
    received = pensioners.sum(axis=1) * spending * workers.sum(axis=1) / pensioners.sum(axis=1)
    check("Every year, what pensioners receive = what workers pay in (the pay-as-you-go rule)",
          ((paid - received).abs() < 1e-6 * paid).all())
    # the Federal Pension Service's counts, as read from the yearbooks: every row must add up
    sfp = pd.read_csv(DATA / "BE_sfp_beneficiaries_by_age.csv")
    parts = sfp[["menage", "isole_marie", "isole_non_marie", "retraite_et_survie", "survie"]].sum(axis=1)
    check(f"Pension Service yearbooks {sfp['year'].min()}-{sfp['year'].max()}: in all {len(sfp)} rows, "
          "total = the sum of the categories", (sfp["total"] == parts).all())
    # the age worked out from them, against an independent source: Partena's payroll data put the
    # average age at which pensions start at about 63.8 every year from 2016 to 2024
    age = ld.age_drawing_pension_from_sfp().loc[2016:2024]
    check(f"Age at which Belgians start drawing a pension, from the yearbooks, 2016-2024: "
          f"{age.min():.2f}-{age.max():.2f} (Partena: about 63.8; limit 0.3 away)", (age - 63.8).abs().max() <= 0.3)
    # PensionStat (all three schemes), as read by code/data_prep/read_pensionstat.py: January 2025 must be the
    # 2,674,520 pensioners PensionStat gives on its page; and civil servants start their pension
    # earlier, so the age counting them must be below the yearbooks' age in every year
    once = ld.pensionstat_pensioners()
    january_2025 = once.loc[once["year"] == 2025, "number"].sum()
    check(f"PensionStat, January 2025: {january_2025:,} pensioners (its website: 2,674,520)", january_2025 == 2_674_520)
    all_schemes, yearbooks = ld.age_drawing_pension_all_schemes(), ld.age_drawing_pension_from_sfp()
    gap = (yearbooks - all_schemes).dropna()
    check(f"Age at which pensions start, civil servants included, {gap.index.min()}-{gap.index.max()}: "
          f"{all_schemes.min():.2f}-{all_schemes.max():.2f}, {gap.min():.2f}-{gap.max():.2f} years below the "
          "yearbooks' age every year", (gap > 0).all())
    # the social security Datawarehouse's civil-service pensioners (typed in by hand from the app):
    # in every year where the app shows a total, the age groups must add up to it (a hidden count
    # "1-3" may be 1, 2 or 3); and the yearbooks + those of them with a civil-service pension only,
    # shifted to PensionStat in 2019, must land on PensionStat in 2020, a year not used for the shift
    bcss = ld.bcss_civil_service_pensioners()
    sums_ok = True
    for (year, who), rows in bcss.groupby(["year_Q4", "pensioners"]):
        groups = rows[rows["age_group"] != "TOTAL"]["persons"]
        low = groups.replace("1-3", "1").astype(int).sum()
        high = groups.replace("1-3", "3").astype(int).sum()
        total = rows.loc[rows["age_group"] == "TOTAL", "persons"]
        sums_ok &= total.empty or low <= int(total.iloc[0]) <= high
    with_civil = ld.age_drawing_pension_with_civil_servants()
    shifted_2020 = with_civil[2020] + all_schemes[2019] - with_civil[2019]
    check(f"Datawarehouse civil-service pensioners {bcss['year_Q4'].min()}-{bcss['year_Q4'].max()}: age groups add "
          f"up to the app's totals; yearbooks + civil servants give {shifted_2020:.2f} for 2020 (PensionStat: "
          f"{all_schemes[2020]:.2f}; limit 0.05 away)", sums_ok and abs(shifted_2020 - all_schemes[2020]) <= 0.05)
    # workers: before scaling, our count (Labour Force Survey) must be close to the Study Committee's
    # (administrative records) in the observed years 2000-2025: the scaling is a small correction
    # there, not a different idea of who works. It is 0-5% below it (2-3% in most years)
    pm_setting = pm.SCALE_TO_NATIONAL_EMPLOYMENT
    pm.SCALE_TO_NATIONAL_EMPLOYMENT = False
    ours = pm.workers_by_age(people, pm.pension_age()).sum(axis=1)
    pm.SCALE_TO_NATIONAL_EMPLOYMENT = pm_setting
    official = ld.be_employment()
    gap = (ours / official - 1).loc[2000:2025].abs().max()
    check(f"Workers 2000-2025: before scaling, our count is within {gap:.1%} of the Study Committee's "
          "employment (limit 5%)", gap <= 0.05)
    check("Workers 2000-2070 = the Study Committee's employment, after scaling",
          ((workers.sum(axis=1) / official - 1).dropna().abs() < 1e-9).all())
    # Pension spending before 1980: the Planning Bureau / National Bank path, scaled so that 1980
    # meets the OECD value used from 1980 (no step between 1979 and 1980)
    spending = pm.pension_spending()
    path = ld.be_pensions_1960_1980()
    scaled = path.loc[1960:1979] * spending[1980] / path[1980]
    check(f"Pension spending 1960-1979 = the Planning Bureau / National Bank series x {spending[1980] / path[1980]:.3f}, "
          f"meeting the OECD's 1980 value ({spending[1980]:.2f}% of GDP): 1960 {spending[1960]:.2f}%, "
          f"1979 {spending[1979]:.2f}%", ((spending.loc[1960:1979] - scaled).abs() < 1e-9).all())
    fifties = ratio.loc[1950:1959].mean()
    around_2000 = ratio.loc[1998:2002]
    check(f"Title '1950s get back 60% more': average for 1950-59 = {fifties:.2f} (within 1.55-1.65)",
          1.55 <= fifties < 1.65)
    check(f"Title 'around 2000 less than 10% more': 1998-2002 between {around_2000.min():.2f} and "
          f"{around_2000.max():.2f} (within 1.00-1.10)", (around_2000 >= 1.0).all() and (around_2000 < 1.10).all())
    decades = ratio.groupby(ratio.index // 10 * 10).mean()
    check("Each decade of birth gets a worse deal than the decade before: "
          + ", ".join(f"{d}s {v:.2f}" for d, v in decades.items()), (decades.diff().dropna() < 0).all())


def graph_3():
    """Graph 3: actual debt against AMECO's own ratio, the title's numbers, and the 'what if'
    lines on the right side of the actual one."""
    print("Graph 3: debt with a later pension age")
    table = saved("graph_3_debt_with_later_pension_age", "debt_with_later_pension_age")
    if table is None:
        return
    # second source for actual debt: AMECO's own debt ratio (% of GDP), not our debt / GDP
    ameco = pd.read_csv(DATA / "BE_ameco.csv", dtype=str).set_index("CODE")
    ratio = ameco.loc["BEL.1.0.319.0.UDGGL", [str(y) for y in table.index]].astype(float).values
    gap = abs(table["Actual"].values - ratio).max()
    check(f"Actual debt matches AMECO's own % of GDP (largest gap {gap:.2f} points)", gap < 0.1)
    wanted = {"Actual": 108, "With Danish pension ages": 82, "With French pension ages": 131,
              "With German pension ages": 104}
    got = {line: table.at[2025, line] for line in wanted if line in table.columns}
    check("Title: debt 2025 " + ", ".join(f"{line.lower()} {v:.1f}%" for line, v in got.items())
          + " (title says 108, 82, 131; the text 104)", {k: round(v) for k, v in got.items()} == wanted)
    # France's legal ages are lower than Belgium's (more debt), Germany's and Denmark's mostly higher (less)
    lower = {c: table[f"With {c} pension ages: debt lower by (bn euro)"] for c in ("French", "German", "Danish")}
    check("The line with French ages ends above the actual line and is never below it; with German and "
          "Danish ages, the other way round",
          (lower["French"] <= 0).all() and lower["French"].iloc[-1] < 0
          and all((lower[c] >= 0).all() and lower[c].iloc[-1] > 0 for c in ("German", "Danish")))


def main():
    """Run every check and print how many passed."""
    print("Checks for Belgium")
    graph_1()
    graph_2()
    graph_3()
    print(f"\n{sum(results)} of {len(results)} checks passed.")


if __name__ == "__main__":
    main()
