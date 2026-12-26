import networkx as nx
import pytest

from passageway.documents import Passage
from passageway.graph import Graph
from passageway.walk import expand, pagerank, project


def test_diffusion():
    a = {0: {1: 1.0, 2: 2.0}, 1: {0: 2.0}, 2: {}, 3: {3: 1.0}}
    g = nx.DiGraph()
    for i, adj in a.items():
        for j, w in adj.items():
            g.add_edge(i, j, weight=w)
    r = pagerank(a, {0: 1})
    assert r == pytest.approx(
        nx.pagerank(g, personalization={0: 1}, tol=1e-11, max_iter=300), abs=1e-8
    )
    assert r[3] == 0 and sum(r.values()) == pytest.approx(1)
    assert pagerank({}, {}) == {}
    with pytest.raises(RuntimeError):
        pagerank(a, {0: 1}, steps=1)


def test_bounds():
    graph = Graph(
        [
            Passage(str(i), 0, 1, t)
            for i, t in enumerate(["Paris", "Paris and Rome", "Rome", "Else"])
        ]
    )
    adj = project(graph)
    a, paths = expand(adj, {0: 1}, 2)
    assert set(a) == {0, 1, 2} and paths[2] == [
        (0, "entity:paris", 1),
        (1, "entity:rome", 2),
    ]
    assert 2 not in expand(adj, {0: 1}, 1)[0]
    assert not any(project(graph, degree=1).values())
    assert set(a) == set(
        nx.single_source_shortest_path_length(
            nx.DiGraph({k: list(v) for k, v in adj.items()}), 0, cutoff=2
        )
    )


@pytest.mark.parametrize("seed", range(5))
def test_randomized_kernel(seed):
    import random

    rng = random.Random(seed)
    g = nx.gnp_random_graph(22, 0.12, directed=True, seed=seed)
    for i, j in g.edges:
        g[i][j]["weight"] = rng.uniform(0.1, 2)
    a = {i: {j: g[i][j]["weight"] for j in g[i]} for i in g}
    seeds = {0: 1, 1: 2, 2: 3}
    expected = nx.pagerank(g, personalization=seeds, tol=1e-12, max_iter=400)
    assert pagerank(a, seeds) == pytest.approx(expected, abs=1e-8)


def test_diffusion_limits():
    with pytest.raises(ValueError):
        pagerank({i: {} for i in range(121)}, {0: 1})
    with pytest.raises(ValueError):
        pagerank({0: {0: -1}}, {0: 1})
    with pytest.raises(ValueError):
        pagerank({0: {}}, {0: -1})
