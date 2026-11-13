"""Conformance tests reconciling HyperCat with HCDS booklet v0.3."""
import json
import pytest
from hypercat import Category, Object, Morphism, TwoCategory, TwoCell
from hypercat.higher.bicategory import (
    FiniteSet, Witness, Span, SpanMap, identity, compose, vertical, associator,
    left_unitor, right_unitor, check_pentagon, check_triangle, horizontal,
)
from hypercat.higher.finite.nerve import nerve_of_category
from hypercat.higher.finite.duskin import nerve2_from_two_category
from hypercat.higher.finite.nsset import FiniteTruncatedSSet
from hypercat.higher.finite.globular import FiniteGlobularSet
from hypercat.diagram.enhanced_diagram_checker import CommutativityChecker, Path
from hypercat.diagram.certificates import ExactPathCertificate
from hypercat.ml.transcat import ArchSpec, ModelHandle, lora_attach, quantize, EmpiricalCommutationCheck, NaturalTransformation


def chain_category():
    c = Category('chain')
    a, b, z = (Object(x) for x in 'ABZ')
    f, g, h = Morphism('f', a, b), Morphism('g', b, z), Morphism('h', a, z)
    for m in [f,g,h]: c.add_morphism(m)
    c.set_composition(f,g,h)
    return c, (a,b,z), (f,g,h)


def span_quad():
    o = [FiniteSet(x,(0,1)) for x in 'ABCDE']
    a = []
    for k in range(4):
        a.append(Span(o[k],o[k+1],(Witness(f'{k}a',0,0),Witness(f'{k}b',1,1))))
    return a


def test_category_axioms_and_hom():
    c, (a,b,z), (f,g,h) = chain_category()
    assert c.validate_axioms()
    assert c.get_hom(a,z) == {h}
    assert c.compose_path([f,g]) == h
    assert c.compose_path([g,f]) is None
    assert c.path_digest([f,g]) == c.path_digest([f,g])
    assert c.path_digest([f,g]) != c.path_digest([g,f])


def test_category_fails_closed_on_unspecified_products():
    c,(a,b,z),(f,g,h)=chain_category()
    del c.composition[(g,f)]
    assert not c.validate_axioms()
    assert c.compose_path([f,g]) is None
    with pytest.raises(ValueError): nerve_of_category(c)


def test_category_conflicting_definition_rejected():
    c,(a,b,z),(f,g,h)=chain_category()
    k=Morphism('k',a,z)
    with pytest.raises(ValueError): c.set_composition(f,g,k)


def test_exact_checker_roundtrip_and_tamper():
    c, _, (f,g,h) = chain_category()
    checker=CommutativityChecker(c)
    ok,proof=checker.check(Path([f,g]),Path([h]))
    assert ok and proof.verify(c)
    recovered=ExactPathCertificate.from_json(proof.to_json())
    assert recovered == proof and recovered.verify(c)
    data=json.loads(proof.to_json())
    data['composite']=['A','f','B']
    assert not ExactPathCertificate.from_json(json.dumps(data)).verify(c)


def test_exact_checker_rejects_unproved_diagrams_and_stale_cert():
    c, (a,b,z), (f,g,h) = chain_category()
    checker=CommutativityChecker(c)
    assert checker.check(Path([f]),Path([h]))==(False,None)
    _, cert = checker.check(Path([f,g]),Path([h]))
    k=Morphism('new',a,z)
    c.add_morphism(k)
    assert not cert.verify(c)  # revision invalidates it
    # A valid check can be made again using the new category revision.
    assert checker.check(Path([f,g]),Path([h]))[0]


def test_checker_fails_if_composition_is_erased_after_cache():
    c,_,(f,g,h)=chain_category()
    checker=CommutativityChecker(c)
    path=Path([f,g]); direct=Path([h])
    assert checker.check_paths_commute(path,direct)
    del c.composition[(g,f)]
    c._revision += 1  # stand-in for an external editor of the category table
    assert not checker.check_paths_commute(path,direct)
    assert checker.check(path,direct)==(False,None)


def test_two_cell_boundaries_and_vertical():
    c = TwoCategory('two')
    a,b=Object('A'),Object('B')
    f,g,h=(Morphism(x,a,b) for x in 'fgh')
    for m in (f,g,h): c.add_morphism(m)
    alpha=TwoCell('a',f,g); beta=TwoCell('b',g,h)
    c.add_two_cell(alpha).add_two_cell(beta)
    with pytest.raises(ValueError): c.set_vertical_composition(alpha,beta,TwoCell('wrong',g,h))
    gamma=TwoCell('ba',f,h)
    c.set_vertical_composition(alpha,beta,gamma)
    assert c.compose_vertical(alpha,beta)==gamma
    assert c.identity_two_cell(f) in c.two_cells


def test_two_cell_horizontal_rejects_unrelated_composites():
    c=TwoCategory('two')
    a,b,z=Object('A'),Object('B'),Object('Z')
    f,g=Morphism('f',a,b),Morphism('g',b,z)
    f2,g2=Morphism('f2',a,b),Morphism('g2',b,z)
    h,h2=Morphism('h',a,z),Morphism('h2',a,z)
    for m in (f,g,f2,g2,h,h2): c.add_morphism(m)
    c.set_composition(f,g,h); c.set_composition(f2,g2,h2)
    alpha,beta=TwoCell('a',f,f2),TwoCell('b',g,g2)
    c.add_two_cell(alpha).add_two_cell(beta)
    with pytest.raises(ValueError): c.set_horizontal_composition(alpha,beta,TwoCell('wrong',f,f2))
    good=TwoCell('hcomp',h,h2)
    c.set_horizontal_composition(alpha,beta,good)
    assert c.compose_horizontal(alpha,beta)==good


