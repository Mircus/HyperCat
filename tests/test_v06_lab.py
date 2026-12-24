from itertools import product
import pytest
from hypercat.hyperdata import (Hyperdata, Cell, cube_shapes, representable,
                                extend, match, globe_shapes)
from hypercat.hyperden import HyperDen
from examples.hyperdata_v06.lab import square, run
from examples.hyperdata_v06.comparisons import film


def test_end_to_end():
    run()


def points(names):
    h = Hyperdata(globe_shapes(0))
    for name in names:
        h.add(Cell.make(name, "0"))
    return h


def test_all_fibres_of_small_maps():
    a, p, x = points("abc"), points("uv"), points("12")
    for left, right in product(product("uv", repeat=3), product("12", repeat=3)):
        i = dict(zip("abc", left))
        b = dict(zip("abc", right))
        expected = [m for m in match(p, x) if all(m[i[k]] == b[k] for k in i)]
        assert list(extend(a, p, x, b, along=i)) == expected


def test_empty_domain():
    p, x = film()
    assert list(extend(p.extract([]), p, x, {})) == list(match(p, x))


def test_nonnatural_and_incomplete_maps():
    p, x = film()
    d = p.extract(["u", "v"])
    with pytest.raises(ValueError, match="Naturality"):
        extend(d, p, x, dict(A="B", B="A", u="f", v="g"))
    with pytest.raises(ValueError, match="total"):
        extend(d, p, x, {})
    with pytest.raises(ValueError, match="Different"):
        extend(points("a"), p, x, {"a": "f"})


def test_square_and_degeneracy():
    full, rim = square()
    assert [len(rim.query(str(i))) for i in range(3)] == [4, 8, 12]
    assert len(full.cells) == 25
    assert full.restrict("1:x0,0", "2:x0,x1") == "1:x0,0"
    assert len(list(match(full, rim))) == 12
    pins = {c: c for c in rim.cells}
    assert not list(extend(rim, full, rim, pins))
    assert list(extend(rim, full, full, pins)) == [{c:c for c in full.cells}]


@pytest.mark.parametrize("n", range(4))
def test_cube_cardinality(n):
    from math import comb
    s = cube_shapes(n)
    for d, e in product(range(n+1), repeat=2):
        size = sum(comb(d,k)*comb(e,k)*2**(e-k) for k in range(min(d,e)+1))
        assert sum(a.source==str(d) and a.target==str(e)
                   for a in s.arrows.values()) == size


def test_cube_limit():
    with pytest.raises(ValueError):
        cube_shapes(4)


def test_reopen_and_reject_invalid(tmp_path):
    _, x = film()
    path = tmp_path / "lab.db"
    with HyperDen(path) as store:
        r = store.save(x, "initial")
        x.add(Cell.make("missing", "1"))
        with pytest.raises(ValueError):
            store.save(x, "invalid")
    with HyperDen(path) as store:
        assert store.revisions() == [(r, "initial")]
        assert store.load(r).to_json() == film()[1].to_json()
        assert store.comparisons(r, "g", "f") == []
        with pytest.raises(KeyError):
            store.load(100)
        with pytest.raises(KeyError):
            store.comparisons(100, "f", "g")
