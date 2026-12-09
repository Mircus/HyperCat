"""Small application-neutral demonstration: globular comparisons and branching data."""
from hypercat.hyperdata import Cell, Hyperdata, globe_shapes, FreeOperad, Operation, OperadicTreeSet

h=Hyperdata(globe_shapes(2))
for name,shape in [('A','0'),('B','0'),('f','1'),('g','1'),('alpha','2')]: h.add(Cell.make(name,shape,{'label':name}))
for e in ('f','g'):
    h.set_restriction('s:0:1',e,'A');h.set_restriction('t:0:1',e,'B')
for a,x in [('s:1:2','f'),('t:1:2','g'),('s:0:2','A'),('t:0:2','B')]:h.set_restriction(a,'alpha',x)
assert h.validate()
print('Globular comparison:', [c.id for c in h.extract(['alpha']).query()])
p=FreeOperad(['raw','part','assembly'],[Operation('build',('raw','raw'),'part'),Operation('assemble',('raw','part'),'assembly')])
t=OperadicTreeSet(p);t.add('build',p.corolla('build'));t.add('assemble',p.corolla('assemble'))
r=t.graft('combined','assemble',1,'build');print('Operadic input profile:',r.inputs,'->',r.color)
print(t.to_json())
