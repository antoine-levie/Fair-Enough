"""
graph_4_what_it_would_take.py - the yearly effort per person to reach a debt target
===================================================================================
Three goals, with Belgium's interest rate of today and with Greece's of 2010. The settings (rates, target,
first year) are in scenarios.py. A second chart shows the debt if nothing changes.
OUTPUT   output/graph_4_what_it_would_take/ (PNG, PDF, CSV)
"""
import pandas as pd

import chart_style as style
import load_data as ld
import scenarios as sc

OUT = style.OUTPUT_DIR / "graph_4_what_it_would_take"
BELGIUM = "Belgian rates of today"
GREECE = f"Stress test: {100 * sc.greek_rate():.0f}% rates, as in Greece in {sc.GREEK_YEAR}"
COLOURS = {BELGIUM: style.BLUE_MID, GREECE: style.RED}
SOURCE = "Sources: Federal Planning Bureau (June 2026), Eurostat, AMECO, rekening.spiri.be; own calculations"
EFFORT = (f"Less spending or more taxes than planned, every year from {sc.FIRST_YEAR}, children counted. In today's terms: a fixed "
          "share of GDP, turned into euros with the GDP and population of 2025.")
RATES = (f"Rates on new loans: {100 * sc.BELGIAN_RATE:.1f}% (Belgium, December 2026) and {100 * sc.greek_rate():.1f}% (Greece, "
         f"average of {sc.GREEK_YEAR}; Greece was later rescued).")
LIMITS = f"Old loans are replaced over {sc.YEARS_TO_REFINANCE} years. The effect on the economy is not counted."


def euros(x):
    return f"€{round(x, -2):,.0f}"


def bars(table, colours, title, subtitle, note, folder, name, left=0.29):
    """Bars with the amount at the end. Several columns: one colour per column. One column: one colour per row."""
    fig = style.new_figure(8, 6.8)
    top = style.header(fig, title, subtitle, {"blue": style.BLUE_MID, "red": style.RED})
    many, biggest = len(table.columns) > 1, table.values.max()
    if many:
        top = style.legend_row(fig, 0.03, top - 0.012, list(colours.items()))
    ax = style.plot_area(fig, top - 0.02, style.footer(fig, note, SOURCE) + 0.03, left=left, right=0.93)
    ax.axis("off")
    ax.set_xlim(0, biggest * 1.08)
    ax.set_ylim(len(table) - 0.45, -0.55)
    ax.axvline(0, color=style.INK, lw=1)
    for i, row in enumerate(table.index):
        ax.text(-0.02, i, row, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=11, color=style.INK)
        for k, column in enumerate(table.columns):
            y, value = i + (k - (len(table.columns) - 1) / 2) * 0.36, table.loc[row, column]
            colour = colours[column if many else row]
            ax.barh(y, value, height=0.32 if many else 0.5, color=colour)
            ax.text(value + biggest * 0.012, y, euros(value), va="center", fontsize=11.5, fontweight="bold", color=style.readable(colour))
    style.save(fig, folder, name)


def rates():
    return {BELGIUM: sc.BELGIAN_RATE, GREECE: sc.greek_rate()}


def goals():
    start = ld.official_forecast().debt[sc.FIRST_YEAR - 1]
    return {f"Keep the debt where it is\n({start:.0f}% of GDP) until 2050": (start, 2050),
            f"Bring it down to {sc.TARGET}%\nof GDP by 2050": (sc.TARGET, 2050),
            f"Bring it down to {sc.TARGET}%\nof GDP by 2030": (sc.TARGET, 2030)}


def efforts():
    """Rows = goals, columns = rates: % of GDP a year."""
    return pd.DataFrame({name: {g: sc.effort_needed(t, by, r) for g, (t, by) in goals().items()}
                         for name, r in rates().items()})


def main():
    print("Graph 4: what it would take")
    pct = efforts()
    eur = pct.apply(sc.euros_per_person)
    table = pd.concat({"% of GDP a year": pct, "euros per person a year": eur}, axis=1)
    table.index = [g.replace("\n", " ") for g in table.index]
    table.columns = [f"{b}, {a}" for a, b in table.columns]
    style.save_table(table, OUT, "what_it_would_take")

    r = rates()
    middle = eur.iloc[1]
    title = (f"Getting the debt to {sc.TARGET}% by 2050 costs {{blue:{euros(middle[BELGIUM])} per person a year}}.\n"
             f"With {{red:Greek rates of {sc.GREEK_YEAR}}}, {euros(middle[GREECE])}")
    bars(eur, COLOURS, title, "Extra effort needed, in euros per person per year", f"{EFFORT} {RATES} {LIMITS}", OUT, "what_it_would_take")

    # the debt if nothing changes
    history, last = ld.ameco("1.0.319.0.UDGGL").loc[2000:ld.LAST_DATA_YEAR], 2040
    names = {BELGIUM: "Belgian\nrates of today", GREECE: f"Greek\nrates of {sc.GREEK_YEAR}"}
    lines = pd.DataFrame({names[n]: {**history.to_dict(), **sc.path(x, 0, last)} for n, x in r.items()}).sort_index()
    style.save_table(lines.rename(columns=lambda c: c.replace("\n", " ")), OUT, "debt_if_nothing_changes")
    colours = {names[n]: c for n, c in COLOURS.items()}
    b, g = lines.iloc[-1]
    title = (f"If nothing changes, the debt reaches {{blue:{b:.0f}% of GDP}} by {last}.\n"
             f"With {{red:Greek rates of {sc.GREEK_YEAR}}}, {g:.0f}%")
    fig, _ = style.line_chart(lines, {**colours, "blue": style.BLUE_MID, "red": style.RED}, title, "Belgian public debt, % of GDP",
                              f"{RATES} Old loans are replaced over {sc.YEARS_TO_REFINANCE} years.", SOURCE, y_step=50, y_range=(0, 250),
                              breaks=[ld.LAST_DATA_YEAR + 1], break_labels={ld.LAST_DATA_YEAR + 1: "Scenarios"}, x_range=(2000, last))
    style.save(fig, OUT, "debt_if_nothing_changes")


if __name__ == "__main__":
    main()
