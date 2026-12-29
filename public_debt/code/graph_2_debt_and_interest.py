"""
graph_2_debt_and_interest.py - the debt, and what it costs in interest
======================================================================
Two panels, one above the other, because the two scales are very different.
OUTPUT   output/graph_2_debt_and_interest/ (PNG, PDF, CSV)
"""
import chart_style as style
import load_data as ld

OUT = style.OUTPUT_DIR / "graph_2_debt_and_interest"
COLOURS = {"Debt": style.BLUE_MID, "Interest": style.RED}
PEAK = 1993                                           # the year the debt was highest
SUBTITLE = "Belgium, all governments together, % of GDP"
NOTE = "Dashed: forecasts of the European Commission (November 2026)."
SOURCE = "Source: European Commission (AMECO, November 2026; spring 2014 for interest before 1995)"


def main():
    print("Graph 2: debt and interest")
    t = ld.debt_and_interest()
    style.save_table(t, OUT, "debt_and_interest")
    now = ld.LAST_DATA_YEAR
    title = (f"Since {PEAK}, {{Debt:the debt}} has only fallen from {t.Debt[PEAK]:.0f}% to {t.Debt[now]:.0f}% of GDP.\n"
             f"But {{Interest:the interest on it}} fell from {t.Interest[PEAK]:.0f}% to {t.Interest[now]:.0f}%")
    fig = style.new_figure(8, 7.2)
    top = style.header(fig, title, SUBTITLE, COLOURS) - 0.03
    bottom = style.footer(fig, NOTE, SOURCE) + 0.06
    height = (top - bottom - 0.09) / 2
    for name, base, high, step in (("Debt", bottom + height + 0.09, 150, 50), ("Interest", bottom, 15, 5)):
        ax = style.plot_area(fig, base + height, base, right=0.93)
        style.style_axes(ax, (t.index[0], t.index[-1]), (0, high), step, x_step=10)
        ax.plot(t.loc[:now].index, t.loc[:now, name], color=COLOURS[name], lw=2.6, zorder=3)
        ax.plot(t.loc[now:].index, t.loc[now:, name], color=COLOURS[name], lw=2.6, ls=(0, (2, 1.2)), zorder=3)
        ax.text(0, 1.03, name, transform=ax.transAxes, fontsize=11.5, fontweight="bold", color=style.readable(COLOURS[name]))
        for year, dx, side in ((PEAK, 0, "center"), (now, -4, "right")):
            ax.plot(year, t[name][year], "o", color=COLOURS[name], ms=6, zorder=4)
            ax.annotate(f"{t[name][year]:.0f}%", (year, t[name][year]), (dx, 8), textcoords="offset points", ha=side,
                        fontsize=10.5, color=style.readable(COLOURS[name]), fontweight="bold")
    style.save(fig, OUT, "debt_and_interest")


if __name__ == "__main__":
    main()
