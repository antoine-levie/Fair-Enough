"""
extra_regions_neighbours_holders.py - three spare charts, in case the post needs them
=====================================================================================
OUTPUT   output/extra_regions/, output/extra_neighbours/, output/extra_who_we_owe/ (PNG, PDF, CSV)
"""
import chart_style as style
import load_data as ld


def regions():
    out, t = style.OUTPUT_DIR / "extra_regions", ld.regional_debt_per_resident()
    style.save_table(t, out, "regional_debt_per_resident")
    style.save_table(ld.debt_by_level(), out, "debt_by_level_of_government")
    t, last = t[["Brussels", "Wallonia", "Flanders"]], t.index[-1]
    colours = dict(zip(t.columns, (style.BLUE_LIGHT, style.RED, style.BLUE_DARK)))
    title = (f"Each region's own debt has grown fast: {{Brussels:€{round(t.Brussels[last], -2):,.0f}}} per resident in Brussels,\n"
             f"{{Wallonia:€{round(t.Wallonia[last], -2):,.0f}}} in Wallonia and {{Flanders:€{round(t.Flanders[last], -2):,.0f}}} in Flanders")
    fig, _ = style.line_chart(t, colours, title, "Debt of the regional governments, euros of 2025 per resident",
                              "Not included: the federal debt (four fifths of the total), the municipalities, and the French Community "
                              f"(€{round(ld.regional_debt_per_resident()['French Community'][last], -2):,.0f} per resident of Wallonia and Brussels). "
                              f"Flanders' figure includes its community tasks, such as schools. Until {last}.",
                              "Source: National Bank of Belgium, AMECO; own calculations", y_step=2000, y_range=(0, 14000), y_format="{:,.0f}")
    fig.axes[0].set_position([0.09, *fig.axes[0].get_position().bounds[1:2], 0.755, fig.axes[0].get_position().height])
    style.save(fig, out, "regional_debt_per_resident")


def neighbours():
    out, t = style.OUTPUT_DIR / "extra_neighbours", ld.other_countries_debt()
    names = {"FR": "France", "BE": "Belgium", "DE": "Germany", "NL": "Netherlands", "DK": "Denmark"}
    t = t[list(names)].rename(columns=names)
    style.save_table(t, out, "debt_of_neighbours")
    colours = dict(zip(t.columns, (style.BLUE_DARK, style.RED, style.BLUE, style.GREY, style.BLUE_LIGHT)))
    a, b = t.index[0], t.index[-1]
    title = (f"In {a} {{Belgium:Belgium}} owed far more than its neighbours.\n"
             f"{{France:France}} has since doubled its debt and overtaken us")
    fig, _ = style.line_chart(t, colours, title, "Government debt, % of GDP", "Denmark: from 2000.", "Source: Eurostat",
                              y_step=20, y_range=(0, 140))
    style.save(fig, out, "debt_of_neighbours")


def holders():
    out, t = style.OUTPUT_DIR / "extra_who_we_owe", ld.debt_holders()
    style.save_table(t, out, "who_holds_the_debt")
    colours = {"Abroad": style.RED, "In Belgium": style.BLUE_MID}
    a, b = t.index[0], t.index[-1]
    title = (f"In {a}, {t['In Belgium'][a]:.0f}% of the debt was {{In Belgium:owed inside Belgium}}.\n"
             f"Today, {t['Abroad'][b]:.0f}% is {{Abroad:owed abroad}}")
    fig, _ = style.line_chart(t, colours, title, "Who holds Belgian public debt, % of the total", "",
                              "Source: National Bank of Belgium", y_step=20, y_range=(0, 100))
    style.save(fig, out, "who_holds_the_debt")


def main():
    print("Extra charts: regions, neighbours, who we owe")
    regions()
    neighbours()
    holders()


if __name__ == "__main__":
    main()
