from passageway.graph import Graph, mentions
from passageway.documents import Passage


def test_mentions():
    assert "new york" in mentions("from New York in March")
    assert "un" in mentions("The U.N. and UN")
    assert "a" not in mentions("A")
    assert "Paris" in mentions("Paris", False)


def test_types():
    ps = [
        Passage("a", 0, 8, "Paris [[b]]"),
        Passage("b", 0, 5, "Paris"),
        Passage("a", 8, 13, "Rome"),
    ]
    g = Graph(ps)
    assert g.links[0][1][0] == "citation"
    assert g.links[0][2][0] == "structure"
    assert g.entities["paris"] == [0, 1]
    assert g.stats()["components"] == 1
    assert Graph([Passage("x", 0, 1, "a")]).stats()["isolated"] == 1
