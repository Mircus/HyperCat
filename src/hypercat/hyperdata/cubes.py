"""Ordered cubical category without connections, symmetries or diagonals."""
from itertools import combinations, product
from .shapes import Cell, ShapeArrow, ShapeCategory, Hyperdata


def cube_shapes(n):
    """Objects 0..n, face insertions and coordinate deletions. Explicit tables."""
    if type(n) is not int or not 0 <= n <= 3:
        raise ValueError("Supported cube dimensions are 0 through 3")
    dims = [str(i) for i in range(n + 1)]
    arrows, ids, words = {}, {}, {}
    for d, e in product(range(n + 1), repeat=2):
        variables = tuple(f"x{i}" for i in range(d))
        for k in range(min(d, e) + 1):
            for positions in combinations(range(e), k):
                for selected in combinations(variables, k):
                    for bits in product("01", repeat=e-k):
                        word = list(bits)
                        for pos, var in zip(positions, selected):
                            word.insert(pos, var)
                        key = str(d) + ":" + ",".join(word)
                        arrows[key] = ShapeArrow(key, str(d), str(e))
                        words[key] = tuple(word)
                        if tuple(word) == variables:
                            ids[str(d)] = key
    comp = {}
    for a, b in product(arrows.values(), repeat=2):
        if a.target == b.source:
            word = [words[a.id][int(v[1:])] if v.startswith("x") else v
                    for v in words[b.id]]
            comp[a.id, b.id] = a.source + ":" + ",".join(word)
    return ShapeCategory(dims, arrows.values(), ids, comp)


def representable(shapes, obj):
    """Yoneda presheaf. Cell IDs are arrow IDs, restrictions are precomposition."""
    if obj not in shapes.objects:
        raise ValueError("Unknown representing object")
    h = Hyperdata(shapes)
    for a in shapes.arrows.values():
        if a.target == obj:
            h.add(Cell.make(a.id, a.source))
    for c in h.cells.values():
        for a in shapes.arrows.values():
            if a.target == c.shape:
                h.set_restriction(a.id, c.id, shapes.compose(a.id, c.id))
    return h
