"""Tiny exact groupoid computation: * x_BG^h * vs strict pullback.

For BG the one-object groupoid of a finite group G, both maps * -> BG
select its sole object and identity morphism. Strict pullback = *.
Iso-comma object (star,g,star) is indexed by g in G; because the two
terminal groupoids have no nonidentity arrows, each g is an isolated object.
Thus pi_0 of the homotopy pullback has |G| elements.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class CyclicGroup:
    order: int

    def __post_init__(self):
        if self.order < 1:
            raise ValueError('group order must be positive')

    def elements(self):
        return tuple(range(self.order))

    def multiply(self, a, b):
        if a not in self.elements() or b not in self.elements():
            raise ValueError('element outside group')
        return (a+b) % self.order


def strict_pullback_objects(group: CyclicGroup):
    # Equalities of the object/arrow maps; exactly one compatible pair.
    return ('star',)


def iso_comma_objects(group: CyclicGroup):
    # Each element supplies a distinct isomorphism in BG.
    return tuple(('star',g,'star') for g in group.elements())


def pi0_iso_comma(group: CyclicGroup):
    # With terminal domain groupoids, no arrows join different choices of g.
    return len(iso_comma_objects(group))


def demo():
    group=CyclicGroup(2)
    return {'strict_pi0':len(strict_pullback_objects(group)),
            'homotopy_pi0':pi0_iso_comma(group),
            'witnesses':iso_comma_objects(group)}

if __name__ == '__main__':
    print(demo())
