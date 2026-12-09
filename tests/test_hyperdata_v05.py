import json
from dataclasses import replace
from itertools import product
import pytest
from hypercat.hyperdata import (
    ShapeArrow, ShapeCategory, Cell, Hyperdata, globe_shapes,
    Operation, Tree, FreeOperad, FiniteOperad, OperadicTreeSet,
    Arrow, History, Rule, Step, Status, RewriteSystem, RewriteCertificate,
)


def globular():
    h=Hyperdata(globe_shapes(2))
    for name,shape in [('x','0'),('y','0'),('f','1'),('g','1'),('a','2')]:
        h.add(Cell.make(name,shape,{'name':name}))
    for e in ('f','g'):
        h.set_restriction('s:0:1',e,'x'); h.set_restriction('t:0:1',e,'y')
    for arrow,face in [('s:1:2','f'),('t:1:2','g'),('s:0:2','x'),('t:0:2','y')]: h.set_restriction(arrow,'a',face)
    return h


def test_globe_laws_and_query():
    for n in range(5): assert globe_shapes(n).validate()
    h=globular(); assert h.validate()
    assert [c.id for c in h.query('1')]==['f','g']
    assert ('s:1:2','a') in h.cofaces('f')
    assert set(h.extract(['a']).cells)==set(h.cells)
    assert set(h.extract(['f']).cells)=={'x','y','f'}
    assert Hyperdata.from_json(h.to_json()).to_json()==h.to_json()


def test_globularity_fails_on_inconsistent_composite():
    h=globular(); d=json.loads(h.to_json())
    d['restrictions']=[['s:0:2','a','y'] if r[:2]==['s:0:2','a'] else r for r in d['restrictions']]
    with pytest.raises(ValueError): Hyperdata.from_json(json.dumps(d))


def test_missing_and_ill_typed_restrictions():
    h=Hyperdata(globe_shapes(1)); h.add(Cell.make('x','0')); h.add(Cell.make('f','1'))
    assert not h.validate()
    with pytest.raises(ValueError): h.to_json()
    with pytest.raises(ValueError): h.set_restriction('s:0:1','f','f')
    with pytest.raises(ValueError): h.add(Cell.make('x','1'))


def test_payload_not_identity_and_not_mutable():
    h=Hyperdata(globe_shapes(0)); h.add(Cell.make('x','0',{'v':[1]})); h.add(Cell.make('y','0',{'v':[1]}))
    h.cells['x'].payload['v'].append(2)
    assert h.cells['x'].payload=={'v':[1]} and len(h.cells)==2
    with pytest.raises(TypeError): h.cells['z']=Cell.make('z','0')


def test_shape_category_rejects_missing_composition():
    with pytest.raises(ValueError): ShapeCategory(['x'],[ShapeArrow('i','x','x')],{'x':'i'},{})


def test_custom_tree_shape_presheaf():
    # A small explicitly specified incidence category, not the full Omega category.
    a=[ShapeArrow('ie','edge','edge'),ShapeArrow('it','tree','tree'),ShapeArrow('root','edge','tree'),ShapeArrow('leaf','edge','tree')]
    c=ShapeCategory(['edge','tree'],a,{'edge':'ie','tree':'it'}, {(x.id,y.id):(y.id if x.source==x.target else x.id) for x in a for y in a if x.target==y.source})
    h=Hyperdata(c); h.add(Cell.make('in','edge')); h.add(Cell.make('out','edge')); h.add(Cell.make('t','tree'))
    h.set_restriction('root','t','out');h.set_restriction('leaf','t','in'); assert h.validate()


def free(): return FreeOperad(['a','b','c'],[Operation('f',('a','b','a'),'c'),Operation('g',('a','a'),'b'),Operation('k',(),'a')])


def test_colored_grafting_and_nullary():
    p=free(); f=p.corolla('f');g=p.corolla('g');k=p.corolla('k')
    t=p.substitute(f,1,g); assert t.inputs==('a','a','a','a') and t.color=='c'
    assert p.substitute(t,1,k).inputs==('a','a','a')
    with pytest.raises(ValueError): p.substitute(f,0,g)
    assert p.substitute(f,0,p.unit('a'))==f
    assert p.substitute(p.unit('c'),0,f)==f


def test_free_operadic_associativity_nested_and_disjoint():
    p=free(); f,g,k=(p.corolla(x) for x in ('f','g','k'))
    assert p.substitute(p.substitute(f,1,g),2,k)==p.substitute(f,1,p.substitute(g,1,k))
    assert p.substitute(p.substitute(f,1,g),0,k)==p.substitute(p.substitute(f,0,k),0,g)


def table():
    # One color, unit and idempotent unary operation, plus a nullary constant.
    ops=[Operation('id',('a',),'a'),Operation('u',('a',),'a'),Operation('z',(),'a')]
    sub={(f,0,g): ('z' if g=='z' else 'u' if 'u' in (f,g) else 'id') for f in ('id','u') for g in ('id','u','z')}
    return FiniteOperad(['a'],ops,{'a':'id'},sub)


