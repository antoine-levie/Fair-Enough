"""
graph_3_why_the_debt_changed.py - who ran up the tab?
=====================================================
The change in the debt over five periods, split into three causes (see load_data.why_debt_changed()).
SETTINGS to change: PERIODS (any years between 1970 and 2025).
OUTPUT   output/graph_3_why_the_debt_changed/ (PNG, PDF, CSV by period and by year)
"""
import pandas as pd

import chart_style as style
import load_data as ld

OUT = style.OUTPUT_DIR / "graph_3_why_the_debt_changed"
PERIODS = {(1975, 1984): "Overspending", (1985, 1993): "The snowball", (1994, 2007): "The clean-up",
           (2008, 2019): "The bank crisis", (2020, 2025): "Covid and after"}
CAUSES = {"Deficit before interest": style.RED, "Interest against growth": style.BLUE_DARK, "Other": style.BEIGE}
TITLE = ("From 1985 to 1993 Belgium collected more than it spent, before interest.\n"
         "The debt still grew: {Interest against growth:interest} was rolling faster than the economy")
SUBTITLE = "Change in Belgian public debt over each period, in points of GDP"
NOTE = ("Below zero: brings the debt down. Interest against growth: interest adds to the debt, growth of GDP in euros "
        "(inflation included) shrinks it. Other: bank rescues, share purchases, currency changes and the like.")
SOURCE = "Source: European Commission (AMECO, November 2026 and spring 2014); own calculations, idea from rekening.spiri.be"


def by_period():
    yearly = ld.why_debt_changed()
    return pd.DataFrame({f"{a}–{b}": yearly.loc[a:b].sum() for a, b in PERIODS}).T


def main():
    print("Graph 3: why the debt changed")
    t = by_period()
    style.save_table(t, OUT, "why_the_debt_changed_by_period")
    style.save_table(ld.why_debt_changed(), OUT, "why_the_debt_changed_by_year")
    fig = style.new_figure(8, 7)
    top = style.header(fig, TITLE, SUBTITLE, CAUSES)
    top = style.legend_row(fig, 0.03, top - 0.012, list(CAUSES.items()))
    ax = style.plot_area(fig, top - 0.01, style.footer(fig, NOTE, SOURCE) + 0.085, right=0.97)
    style.style_axes(ax, (0, len(t) - 1), (-80, 80), 20, y_format="{:+g}")
    ax.set_yticks(range(-80, 81, 20), ["0" if v == 0 else f"{v:+d}" for v in range(-80, 81, 20)])
    ax.set_xlim(-0.6, len(t) - 0.4)
    for i, (_, row) in enumerate(t.iterrows()):
        up = down = 0
        for cause, colour in CAUSES.items():
            v = row[cause]
            ax.bar(i, v, bottom=up if v > 0 else down, color=colour, width=0.56, zorder=3)
            up, down = (up + v, down) if v > 0 else (up, down + v)
        ax.text(i, up + 3, f"Total {row['Total']:+.0f}", ha="center", fontsize=11.5, fontweight="bold", color=style.INK, zorder=5)
    ax.set_xticks(range(len(t)))
    ax.set_xticklabels([f"{p}\n{n}" for p, n in zip(t.index, PERIODS.values())], fontsize=10, color=style.INK)
    ax.tick_params(axis="x", length=0, pad=6)
    style.save(fig, OUT, "why_the_debt_changed")


if __name__ == "__main__":
    main()
