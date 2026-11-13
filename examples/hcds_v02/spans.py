"""Finite spans with explicit witness identities, associator, and pentagon.

A composite record's tag is a binary tree; parenthesization differences are
witnessed by canonical tuple reassociation, not raw equality of apex sets.
"""
from dataclasses import dataclass
from typing import Any, Tuple

@dataclass(frozen=True)
class Record:
    tag: Any
    left: Any
    right: Any

@dataclass(frozen=True)
class Span:
    left_type: str
    right_type: str
    rows: Tuple[Record, ...]

    def __post_init__(self):
        if len(set(row.tag for row in self.rows)) != len(self.rows):
            raise ValueError("witness identities must be distinct")


def compose(first: Span, second: Span) -> Span:
    if first.right_type != second.left_type:
        raise ValueError("span boundaries do not match")
    index = {}
    for t in second.rows:
        index.setdefault(t.left, []).append(t)
    out = tuple(Record((s.tag, t.tag), s.left, t.right)
                for s in first.rows for t in index.get(s.right, ()))
    return Span(first.left_type, second.right_type, out)


def alpha(node):
    """The canonical associator: ((a,b),c) -> (a,(b,c))."""
    if not isinstance(node, tuple) or len(node) != 2:
        raise ValueError("not a binary composite")
    left, c = node
    if not isinstance(left, tuple) or len(left) != 2:
        raise ValueError("associator requires left-nested source")
    a, b = left
    return (a, (b, c))


def rotate_at(tree, path: str):
    if not path:
        return alpha(tree)
    if not isinstance(tree, tuple) or len(tree) != 2:
        raise ValueError("path outside a binary tree")
    a, b = tree
    if path[0] == 'L':
        return (rotate_at(a, path[1:]), b)
    if path[0] == 'R':
        return (a, rotate_at(b, path[1:]))
    raise ValueError("path must contain only L/R")


def pentagon_paths(witness):
    """Two routes around Mac Lane's pentagon for four witness atoms."""
    a,b,c,d = witness
    start = (((a,b),c),d)
    short = rotate_at(rotate_at(start, ''), '')
    long = rotate_at(rotate_at(rotate_at(start, 'L'), ''), 'R')
    return (short, long)


def associator_is_bijection(a: Span, b: Span, c: Span) -> bool:
    left = compose(compose(a,b),c)
    right = compose(a,compose(b,c))
    mapped = {(alpha(w.tag), w.left, w.right) for w in left.rows}
    target = {(w.tag, w.left, w.right) for w in right.rows}
    return mapped == target and len(left.rows) == len(right.rows)


def sample():
    s = Span('Person','Team',(
        Record('s1','Ada','red'), Record('s2','Ben','red'),
        Record('s3','Ben','blue')))
    t = Span('Team','Task',(
        Record('t1','red','T1'), Record('t2','red','T2'),
        Record('t3','blue','T3')))
    u = Span('Task','Result',(
        Record('u1','T1','done'), Record('u2','T2','done'),
        Record('u3','T3','todo')))
    return s,t,u


def demo():
    s,t,u = sample()
    joined = compose(s,t)
    return {"witnesses": len(joined.rows),
            "associator_bijection": associator_is_bijection(s,t,u),
            "pentagon": pentagon_paths(('a','b','c','d'))[0] ==
                        pentagon_paths(('a','b','c','d'))[1]}

if __name__ == '__main__':
    print(demo())