def test_finite_table_laws_and_edge_contraction():
    p=table(); assert p.validate_laws()
    data=OperadicTreeSet(p); data.add('u',p.corolla('u')); data.add('z',p.corolla('z'))
    tree=data.graft('uz','u',0,'z'); assert tree.inputs==() and p.evaluate(tree)=='z'
    contracted=data.contract('collapsed','uz',(),0); assert contracted==p.corolla('z')
    assert data.extract('sub','uz',(0,))==p.corolla('z')
    assert OperadicTreeSet.from_json(p,data.to_json()).to_json()==data.to_json()
    with pytest.raises(ValueError): data.contract('bad','u',(),0)


def test_finite_table_rejects_missing_unit_or_wrong_result():
    p=table(); s=dict(p.substitutions);del s[('id',0,'u')]
    with pytest.raises(ValueError): FiniteOperad(p.colors,p.operations.values(),p.units,s)
    s=dict(p.substitutions);s[('id',0,'u')]='id'
    with pytest.raises(ValueError): FiniteOperad(p.colors,p.operations.values(),p.units,s)


def test_finite_multicolor_disjoint_substitution_law():
    # Two inputs of a unique color with a unique nullary constant. Finite
    # because no operation outputs the input color except its unit/constant.
    ops=[Operation('ia',('a',),'a'),Operation('ib',('b',),'b'),Operation('z',(),'a'),
         Operation('f2',('a','a'),'b'),Operation('f1',('a',),'b'),Operation('f0',(),'b')]
    lookup={o.id:o for o in ops}; units={'a':'ia','b':'ib'}; s={}
    for f in ops:
        for i,c in enumerate(f.inputs):
            for g in ops:
                if g.output!=c:continue
                if f.id in units.values(): h=g.id
                elif g.id in units.values(): h=f.id
                else: h='f'+str(len(f.inputs)-1)
                s[(f.id,i,g.id)]=h
    p=FiniteOperad(['a','b'],ops,units,s)
    assert p.evaluate(p.substitute(p.substitute(p.corolla('f2'),1,p.corolla('z')),0,p.corolla('z')))=='f0'


def test_forged_operation_and_tree_rejected():
    p=free(); t=Tree.corolla(Operation('f',('a',),'c')); assert not p.validate(t)
    with pytest.raises(ValueError): OperadicTreeSet(p).add('forged',t)
    with pytest.raises(ValueError): Tree('a',p.operations['g'],())


def rewrite():
    a=[Arrow('f','A','B'),Arrow('g','B','C'),Arrow('h','A','C')]
    p,q=History('A',('f','g')),History('A',('h',))
    return RewriteSystem(a,[Rule('r',p,q)]),p,q


def test_directed_rewrite_and_replay():
    s,p,q=rewrite(); status,c=s.search(p,q)
    assert status==Status.VALID and c.verify(s)==Status.VALID
    assert RewriteCertificate.from_json(c.to_json()).verify(s)==Status.VALID
    assert s.search(q,p)==(Status.UNKNOWN,None)
    assert s.search(p,q,budget=0)==(Status.UNKNOWN,None)
    assert s.search(p,p)[1].steps==()
    assert replace(c,steps=(Step('r',0,True),)).verify(s)==Status.INVALID
    assert c.verify(RewriteSystem(s.arrows.values()))==Status.STALE


def test_rewrite_rejects_nonparallel_and_preserves_boundaries():
    s,p,q=rewrite()
    with pytest.raises(ValueError): RewriteSystem(s.arrows.values(),[Rule('bad',p,History('A',('f',)))])
    assert s.search(p,History('A',('f',)))[0]==Status.INVALID
    assert s.compose(History('A',('f',)),History('B',('g',)))==p


def test_simplex_shapes_constant_presheaf():
    from hypercat.hyperdata import simplex_shapes
    h=Hyperdata(simplex_shapes(2))
    for o in h.shapes.objects: h.add(Cell.make('c'+o,o))
    for a in h.shapes.arrows.values(): h.set_restriction(a.id,'c'+a.target,'c'+a.source)
    assert h.validate() and Hyperdata.from_json(h.to_json()).validate()


def test_operadic_nerve_treewise_decorations_and_unit():
    from hypercat.hyperdata import TreeShape, decorations, insert_unit
    p=table(); edge=TreeShape(); unary=TreeShape((edge,)); nullary=TreeShape(())
    assert list(decorations(p,edge))==[p.unit('a')]
    assert {t.operation.id for t in decorations(p,unary)}=={'id','u'}
    assert list(decorations(p,nullary))==[p.corolla('z')]
    t=p.corolla('u'); assert TreeShape.of(t)==unary
    with_unit=insert_unit(p,t,(0,)); assert p.evaluate(with_unit)==p.evaluate(t)
    h=OperadicTreeSet(p); h.add('expanded',with_unit)
    assert h.contract('contracted','expanded',(),0)==t
