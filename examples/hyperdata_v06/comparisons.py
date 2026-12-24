"""Two edits of one film. A comparison has direction and its own identity."""
from hypercat.hyperdata import Hyperdata, Cell, globe_shapes, match


def globe(edges, comparisons):
    h = Hyperdata(globe_shapes(2))
    for name in ("A", "B"):
        h.add(Cell.make(name, "0"))
    for edge in edges:
        h.add(Cell.make(edge, "1"))
        h.set_restriction("s:0:1", edge, "A")
        h.set_restriction("t:0:1", edge, "B")
    for key, (source, target) in comparisons.items():
        h.add(Cell.make(key, "2"))
        for arrow, face in [("s:1:2", source), ("t:1:2", target),
                            ("s:0:2", "A"), ("t:0:2", "B")]:
            h.set_restriction(arrow, key, face)
    assert h.validate()
    return h


def film():
    pattern = globe(["u", "v"], {"w": ("u", "v")})
    data = globe(["f", "g", "h"], {"audio": ("f", "g"),
                                    "picture": ("f", "g"),
                                    "timing": ("g", "h")})
    return pattern, data


if __name__ == "__main__":
    pattern, data = film()
    for u, v in [("f", "g"), ("g", "h"), ("g", "f"), ("f", "h")]:
        results = match(pattern, data, fixed={"u": u, "v": v})
        print(u, v, sorted(m["w"] for m in results))
