"""A finite truncated simplicial set with checked face/degeneracy maps.

`validate` tests the ordinary simplicial identities where their dimensions fit
inside the truncation. It does not test inner-horn filling or claim quasi-category
status. A partial boundary map is not an accepted simplicial set.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class FiniteTruncatedSSet:
    n: int
    simplices: Dict[int, List[object]] = field(default_factory=dict)
    d: Dict[Tuple[int, int], Dict[int, int]] = field(default_factory=dict)
    s: Dict[Tuple[int, int], Dict[int, int]] = field(default_factory=dict)

    def __post_init__(self):
        if self.n < 0:
            raise ValueError("Negative truncation")
        for k in range(self.n + 1):
            self.simplices.setdefault(k, [])

    def add_simplex(self, k: int, data: object) -> int:
        if not 0 <= k <= self.n:
            raise ValueError("Simplex dimension out of bounds")
        idx = len(self.simplices[k])
        self.simplices[k].append(data)
        return idx

    def set_face(self, k: int, i: int, sigma: int, face: int):
        if not (1 <= k <= self.n and 0 <= i <= k and
                0 <= sigma < len(self.simplices[k]) and
                0 <= face < len(self.simplices[k-1])):
            raise ValueError("Invalid face map index or boundary")
        self.d.setdefault((k, i), {})[sigma] = face

    def set_degeneracy(self, k: int, i: int, sigma: int, deg: int):
        if not (0 <= k < self.n and 0 <= i <= k and
                0 <= sigma < len(self.simplices[k]) and
                0 <= deg < len(self.simplices[k+1])):
            raise ValueError("Invalid degeneracy map index or boundary")
        self.s.setdefault((k, i), {})[sigma] = deg

    def face(self, k, i, x):
        return self.d[(k, i)][x]

    def degeneracy(self, k, i, x):
        return self.s[(k, i)][x]

    def validate(self) -> bool:
        """Check all maps are total and the simplicial identities up to n."""
        try:
            for k in range(1, self.n + 1):
                for i in range(k + 1):
                    values = self.d.get((k,i), {})
                    if (set(values) != set(range(len(self.simplices[k]))) or
                            not all(0 <= v < len(self.simplices[k-1]) for v in values.values())):
                        return False
            for k in range(self.n):
                for i in range(k + 1):
                    values = self.s.get((k,i), {})
                    if (set(values) != set(range(len(self.simplices[k]))) or
                            not all(0 <= v < len(self.simplices[k+1]) for v in values.values())):
                        return False
            # d_i d_j = d_{j-1} d_i, i < j
            for k in range(2, self.n + 1):
                for x in range(len(self.simplices[k])):
                    for i in range(k):
                        for j in range(i+1, k+1):
                            if self.face(k-1,i,self.face(k,j,x)) != self.face(k-1,j-1,self.face(k,i,x)):
                                return False
            # s_i s_j = s_{j+1} s_i, i <= j
            for k in range(self.n-1):
                for x in range(len(self.simplices[k])):
                    for i in range(k+1):
                        for j in range(i,k+1):
                            if self.degeneracy(k+1,i,self.degeneracy(k,j,x)) != self.degeneracy(k+1,j+1,self.degeneracy(k,i,x)):
                                return False
            # Face-degeneracy identities d_i s_j.
            for k in range(self.n):
                for x in range(len(self.simplices[k])):
                    for i in range(k+2):
                        for j in range(k+1):
                            lhs = self.face(k+1,i,self.degeneracy(k,j,x))
                            if i == j or i == j+1:
                                rhs = x
                            elif i < j:
                                rhs = self.degeneracy(k-1,j-1,self.face(k,i,x))
                            else:
                                rhs = self.degeneracy(k-1,j,self.face(k,i-1,x))
                            if lhs != rhs:
                                return False
            return True
        except (KeyError, IndexError, ValueError):
            return False
