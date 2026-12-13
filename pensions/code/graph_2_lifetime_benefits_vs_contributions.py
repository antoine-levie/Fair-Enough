"""
graph_2_lifetime_benefits_vs_contributions.py
=============================================
FT chart: "Older generations paid in less than they will receive from their pensions; today's
          young will not be so lucky" (lifetime public pension benefits received as a multiple
          of contributions paid, by year of birth)

Belgian version: the same measure for Belgians born 1945-2005.

METHOD (the FT's, kept as simple as theirs)
  Pay-as-you-go: the pensions paid in a year are paid for by the people working that same year.
  So each year:
    - all workers together pay in what the pensioners receive (pension spending, % of GDP);
    - each worker pays the same share of the average wage;
    - each pensioner receives the same amount.
  Then we follow each birth year through its life and add up what it paid and what it received.
  The graph shows received / paid: 2.0x = got back twice what they paid in.

  "Discounted by wage growth": every amount is counted in average wages of its own year, so a
  pension of half the average wage in 1990 counts the same as half the average wage in 2050.
  In practice: if wages are a fixed share of GDP, one worker pays (spending as % of GDP) of a wage,
  and one pensioner receives that times (workers / pensioners). The fixed share cancels out in the
  ratio, so it does not need a number.

  Why the ratio falls for younger generations: they pay in while spending is high (11-12% of GDP
  instead of 9%), and they draw their pension when there are fewer workers per pensioner.
  See the columns of the CSV for each part.

DATA     see pension_model.py: pension spending (OECD, Eurostat, Study Committee on Ageing),
         population (Eurostat demo_pjan, Federal Planning Bureau projection), employment (Eurostat
         lfsa_ergan, AMECO, Study Committee on Ageing), the age at which pensions start (Federal
         Pension Service, PensionStat, social security Datawarehouse)
OUTPUT   output/graph_2_lifetime_benefits_vs_contributions/  (the graph, plus
         how_it_works_two_lives.png: the same calculation shown for two generations, to explain the method)
RUN      python3 code/graph_2_lifetime_benefits_vs_contributions.py
"""

import pandas as pd

import chart_style as style
import pension_model as pm

# =============================================================================================
# SETTINGS
# =============================================================================================

OUT = style.OUTPUT_DIR / "graph_2_lifetime_benefits_vs_contributions"
BIRTH_YEARS = range(1945, 2006)        # the FT shows 1947-2005
COUNT_PEOPLE_AT_AGE = 20               # "per person" in the CSV = per person alive at this age

COLOURS = {"Belgium": style.RED_DARK}

# The explainer picture (how_it_works_two_lives.png): two generations side by side
EXAMPLE_LIVES = [1955, 2000]
LIFE_COLOURS = {"Paid in so far": style.BLUE, "Received so far": style.RED}

TITLE = ("Belgians born in the 1950s will get back 60% more than they paid in\n"
         "for pensions; those born around 2000 less than 10% more")
SUBTITLE = "Lifetime public pension benefits received as a multiple of contributions paid, by year of birth"
# As little text on the chart as the FT's; the details (the age at which pensions start: 62.1 in
# 2006, 63.3 in 2025; workers and population from the Study Committee on Ageing's figures; spending
# 1960-1979 scaled to meet the OECD's 1980 value; after 2070 held at 2070) are in README.md
NOTE = ("Modelled as a pay-as-you-go system: pensions paid out in a year are paid for by the people "
        "in work that year. All figures discounted by wage growth.")
SOURCE = ("Sources: Eurostat, OECD, Federal Pension Service, Planning Bureau, National Bank, "
          "Study Committee on Ageing. After the FT graphic by John Burn-Murdoch")


# =============================================================================================
# DATA
# =============================================================================================

def yearly_tables():
    """The model, year by year (rows = years, columns = ages):
    who works, who draws a pension, what each pays in and what each receives."""
    spending = pm.pension_spending()                   # % of GDP, per year
    pension_age = pm.pension_age()
    people = pm.population()                           # year x age
    pensioners = pm.pensioners_by_age(people, pension_age)
    workers = pm.workers_by_age(people, pension_age)

    # Each year, in average wages of that year (up to a constant that cancels in the ratio):
    workers_per_pensioner = workers.sum(axis=1) / pensioners.sum(axis=1)
    paid_by_one_worker = spending
    received_by_one_pensioner = spending * workers_per_pensioner
    paid = workers.mul(paid_by_one_worker, axis=0)               # year x age
    received = pensioners.mul(received_by_one_pensioner, axis=0)  # year x age
    return {"spending": spending, "people": people, "workers": workers, "pensioners": pensioners,
            "workers_per_pensioner": workers_per_pensioner, "paid": paid, "received": received}


