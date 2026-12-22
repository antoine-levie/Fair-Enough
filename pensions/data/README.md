# Data

Every file the charts read, already downloaded and cut to Belgium. The Eurostat, OECD and AMECO
files were downloaded in November 2026; the other dates are in the table. Some full downloads are
too large for GitHub (government spending by function is about 100 MB), so the files here keep
only the rows the charts use, in the original layout. [`code/data_prep/make_extracts.py`](../code/data_prep/make_extracts.py) shows how.

| File | What | Used in | Source |
|---|---|---|---|
| `BE_gov_10a_exp.csv` | Government spending by function (COFOG), general government, total expenditure, € million, 1995–2024 (detailed functions from 2001) | 1 | Eurostat `gov_10a_exp` |
| `BE_spr_exp_pens.csv` | Pension spending (old-age and survivors' pensions), % of GDP, 1995–2024 | 2, 3 | Eurostat ESSPROS `spr_exp_pens` |
| `BE_oecd_socx.csv` | Public old-age and survivors' cash benefits, % of GDP, 1980–2021 (used for 1980–1994) | 2, 3 | OECD Social Expenditure Database (SOCX) |
| `DATA_FOR_VERG_FR.xlsx` | Pension spending projection to 2070 (% of GDP); employment and number of pensions by scheme, 2000–2070 | 2, 3, 4 | Federal Planning Bureau, Study Committee on Ageing, annual report July 2026: https://www.plan.be/fr/donn%C3%A9es/rapport-annuel-de-juillet-2026-du-comite-detude |
| `BE_demo_pjan.csv` | Population on 1 January by single age, 1960–2025 | 2, 3, 4 | Eurostat `demo_pjan` |
| `BE_proj_25np.csv` | Population projection by single age, 2025–2100, baseline (used for 2025 and after 2081) | 2, 3, 4 | Eurostat EUROPOP2025 `proj_25np` |
| `DATA_FOR_Demo_Pop_popbel_FR.xlsx` | Population on 1 January by single age, 1992–2081: Statbel's counts to 2025, the official projection from 2026 (used from 2026) | 2, 3, 4 | Federal Planning Bureau and Statbel, February 2026: https://www.plan.be/fr/donn%C3%A9es/perspectives-de-population-2025-2080 ("Population de la Belgique par âge") |
| `BE_lfsa_ergan.csv` | Employment rates by five-year age group, 1995–2025 | 2, 3, 4 | Eurostat Labour Force Survey `lfsa_ergan` |
| `BE_ameco.csv` | GDP, employment, government debt, interest rates (all Belgian AMECO series) | 2, 3, 4 | European Commission, AMECO: https://economy-finance.ec.europa.eu/economic-research-and-databases/economic-databases/ameco-database_en |
| `BE_oecd_pensions_at_a_glance.csv` | OECD Pensions at a Glance indicators; the one used is the effective labour market exit age, men and women, 1970–2024 (the pension age before 1983) | 2, 3 | OECD Pensions at a Glance |
| `BE_sfp_beneficiaries_by_age.csv` | Pensioners on 1 January by age group and category, 2006–2025 (employees' and self-employed schemes) | 2, 3 | Federal Pension Service yearbooks, "Statistique annuelle des bénéficiaires de prestations", 2006–2025 editions: https://www.sfpd.fgov.be/fr/centre-de-connaissances/statistiques/statistiques-salaries. Read from the PDFs by `code/data_prep/read_sfp_statistics.py` |
| `BE_pensionstat_pensioners.csv` | Everyone with a Belgian legal pension, all three schemes, each person once, January 2019–2025, by type of pension, residence, age group and schemes | 2, 3 | PensionStat.be (Federal Pension Service and Sigedis): https://www.pensionstat.be/fr/chiffres-cles/pension-legale/pensionnes (Downloads, 2025, `data-2025-fr.xlsx`). Read by `code/data_prep/read_pensionstat.py` |
| `BE_bcss_civil_service_pensioners.csv` | People with a civil-service retirement pension on 31 December, by five-year age group, 2005–2019 ("any"); and those of them with no employee or self-employed retirement pension, 2018 ("only") | 2, 3 | Social security Datawarehouse (KSZ-BCSS), "Chiffres globaux": https://sami.ksz-bcss.fgov.be/samigc/. Criteria: 4th quarter; "Pension de retraite régime des fonctionnaires" = Oui (for "only", also employees' and self-employed retirement pension = Non); detailed age classes. Typed in by hand from the result pages in December 2026 (the site has a CAPTCHA). The site hides counts of 1 to 3, written `1-3` |
| `BE_pensions_1960_1980.csv` | All public pensions (employees, self-employed, civil servants), % of GDP, 1960–1980 (chart 2 uses its path before 1980, scaled to meet the OECD's 1980 value) | 2 | 1970–1980: Federal Planning Bureau, Planning Paper 31 (1988), Bijlage 1. 1960–1969: Planning Paper 83 (1997), Figure 9 (employees, self-employed, guaranteed income for the elderly), plus civil servants: the State's pensions budget ("pensions civiles, ecclésiastiques et militaires", adjusted credits) from the National Bank of Belgium's Bulletins, divided by AMECO's GDP and scaled so that 1970 equals Planning Paper 31's civil servants (1.30% of GDP). Typed in by hand, December 2026 |
| `ALL_statutory_pension_ages.csv` | Legal pension ages of Belgium, France, Germany and Denmark since 1983, one row per change | 3 | Compiled from the pension laws; each row gives its official source in the `source` column |

## The rows each file keeps

The full downloads hold more than the charts need. These files keep only these rows (the same
filters are written in `code/data_prep/make_extracts.py`); the other files are whole downloads.

| File | Rows kept |
|---|---|
| `BE_gov_10a_exp.csv` | sector `S13` (general government), `na_item` = `TE` (total expenditure), unit `MIO_EUR` (€ million); all COFOG functions |
| `BE_spr_exp_pens.csv` | unit `PC_GDP` (% of GDP), `spdepm` = `TOTAL`; all types of pension (`spdepb`) |
| `BE_oecd_socx.csv` | `PROGRAMME_TYPE` = `TP01` (old age and survivors), `EXPEND_SOURCE` = `ES10` (public), `SPENDING_TYPE` = `C` (cash), `UNIT_MEASURE` = `PT_B1GQ` (% of GDP) |
| `BE_demo_pjan.csv` | sex `T` (both sexes), unit `NR` (persons); all ages |
| `BE_proj_25np.csv` | sex `T`, projection `BSL` (baseline); all ages |
| `BE_lfsa_ergan.csv` | sex `T`, `citizen` = `TOTAL`, unit `PC` (% of the age group in work); all age groups |
| `BE_ameco.csv` | all series whose code starts with `BEL.` (Belgium) |
| `BE_sfp_beneficiaries_by_age.csv` | one table per yearbook: "Toutes carrières ~ Hommes et femmes", beneficiaries by age group and category |
| `BE_pensionstat_pensioners.csv` | PensionStat's sheet "Pensionnés", with sex, civil status and nationality added up |

## Downloading again

Eurostat (or in the data browser: *Download → SDMX-CSV 1.0*, filtered to Belgium):

```
https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/gov_10a_exp/A.MIO_EUR.S13..TE.BE?format=SDMX-CSV&compressed=false
https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/spr_exp_pens/A..TOTAL.PC_GDP.BE?format=SDMX-CSV&compressed=false
https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/demo_pjan/A.NR..T.BE?format=SDMX-CSV&compressed=false
https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/proj_25np/A.T..BSL.PER.BE?format=SDMX-CSV&compressed=false
https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/lfsa_ergan/A.PC.T..TOTAL.BE?format=SDMX-CSV&compressed=false
```

OECD:

```
https://sdmx.oecd.org/public/rest/data/OECD.ELS.SPD,DSD_SOCX_AGG@DF_SOCX_AGG,1.0/BEL.A.SOCX.PT_B1GQ.ES10.C.TP01.?format=csvfilewithlabels
https://sdmx.oecd.org/public/rest/data/OECD.ELS.SPD,DSD_PAG@DF_PAG,1.0/BEL.A.ELMEA....?format=csvfilewithlabels
```

Files downloaded this way can differ slightly in layout from the ones here (column names, labels,
other countries in the same file); `code/load_data.py` reads either. Save each under the name in the
table above. To compare Belgium with other countries' exit ages in graph 3, put their codes in the
second OECD link (e.g. `BEL+DEU+DNK`).

The raw yearbook PDFs (about 70 MB) and PensionStat's workbook are not in this repository. To
rebuild their CSVs, put them in `data/raw/` (ignored by git) and run the scripts in [`code/data_prep/`](../code/data_prep).
