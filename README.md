# Fair Enough?

The code, data and charts behind *Fair Enough?*, a blog series on fairness between generations in
Belgium. Each topic of the series has its own folder, and every number in its charts can be
rebuilt from the files in that folder.

| Folder | Topic | What is in it |
|---|---|---|
| [`pensions/`](pensions) | Pensions | Three charts after the *Financial Times*' "How pensions ate the state" (John Burn-Murdoch, 20 November 2026), rebuilt for Belgium: pensions against other government spending, what each generation gets back for what it paid in, and debt if Belgium had followed other countries' pension ages; plus one more of our own: how many people are working for every person aged 65 or over |
| [`public_debt/`](public_debt) | Public debt | Four charts: debt per person and what each generation started with, the debt and its interest, why the debt grew or shrank, and what it would take to bring it down; plus spare charts on the regions, the neighbours and who holds the debt |

More topics will follow, each in a folder of its own with the same layout:

```
<topic>/
  README.md     what the charts show, how they are made, where the data come from
  code/         the Python code (each file starts with what it does and how to run it)
  data/         the data, already downloaded, with its sources in data/README.md
  output/       the charts (PNG, PDF) and the numbers behind them (CSV)
```

## Running the code

The code needs Python 3.9 or later and a few common packages:

```bash
pip install -r requirements.txt
python3 pensions/code/make_all_graphs.py
python3 public_debt/code/make_all_graphs.py
```

The other lines make each topic's charts in its `output/` folder and then check their numbers.
Each topic's README explains its own steps.

## Written with AI

The code and the text in this repository were written with AI (Claude, made by Anthropic). The authors of
the series chose the charts and made the decisions. All sources are listed, so anyone can check them.

## Licence

The code and text in this repository are dedicated to the public domain under CC0 1.0 (see
[`LICENSE`](LICENSE)). The data files in each `data/` folder come from the public sources listed
in that folder's README and remain under their publishers' terms.
