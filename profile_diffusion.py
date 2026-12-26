import json
from time import perf_counter as clock

from passageway.corpus import load
from passageway.store import Store
from passageway.walk import expand, pagerank

with Store("data/hotpot-measured.sqlite") as s:
    x = s.load()
cases = []
for q in load("hotpot")[1][:50]:
    seeds = {i: 1 / (r + 1) for r, i in enumerate(x.lex.rank(q.text, 6))}
    ids = expand(x.adj, seeds)[0]
    cases.append(
        ({i: {j: w for j, (_, w) in x.adj[i].items() if j in ids} for i in ids}, seeds)
    )
for _ in range(3):
    t = clock()
    rows = [pagerank(*a) for a in cases]
    print((clock() - t) * 1000, flush=True)
print(json.dumps(rows))
