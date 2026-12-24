"""Exercise the actual notebook cells in order, including the final claims."""
import json
from pathlib import Path


def test_quickstart():
    path = Path(__file__).resolve().parents[1] / "examples/00_quickstart.ipynb"
    scope = {"__name__": "__main__"}
    for cell in json.loads(path.read_text(encoding="utf8"))["cells"]:
        if cell["cell_type"] == "code":
            exec("".join(cell["source"]), scope)
    assert scope["F"].is_functor()
    assert scope["eta"].is_natural()
