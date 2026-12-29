"""
variants.py - other ways to show the same story
===============================================
One short function per variant. Each is explained in output/variants/README.md.
RUN      python3 public_debt/code/variants.py
OUTPUT   output/variants/ (PNG, PDF, CSV)
"""
import pandas as pd

import chart_style as style
import graph_1_debt_per_person as g1
import graph_4_what_it_would_take as g4
import load_data as ld
import scenarios as sc

OUT = style.OUTPUT_DIR / "variants"
NOW = ld.LAST_DATA_YEAR
BLUE, LIGHT, RED = style.BLUE_MID, style.RED_LIGHT, style.RED
BELGIAN_RATE = f"Rate on new loans: {100 * sc.BELGIAN_RATE:.1f}% (December 2026)."


def debt_per_person_in_work():
    line = ld.debt_per_person()["Debt per person in work"].loc[1970:NOW]
    style.save_table(line.to_frame(), OUT, "debt_per_person_in_work")
    title = (f"Divided by the people in work, someone born in 1954 started with\n{g1.thousands(line[1974])} of public debt. "
             f"Someone born in 2005: {{debt:{g1.thousands(line[2025])}}}")
    g1.draw(line, title, "Belgian public debt per person in work, in euros of 2025. Dots: the year each generation turned 20",
            "Total debt of all Belgian governments divided by the number of people in work.",
            160000, 20000, g1.thousands, "{:,.0f}", OUT, "debt_per_person_in_work")


def debt_share_of_gdp():
    line = ld.debt_per_person()["Debt, % of GDP"].loc[1970:NOW]
    style.save_table(line.to_frame(), OUT, "debt_share_of_gdp")
    title = (f"Someone born in 1954 started adult life with a debt of {line[1974]:.0f}% of GDP.\n"
             f"For someone born in 2005, it is {{debt:{line[2025]:.0f}%}}; for those born in 1973, {line[1993]:.0f}%")
    g1.draw(line, title, "Belgian public debt, % of GDP. Dots: the year each generation turned 20",
            "Compared with the size of the economy, so it takes into account that we are richer now.",
            160, 20, "{:.0f}%".format, "{:g}", OUT, "debt_share_of_gdp")


def interest_per_person():
    line = ld.interest_per_person().loc[1970:NOW]
    style.save_table(line.to_frame("Interest per person, euros of 2025"), OUT, "interest_per_person")
    peak = line.idxmax()
    title = (f"In {peak}, interest on the public debt cost {{red:{g4.euros(line[peak])} per person}}.\n"
             f"In {NOW} it cost {{red:{g4.euros(line[NOW])}}}, but it is rising again")
    fig = style.new_figure(8, 6.6)
    top = style.header(fig, title, "Interest paid by all Belgian governments, per person per year, in euros of 2025", {"red": RED})
    bottom = style.footer(fig, "Divided by the whole population, children included.",
                          "Source: European Commission (AMECO, November 2026; spring 2014 for interest before 1995); own calculations")
    ax = style.plot_area(fig, top - 0.015, bottom + 0.065, left=0.1, right=0.95)
    style.style_axes(ax, (1970, NOW), (0, 5000), 1000, x_step=10, y_format="{:,.0f}")
    ax.plot(line.index, line, color=RED, lw=2.6, zorder=3)
    for year, dx, side in ((peak, 0, "center"), (NOW, -4, "right")):
        ax.plot(year, line[year], "o", color=style.RED_DARK, ms=8, zorder=4, clip_on=False)
        ax.annotate(f"{year}: {g4.euros(line[year])}", (year, line[year]), (dx, 12), textcoords="offset points", ha=side,
                    fontsize=11, fontweight="bold", color=style.RED_DARK)
    style.save(fig, OUT, "interest_per_person")


def effort_bars(name, efforts, colours, title, subtitle, note, left=0.29):
    """efforts: % of GDP a year, one column per colour or one row per bar."""
    euros = efforts.apply(sc.euros_per_person)
    style.save_table(euros.rename(index=lambda x: x.replace("\n", " ")), OUT, name)
    g4.bars(euros, colours, title(euros), subtitle, note, OUT, name, left)


