"""Finite presheaf queries. Only shape and incidence constrain a match."""
from .shapes import Hyperdata


def match(pattern: Hyperdata, data: Hyperdata, *, fixed=None):
    """Iterate natural transformations pattern -> data as dictionaries of IDs.

    fixed is a partial assignment of pattern IDs to data IDs. Well-typed
    conflicts yield no solutions. Bad IDs, mismatched shapes, or incomplete
    presheaves raise ValueError. Payloads are ignored. Maps may identify cells.
    Shape categories must use the same named presentation. Snapshot both
    structures at call time so subsequent edits cannot change a query.
    """
    s, t = pattern.shapes, data.shapes
    if any(getattr(s, k) != getattr(t, k)
           for k in ("objects", "arrows", "identities", "composition")):
        raise ValueError("Shape categories differ")
    if not pattern.validate() or not data.validate():
        raise ValueError("Expected complete presheaves")
    pins = {} if fixed is None else dict(fixed)
    for p, x in pins.items():
        if p not in pattern.cells or x not in data.cells:
            raise ValueError("Unknown cell ID")
        if pattern.cells[p].shape != data.cells[x].shape:
            raise ValueError("Pinned cell has wrong shape")

    targets = {c: tuple(x.id for x in data.query(c)) for c in s.objects}
    choices = {p: (pins[p],) if p in pins else targets[cell.shape]
               for p, cell in pattern.cells.items()}
    faces = {p: [] for p in choices}
    for (arrow, p), face in pattern.restrictions.items():
        faces[p].append((arrow, face))
    restrictions = dict(data.restrictions)
    order = sorted(choices, key=lambda p: (p not in pins, -len(faces[p]),
                                           len(choices[p]), p))

    def solutions():
        # Every arrow, including each composite, is explicit. One pass
        # propagates all faces. Repeated faces and endomorphisms must agree.
        stack = [(0, {})]
        while stack:
            i, assignment = stack.pop()
            if i == len(order):
                yield assignment
                continue
            p = order[i]
            domain = (assignment[p],) if p in assignment else choices[p]
            for x in reversed(domain):
                if p in pins and pins[p] != x:
                    continue
                trial = assignment.copy()
                trial[p] = x
                for arrow, q in faces[p]:
                    y = restrictions[arrow, x]
                    if trial.setdefault(q, y) != y:
                        break
                else:
                    stack.append((i + 1, trial))
    return solutions()
