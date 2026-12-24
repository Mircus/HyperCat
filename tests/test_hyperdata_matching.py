"""Independent exhaustive oracle for small, finite naturality problems."""
from itertools import product
import pytest
from hypercat.hyperdata import Cell, Hyperdata, globe_shapes, simplex_shapes, match
from examples.hyperdata_v06.comparisons import film, globe


def oracle(p, x, pins):
    domains = [[c.id for c in x.query(a.shape)] for a in p.cells.values()]
    for images in product(*domains):
        m = dict(zip(p.cells, images))
        if all(m[i] == j for i, j in pins.items()) and all(
            m[p.restrict(a.id, c.id)] == x.restrict(a.id, m[c.id])
            for a in p.shapes.arrows.values() for c in p.query(a.target)
        ):
            yield m


def test_compare_all_boundaries():
    p, x = film()
    assert len(list(match(p, x))) == 3
    for a, b in product("fgh", repeat=2):
        pins = dict(u=a, v=b)
        assert list(match(p, x, fixed=pins)) == list(oracle(p, x, pins))


def test_empty_and_identifications():
    x = Hyperdata(globe_shapes(0))
    p = Hyperdata(globe_shapes(0))
    assert list(match(p, x)) == [{}]
    for c in "uv":
        p.add(Cell.make(c, "0"))
    assert list(match(p, x)) == []
    x.add(Cell.make("a", "0", {"label": 5}))
    results = match(p, x)
    x.add(Cell.make("b", "0"))
    assert list(results) == [{"u": "a", "v": "a"}]
    assert len(list(match(p, x))) == 4


def test_repeated_face():
    p = globe(["u"], {"w": ("u", "u")})
    _, x = film()
    assert list(match(p, x)) == []
    y = globe(["f"], {"loop": ("f", "f")})
    assert len(list(match(p, y))) == 1


def test_bad_inputs():
    p, x = film()
    for pins in [{"unknown": "f"}, {"u": "absent"}, {"u": "A"}]:
        with pytest.raises(ValueError):
            match(p, x, fixed=pins)
    with pytest.raises(ValueError):
        match(p, Hyperdata(globe_shapes(0)))
    x.add(Cell.make("unfinished", "1"))
    with pytest.raises(ValueError):
        match(p, x)


def test_simplex_with_endomorphisms():
    s = simplex_shapes(1)
    def representable(k):
        h = Hyperdata(s)
        for a in s.arrows.values():
            if a.target == k:
                h.add(Cell.make(a.id, a.source))
        for c in h.cells.values():
            for a in s.arrows.values():
                if a.target == c.shape:
                    h.set_restriction(a.id, c.id, s.compose(a.id, c.id))
        return h
    for i, j in product(s.objects, repeat=2):
        p, x = representable(i), representable(j)
        maps = list(match(p, x))
        assert len(maps) == len(x.query(i))
        assert {m[s.identities[i]] for m in maps} == {c.id for c in x.query(i)}
        assert all(m in maps for m in oracle(p, x, {}))


def test_two_review_pattern_and_missing_direct_review():
    p = globe(["u", "v", "z"], {"one": ("u", "v"), "two": ("v", "z")})
    _, x = film()
    pairs = [(m["one"], m["two"]) for m in match(p, x)]
    assert sorted(pairs) == [("audio", "timing"), ("picture", "timing")]
    assert len(list(oracle(p, x, {}))) == 2


def test_all_small_directed_graphs():
    def graph(mask):
        h = Hyperdata(globe_shapes(1))
        for v in "ab":
            h.add(Cell.make(v, "0"))
        for i, (a, b) in enumerate(product("ab", repeat=2)):
            if mask & (1 << i):
                h.add(Cell.make(a+b, "1"))
                h.set_restriction("s:0:1", a+b, a)
                h.set_restriction("t:0:1", a+b, b)
        return h
    graphs = [graph(mask) for mask in range(16)]
    for p, x in product(graphs, repeat=2):
        expected = list(oracle(p, x, {}))
        actual = list(match(p, x))
        assert len(actual) == len(expected)
        assert all(m in actual for m in expected)
