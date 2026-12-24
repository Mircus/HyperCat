"""Finite presheaf maps and fibres of precomposition."""
from .matching import match


def _check_map(source, target, mapping):
    if source.shapes.to_dict() != target.shapes.to_dict():
        raise ValueError("Different named shape categories")
    if not source.validate() or not target.validate():
        raise ValueError("Incomplete presheaf")
    if set(mapping) != set(source.cells):
        raise ValueError("A natural transformation must be total on the source")
    for p, q in mapping.items():
        if q not in target.cells or target.cells[q].shape != source.cells[p].shape:
            raise ValueError(f"Bad image for {p}")
    for (arrow, p), face in source.restrictions.items():
        if target.restrict(arrow, mapping[p]) != mapping[face]:
            raise ValueError(f"Naturality fails at {p} along {arrow}")


def extend(boundary, pattern, data, realization, *, along=None):
    """Enumerate m:pattern -> data with m after along equal to realization.

    Both supplied maps use cell IDs. By default along is inclusion by ID.
    A valid pair with no solution gives an empty iterator. Malformed diagrams
    raise ValueError. No new archive cells are created.
    """
    i = {p: p for p in boundary.cells} if along is None else dict(along)
    b = dict(realization)
    _check_map(boundary, pattern, i)
    _check_map(boundary, data, b)
    fixed = {}
    for p, q in i.items():
        if fixed.setdefault(q, b[p]) != b[p]:
            return iter(())
    return match(pattern, data, fixed=fixed)