def price_of_waiting():
    starts = [sc.FIRST_YEAR, sc.FIRST_YEAR + 5, sc.FIRST_YEAR + 10]
    table = pd.DataFrame({"effort": {f"Start in {y}": sc.effort_needed(60, 2050, sc.BELGIAN_RATE, y) for y in starts}})
    effort_bars("price_of_waiting", table, dict(zip(table.index, (BLUE, LIGHT, RED))),
                lambda t: f"Start now, and getting the debt to 60% by 2050 costs {{blue:{g4.euros(t.iloc[0, 0])}}} per\n"
                          f"person a year. Start ten years later, and it costs {{red:{g4.euros(t.iloc[2, 0])}}}",
                "Extra effort needed until 2050, in euros per person per year, by starting year",
                f"{g4.EFFORT.replace(f'every year from {sc.FIRST_YEAR}', 'every year from the start')} {BELGIAN_RATE} {g4.LIMITS}", left=0.2)


def three_interest_rates():
    paid = ld.greek_rate_paid().loc[2010:2012].max()
    rates = {f"Belgium today\n({100 * sc.BELGIAN_RATE:.1f}%)": sc.BELGIAN_RATE, f"What Greece really paid\non all its debt ({paid:.1f}%)": paid / 100,
             f"Greece in {sc.GREEK_YEAR},\nnew loans ({100 * sc.greek_rate():.1f}%)": sc.greek_rate()}
    table = pd.DataFrame({"effort": {name: sc.effort_needed(60, 2050, rate) for name, rate in rates.items()}})
    effort_bars("three_interest_rates", table, dict(zip(table.index, (BLUE, LIGHT, RED))),
                lambda t: f"Getting the debt to 60% by 2050 costs {{blue:{g4.euros(t.iloc[0, 0])} per person a year}}.\n"
                          f"The higher the interest rate, the more: up to {{red:{g4.euros(t.iloc[2, 0])}}}",
                "Extra effort needed to reach 60% of GDP by 2050, in euros per person per year",
                f"{g4.EFFORT} What Greece really paid: the highest of 2010–2012, kept down by rescue loans. {g4.LIMITS}", left=0.32)


def both_eu_norms():
    table = pd.DataFrame({name: {"Deficit down to 3%\nof GDP by 2030": sc.effort_for_deficit(3, 2030, rate),
                                 "Debt down to 60%\nof GDP by 2050": sc.effort_needed(60, 2050, rate),
                                 "Debt down to 60%\nof GDP by 2030": sc.effort_needed(60, 2030, rate)} for name, rate in g4.rates().items()})
    effort_bars("both_eu_norms", table, g4.COLOURS,
                lambda t: f"Europe's 3% deficit norm by 2030 costs {{blue:{g4.euros(t.iloc[0, 0])} per person a year}}.\n"
                          f"Its 60% debt norm by 2050 costs {{blue:{g4.euros(t.iloc[1, 0])}}}",
                "Extra effort needed, in euros per person per year", f"{g4.EFFORT} {g4.RATES} {g4.LIMITS}")


def federal_and_regions():
    t = ld.debt_by_level()[["Federal", "Communities and regions", "Local"]]
    style.save_table(t, OUT, "federal_and_regions")
    t.columns = ["Federal", "Regions", "Local"]
    title = (f"{{Federal:The federal government}} owes {t.Federal[NOW]:.0f}% of GDP.\n"
             f"{{Regions:Regions and communities}} owe {t.Regions[NOW]:.0f}%, up from {t.Regions[2019]:.0f}% in 2019")
    fig, _ = style.line_chart(t, {"Federal": RED, "Regions": BLUE, "Local": style.GREY}, title, "Debt by level of government, % of GDP",
                              "Regions: regions and communities together. Local: municipalities, provinces and the like. What governments owe "
                              "each other is still included.", "Source: National Bank of Belgium; own calculations", y_step=20, y_range=(0, 120))
    style.save(fig, OUT, "federal_and_regions")


