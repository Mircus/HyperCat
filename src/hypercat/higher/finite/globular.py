
from dataclasses import dataclass, field
from typing import Dict, List, Any

@dataclass
class FiniteGlobularSet:
    n: int
    cells: Dict[int, List[Any]] = field(default_factory=dict)
    s: Dict[int, Dict[int, int]] = field(default_factory=dict)
    t: Dict[int, Dict[int, int]] = field(default_factory=dict)

    def __post_init__(self):
        for k in range(self.n + 1):
            self.cells.setdefault(k, [])
        for k in range(1, self.n + 1):
            self.s.setdefault(k, {})
            self.t.setdefault(k, {})

    def add_cell(self, k: int, payload: Any, src: int = None, tgt: int = None) -> int:
        if not 0 <= k <= self.n:
            raise ValueError("Dimension out of bounds")
        if k > 0:
            if (src is None or tgt is None or
                    not 0 <= src < len(self.cells[k-1]) or
                    not 0 <= tgt < len(self.cells[k-1])):
                raise ValueError("Source/target must be existing (k-1)-cells")
            if k >= 2 and (self.s[k-1][src] != self.s[k-1][tgt] or
                           self.t[k-1][src] != self.t[k-1][tgt]):
                raise ValueError("Globularity requires parallel boundary cells")
        idx = len(self.cells[k])
        self.cells[k].append(payload)
        if k > 0:
            self.s[k][idx] = src
            self.t[k][idx] = tgt
        return idx
