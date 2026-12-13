"""
graph_1_pensions_vs_other_spending.py
=====================================
FT chart: "France and Spain now spend more on pensions than on education, policing, housing,
          infrastructure and defence combined" (% of government spending, stacked areas + a line)

Belgian version: the share of all government spending going to old age (red line) against
education, transport, police, defence and housing stacked on top of each other.

The red line is OLD AGE ONLY (COFOG 10.2), as in the FT's legend ("Old age"): in the FT podcast
John Burn-Murdoch says survivors' benefits only count where they are strictly an old-age pension.
Set INCLUDE_SURVIVORS = True below to add survivors' pensions (COFOG 10.3).

DATA     Eurostat gov_10a_exp: government spending by function (COFOG), general government (S13),
         total expenditure (TE), million euro. Share = function / total (COFOG "TOTAL") x 100.
         For Belgium, the detailed functions (e.g. police, old age) start in 2001 (the FT's
         France and Spain start in 1995).
OUTPUT   output/graph_1_pensions_vs_other_spending/
RUN      python3 code/graph_1_pensions_vs_other_spending.py
"""

import pandas as pd

import chart_style as style
import load_data as ld

# =============================================================================================
# SETTINGS
# =============================================================================================

OUT = style.OUTPUT_DIR / "graph_1_pensions_vs_other_spending"

# The red line. False = old age only (COFOG 10.2), as in the FT.
# True = old age + survivors (10.2 + 10.3).
INCLUDE_SURVIVORS = False
if INCLUDE_SURVIVORS:
    PENSIONS = {"Old age & survivors": ["GF1002", "GF1003"]}
else:
    PENSIONS = {"Old age": ["GF1002"]}

# The stacked areas, bottom to top: name -> COFOG codes added together.
# Police and housing: the FT uses the whole COFOG divisions, public order and safety (03) and
# housing and community amenities (06): only with those do the same calculations for France and
# Spain match the FT's French and Spanish panels (within 0.3 and 0.6 points every year).
# False = narrower codes: police 03.1, housing 06.1 + 10.6.
FT_DEFINITIONS = True
OTHERS = {
    "Education": ["GF09"],
    "Transport": ["GF0405"],
    "Police":    ["GF03"] if FT_DEFINITIONS else ["GF0301"],
    "Defence":   ["GF02"],
    "Housing":   ["GF06"] if FT_DEFINITIONS else ["GF0601", "GF1006"],
}

COLOURS = {"Old age": style.RED, "Old age & survivors": style.RED,
           "Education": style.BLUE_MID, "Transport": style.BLUE, "Police": style.BLUE_LIGHT,
           "Defence": "#9CCFF0", "Housing": "#C9BBAE"}

TITLE = ("Belgium now spends {Old age:19% of its budget on old age}, up from 14% in 2001,\n"
         "against 23% on education, transport, police, defence and housing together")
SUBTITLE = "% of all government spending"
# As little text on the chart as the FT's; the details are in README.md (old age = COFOG 10.2
# without survivors' pensions; police and housing = the whole groups 03 and 06; transport 2005
# includes a one-off transfer of about EUR 7 billion; 2024 provisional; detail starts in 2001)
NOTE = ""
SOURCE = "Source: Eurostat. After the FT graphic by John Burn-Murdoch"


# =============================================================================================
# DATA
# =============================================================================================

def get_data():
    """One row per year: the red line and each stacked area, in % of all government spending.
    Shares are worked out from the euro amounts (spending on the function / total spending x 100)
    rather than by adding Eurostat's published shares, which are rounded to 0.1 each."""
    codes = sorted({c for group in [PENSIONS, OTHERS] for codes in group.values() for c in codes})
    euros, _ = ld.eurostat("gov_10a_exp", columns="cofog99", unit="MIO_EUR", sector="S13",
                           na_item="TE", cofog99=codes + ["TOTAL"])
    table = pd.DataFrame({name: euros[codes].sum(axis=1, min_count=len(codes)) / euros["TOTAL"] * 100
                          for group in [PENSIONS, OTHERS] for name, codes in group.items()})
    return table.dropna()                       # detailed functions only from 2001


# =============================================================================================
# DRAW
# =============================================================================================

def main():
    """Make graph 1: save its numbers as CSV, then draw it and save it as PNG and PDF."""
    print("Graph 1: pensions vs other spending")
    data = get_data()
    data["All five combined"] = data[list(OTHERS)].sum(axis=1)
    style.save_table(data, OUT, "pensions_vs_other_spending")

    fig = style.new_figure(8, 6.8)
    top = style.header(fig, TITLE, SUBTITLE, COLOURS)
    below_legend = style.legend_row(fig, 0.03, top - 0.012,
                                    [(name, COLOURS[name]) for name in OTHERS], size=10)
    bottom = style.footer(fig, NOTE, SOURCE) + 0.065
    ax = style.plot_area(fig, below_legend - 0.01, bottom)
    years = list(data.index)
    style.style_axes(ax, (min(years), max(years)), (0, 26), 5)

    # stacked areas, with a thin line in the background colour between them
    ax.stackplot(years, [data[name] for name in OTHERS], colors=[COLOURS[n] for n in OTHERS],
                 edgecolor=style.BACKGROUND, linewidth=0.6, zorder=2)
    # the red line on top
    name = list(PENSIONS)[0]
    ax.plot(years, data[name], color=COLOURS[name], lw=2.8, zorder=4, solid_capstyle="round")
    label = name.replace(" & ", " &\n")                       # "Old age &\nsurvivors" on two lines
    style.label_line_ends(ax, data[[name]].rename(columns={name: label}), {label: COLOURS[name]})
    style.save(fig, OUT, "pensions_vs_other_spending")


if __name__ == "__main__":
    main()
