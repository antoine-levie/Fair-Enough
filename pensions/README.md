# Fair Enough? Pension charts for Belgium

In November 2026 the *Financial Times* published "How pensions ate the state" (John Burn-Murdoch,
20 November 2026), with three charts on France, Spain and the UK. This folder rebuilds those
three charts for **Belgium**, following the FT's method as closely as we could. It holds the code,
the data and the finished charts behind the second post of the *Fair Enough?* series. A fourth
chart, not in the FT's piece, shows how many people are working for every person aged 65 or over.

The code and this text were written with AI (see [Written with AI](../README.md#written-with-ai)).

Everything runs from the files in this folder: no downloads, no API keys. From the repository's
top folder:

```bash
pip install -r requirements.txt
python3 pensions/code/make_all_graphs.py
```

That makes the four charts in `pensions/output/` (PNG, PDF, and a CSV with every number in the chart),
then runs 18 checks on the numbers (see [Checks](#checks)).

The charts themselves carry only a title, one line of method and their sources, like the FT's.
Everything else (definitions, assumptions, the choices we made and why) is in this README.

## The three charts

### 1. Pensions against everything else the state does

![Graph 1](output/graph_1_pensions_vs_other_spending/pensions_vs_other_spending.png)

Belgium spent **18.8%** of all government spending on old age in 2024, up from 13.8% in 2001.
Education, transport, police, defence and housing *together* took 23.2%. In the FT's chart, France
and Spain already spend more on pensions than on all five combined; Belgium does not, yet.

- **Data:** Eurostat `gov_10a_exp`, government spending by function (COFOG), general government.
  Old age = COFOG 10.2 only, as in the FT (survivors' pensions are left out). Police and housing
  are the whole COFOG divisions 03 and 06, as the FT does.
- **Code:** [`code/graph_1_pensions_vs_other_spending.py`](code/graph_1_pensions_vs_other_spending.py)
- **Words that cover more than they say:** "police" is all of public order and safety, so it
  includes courts, prisons and fire services; "housing" is all of housing and community amenities,
  so it includes water supply and street lighting. That is how the FT's numbers come out.
- **Transport in 2005** includes a one-off capital transfer of about €7 billion. **2024** figures are
  provisional.
- **Limit:** Eurostat's detailed Belgian figures start in 2001, so the chart starts in 2001
  (the FT's French and Spanish panels start in 1995). Eurostat requires that level of detail only
  from 2001, and the National Bank and the OECD have no Belgian figures before it either.

### 2. What each generation gets back for what it paid in

![Graph 2](output/graph_2_lifetime_benefits_vs_contributions/lifetime_benefits_vs_contributions.png)

Belgians born in the 1950s get back about **1.6 times** what they paid in for pensions (1.62 on
average; 1.75 for those born in 1947). Those born around 2000 get back 1.07–1.10 times. Each decade of birth gets a
worse deal than the one before.

How it works, as in the FT: treat pensions as pay-as-you-go. Each year, the people in work pay in
exactly what that year's pensioners receive. Every worker pays the same share of the average wage;
every pensioner receives the same amount. Follow each year of birth through its life and add up
what it paid and what it received, every amount counted in average wages of its own year
("discounted by wage growth"). The ratio falls for younger generations for two reasons: they pay in
while pension spending is higher (11.8% of GDP on average while those born in 2000 work, against
8.7% for those born in 1947), and they draw their pension when there are fewer workers per
pensioner (1.58 for those born in 2000, against 2.02 for those born in 1947). This picture shows the calculation for two generations:

![How graph 2 works](output/graph_2_lifetime_benefits_vs_contributions/how_it_works_two_lives.png)

**In euros.** On average per person, at today's wage level:

| Born in | Pays in | Gets back | Difference |
|---|---|---|---|
| 1950 | €328,000 | €553,000 | +€225,000 |
| 1960 | €395,000 | €610,000 | +€215,000 |
| 1970 | €483,000 | €633,000 | +€150,000 |
| 1980 | €563,000 | €688,000 | +€125,000 |
| 1990 | €600,000 | €682,000 | +€82,000 |
| 2000 | €614,000 | €666,000 | +€52,000 |

These are averages over everyone in the generation, whether they worked or not, and "pays in" includes
the taxes that help pay for pensions. "At today's wage level" means that every amount is counted as a
share of what a working person produced that year, and then turned into euros of 2025. So this is not
the sum of the amounts on someone's payslips, and not anyone's own pension.
Code: [`code/graph_2_in_euros.py`](code/graph_2_in_euros.py).

- **Data:** pension spending (Planning Bureau and National Bank 1960–1979, see below; OECD SOCX
  1980–1994; Eurostat ESSPROS 1995–2024; the Study Committee on Ageing's projection 2025–2070, held
  at its 2070 level after that); population (Eurostat to 2025, then the Federal Planning
  Bureau's projection to 2081); people in work (Eurostat Labour Force Survey, AMECO, scaled to the Study
  Committee's employment figures); the age at which Belgians start drawing a pension (see below).
- **Code:** [`code/graph_2_lifetime_benefits_vs_contributions.py`](code/graph_2_lifetime_benefits_vs_contributions.py)
  and [`code/pension_model.py`](code/pension_model.py), where every assumption is written down with its reason.

**Pension spending before 1980.** People born in the 1940s and 1950s started paying in during the
1960s, but the OECD series starts in 1980. Before that we use an older Belgian series of all public
pensions: the Federal Planning Bureau's Planning Paper 83 (1997) for employees and the self-employed
in 1960–1969, plus civil servants from the State's pensions budget (National Bank of Belgium
Bulletins), and Planning Paper 31 (1988) for all three groups in 1970–1980. It rises from 4.45% of
GDP in 1960 to 8.61% in 1980. The OECD gives 9.07% for 1980: it counts some benefits the older
series probably leaves out (notably civil servants' survivors' pensions), and probably divides by
today's revised, larger GDP (not verified). So we keep the older series' path and scale it to meet
the OECD's 1980 value (every year × 1.054), instead of letting spending jump by 0.6 points of GDP
from 1979 to 1980. Holding spending at its 1980 level instead, as a first version did, gives 1.59 for the
1950s; keeping the older numbers with a step in 1980 gives 1.63. Born 1960 and later: no change.
The series is [`data/BE_pensions_1960_1980.csv`](data/BE_pensions_1960_1980.csv).

**The age at which pensions start.** Everyone above this age counts as a pensioner. It comes from
the official counts of pensioners by age group, compared with the population of the same age:

| Years | Source | Value |
|---|---|---|
| 2019–2025 | PensionStat.be: everyone with a Belgian legal pension, all three schemes | 63.0 (2019) to 63.3 (2025) |
| 2006–2018 | Federal Pension Service yearbooks (employees and self-employed), plus the people with a civil-service pension only, from the social security Datawarehouse (KSZ-BCSS) | 62.1 (2006) to 63.0 (2018) |
| 1983–2005 | held at its 2006 value | 62.1 |
| before 1983 | OECD effective labour market exit age | |
| after 2025 | rises with the legal pension age: 66 in 2025, 67 in 2030 | |

### 3. Debt, if Belgium had followed other countries' pension ages

![Graph 3](output/graph_3_debt_with_later_pension_age/debt_with_later_pension_age.png)

Belgian government debt in 2025 if Belgium had followed another country's legal pension ages since
1983 (actual: 108% of GDP):

| With the pension ages of | Debt in 2025 | Difference |
|---|---|---|
| France | **131% of GDP** | €148 billion more |
| Germany | **104% of GDP** | €26 billion less |
| Denmark | **82% of GDP** | €167 billion less |

France's legal age is lower than Belgium's (60 until 2011, 62 years 9 months today), so with French
ages Belgians would have drawn their pension earlier and the debt would be higher. German legal ages
were close to Belgium's for most of the period, except from 1991 to mid-1997, when Belgian men could
retire from 60. Denmark's was 67 for most of it.

**How it works.** We start from the age at which Belgians really start drawing a pension (the one in
graph 2: 62.1 in 2006, 63.3 in 2025) and move it by about a third of the gap between the other
country's legal pension age and Belgium's. If pensions start later, the youngest pensioners drop out
and pension spending falls by the same share as the number of pensioners; if they start earlier, it
rises. Each year's saving lowers the debt, and a lower debt means less interest to pay. GDP, taxes and
all other spending stay as they were.

#### Why only a third of the gap?

When a country raises its legal pension age by a year, people don't retire a full year later. Many
still leave early, for example after a long career. So we count only part of the gap.

*Example:* in 1983 Denmark's legal age was 67 and Belgium's was 62.5 on average (65 for men, 60 for
women), a gap of 4.5 years. We assume that Belgians would have started their pension 1.5 years later,
not 4.5.

- **Where the number comes from.** The FT doesn't say how much of the gap it applies. We ran the same
  model for France and tried every share. One share for both of the FT's lines comes closest at
  **0.34**: on average 3.1 points of GDP from its German line and 1.5 from its Danish line (each line
  alone fits best at 0.40 and 0.32, within 1.4 and 0.9 points). With the full gap the model is 30 and
  65 points away. So the third is our reading of the FT's chart, not something the FT states.
- **Does it fit what people really do?** Yes. [Turner and Morgavi (OECD, 2021)](https://doi.org/10.3326/pse.45.2.4)
  estimate that one more year of legal pension age raises the average retirement age by 2.4 to 5
  months, depending on the model; earlier studies found about 2 months. A third of a year is 4 months.
  (They measure when people stop working, which is close to, but not the same as, when they start
  drawing a pension.)
- **It matters a lot.** Belgian debt in 2025, as % of GDP, for other shares:

| Share of the gap | French ages | German ages | Danish ages |
|---|---|---|---|
| **A third (0.34), used here** | **131** | **104** | **82** |
| Half | 142 | 102 | 70 |
| All of it (every extra year counts in full) | 178 | 96 | 35 |

To try another share, change `SHARE_OF_THE_GAP` in the code.

#### What if Belgians had followed our own legal age?

Belgium's legal pension age is 66, but Belgians start their pension at 63.3 on average, for example
because they can retire early after a long career. If everyone had started exactly at our own legal age
since 1983, debt in 2025 would be **89% of GDP instead of 108%**, about €120 billion less.

This number isn't in the chart, because it is worked out differently. The chart assumes that a legal
age one year higher makes people start their pension about four months later. Here, everyone starts
exactly at the legal age. Worked out the same way, the other countries' legal ages give:

| Everyone starts exactly at the legal age of | Debt in 2025, % of GDP |
|---|---|
| **Belgium** | **89** |
| France | 156 |
| Germany | 77 |
| Denmark | 17 |

Read these as a thought experiment, not as a forecast. Not everyone can work until the legal age, and
some people would draw unemployment or sickness benefits instead of a pension. On the other hand,
people who work longer also pay taxes and contributions for longer. Neither is counted here.

To recalculate: `python3 pensions/code/what_if_legal_age_followed_exactly.py`.

#### Data and choices

- **Legal ages**, from which anyone can draw a pension: Belgium 65 for men (60 from January 1991 to
  June 1997: a flexible age from 60 with no career condition, law of 20 July 1990), 60 for women rising to
  65 in 1997–2009, 66 from 2025; France 60, rising from 2011 to 62 in 2017 and 62 years 9 months in
  2026; Germany 65, 60 for women until 2000, rising to 66; Denmark 67, 65 from 2004, back to 67 in
  2023. Three choices behind these: France's age is a minimum, and people with a short career get a
  lower pension before 67; German women's 60 is a special women's pension, counted because the FT's
  French lines only match with it; Denmark's age is its public pension age, without its
  early-retirement benefit (efterløn). These ages still need a check by someone who knows the pension
  laws.
- **Data:** AMECO (GDP, debt, interest rates); the legal pension ages of Belgium, France, Germany and
  Denmark since 1983 ([`data/ALL_statutory_pension_ages.csv`](data/ALL_statutory_pension_ages.csv),
  one row per change, each with an official source); pension spending and population as in graph 2.
- **Code:** [`code/graph_3_debt_with_later_pension_age.py`](code/graph_3_debt_with_later_pension_age.py)

## One more chart (not the FT's)

### 4. How many people work for every person aged 65 or over

![Graph 4](output/graph_4_people_in_work_per_older_person/people_in_work_per_older_person.png)

Belgium has **2.1 people working** (aged 20–64) for every person aged 65 or over, down from 3.1 in
1960. The Federal Planning Bureau's projections give 1.6 by 2070. Counting everyone aged 20–64,
working or not (the usual old-age dependency ratio, turned round), it goes from 4.9 (1960) to 2.9
(2025) and 2.0 (2070).

- **Why two lines:** pensions are paid each year out of what the people in work pay, so the lower
  line is the one that matters for pensions. The gap between the lines is the 20–64s without a job:
  students, unemployed people, people at home, early retirees. The share of 20–64s in work went
  from about 64% in 1960 (an estimate, see below) to 72% in 2025, so the lower line fell less.
- **Two versions:** to 2070 with the projections dashed (above), and to 2025, data years only
  ([`people_in_work_per_older_person_to_2025.png`](output/graph_4_people_in_work_per_older_person/people_in_work_per_older_person_to_2025.png)).
- **Data:** population and people in work as in graph 2. Population: Eurostat to 2025, then the
  Federal Planning Bureau and Statbel's projection. People in work: the Labour Force Survey's
  employment rates by age (1995–2025), scaled every year to the Study Committee on Ageing's count of
  people in work, which also gives the projection to 2070. Only the split by age, to keep the
  20–64s, is ours. **Before 1995** there is no survey: AMECO's total employment is spread over ages
  as in 1995, so those years are an estimate.
- **Why not workers per pensioner:** that needs the age at which pensions start, which is an
  estimate before 1983 (see graph 2); such a line jumps in 1983, where the estimate meets the
  measured ages. Counting everyone aged 65 or over needs no pension age.
- **Code:** [`code/graph_4_people_in_work_per_older_person.py`](code/graph_4_people_in_work_per_older_person.py).
  Its titles are written from its data by the code, so they need no separate check.

## Where the data come from

All public, all official. Every file, with its years, link and the rows kept, is listed in
[`data/README.md`](data/README.md).

| Source | What we take from it | Charts |
|---|---|---|
| [Eurostat](https://ec.europa.eu/eurostat/data/database) | Government spending by function (`gov_10a_exp`); pension spending (`spr_exp_pens`); population by age (`demo_pjan`) and its projection (`proj_25np`); employment rates by age (`lfsa_ergan`) | 1, 2, 3, 4 |
| Federal Planning Bureau, Planning Papers 31 (1988) and 83 (1997); National Bank of Belgium, Bulletins 1960–1970 | Public pension spending 1960–1980 | 2 |
| [OECD](https://www.oecd.org/en/data.html) | Pension spending 1980–1994 (Social Expenditure Database, SOCX); the age people leave work (Pensions at a Glance) | 2, 3 |
| [European Commission, AMECO](https://economy-finance.ec.europa.eu/economic-research-and-databases/economic-databases/ameco-database_en) | GDP, employment, government debt, interest rates | 2, 3, 4 |
| [Federal Planning Bureau, Study Committee on Ageing](https://www.plan.be/fr/donn%C3%A9es/rapport-annuel-de-juillet-2026-du-comite-detude) (July 2026) | Pension spending projection to 2070; employment 2000–2070 | 2, 3, 4 |
| [Federal Planning Bureau and Statbel](https://www.plan.be/fr/donn%C3%A9es/perspectives-de-population-2025-2080) (February 2026) | Population by single age, 1992–2081 (the official projection from 2026) | 2, 3, 4 |
| [Federal Pension Service](https://www.sfpd.fgov.be/fr/centre-de-connaissances/statistiques/statistiques-salaries), yearbooks 2006–2025 | Pensioners by age group (employees and self-employed) | 2, 3 |
| [PensionStat.be](https://www.pensionstat.be/fr/chiffres-cles/pension-legale/pensionnes) (Federal Pension Service and Sigedis) | Everyone with a Belgian legal pension, all three schemes, by age group, 2019–2025 | 2, 3 |
| [Social security Datawarehouse (KSZ-BCSS)](https://sami.ksz-bcss.fgov.be/samigc/) | People with a civil-service pension, by age group, 2005–2019 (queried by hand) | 2, 3 |
| Pension laws of Belgium, France, Germany and Denmark | Legal pension ages since 1983, one official source per row in [`data/ALL_statutory_pension_ages.csv`](data/ALL_statutory_pension_ages.csv) | 3 |

## How close is this to the FT?

To test the method, the same code was also run for France, Spain and the UK and the results
compared with the FT's own lines, read off its charts. Those test runs used a multi-country
version of this code that is not part of this repository. The results:

- **Graph 1:** with the whole COFOG divisions for police and housing, our French and Spanish shares
  match the FT's panels within 0.3 and 0.6 points of spending every year.
- **Graph 2:** our lines have the FT's shape for all three countries; the average gap to the FT's
  line is 0.03 (France), 0.11 (Spain) and 0.08 (UK) on the ratio.
- **Graph 3:** the FT drew it for France only; see [why only a third of the gap](#why-only-a-third-of-the-gap).

## What the model leaves out

The model is as simple as the FT's, on purpose:

- All pensioners in a year receive the same amount; all workers pay the same. There are no
  pension rules, careers, or differences between schemes.
- Pension spending before 1980 comes from older Planning Bureau figures, scaled to the OECD's 1980
  level; after 2070 it is held at the projected 2070 level.
- Graph 3 changes only pension spending. In reality, people working longer would also pay more
  taxes (the effect would be larger), and some would draw other benefits instead (smaller).
- Belgians leave work earlier than they start drawing a pension (OECD exit age 61.5 in 2024),
  so the age used here is not the age at which people stop working.

## Files

```
code/              all the Python code
  data_prep/       how some data files were made from the raw downloads (not needed to run the charts)
data/              all the data, already downloaded and cut to Belgium
output/            the charts (PNG, PDF) and the numbers behind them (CSV)
```

| File | What it does |
|---|---|
| [`code/make_all_graphs.py`](code/make_all_graphs.py) | Makes the four charts, then runs the checks |
| `code/graph_1_…py` to `code/graph_4_…py` | One file per chart: SETTINGS (titles, choices), DATA (the numbers), DRAW (the chart) |
| [`code/graph_2_in_euros.py`](code/graph_2_in_euros.py) | An extra calculation for graph 2: what one person pays in and gets back on average, in euros (no chart) |
| [`code/what_if_legal_age_followed_exactly.py`](code/what_if_legal_age_followed_exactly.py) | An extra calculation for graph 3: debt if everyone had started their pension exactly at the legal age (no chart) |
| [`code/pension_model.py`](code/pension_model.py) | What graphs 2, 3 and 4 share: pension spending, the pension age, pensioners and workers by age, every year 1960–2110 |
| [`code/load_data.py`](code/load_data.py) | Reads every file in `data/` |
| [`code/chart_style.py`](code/chart_style.py) | The look of the charts (colours, fonts, titles, notes) |
| [`code/check_graphs.py`](code/check_graphs.py) | 18 checks, see below |
| [`code/data_prep/`](code/data_prep) | `make_extracts.py` cuts the large Eurostat, OECD and AMECO downloads to the rows used; `read_sfp_statistics.py` and `read_pensionstat.py` read the Pension Service yearbooks (PDF) and PensionStat's workbook into CSV |
| [`data/`](data) | All the data, already downloaded and cut to Belgium. Sources: [`data/README.md`](data/README.md) |
| `output/` | The charts and their numbers |

Every code file starts with a short description of what it does, its data, what it writes and how
to run it. Each graph can also be made on its own, e.g.
`python3 pensions/code/graph_2_lifetime_benefits_vs_contributions.py`. All paths in this README and
in the code (`code/`, `data/`, `output/`) are inside the `pensions/` folder.

## Checks

`code/check_graphs.py` rebuilds numbers in a different way and compares. It prints PASS or FAIL for
each of 18 checks. Among them:

- every number quoted in a title is what the chart's data says;
- graph 1's shares, rebuilt straight from the Eurostat file without `load_data.py`;
- the pay-as-you-go rule holds every year (pensioners receive what workers pay in);
- pension spending 1960–1979 is the older series scaled to meet the OECD's 1980 value, with no step;
- the data read from the Pension Service yearbooks add up (every row's total), and PensionStat's
  January 2025 count is the total on its website;
- the age at which pensions start, rebuilt for 2020 from the yearbooks and the Datawarehouse,
  lands within 0.05 years of PensionStat's 2020 value (a year not used to fit it);
- actual debt matches AMECO's own debt ratio.

If you change a setting and a title stops being true, its check fails: then change the title.

## Credits and licence

The charts, their questions and the method are John Burn-Murdoch's, in the *Financial Times*,
20 November 2026. This repository is not affiliated with the FT. The charts are drawn in a similar
newspaper style so that readers can compare them with the originals.

The code and text in this repository are dedicated to the public domain under CC0 1.0 (see
[`LICENSE`](../LICENSE)). The data files in `data/` come from the public sources listed in
[`data/README.md`](data/README.md) and remain under their publishers' terms.
