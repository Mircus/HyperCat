"""Same ordered-pair query on a typed graph, finite presheaf and SQLite index."""
from collections import defaultdict
from statistics import median
from tempfile import TemporaryDirectory
from pathlib import Path
from time import perf_counter_ns
from hypercat.hyperdata import extend
from hypercat.hyperden import HyperDen
from .comparisons import film, globe


def timed(query, expected):
    samples = []
    for _ in range(11):
        start = perf_counter_ns()
        result = query()
        samples.append(perf_counter_ns() - start)
        if result != expected:
            raise AssertionError("Different witnesses")
    return round(median(samples) / 1000, 2)


def trial(n, den):
    p, _ = film()
    d = p.extract(["u", "v"])
    b = dict(A="A", B="B", u="f", v="g")
    records = {f"r{i}": ("f", "g") if i % 10 == 0 else ("g", "h") for i in range(n)}
    data = globe("fgh", records)
    rev = den.save(data, str(n))
    # Two typed inverse adjacency lists for reified review vertices.
    sources, targets = defaultdict(set), defaultdict(set)
    for key, (s, t) in records.items():
        sources[s].add(key)
        targets[t].add(key)
    expected = sorted(k for k, pair in records.items() if pair == ("f", "g"))
    queries = [lambda: sorted(sources["f"] & targets["g"]),
               lambda: den.comparisons(rev, "f", "g"),
               lambda: sorted(m["w"] for m in extend(d, p, data, b))]
    print(n, len(expected), *(timed(q, expected) for q in queries), sep=",")


if __name__ == "__main__":
    print("reviews,hits,graph_us,hyperden_us,extend_us")
    with TemporaryDirectory() as folder, HyperDen(Path(folder)/"bench.db") as db:
        for size in (10, 100, 1000):
            trial(size, db)
