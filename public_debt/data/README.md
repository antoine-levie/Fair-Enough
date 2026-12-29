# Data

Everything the charts read. Downloaded in November and December 2026.
[`code/data_prep/make_extracts.py`](../code/data_prep/make_extracts.py) shows which rows were kept from the full downloads.

| File | What | Used in | Source |
|---|---|---|---|
| `BE_ameco.csv` | Debt, GDP, interest, balance, deficit, investment, revenue, population, employment, prices; years after 2025 are forecasts | 1–4 | European Commission, AMECO, November 2026: https://economy-finance.ec.europa.eu/economic-research-and-databases/economic-databases/ameco-database_en |
| `BE_gov_10a_exp.csv` | Government spending: total, education, police and justice, defence, € million, 1995–2024 | variants | Eurostat `gov_10a_exp` |
| `BE_ameco_spring2014.csv` | Debt, GDP, interest and balance from 1970: the current edition has no balances before 1995 | 2, 3 | AMECO, spring 2014: https://economy-finance.ec.europa.eu/document/download/e5dfa67a-695a-4535-9615-e594cf88fd85_en?filename=ameco_spring2014.zip |
| `BE_imf_public_finances.csv` | Debt from 1835, interest, revenue (used: debt 1960–1969, revenue 1970–1994, and a check) | 1, 2 | IMF, Public Finances in Modern History: https://www.imf.org/external/datamapper/ |
| `DATA_FOR_MLT_NL.xlsx` | Outlook 2026–2031: debt, GDP, interest, balance | 4 | Federal Planning Bureau, June 2026: https://www.plan.be/nl/data/economische-vooruitzichten-mlt-2026-2031-juni-2026 |
| `ALL_irt_lt_mcby_a.csv` | Interest rate on 10-year government loans | 4 | Eurostat `irt_lt_mcby_a` |
| `ALL_gov_10a_main_interest.csv` | Interest paid by governments, % of GDP | variants | Eurostat `gov_10a_main` |
| `EL_nama_10_gdp.csv` | GDP of Greece in euros | variants | Eurostat `nama_10_gdp` |
| `ALL_gov_10dd_edpt1.csv` | Government debt of seven areas, % of GDP | neighbours, variants | Eurostat `gov_10dd_edpt1` |
| `BE_nbb_debt_by_level.csv` | Debt by level of government, 1998–2025 | regions | National Bank of Belgium, NBB.Stat `DF_CGD` |
| `BE_nbb_debt_communities_regions.csv` | Debt of each region and community, 1998–2025 | regions | NBB.Stat `DF_CGDS1312` |
| `BE_nbb_population_regions.csv` | Average population by region, 1995–2024 | regions | NBB.Stat `DF_REGPOP` |
| `BE_nbb_debt_holders.csv` | Debt by holder, 1995–2025 | who we owe | NBB.Stat `DF_CGDHCM` |

Belgium's interest rate of 23 December 2026 (4.33%) was read on https://rekening.spiri.be and is written in `code/scenarios.py`.