def interest_while_young():
    t = ld.interest_while_young()
    style.save_table(t.to_frame("Interest per person at ages 20 to 39, euros of 2025"), OUT, "interest_while_young")
    top_year, last = t.idxmax(), t.index[-1]
    title = (f"Between ages 20 and 39, someone born in {top_year} lived through {{red:{g1.thousands(t[top_year])}}}\n"
             f"of interest per person. For someone born in {last}, it was {{red:{g1.thousands(t[last])}}}")
    fig = style.new_figure(8, 6.6)
    top = style.header(fig, title, "Interest on the public debt per person, added up over ages 20 to 39, by year of birth. Euros of 2025", {"red": RED})
    bottom = style.footer(fig, "Interest of each year divided by the whole population: an average, not what each generation paid in taxes.",
                          "Source: European Commission (AMECO, November 2026; spring 2014 for interest before 1995); own calculations")
    ax = style.plot_area(fig, top - 0.015, bottom + 0.065, left=0.1, right=0.95)
    style.style_axes(ax, (t.index[0], last), (0, 80000), 20000, x_step=5, y_format="{:,.0f}")
    ax.plot(t.index, t, color=RED, lw=2.6, zorder=3)
    for born, dx, dy, side in ((1950, 10, -6, "left"), (top_year, 0, 12, "center"), (1973, 10, 4, "left"), (last, 0, -22, "right")):
        ax.plot(born, t[born], "o", color=style.RED_DARK, ms=8, zorder=4, clip_on=False)
        ax.annotate(f"Born {born}: {g1.thousands(t[born])}", (born, t[born]), (dx, dy), textcoords="offset points", ha=side,
                    fontsize=11, fontweight="bold", color=style.RED_DARK)
    style.save(fig, OUT, "interest_while_young")


def tree_or_chair():
    t = ld.deficit_and_investment()
    style.save_table(t, OUT, "tree_or_chair")
    since = t.index[t.Deficit <= t.Investment][-1] + 1
    title = (f"In {NOW}, Belgium {{Deficit:borrowed {t.Deficit[NOW]:.1f}% of GDP}} and {{Investment:invested {t.Investment[NOW]:.1f}%}}.\n"
             f"Since {since}, it has borrowed more than it invests every year")
    fig, _ = style.line_chart(t, {"Deficit": RED, "Investment": BLUE}, title, "Government deficit and public investment, % of GDP",
                              "Deficit below zero: the government had a surplus. Investment: roads, railways, schools and the like, before wear and tear.",
                              "Source: European Commission (AMECO, November 2026)", y_step=2, y_range=(-2, 10))
    style.save(fig, OUT, "tree_or_chair")


def interest_and_other_spending():
    t = ld.interest_and_other_spending()
    style.save_table(t, OUT, "interest_and_other_spending")
    a, b = t.index[0], t.index[-1]
    title = (f"In {a}, {{Interest:interest}} took {t.Interest[a]:.0f}% of government spending, {{Education:education}} {t.Education[a]:.0f}%.\n"
             f"In {b} it took {t.Interest[b]:.0f}%: less than education, but still more than police or defence")
    t = t.rename(columns={"Police and justice": "Police and\njustice"})
    fig, _ = style.line_chart(t, {"Interest": RED, "Education": BLUE, "Police and\njustice": style.BLUE_LIGHT, "Defence": style.GREY}, title,
                              "% of all government spending", "Police and justice: public order and safety, with courts, prisons and the fire service.",
                              "Source: Eurostat, European Commission (AMECO); own calculations", y_step=5, y_range=(0, 20))
    style.save(fig, OUT, "interest_and_other_spending")


def main():
    print("Variants")
    for variant in (debt_per_person_in_work, debt_share_of_gdp, interest_per_person, price_of_waiting, three_interest_rates,
                    both_eu_norms, federal_and_regions, interest_while_young, tree_or_chair, interest_and_other_spending):
        variant()


if __name__ == "__main__":
    main()
