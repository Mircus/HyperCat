"""Small strict 2-category with checked boundaries and explicit composition tables.

This class is intentionally finite/presented: an unspecified composition does not
become an equation. For weak associativity, use the finite-span bicategory.
"""
from typing import Dict, Set, Tuple, Optional
from hypercat.core.core import Morphism, Category


class TwoCell:
    def __init__(self, name: str, source: Morphism, target: Morphism):
        if source.source != target.source or source.target != target.target:
            raise ValueError("2-cell source and target must be parallel")
        self.name = name
        self.source = source
        self.target = target

    def __str__(self):
        return f"{self.name}: {self.source.name} ⇒ {self.target.name}"

    def __repr__(self):
        return f"TwoCell({self.name!r}, {self.source!r}, {self.target!r})"

    def __eq__(self, other):
        return (isinstance(other, TwoCell) and
                (self.name, self.source, self.target) ==
                (other.name, other.source, other.target))

    def __hash__(self):
        return hash((self.name, self.source, self.target))


class TwoCategory(Category):
    def __init__(self, name: str):
        super().__init__(name)
        self.two_cells: Set[TwoCell] = set()
        self.vertical_composition: Dict[Tuple[TwoCell, TwoCell], TwoCell] = {}
        self.horizontal_composition: Dict[Tuple[TwoCell, TwoCell], TwoCell] = {}

    def add_two_cell(self, two_cell: TwoCell) -> 'TwoCategory':
        if two_cell.source not in self.morphisms or two_cell.target not in self.morphisms:
            raise ValueError("2-cell boundary arrows must belong to the category")
        self.two_cells.add(two_cell)
        return self

    def identity_two_cell(self, arrow: Morphism) -> TwoCell:
        if arrow not in self.morphisms:
            raise ValueError("Unknown 1-cell")
        cell = TwoCell(f"id2_{arrow.name}", arrow, arrow)
        self.add_two_cell(cell)
        return cell

    def set_vertical_composition(self, alpha: TwoCell, beta: TwoCell, gamma: TwoCell):
        """Set beta · alpha; requires gamma : alpha.source ⇒ beta.target."""
        if not {alpha, beta}.issubset(self.two_cells):
            raise ValueError("Register both input 2-cells first")
        if alpha.target != beta.source:
            raise ValueError("Vertical composition mismatch")
        if gamma.source != alpha.source or gamma.target != beta.target:
            raise ValueError("Vertical composite has incorrect boundary")
        existing = self.vertical_composition.get((beta, alpha))
        if existing is not None and existing != gamma:
            raise ValueError("Conflicting vertical composition")
        self.add_two_cell(gamma)
        self.vertical_composition[(beta, alpha)] = gamma
        return self

    def set_horizontal_composition(self, alpha: TwoCell, beta: TwoCell, gamma: TwoCell):
        """Set beta * alpha; first alpha:A=>B then beta:B=>C."""
        if not {alpha, beta}.issubset(self.two_cells):
            raise ValueError("Register both input 2-cells first")
        source = self.compose(alpha.source, beta.source)
        target = self.compose(alpha.target, beta.target)
        if source is None or target is None:
            raise ValueError("Unspecified/noncomposable 1-cell boundaries")
        if gamma.source != source or gamma.target != target:
            raise ValueError("Horizontal composite has incorrect boundary")
        existing = self.horizontal_composition.get((beta, alpha))
        if existing is not None and existing != gamma:
            raise ValueError("Conflicting horizontal composition")
        self.add_two_cell(gamma)
        self.horizontal_composition[(beta, alpha)] = gamma
        return self

    def compose_vertical(self, alpha: TwoCell, beta: TwoCell) -> Optional[TwoCell]:
        return self.vertical_composition.get((beta, alpha))

    def compose_horizontal(self, alpha: TwoCell, beta: TwoCell) -> Optional[TwoCell]:
        return self.horizontal_composition.get((beta, alpha))

    def check_interchange(self, alpha: TwoCell, alpha2: TwoCell,
                          beta: TwoCell, beta2: TwoCell) -> bool:
        """Check a fully registered interchange square; fail closed on gaps."""
        lhs_alpha = self.compose_vertical(alpha, alpha2)
        lhs_beta = self.compose_vertical(beta, beta2)
        bottom = self.compose_horizontal(alpha, beta)
        top = self.compose_horizontal(alpha2, beta2)
        if any(v is None for v in (lhs_alpha, lhs_beta, bottom, top)):
            return False
        left = self.compose_horizontal(lhs_alpha, lhs_beta)
        right = self.compose_vertical(bottom, top)
        return left is not None and right is not None and left == right

    def validate_two_axioms(self) -> bool:
        """Exact validation of a fully registered finite strict 2-category.

        Identity 2-cells and their composites must be explicitly registered.
        A partial presentation is not certified. No mutation during validation.
        """
        if not self.validate_axioms(): return False
        cells=self.two_cells
        ids={f:TwoCell(f"id2_{f.name}",f,f) for f in self.morphisms}
        if not set(ids.values())<=cells: return False
        if any(a.source not in self.morphisms or a.target not in self.morphisms or
               (a.source.source,a.source.target)!=(a.target.source,a.target.target) for a in cells): return False
        V,H=self.compose_vertical,self.compose_horizontal
        hp=lambda a,b: a.source.target==b.source.source
        vp=lambda a,b: a.target==b.source
        for a in cells:
            if V(ids[a.source],a)!=a or V(a,ids[a.target])!=a: return False
            if H(ids[self.identities[a.source.source]],a)!=a or H(a,ids[self.identities[a.source.target]])!=a: return False
            for b in cells:
                if vp(a,b):
                    x=V(a,b)
                    if x not in cells or (x.source,x.target)!=(a.source,b.target): return False
                if hp(a,b):
                    x=H(a,b)
                    if x not in cells or (x.source,x.target)!=(self.compose(a.source,b.source),self.compose(a.target,b.target)): return False
        for a in cells:
            for b in cells:
                for c in cells:
                    if vp(a,b) and vp(b,c) and V(V(a,b),c)!=V(a,V(b,c)): return False
                    if hp(a,b) and hp(b,c) and H(H(a,b),c)!=H(a,H(b,c)): return False
        for f in self.morphisms:
            for g in self.morphisms:
                if f.target==g.source and H(ids[f],ids[g])!=ids[self.compose(f,g)]: return False
        for a in cells:
            for ap in cells:
                if not vp(a,ap): continue
                for b in cells:
                    if not hp(a,b): continue
                    for bp in cells:
                        if vp(b,bp) and hp(ap,bp) and not self.check_interchange(a,ap,b,bp): return False
        return True
