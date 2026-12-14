"""
graph_4_people_in_work_per_older_person.py
==========================================
Not one of the FT's charts: added for Belgium. How many people aged 20-64 there are for every
person aged 65 or over, and how many of those 20-64s are in work, 1960-2070.

The two lines show the difference between the usual "dependency ratio" (everyone of working age,
working or not) and the people who actually pay for pensions (those in work). The gap between the
lines is the 20-64s without a job: students, the unemployed, people at home, early retirees.

DATA     People by age: Eurostat (demo_pjan) to 2025; from 2026 the Federal Planning Bureau and
         Statbel's population projection, then Eurostat's EUROPOP2025 (load_data.population_by_age()).
         People in work by age: the same as in graph 2 (pension_model.workers_by_age()): the Labour
         Force Survey's employment rates by age (1995-2025), scaled every year to the Study Committee
         on Ageing's count of people in work, which also gives the projection to 2070. Only the split
         by age, to keep the 20-64s, is ours (from 2026: the 2025 rates by age, the older ages moving
         up with the pension age). Before 1995 there is no survey: AMECO's total employment is spread
         over ages as in 1995, so those years are an estimate.
         Workers per pensioner is not drawn: it needs the age at which pensions start, which is an
         estimate before 1983 and makes such a line jump in 1983.
OUTPUT   output/graph_4_people_in_work_per_older_person/: two versions of the chart, to 2070 with the
         projection dashed, and to 2025 (data years only); the numbers as CSV
RUN      python3 code/graph_4_people_in_work_per_older_person.py
"""

import pandas as pd

import chart_style as style
import graph_2_lifetime_benefits_vs_contributions as g2

# =============================================================================================
# SETTINGS
# =============================================================================================

OUT = style.OUTPUT_DIR / "graph_4_people_in_work_per_older_person"
LAST_DATA_YEAR = 2025                    # projections from the next year on
VERSIONS = {2070: "people_in_work_per_older_person",              # last year shown -> file name
            LAST_DATA_YEAR: "people_in_work_per_older_person_to_2025"}

EVERYONE, IN_WORK = "Everyone\naged 20–64", "In work"
COLOURS = {EVERYONE: style.BLUE_LIGHT, IN_WORK: style.BLUE_MID}
SUBTITLE = "People aged 20–64 for every person aged 65 or over"
NOTE = "People in work before 1995: an estimate from total employment and the 1995 age profile."
NOTE_PROJECTION = ("Dashed: projections of the Federal Planning Bureau (population, with Statbel; people in "
                   "work, Study Committee on Ageing). ")
SOURCE = "Sources: Eurostat, Statbel, Federal Planning Bureau, AMECO; own calculations"


# =============================================================================================
# DATA
# =============================================================================================

def get_data():
    """One row per year, 1960-2070: everyone aged 20-64, and those of them in work, per person 65+."""
    t = g2.yearly_tables()
    people, workers = t["people"], t["workers"]
    ages = people.columns.astype(int)
    working_age, older = (ages >= 20) & (ages <= 64), ages >= 65
    over_65 = people.loc[:, older].sum(axis=1)
    table = pd.DataFrame({EVERYONE: people.loc[:, working_age].sum(axis=1) / over_65,
                          IN_WORK: workers.loc[:, working_age].sum(axis=1) / over_65})
    return table.loc[1960:max(VERSIONS)]


def one_decimal(x):
    """Rounded half up to one decimal, as written in the title (2.0565 -> 2.1)."""
    return f"{int(x * 10 + 0.5) / 10:.1f}"


# =============================================================================================
# DRAW
# =============================================================================================

def draw(values, last_year, name):
    """One version of the chart, from 1960 to last_year. The title's numbers come from the data."""
    shown = values.loc[:last_year]
    in_work = values[IN_WORK]
    title = (f"Belgium has {{{IN_WORK}:{one_decimal(in_work[LAST_DATA_YEAR])} people in work}} for every person "
             f"aged 65 or over,\ndown from {one_decimal(in_work[1960])} in 1960")
    note = NOTE
    projection = last_year > LAST_DATA_YEAR
    if projection:
        title += f". Official projections give {one_decimal(in_work[last_year])} by {last_year}"
        note = NOTE_PROJECTION + NOTE
    fig = style.new_figure(8, 6.6)
    top = style.header(fig, title, SUBTITLE, COLOURS)
    bottom = style.footer(fig, note, SOURCE) + 0.065
    ax = style.plot_area(fig, top - 0.015, bottom, right=0.85)
    style.style_axes(ax, (1960, last_year), (0, 5), 1, x_step=10)
    for line in shown.columns:
        ax.plot(shown.loc[:LAST_DATA_YEAR].index, shown.loc[:LAST_DATA_YEAR, line], color=COLOURS[line],
                lw=2.6, zorder=3, solid_capstyle="round")
        if projection:                    # the projection dashed, joined to the last data year
            ax.plot(shown.loc[LAST_DATA_YEAR:].index, shown.loc[LAST_DATA_YEAR:, line], color=COLOURS[line],
                    lw=2.6, ls=(0, (3, 2)), zorder=3)
    if projection:
        style.draw_breaks(ax, [LAST_DATA_YEAR + 1], {LAST_DATA_YEAR + 1: "Projection"})
    style.label_line_ends(ax, shown, COLOURS, size=11)
    style.save(fig, OUT, name)


def main():
    print("Graph 4: people in work per person aged 65 or over (not an FT chart)")
    values = get_data()
    style.save_table(values.rename(columns=lambda c: c.replace("\n", " ")).round(3), OUT,
                     "people_in_work_per_older_person")
    for last_year, name in VERSIONS.items():
        draw(values, last_year, name)


if __name__ == "__main__":
    main()
