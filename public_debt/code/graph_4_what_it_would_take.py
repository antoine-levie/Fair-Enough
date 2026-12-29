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
BELGIUM, GREECE = "Belgian rates of today", f"Greek rates of {sc.GREEK_YEAR}"
COLOURS = {BELGIUM: style.BLUE_MID, GREECE: style.RED}
SOURCE = "Sources: Federal Planning Bureau (June 2026), Eurostat, AMECO, rekening.spiri.be; own calculations"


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
    title = (f"Getting the debt to {sc.TARGET}% by 2050 costs {{{BELGIUM}:€{round(middle[BELGIUM], -2):,.0f} per person a year}}.\n"
             f"With {{{GREECE}:Greek interest rates}}, €{round(middle[GREECE], -2):,.0f}")
    note = (f"Less spending or more taxes than planned, every year from {sc.FIRST_YEAR}, children counted; euros of 2025. "
            f"Rates on new loans: {100 * r[BELGIUM]:.1f}% (Belgium, December 2026) and {100 * r[GREECE]:.1f}% (Greece, "
            f"average of {sc.GREEK_YEAR}), reaching the whole debt after {sc.YEARS_TO_REFINANCE} years. "
            "The effect of the effort on the economy is not counted.")
    fig = style.new_figure(8, 6.6)
    top = style.header(fig, title, "Extra effort needed, in euros per person per year", COLOURS)
    top = style.legend_row(fig, 0.03, top - 0.012, list(COLOURS.items()))
    ax = style.plot_area(fig, top - 0.02, style.footer(fig, note, SOURCE) + 0.03, left=0.29, right=0.93)
    ax.set_facecolor(style.BACKGROUND)
    ax.axis("off")
    ax.set_xlim(0, eur.values.max() * 1.08)
    ax.set_ylim(len(eur) - 0.45, -0.55)
    ax.axvline(0, color=style.INK, lw=1)
    for i, goal in enumerate(eur.index):
        ax.text(-0.02, i, goal, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=11, color=style.INK)
        for name, shift in ((BELGIUM, -0.18), (GREECE, 0.18)):
            v = eur.loc[goal, name]
            ax.barh(i + shift, v, height=0.32, color=COLOURS[name])
            ax.text(v + eur.values.max() * 0.012, i + shift, f"€{round(v, -2):,.0f}", va="center", fontsize=11.5,
                    fontweight="bold", color=style.readable(COLOURS[name]))
    style.save(fig, OUT, "what_it_would_take")

    # the debt if nothing changes
    history = ld.ameco("1.0.319.0.UDGGL").loc[2000:ld.LAST_DATA_YEAR]
    last = 2040
    lines = pd.DataFrame({n.replace(" rates", "\nrates"): {**history.to_dict(), **sc.path(x, 0, last)} for n, x in r.items()}).sort_index()
    colours = {n.replace(" rates", "\nrates"): c for n, c in COLOURS.items()}
    style.save_table(lines.rename(columns=lambda c: c.replace("\n", " ")), OUT, "debt_if_nothing_changes")
    b, g = lines.columns
    title = (f"If nothing changes, the debt reaches {{BE:{lines[b][last]:.0f}% of GDP}} by {last}.\n"
             f"With {{EL:Greek interest rates}}, {lines[g][last]:.0f}%")
    colours.update(BE=colours[b], EL=colours[g])
    fig, ax = style.line_chart(lines, colours, title, "Belgian public debt, % of GDP", note.split(". ", 1)[1].split(" The effect")[0],
                               SOURCE, y_step=50, y_range=(0, 250), breaks=[ld.LAST_DATA_YEAR + 1],
                               break_labels={ld.LAST_DATA_YEAR + 1: "Scenarios"}, x_range=(2000, last))
    style.save(fig, OUT, "debt_if_nothing_changes")


if __name__ == "__main__":
    main()
