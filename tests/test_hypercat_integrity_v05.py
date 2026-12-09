"""Integration tests to run after applying to the actual audited checkout."""
import pytest
from hypercat import Category, Object, Morphism, Functor, NaturalTransformation, TwoCategory
from hypercat.core.core import Diagram, Cone, Limit, Cocone, Colimit, IndexCategory, CategoricalConstructions
from hypercat.higher.bicategory import FiniteSet, Witness, Span, compose


def test_functor_and_naturality_require_totality():
    c=Category('C');x=Object('x');y=Object('y');f=Morphism('f',x,y);c.add_morphism(f)
    F=Functor('F',c,c);assert not F.is_functor()
    F.map_object(x,x).map_object(y,y);assert not F.is_functor()
    F.map_morphism(f,f);assert F.is_functor()
    a=NaturalTransformation('a',F,F);assert not a.is_natural()
    a.set_component(x,c.identities[x]);assert not a.is_natural()
    a.set_component(y,c.identities[y]);assert a.is_natural()


def test_cone_is_not_necessarily_limit_and_dual():
    c=Category('chain');x=Object('x');y=Object('y');f=Morphism('f',x,y);c.add_morphism(f)
    idx=IndexCategory('one');i=Object('i');idx.add_object(i)
    d=Diagram('D',idx,c);d.map_object(i,y)
    incomplete=Cone(x,d);assert not incomplete.is_valid_cone()
    a=Cone(x,d);a.add_projection(i,f);assert a.is_valid_cone() and not Limit(a).is_limit()
    b=Cone(y,d);b.add_projection(i,c.identities[y]);assert Limit(b).is_limit()
    d2=Diagram('D2',idx,c);d2.map_object(i,x)
    a=Cocone(y,d2);a.add_injection(i,f);assert a.is_valid_cocone() and not Colimit(a).is_colimit()
    b=Cocone(x,d2);b.add_injection(i,c.identities[x]);assert Colimit(b).is_colimit()
    assert CategoricalConstructions.find_products(c)[(x,y)]==x


def test_two_category_requires_identity_composites():
    c=TwoCategory('terminal');x=Object('x');c.add_object(x)
    assert not c.validate_two_axioms()
    i=c.identity_two_cell(c.identities[x]);assert not c.validate_two_axioms()
    c.set_vertical_composition(i,i,i);c.set_horizontal_composition(i,i,i)
    assert c.validate_two_axioms()


def test_indexed_span_join_preserves_order_and_multiplicity():
    a=FiniteSet('A',(0,1)); b=FiniteSet('B',(0,1)); c=FiniteSet('C',(0,1))
    x=Span(a,b,(Witness('a',0,0),Witness('b',1,0),Witness('c',1,1)))
    y=Span(b,c,(Witness('d',0,1),Witness('e',1,0),Witness('f',0,0)))
    expected=tuple(Witness((r.label,s.label),r.left,s.right) for r in x.rows for s in y.rows if r.right==s.left)
    assert compose(x,y).rows==expected


def test_legacy_placeholders_fail_explicitly():
    from hypercat import Topos, InfinityCategory, HomotopyType, SimplicialSet
    from hypercat.categories.monoidalcategory import SymmetricMonoidalCategory
    for f in (Topos('t').has_exponentials,Topos('t').has_finite_limits,
              InfinityCategory('i').nerve,HomotopyType('h').is_contractible,
              SimplicialSet('s').geometric_realization,SymmetricMonoidalCategory('m').is_symmetric):
        with pytest.raises(NotImplementedError): f()
