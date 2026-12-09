"""A small, executable *bicategory of spans of finite sets*.

1-cells are spans, 2-cells are boundary-preserving functions of apices.
Composition uses the actual fiber product, hence is associative only up to
canonical isomorphism; we retain the nested pair witnesses instead of flattening.
This is a concrete bicategory fragment, not a universal bicategory engine.
"""
from dataclasses import dataclass
from typing import Any, Tuple


@dataclass(frozen=True)
class FiniteSet:
    name: str
    elements: tuple

    def __post_init__(self):
        if len(set(self.elements)) != len(self.elements):
            raise ValueError("FiniteSet elements must be distinct")


@dataclass(frozen=True)
class Witness:
    label: Any
    left: Any
    right: Any


@dataclass(frozen=True)
class Span:
    left: FiniteSet
    right: FiniteSet
    rows: Tuple[Witness, ...]

    def __post_init__(self):
        labels = [w.label for w in self.rows]
        if len(set(labels)) != len(labels):
            raise ValueError("Span witness labels must be distinct")
        for w in self.rows:
            if w.left not in self.left.elements or w.right not in self.right.elements:
                raise ValueError("Witness outside the boundary sets")

    def by_label(self):
        return {w.label: w for w in self.rows}


def identity(obj: FiniteSet) -> Span:
    return Span(obj, obj, tuple(Witness(('identity', x), x, x) for x in obj.elements))


def compose(first: Span, second: Span) -> Span:
    """Return second ∘ first, preserving every matching *pair* of witnesses."""
    if first.right != second.left:
        raise ValueError("Span boundaries do not match")
    by_left = {}
    for b in second.rows:
        by_left.setdefault(b.left, []).append(b)
    rows = tuple(Witness((a.label, b.label), a.left, b.right)
                 for a in first.rows for b in by_left.get(a.right, ()))
    return Span(first.left, second.right, rows)


@dataclass(frozen=True)
class SpanMap:
    """A 2-cell: a total witness map commuting with both span legs."""
    source: Span
    target: Span
    pairs: tuple  # (source_label, target_label)

    def __post_init__(self):
        if self.source.left != self.target.left or self.source.right != self.target.right:
            raise ValueError("2-cell spans must have the same boundary objects")
        source = self.source.by_label()
        target = self.target.by_label()
        mapping = dict(self.pairs)
        if len(mapping) != len(self.pairs) or set(mapping) != set(source):
            raise ValueError("2-cell must map each source witness exactly once")
        for a, b in mapping.items():
            if b not in target or (source[a].left, source[a].right) != (target[b].left, target[b].right):
                raise ValueError("2-cell witness map does not respect span legs")

    def apply(self, label):
        return dict(self.pairs)[label]

    def inverse(self):
        if len({v for _, v in self.pairs}) != len(self.target.rows):
            raise ValueError("Non-bijective span map has no inverse")
        return SpanMap(self.target, self.source, tuple((v, k) for k, v in self.pairs))

    def to_json(self):
        """JSON-compatible inspectable certificate, with tuple shape preserved."""
        def enc(x):
            if isinstance(x, tuple):
                return {'tuple': [enc(a) for a in x]}
            return x
        return {'type': 'finite-span-map', 'left': self.source.left.name,
                'right': self.source.right.name,
                'mapping': [[enc(a), enc(b)] for a, b in self.pairs]}


def vertical(first: SpanMap, second: SpanMap) -> SpanMap:
    if first.target != second.source:
        raise ValueError("Vertical 2-cell boundaries do not match")
    return SpanMap(first.source, second.target,
                   tuple((label, second.apply(first.apply(label)))
                         for label in first.source.by_label()))


def whisker_right(cell: SpanMap, right: Span) -> SpanMap:
    """Postcompose a 2-cell by a span on its right."""
    a = compose(cell.source, right)
    b = compose(cell.target, right)
    return SpanMap(a, b, tuple((w.label, (cell.apply(w.label[0]), w.label[1]))
                               for w in a.rows))


def whisker_left(left: Span, cell: SpanMap) -> SpanMap:
    """Precompose a 2-cell by a span on its left."""
    a = compose(left, cell.source)
    b = compose(left, cell.target)
    return SpanMap(a, b, tuple((w.label, (w.label[0], cell.apply(w.label[1])))
                               for w in a.rows))


def associator(a: Span, b: Span, c: Span) -> SpanMap:
    source = compose(compose(a, b), c)
    target = compose(a, compose(b, c))
    return SpanMap(source, target,
                   tuple((w.label, (w.label[0][0], (w.label[0][1], w.label[1])))
                         for w in source.rows))


def left_unitor(s: Span) -> SpanMap:
    source = compose(identity(s.left), s)
    return SpanMap(source, s, tuple((w.label, w.label[1]) for w in source.rows))


def right_unitor(s: Span) -> SpanMap:
    source = compose(s, identity(s.right))
    return SpanMap(source, s, tuple((w.label, w.label[0]) for w in source.rows))


def check_pentagon(a: Span, b: Span, c: Span, d: Span) -> bool:
    """Compare both full composites from (((ab)c)d) to (a(b(cd)))."""
    left1 = whisker_right(associator(a, b, c), d)
    left2 = associator(a, compose(b, c), d)
    left3 = whisker_left(a, associator(b, c, d))
    long_route = vertical(vertical(left1, left2), left3)
    short1 = associator(compose(a, b), c, d)
    short2 = associator(a, b, compose(c, d))
    short_route = vertical(short1, short2)
    return (long_route.source == short_route.source and
            long_route.target == short_route.target and
            dict(long_route.pairs) == dict(short_route.pairs))


def horizontal(first: SpanMap, second: SpanMap) -> SpanMap:
    """Horizontal 2-cell composition via whiskering and vertical composition."""
    if first.source.right != second.source.left:
        raise ValueError("Horizontal 2-cell interfaces do not match")
    route1 = vertical(whisker_right(first, second.source),
                      whisker_left(first.target, second))
    route2 = vertical(whisker_left(first.source, second),
                      whisker_right(first, second.target))
    if route1 != route2:
        raise AssertionError("Interchange failed: inconsistent horizontal composite")
    return route1


def check_triangle(a: Span, b: Span) -> bool:
    """Unitor/associator triangle for a pair of spans."""
    middle = identity(a.right)
    long_route = vertical(associator(a,middle,b),
                          whisker_left(a,left_unitor(b)))
    short_route = whisker_right(right_unitor(a),b)
    return long_route == short_route


def check_associator_naturality(alpha: SpanMap, beta: SpanMap, gamma: SpanMap) -> bool:
    """Check the pseudonaturality square of associator on actual apex maps.

    ((alpha * beta) * gamma); associator(targets) =
    associator(sources); (alpha * (beta * gamma)).
    Both routes are compared as 2-cells, not only by their boundaries.
    """
    left_route = vertical(
        horizontal(horizontal(alpha, beta), gamma),
        associator(alpha.target, beta.target, gamma.target),
    )
    right_route = vertical(
        associator(alpha.source, beta.source, gamma.source),
        horizontal(alpha, horizontal(beta, gamma)),
    )
    return left_route == right_route