def test_span_witnesses_and_associator_certificate():
    a,b,c,d = span_quad()
    assoc=associator(a,b,c)
    assert assoc.source != assoc.target
    assert assoc.inverse().inverse() == assoc
    assert vertical(assoc,assoc.inverse()).source == vertical(assoc,assoc.inverse()).target
    assert len(compose(a,b).rows)==2
    assert check_pentagon(a,b,c,d)
    json.dumps(assoc.to_json())


def test_span_unitors_and_boundary_rejections():
    a,b,c,d=span_quad()
    assert set(v for _,v in left_unitor(a).pairs)==set(x.label for x in a.rows)
    assert set(v for _,v in right_unitor(a).pairs)==set(x.label for x in a.rows)
    with pytest.raises(ValueError): compose(b,a)
    with pytest.raises(ValueError): Span(a.left,a.right,(Witness('bad',99,0),))
    with pytest.raises(ValueError): SpanMap(a,a,(('0a','0b'),('0b','0a')))


@pytest.mark.parametrize('degree', [0,1,2,3])
def test_nerve_strict_chain_laws(degree):
    c,_,_=chain_category()
    s=nerve_of_category(c,degree)
    assert s.validate()
    if degree>=2:
        assert len(s.simplices[2]) >= 1
    if degree>=3:
        assert len(s.simplices[3]) >= 1


def test_nerve_broken_simplicial_identity_is_detected():
    c,_,_=chain_category()
    s=nerve_of_category(c,2)
    k=next(i for i in s.d[(2,1)] if s.d[(2,1)][i] != s.d[(2,0)][i])
    s.d[(2,1)][k]=s.d[(2,0)][k]
    assert not s.validate()


def test_nerve_missing_degeneracy_fails_closed():
    c,_,_=chain_category()
    s=nerve_of_category(c,2)
    s.s[(0,0)].pop(0)
    assert not s.validate()


def test_duskin_2_skeleton_repair():
    c=TwoCategory('term')
    c.add_object(Object('x'))
    s=nerve2_from_two_category(c)
    assert s.validate()
    assert [len(s.simplices[k]) for k in (0,1,2)]==[1,1,1]


def test_empirical_certificate_is_not_universal_proof():
    models=[ModelHandle(ArchSpec('M'), {'x':0.2}), ModelHandle(ArchSpec('M'),{'x':-0.2})]
    metric=lambda a,b: abs(a.weights['x']-b.weights['x'])
    check=EmpiricalCommutationCheck(lora_attach(.1)>>quantize(.5),
                                    quantize(.5)>>lora_attach(.1),.5,metric)
    report=check.certify_report(models)
    assert report.sample_size==2 and len(report.sample_digest)==64
    assert check.certify(models)==(report.passed,report.worst)
    assert isinstance(NaturalTransformation(check.lhs,check.rhs,.5,metric),EmpiricalCommutationCheck)
    with pytest.raises(ValueError): check.certify_report([])
    with pytest.raises(ValueError): EmpiricalCommutationCheck(check.lhs,check.rhs,-1,metric).certify_report(models)


def test_span_triangle_and_horizontal_interchange():
    a,b,c,d=span_quad()
    assert check_triangle(a,b)
    # Each span 2-cell is a boundary-preserving identity function.
    ca=SpanMap(a,a,tuple((w.label,w.label) for w in a.rows))
    cb=SpanMap(b,b,tuple((w.label,w.label) for w in b.rows))
    cc=SpanMap(c,c,tuple((w.label,w.label) for w in c.rows))
    assert horizontal(ca,cb).source == compose(a,b)
    # Associative comparison of horizontal maps requires the associator, not raw equality.
    assert len(horizontal(ca,cb).pairs) == len(compose(a,b).rows)


def test_finite_globularity_rejects_unparallel_boundaries():
    G=FiniteGlobularSet(2)
    x,y,z=[G.add_cell(0,u) for u in 'xyz']
    f=G.add_cell(1,'f',x,y)
    g=G.add_cell(1,'g',x,y)
    h=G.add_cell(1,'h',y,z)
    G.add_cell(2,'alpha',f,g)
    with pytest.raises(ValueError):G.add_cell(2,'bad',f,h)
    with pytest.raises(ValueError):G.add_cell(1,'bad_index',99,0)


def test_certificates_refuse_incomplete_or_inconsistent_tables():
    c,(a,b,z),(f,g,h)=chain_category()
    checker=CommutativityChecker(c)
    assert checker.check(Path([f,g]),Path([h]))[0]
    with pytest.raises(ValueError):
        c.set_composition(c.identities[a],f,h)
    # A partial table must not masquerade as a category, even for a
    # trivially identical path f = f.
    del c.composition[(g,f)]
    assert not c.validate_axioms()
    assert checker.check(Path([f]),Path([f])) == (False,None)
