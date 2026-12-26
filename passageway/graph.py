"""Sparse typed incidence. Passage IDs follow stable source and offset order."""

import re
from collections import defaultdict

import numpy as np

from .documents import Passage, terms

NAME = re.compile(
    r"(?<!\w)(?:[A-Z]\.){2,}|(?<!\w)[A-Z][\w'-]*(?:[ \t]+[A-Z][\w'-]*){0,3}"
)
STOP = {
    "A",
    "An",
    "The",
    "Where",
    "What",
    "Which",
    "Who",
    "Whose",
    "When",
    "How",
    "In",
    "It",
    "He",
    "She",
    "They",
    "Its",
    "This",
    "Both",
    "Are",
    "Was",
    "Is",
    "Did",
    "Do",
    "Of",
    "On",
    "For",
    "To",
    "And",
    "As",
    "During",
}


def mentions(text: str, normalize=True) -> set[str]:
    names = set()
    for m in NAME.finditer(text):
        raw = m.group().split()
        while raw and raw[0] in STOP:
            raw.pop(0)
        label = " ".join(raw)
        if len(label) > 1:
            names.add(" ".join(terms(label.replace(".", ""))) if normalize else label)
    return names


def signals(p: Passage, normalize=True):
    return sorted(mentions(p.text, normalize))[:64], sorted(
        set(re.findall(r"\[\[([^\]\n]{1,512})\]\]", p.text))
    )[:16]


class Graph:
    def __init__(self, ps: list[Passage], saved=None, normalize=True):
        self.normalize = normalize
        self.documents: dict[str, list[int]] = defaultdict(list)
        self.entities: dict[str, list[int]] = defaultdict(list)
        self.links: dict[int, dict[int, tuple[str, float]]] = defaultdict(dict)
        self.names: list[list[str]] = []
        for i, p in enumerate(ps):
            group = self.documents[p.key]
            if group:
                self.links[i][group[-1]] = self.links[group[-1]][i] = ("structure", 0.7)
            group.append(i)
        for i, p in enumerate(ps):
            names, refs = saved[i] if saved is not None else signals(p, normalize)
            self.names.append(names)
            for name in names:
                self.entities[name].append(i)
            for k in refs:
                if k != p.key and k in self.documents:
                    self.links[i][self.documents[k][0]] = ("citation", 1.0)

    def stats(self):
        # Components of the undirected incidence graph, including document nodes.
        n = len(self.names)
        groups = list(self.documents.values()) + list(self.entities.values())
        deg = [len(x) for x in groups] + [len(x) + 1 for x in self.names]
        parent = list(range(n))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        def join(i, j):
            parent[root(i)] = root(j)

        for group in groups:
            for i in group[1:]:
                join(group[0], i)
        for i, links in self.links.items():
            for j in links:
                join(i, j)
        edges = sum(map(len, groups))
        for i, adj in self.links.items():
            for j, (kind, _) in adj.items():
                if kind == "citation" or i < j:
                    edges += 1
                    deg[len(groups) + i] += 1
                    deg[len(groups) + j] += 1
        return {
            "documents": len(self.documents),
            "passages": n,
            "entities": len(self.entities),
            "nodes": len(deg),
            "edges": edges,
            "components": len({root(i) for i in range(n)}),
            "isolated": deg.count(0),
            "without_mentions": sum(not a for a in self.names),
            "merged_mentions": sum(map(len, self.names)) - len(self.entities),
            "degree_p50_p95_max": np.percentile(deg, [50, 95, 100]).tolist()
            if n
            else [],
        }
