"""The booklet's (N,+) example: a testable fragment of Cat.

The object is the one-object category B(N,+), 1-cells are endofunctors
F_k(n) = k*n, 2-cells are natural endotransformations F_k => F_k.
Distinct k have no 2-cells between them. The 2-cell component is a >= 0 integer.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class TwoCell:
    k: int
    component: int

    def __post_init__(self):
        if self.k < 0 or self.component < 0:
            raise ValueError("natural transformations require nonnegative integers")

    @property
    def boundary(self):
        return (self.k, self.k)


def identity(k: int) -> TwoCell:
    return TwoCell(k, 0)


def vertical(first: TwoCell, second: TwoCell) -> TwoCell:
    """second . first; defined only for parallel endotransformations."""
    if first.k != second.k:
        raise ValueError("ill-typed vertical composite")
    return TwoCell(first.k, first.component + second.component)


def horizontal(outer: TwoCell, inner: TwoCell) -> TwoCell:
    """outer * inner, with F_m composed after F_k: b + m a."""
    return TwoCell(outer.k * inner.k,
                   outer.component + outer.k * inner.component)


def interchange(beta: TwoCell, beta_prime: TwoCell,
                alpha: TwoCell, alpha_prime: TwoCell) -> bool:
    lhs = horizontal(vertical(beta, beta_prime),
                     vertical(alpha, alpha_prime))
    rhs = vertical(horizontal(beta, alpha),
                   horizontal(beta_prime, alpha_prime))
    return lhs == rhs


def demo():
    a, a1 = TwoCell(3, 4), TwoCell(3, 2)
    b, b1 = TwoCell(5, 7), TwoCell(5, 6)
    return {"horizontal": horizontal(b, a),
            "interchange": interchange(b, b1, a, a1)}

if __name__ == "__main__":
    print(demo())
