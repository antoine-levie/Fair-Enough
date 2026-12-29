"""
graph_1_debt_per_person.py - public debt per person, and what each generation started with
==========================================================================================
The dots mark the debt per person in the year each generation turned 20.
SETTINGS to change: GENERATIONS, FIRST_YEAR.
OUTPUT   output/graph_1_debt_per_person/ (PNG, PDF, CSV)
"""
import chart_style as style
import load_data as ld

OUT = style.OUTPUT_DIR / "graph_1_debt_per_person"
FIRST_YEAR = 1970                                     # before 1969 the figures are a rough estimate
GENERATIONS = {1954: (4, -20, "left"), 1973: (0, 12, "center"), 1987: (0, -20, "center"), 2005: (-8, 12, "right")}
SUBTITLE = "Belgian public debt per person, in euros of 2025. Dots: the year each generation turned 20"
NOTE = "Total debt of all Belgian governments divided by the whole population, children included."
SOURCE = "Source: European Commission (AMECO); own calculations"


def thousands(x):
    return f"€{round(x, -3):,.0f}"


def draw(line, title, subtitle, note, y_max, y_step, show, y_format, folder, name):
    """One line since 1970, with a dot for the year each generation turned 20."""
    fig = style.new_figure(8, 6.6)
    top = style.header(fig, title, subtitle, {"debt": style.RED})
    ax = style.plot_area(fig, top - 0.015, style.footer(fig, note, SOURCE) + 0.065, left=0.1, right=0.95)
    style.style_axes(ax, (FIRST_YEAR, ld.LAST_DATA_YEAR), (0, y_max), y_step, x_step=10, y_format=y_format)
    ax.plot(line.index, line, color=style.RED, lw=2.6, zorder=3, solid_capstyle="round")
    for born, (dx, dy, side) in GENERATIONS.items():
        value = line[born + 20]
        ax.plot(born + 20, value, "o", color=style.RED_DARK, ms=8, zorder=4, clip_on=False)
        ax.annotate(f"Born {born}: {show(value)}", (born + 20, value), (dx, dy), textcoords="offset points",
                    ha=side, fontsize=11, fontweight="bold", color=style.RED_DARK)
    style.save(fig, folder, name)


def main():
    print("Graph 1: debt per person")
    table = ld.debt_per_person()
    style.save_table(table.loc[:ld.LAST_DATA_YEAR], OUT, "debt_per_person")
    line = table["Debt per person"].loc[FIRST_YEAR:ld.LAST_DATA_YEAR]
    old, young = min(GENERATIONS), max(GENERATIONS)
    title = (f"Someone born in {old} started adult life with {thousands(line[old + 20])} of public\n"
             f"debt per person. For someone born in {young}, it is {{debt:{thousands(line[young + 20])}}}")
    draw(line, title, SUBTITLE, NOTE, 70000, 10000, thousands, "{:,.0f}", OUT, "debt_per_person")


if __name__ == "__main__":
    main()
