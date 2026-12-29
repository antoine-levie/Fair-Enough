"""
make_all_graphs.py - makes every chart, then checks the numbers
===============================================================
RUN      python3 public_debt/code/make_all_graphs.py
OUTPUT   output/<chart>/ (PNG, PDF and the numbers as CSV)

Each chart can also be made on its own, e.g. python3 public_debt/code/graph_1_debt_per_person.py
To leave one out, put a # in front of its line in GRAPHS.
"""
import check_graphs
import extra_regions_neighbours_holders
import graph_1_debt_per_person
import graph_2_debt_and_interest
import graph_3_why_the_debt_changed
import graph_4_what_it_would_take
import variants

GRAPHS = [
    graph_1_debt_per_person,
    graph_2_debt_and_interest,
    graph_3_why_the_debt_changed,
    graph_4_what_it_would_take,
    extra_regions_neighbours_holders,
    variants,
]

if __name__ == "__main__":
    for graph in GRAPHS:
        graph.main()
    print("\nChecking the numbers:")
    check_graphs.main()
