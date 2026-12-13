"""
make_all_graphs.py - makes the three graphs, then checks them
=============================================================
RUN      python3 make_all_graphs.py
OUTPUT   output/graph_<n>_<name>/ for each graph (PNG, PDF and the numbers as CSV)

Each graph can also be run on its own, e.g. python3 graph_2_lifetime_benefits_vs_contributions.py
To leave one out, put a # in front of its line in GRAPHS.
"""

import check_graphs
import graph_1_pensions_vs_other_spending
import graph_2_lifetime_benefits_vs_contributions
import graph_3_debt_with_later_pension_age

GRAPHS = [
    graph_1_pensions_vs_other_spending,
    graph_2_lifetime_benefits_vs_contributions,
    graph_3_debt_with_later_pension_age,
]

if __name__ == "__main__":
    print("Making the graphs for Belgium (output/)\n")
    for graph in GRAPHS:
        graph.main()
    print("\nChecking the numbers:")
    check_graphs.main()
