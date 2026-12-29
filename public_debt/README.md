# Fair Enough? Public debt charts for Belgium

> **Work in progress:** the post is not published yet, and these charts may still change.

The code, the data and the charts behind the public debt post of the *Fair Enough?* series: what each
generation inherits, what the debt costs, why it grew, and what it would take to bring it down.

The code and this text were written with AI (see [Written with AI](../README.md#written-with-ai)).

Everything runs from the files in this folder: no downloads, no API keys. From the repository's top folder:

```bash
pip install -r requirements.txt
python3 public_debt/code/make_all_graphs.py
```

That makes every chart in `public_debt/output/` (PNG, PDF, and a CSV with the numbers), then runs 33 checks.

**To change a chart**, open its file in `code/`: the settings (years, generations, periods, targets, rates) are at
the top. The titles take their numbers from the data. Each chart can also be made on its own.

## The charts

"Debt" is always the gross debt of all Belgian governments together (federal, regions, communities, municipalities,
social security), after taking off what they owe each other.

### 1. Debt per person

![Graph 1](output/graph_1_debt_per_person/debt_per_person.png)

- The debt divided by the whole population, in euros of 2025 (household consumption prices). The dots mark the year
  each generation turned 20.
- Nobody receives a bill for this amount. It leaves out what the state owns, and part of the debt is owed to Belgians.
- The CSV starts in 1960. **Before 1969 it is a rough estimate**: the IMF's series scaled up by 22% to meet AMECO's in 1969.
  The chart starts in 1970.
- Code: [`code/graph_1_debt_per_person.py`](code/graph_1_debt_per_person.py)

### 2. The debt and its interest

![Graph 2](output/graph_2_debt_and_interest/debt_and_interest.png)

- Two panels, because the scales are very different. Interest before 1995 comes from an older AMECO edition
  (spring 2014); in 1995 the two editions differ by 0.1 point.
- Code: [`code/graph_2_debt_and_interest.py`](code/graph_2_debt_and_interest.py)

### 3. Why the debt changed

![Graph 3](output/graph_3_why_the_debt_changed/why_the_debt_changed.png)

- **Deficit before interest:** spending minus revenue, interest left out. Below zero = a surplus.
- **Interest against growth ("snowball"):** interest adds to the debt; growth of GDP in euros, inflation included, shrinks it
  as a share of GDP.
- **Other:** everything else that moves the debt, such as bank rescues, share purchases and currency changes. It is what is left over.
- 1970–1994 from AMECO's spring 2014 edition, 1995–2025 from November 2026. The choice of periods is ours.
- The idea comes from [De Publieke Rekening](https://rekening.spiri.be) by Kevin Spiritus; the numbers are rebuilt from AMECO
  and match that site in the four years checked.
- Code: [`code/graph_3_why_the_debt_changed.py`](code/graph_3_why_the_debt_changed.py)

### 4. What it would take

![Graph 4](output/graph_4_what_it_would_take/what_it_would_take.png)

![Debt if nothing changes](output/graph_4_what_it_would_take/debt_if_nothing_changes.png)

- Start: the Federal Planning Bureau's outlook of June 2026, with no new measures, to 2031. After that, growth in euros (3.0%) and the
  deficit before interest (2.9% of GDP) stay as in 2031.
- **Rates:** new loans at 4.33% (Belgium, 23 December 2026) or 9.09% (Greece, average of 2010). The average rate on the debt gets
  there in ten years, because old loans are replaced little by little.
- **Effort:** less spending or more taxes, the same share of GDP every year from 2027 to the target year. In euros per person,
  children included, with the GDP and population of 2025: what it would feel like in today's economy.
- **60% by 2030 is not an EU demand.** The treaties name 60% as the reference value; Belgium's current plan with the EU sets limits on
  spending over 2025–2031.
- **Greek rates are a stress test, not a forecast.** Greece got rescue loans, so the average rate it really paid on its
  whole debt was never above 4.7% in 2010–2012.
- **Not counted:** spending cuts and tax rises slow the economy, so the real effort would be larger.
- With the Planning Bureau's own rates, the model gives the same results as the calculator on De Publieke Rekening.
- Code: [`code/scenarios.py`](code/scenarios.py) (the model and its settings) and [`code/graph_4_what_it_would_take.py`](code/graph_4_what_it_would_take.py)

### Spare charts

Code: [`code/extra_regions_neighbours_holders.py`](code/extra_regions_neighbours_holders.py)

| Chart | Good to know |
|---|---|
| [Regions](output/extra_regions/regional_debt_per_resident.png) | Each regional government's own debt per resident, 1998–2024, in euros of 2025. The federal debt is not split. Flanders' figure includes community tasks such as schools; for Wallonia and Brussels those belong to the French Community, given in the note. |
| [Neighbours](output/extra_neighbours/debt_of_neighbours.png) | Eurostat, 1995–2025; Denmark from 2000. |
| [Who we owe](output/extra_who_we_owe/who_holds_the_debt.png) | National Bank, 1995–2025. |

### Variants

Other ways to show the same story (per person in work, the price of waiting, interest by generation and more), each with a short explanation:
[`output/variants/`](output/variants).

## Thanks to De Publieke Rekening

[De Publieke Rekening](https://rekening.spiri.be) (SPIRI), by Kevin Spiritus, follows Belgium's public finances (in Dutch). We used it for:

- the idea behind chart 3. The numbers are rebuilt from AMECO;
- Belgium's interest rate of 23 December 2026 (4.33%), in chart 4 and the variants based on it;
- checking our sums: the causes in chart 3 and the model behind chart 4 (`code/check_graphs.py`).

## Data

Every file, its source and its date: [`data/README.md`](data/README.md).