def get_data():
    """One row per birth year: what that generation paid in, what it received, the ratio, and
    the parts that explain the ratio."""
    t = yearly_tables()
    spending, people, workers_per_pensioner = t["spending"], t["people"], t["workers_per_pensioner"]
    rows = []
    for born in BIRTH_YEARS:
        paid_c = pm.follow_birth_year(t["paid"], born)
        received_c = pm.follow_birth_year(t["received"], born)
        working_c = pm.follow_birth_year(t["workers"], born)
        pension_c = pm.follow_birth_year(t["pensioners"], born)
        size = people.at[born + COUNT_PEOPLE_AT_AGE, COUNT_PEOPLE_AT_AGE]
        rows.append({
            "year of birth": born,
            "benefits / contributions": received_c.sum() / paid_c.sum(),
            # the parts behind the ratio, per person alive at age 20:
            "years in work": working_c.sum() / size,
            "years drawing a pension": pension_c.sum() / size,
            "pension spending while working (% of GDP)": (spending[working_c.index] * working_c).sum() / working_c.sum(),
            "pension spending while retired (% of GDP)": (spending[pension_c.index] * pension_c).sum() / pension_c.sum(),
            "workers per pensioner while retired": (workers_per_pensioner[pension_c.index] * pension_c).sum() / pension_c.sum(),
        })
    return pd.DataFrame(rows).set_index("year of birth")


def two_lives():
    """For the birth years in EXAMPLE_LIVES: what that generation has paid in and received so far,
    at each age. Everything it pays in over its whole life is set to 100, so the 'received' line
    ends at 100 x the ratio in the main graph (e.g. 168 = got back 1.68 times what it paid)."""
    t = yearly_tables()
    lives = {}
    for born in EXAMPLE_LIVES:
        paid = pm.follow_birth_year(t["paid"], born)
        received = pm.follow_birth_year(t["received"], born)
        total_paid = paid.sum()
        life = pd.DataFrame({"Paid in so far": paid.cumsum() / total_paid * 100,
                             "Received so far": received.cumsum() / total_paid * 100})
        life.index = life.index - born                      # years -> ages
        lives[born] = life.loc[15:99]
    return lives


# =============================================================================================
# DRAW
# =============================================================================================

def main():
    """Make graph 2 and its explainer picture: save the numbers as CSV, draw, save as PNG and PDF."""
    print("Graph 2: lifetime pension benefits vs contributions, by year of birth")
    data = get_data()
    style.save_table(data, OUT, "lifetime_benefits_vs_contributions")

    line = data[["benefits / contributions"]].rename(columns={"benefits / contributions": "Belgium"})
    fig, ax = style.line_chart(line, COLOURS, TITLE, SUBTITLE, NOTE, SOURCE, y_step=0.5,
                               y_range=(0.5, 2.0), y_format="{:.1f}x", x_range=(min(BIRTH_YEARS), max(BIRTH_YEARS)),
                               label_ends=True)
    ax.axhline(1, color=style.INK, lw=1, ls=(0, (3, 2)), zorder=2)
    ax.text(min(BIRTH_YEARS) + 1, 1.03, "Contributions = receipts", fontsize=10, color=style.INK, va="bottom")
    ax.set_xlabel("Year of birth", fontsize=11, color=style.INK_SOFT)
    style.save(fig, OUT, "lifetime_benefits_vs_contributions")
    draw_two_lives()


def draw_two_lives():
    """The explainer picture: for two birth years, what they paid in and received so far, by age."""
    lives = two_lives()
    table = pd.concat({born: life for born, life in lives.items()}, axis=1)
    style.save_table(table, OUT, "how_it_works_two_lives")

    fig = style.new_figure(9, 5.8)
    top = style.header(fig, "How graph 2 works: follow one generation through life, adding up what it\n"
                         "{Paid in so far:pays in} while working and what it {Received so far:receives} as pensioners",
                    "Everything a generation pays in over its whole life = 100", LIFE_COLOURS)
    ratios = "; ".join(f"born {born}: {life['Received so far'].iloc[-1] / 100:.2f} times"
                       for born, life in lives.items())
    note = (f"Same model as graph 2. The 'received' line ends at 100 times the ratio in graph 2 "
            f"({ratios}).")
    bottom = style.footer(fig, note, "Source: see graph 2", width_chars=140) + 0.08
    for i, (born, life) in enumerate(lives.items()):
        ax = fig.add_axes([0.06 + i * 0.47, bottom, 0.33, top - 0.05 - bottom])
        style.style_axes(ax, (15, 99), (0, 200), 50, x_step=20)
        ax.axhline(100, color=style.INK, lw=0.8, ls=(0, (3, 2)), zorder=2)
        for name in life.columns:
            ax.plot(life.index, life[name], color=LIFE_COLOURS[name], lw=2.4, zorder=3)
        # each line is labelled with its end value; the "received" label gets a trailing space so
        # the two labels stay apart when both lines end on the same number (e.g. 100 and 100)
        label = {n: f"{life[n].iloc[-1]:.0f}" + (" " if n == "Received so far" else "") for n in life.columns}
        style.label_line_ends(ax, life.rename(columns=label), {label[n]: LIFE_COLOURS[n] for n in life.columns})
        ax.set_title(f"Born {born}", loc="left", fontsize=12, fontweight="bold", color=style.INK, pad=8)
        ax.set_xlabel("Age", fontsize=10, color=style.INK_SOFT)
    style.save(fig, OUT, "how_it_works_two_lives")


if __name__ == "__main__":
    main()
