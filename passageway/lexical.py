from collections import Counter, defaultdict
from heapq import nsmallest
from math import log1p

from .documents import terms


def top(scores: dict, k: int) -> dict:
    return dict(nsmallest(k, scores.items(), key=lambda x: (-x[1], x[0])))


class BM25:
    def __init__(self):
        self.post: dict[str, dict[int, int]] = defaultdict(dict)
        self.docs: dict[int, Counter[str]] = {}
        self.length: dict[int, int] = {}
        self.total = 0

    def drop(self, i: int):
        for word in self.docs.pop(i, {}):
            del self.post[word][i]
            if not self.post[word]:
                del self.post[word]
        self.total -= self.length.pop(i, 0)

    def put(self, i: int, text: str):
        self.drop(i)
        counts = Counter(terms(text))
        self.docs[i] = counts
        self.length[i] = counts.total()
        self.total += counts.total()
        for word, n in counts.items():
            self.post[word][i] = n

    def rank(self, q: str, k=40) -> dict[int, float]:
        n = len(self.docs)
        scores: dict[int, float] = defaultdict(float)
        for term in dict.fromkeys(terms(q)):
            bucket = self.post.get(term, {})
            idf = log1p((n - len(bucket) + 0.5) / (len(bucket) + 0.5))
            for i, f in bucket.items():
                scores[i] += (
                    idf * 2.2 * f / (f + 0.3 + 0.9 * self.length[i] * n / self.total)
                )
        return top(scores, k)
