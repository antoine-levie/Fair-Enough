"""
make_all_graphs.py - makes the four graphs, then checks them
============================================================
RUN      python3 code/make_all_graphs.py      (in the pensions/ folder; it also works from anywhere else)
OUTPUT   output/graph_<n>_<name>/ for each graph (PNG, PDF and the numbers as CSV)

Each graph can also be run on its own, e.g. python3 code/graph_2_lifetime_benefits_vs_contributions.py
To leave one out, put a # in front of its line in GRAPHS.
Paths in these files (code/, data/, output/) are inside the pensions/ folder.
"""

# the chart scripts (graphs 1-3 after the FT; graph 4 is ours), and the checks run after them (all in this folder)
import check_graphs
import graph_1_pensions_vs_other_spending
import graph_2_lifetime_benefits_vs_contributions
import graph_3_debt_with_later_pension_age
import graph_4_people_in_work_per_older_person

GRAPHS = [
    graph_1_pensions_vs_other_spending,
    graph_2_lifetime_benefits_vs_contributions,
    graph_3_debt_with_later_pension_age,
    graph_4_people_in_work_per_older_person,
]

# each graph module has a main() that makes its chart; the checks then read the saved CSVs
if __name__ == "__main__":
    print("Making the graphs for Belgium (output/)\n")
    for graph in GRAPHS:
        graph.main()
    print("\nChecking the numbers:")
    check_graphs.main()
