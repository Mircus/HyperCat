"""Run with python -m examples.hyperdata_v06.lab from the source root."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hypercat.hyperdata import cube_shapes, representable, extend
from hypercat.hyperden import HyperDen
from .comparisons import film


def square():
    shapes = cube_shapes(2)
    full = representable(shapes, "2")
    # Close the four generating edges under all restrictions, including degeneracies.
    rim = full.extract(["1:x0,0", "1:x0,1", "1:0,x0", "1:1,x0"])
    return full, rim


def run():
    p, x = film()
    boundary = p.extract(["u", "v"])
    b = dict(A="A", B="B", u="f", v="g")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "reviews.db"
        with HyperDen(path) as den:
            first = den.save(x.extract(["audio", "timing"]), "audio and timing")
            second = den.save(x, "picture added")
        with HyperDen(path) as den:
            for rev in (first, second):
                found = sorted(m["w"] for m in extend(boundary, p, den.load(rev), b))
                assert found == den.comparisons(rev, "f", "g")
                print("Revision", rev, found)
    full, rim = square()
    fixed = {p: p for p in rim.cells}
    counts = [len(list(extend(rim, full, data, fixed))) for data in (rim, full)]
    print("Square boundary / full cells:", len(rim.cells), len(full.cells))
    print("Fillers in boundary / full:", counts)
    assert counts == [0, 1]


if __name__ == "__main__":
    run()
