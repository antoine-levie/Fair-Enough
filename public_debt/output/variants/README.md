# Variants

Other ways to show the same story. All are made by [`code/variants.py`](../../code/variants.py) from the files in [`data/`](../../data).
The Belgian interest rate of today comes from [De Publieke Rekening](https://rekening.spiri.be) (SPIRI).

To redraw them, from the repository's top folder: `python3 public_debt/code/variants.py`

## Debt per person in work
![Debt per person in work](debt_per_person_in_work.png)

- **What it shows:** the debt each generation started with, shared among the people in work instead of everyone.
- **How it is calculated:** total public debt ÷ number of people in work, in euros of 2025.
- **Source:** European Commission (AMECO).

## Debt as a share of GDP
![Debt as a share of GDP](debt_share_of_gdp.png)

- **What it shows:** the same generations, compared with the size of the economy, because we are richer now than in 1974.
- **How it is calculated:** total public debt ÷ GDP of the same year.
- **Source:** European Commission (AMECO).

## Interest per person
![Interest per person](interest_per_person.png)

- **What it shows:** what the debt costs each person per year in interest.
- **How it is calculated:** interest paid by all governments ÷ population, in euros of 2025.
- **Source:** European Commission (AMECO, November 2026; spring 2014 for interest before 1995).

## The price of waiting
![The price of waiting](price_of_waiting.png)

- **What it shows:** the later we start, the more it takes each year to reach the same goal.
- **How it is calculated:** the same sum as chart 4 (60% of GDP by 2050, Belgian rates of today), with the effort starting in 2027, 2032 or 2037.
- **Good to know:** it costs more each year because there are fewer years left, and because the debt and its interest grow in the meantime.
- **Sources:** as chart 4.

## Three interest rates
![Three interest rates](three_interest_rates.png)

- **What it shows:** how much the answer depends on the interest rate.
- **How it is calculated:** the same sum as chart 4, for one goal and three rates. "What Greece really paid" is interest ÷ the debt a year earlier,
  the highest of 2010–2012. It is far below the 9.1% on new loans, because old loans were cheaper and Greece got rescue loans.
- **Sources:** as chart 4, and Eurostat `gov_10a_main`, `gov_10dd_edpt1` and `nama_10_gdp` for Greece.

## Both EU norms
![Both EU norms](both_eu_norms.png)

- **What it shows:** Europe has two norms: a deficit of at most 3% of GDP, and a debt of at most 60%. The first takes less effort.
- **How it is calculated:** the same sum as chart 4. For the deficit: the yearly effort that brings it to 3% of GDP in 2030, interest included.
- **Good to know:** 3% is not enough to bring the debt down. With that effort alone, and Belgian rates of today, the debt would still be about 128% of GDP in 2050.
- **Sources:** as chart 4.

## Federal government and regions
![Federal government and regions](federal_and_regions.png)

- **What it shows:** most of the debt is federal, but the regions' and communities' share is growing.
- **How it is calculated:** debt of each level of government ÷ GDP. What governments owe each other is still included, so the lines add up to more than the total.
- **Source:** National Bank of Belgium.

## Interest while you were young
![Interest while you were young](interest_while_young.png)

- **What it shows:** how heavy the interest bill was during each generation's first twenty years as adults.
- **How it is calculated:** interest per person (see above), added up over the years someone was 20 to 39, by year of birth. In euros of 2025.
- **Good to know:** it is an average over everyone, children included, not what each generation paid in taxes. The last generation shown was born in 1986, because it turned 39 in 2025.
- **Source:** European Commission (AMECO, November 2026; spring 2014 for interest before 1995).

## A tree or a chair
![A tree or a chair](tree_or_chair.png)

- **What it shows:** whether the government borrows more than it invests. Investment leaves something for the next generation; borrowing beyond that mostly doesn't.
- **How it is calculated:** the deficit of all governments, and their investment (gross fixed capital formation), both ÷ GDP.
- **Good to know:** subsidies for other people's investments are not counted as investment here.
- **Source:** European Commission (AMECO).

## Interest and other spending
![Interest and other spending](interest_and_other_spending.png)

- **What it shows:** how much room interest takes in the budget, next to things we know.
- **How it is calculated:** each amount ÷ all government spending. Police and justice is the whole group "public order and safety" (COFOG 03), as in the pension charts.
- **Sources:** Eurostat `gov_10a_exp` for the spending, European Commission (AMECO) for the interest.
