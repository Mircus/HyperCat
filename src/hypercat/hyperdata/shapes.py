"""Finite shape-indexed hyperdata. No higher-category laws are inferred from incidence."""
from dataclasses import dataclass
from types import MappingProxyType
from itertools import product
import json


def _name(x):
    if not isinstance(x, str) or not x:
        raise ValueError('IDs must be nonempty strings')
    return x


@dataclass(frozen=True)
class ShapeArrow:
    id: str
    source: str
    target: str

    def __post_init__(self):
        for x in (self.id, self.source, self.target):
            _name(x)


class ShapeCategory:
    """An explicit finite category of shapes, with total composition.

    compose(f,g) means g after f. All data are copied and exposed read-only.
    """
    def __init__(self, objects, arrows, identities, composition):
        objects, arrows = tuple(objects), tuple(arrows)
        if len(set(objects)) != len(objects):
            raise ValueError('Duplicate shape')
        self._objects = frozenset(_name(o) for o in objects)
        self._arrows = MappingProxyType({a.id: a for a in arrows})
        if len(self._arrows) != len(arrows):
            raise ValueError('Duplicate shape arrow')
        self._identities = MappingProxyType(dict(identities))
        self._composition = MappingProxyType(dict(composition))
        if not self.validate():
            raise ValueError('Invalid or incomplete shape category')

    @property
    def objects(self): return self._objects
    @property
    def arrows(self): return self._arrows
    @property
    def identities(self): return self._identities
    @property
    def composition(self): return self._composition

    def compose(self, f, g):
        return self.composition[(f,g)]

    def validate(self):
        A, O, I, C = self.arrows, self.objects, self.identities, self.composition
        if set(I) != O or any(a.source not in O or a.target not in O for a in A.values()): return False
        for o, i in I.items():
            if i not in A or (A[i].source,A[i].target)!=(o,o): return False
        pairs = {(f.id,g.id) for f in A.values() for g in A.values() if f.target==g.source}
        if set(C)!=pairs: return False
        for (f,g),h in C.items():
            if h not in A or (A[h].source,A[h].target)!=(A[f].source,A[g].target): return False
        for f in A.values():
            if C[(I[f.source],f.id)]!=f.id or C[(f.id,I[f.target])]!=f.id: return False
        for f,g in pairs:
            for h in A.values():
                if A[g].target==h.source and C[(C[(f,g)],h.id)]!=C[(f,C[(g,h.id)])]: return False
        return True

    def to_dict(self):
        return {'objects':sorted(self.objects), 'arrows':[vars(a) for a in sorted(self.arrows.values(),key=lambda a:a.id)],
                'identities':dict(self.identities), 'composition':[[f,g,h] for (f,g),h in sorted(self.composition.items())]}

    @classmethod
    def from_dict(cls,d):
        entries=d['composition']; comp={(f,g):h for f,g,h in entries}
        if len(comp)!=len(entries): raise ValueError('Duplicate composition entry')
        return cls(d['objects'],[ShapeArrow(**a) for a in d['arrows']],d['identities'],comp)


@dataclass(frozen=True)
class Cell:
    """Stable ID, shape and JSON payload. Payload is stored as immutable JSON text."""
    id: str
    shape: str
    payload_json: str = 'null'

    def __post_init__(self):
        _name(self.id); _name(self.shape)
        if not isinstance(self.payload_json,str): raise ValueError('Expected JSON text')
        data=json.loads(self.payload_json)
        object.__setattr__(self,'payload_json',json.dumps(data,sort_keys=True,allow_nan=False,separators=(',',':')))

    @classmethod
    def make(cls,id,shape,payload=None):
        return cls(id,shape,json.dumps(payload,allow_nan=False))

    @property
    def payload(self): return json.loads(self.payload_json)


class Hyperdata:
    """Finite presheaf S^op -> Set. Explicit restrictions may be built incrementally.

    A partial instance is not certified as a presheaf until validate() succeeds.
    Arbitrary composition or fillers are NOT implied by presheaf laws.
    """
    def __init__(self, shapes):
        self.shapes=shapes
        self._cells={}
        self._by_shape={o:set() for o in shapes.objects}
        self._restrictions={}
        self._cofaces={}

    @property
    def cells(self): return MappingProxyType(self._cells)
    @property
    def restrictions(self): return MappingProxyType(self._restrictions)

    def add(self,cell):
        if cell.id in self._cells or cell.shape not in self.shapes.objects:
            raise ValueError('Duplicate cell ID or unknown shape')
        self._cells[cell.id]=cell; self._by_shape[cell.shape].add(cell.id)
        return cell

    def restrict(self,arrow,cell):
        a=self.shapes.arrows[arrow]
        if self.cells[cell].shape!=a.target: raise ValueError('Restriction domain mismatch')
        if arrow==self.shapes.identities[a.target]: return cell
        return self._restrictions[(arrow,cell)]

    def set_restriction(self,arrow,cell,face):
        a=self.shapes.arrows[arrow]
        if self.cells[cell].shape!=a.target or self.cells[face].shape!=a.source:
            raise ValueError('Restriction boundary mismatch')
        if arrow==self.shapes.identities[a.target]:
            if cell!=face: raise ValueError('Identity must restrict to itself')
            return
        key=(arrow,cell)
        if key in self._restrictions and self._restrictions[key]!=face: raise ValueError('Conflicting restriction')
        self._restrictions[key]=face
        self._cofaces.setdefault(face,set()).add((arrow,cell))

    def query(self,shape=None,predicate=None):
        ids=self._cells if shape is None else self._by_shape[shape]
        return tuple(self.cells[i] for i in sorted(ids) if predicate is None or predicate(self.cells[i]))

    def cofaces(self,cell):
        if cell not in self.cells: raise KeyError(cell)
        return tuple(sorted(self._cofaces.get(cell,())))

    def validate(self):
        try:
            for a in self.shapes.arrows.values():
                for c in self._by_shape[a.target]: self.restrict(a.id,c)
            for (f,g),h in self.shapes.composition.items():
                for c in self._by_shape[self.shapes.arrows[g].target]:
                    if self.restrict(f,self.restrict(g,c))!=self.restrict(h,c): return False
            return True
        except (KeyError,ValueError): return False

    def extract(self,ids):
        """Smallest restriction-closed subpresheaf containing the selected cells."""
        if not self.validate(): raise ValueError('Extraction requires a complete presheaf')
        seen=set(ids); todo=list(seen)
        while todo:
            c=todo.pop()
            for a in self.shapes.arrows.values():
                if a.target==self.cells[c].shape:
                    x=self.restrict(a.id,c)
                    if x not in seen: seen.add(x); todo.append(x)
        out=Hyperdata(self.shapes)
        for c in sorted(seen): out.add(self.cells[c])
        for (a,c),x in self.restrictions.items():
            if c in seen: out.set_restriction(a,c,x)
        return out

    def to_json(self):
        if not self.validate(): raise ValueError('Cannot serialize as a certified presheaf: incomplete or invalid')
        return json.dumps({'version':1,'shapes':self.shapes.to_dict(),'cells':[vars(c) for c in self.query()],
                           'restrictions':[[a,c,x] for (a,c),x in sorted(self.restrictions.items())]},sort_keys=True)

    @classmethod
    def from_json(cls,raw):
        d=json.loads(raw)
        if d['version']!=1: raise ValueError('Unknown schema version')
        out=cls(ShapeCategory.from_dict(d['shapes']))
        for c in d['cells']: out.add(Cell(**c))
        for a,c,x in d['restrictions']: out.set_restriction(a,c,x)
        if not out.validate(): raise ValueError('Invalid presheaf')
        return out


def globe_shapes(n):
    """Finite globe category: two maps i -> j for i<j; composition retains first polarity."""
    if type(n) is not int or n<0: raise ValueError('Invalid dimension')
    objs=[str(i) for i in range(n+1)]
    ids={o:'id:'+o for o in objs}
    arrows=[ShapeArrow(i,o,o) for o,i in ids.items()]
    for i in range(n+1):
        for j in range(i+1,n+1):
            for p in ('s','t'): arrows.append(ShapeArrow(f'{p}:{i}:{j}',str(i),str(j)))
    comp={}
    for f,g in product(arrows,repeat=2):
        if f.target!=g.source: continue
        h=g.id if f.source==f.target else f.id if g.source==g.target else f'{f.id[0]}:{f.source}:{g.target}'
        comp[(f.id,g.id)]=h
    return ShapeCategory(objs,arrows,ids,comp)


def simplex_shapes(n):
    """Full subcategory of Delta on [0],...,[n]; explicit order-preserving maps.

    Capped at 3 because this reference implementation verifies the finite
    composition table exhaustively. Its opposite presheaves are n-truncated
    simplicial sets, including degeneracies.
    """
    from itertools import combinations_with_replacement
    if type(n) is not int or not 0<=n<=3: raise ValueError('Explicit simplex shapes support dimensions 0..3')
    def key(i,j,v): return f'{i}>{j}:'+','.join(map(str,v))
    objs=[str(i) for i in range(n+1)]; arrows=[]; values={}; ids={}
    for i in range(n+1):
        ids[str(i)]=key(i,i,tuple(range(i+1)))
        for j in range(n+1):
            for v in combinations_with_replacement(range(j+1),i+1):
                a=ShapeArrow(key(i,j,v),str(i),str(j)); arrows.append(a); values[a.id]=v
    comp={}
    for f,g in product(arrows,repeat=2):
        if f.target==g.source:
            comp[(f.id,g.id)]=key(f.source,g.target,tuple(values[g.id][k] for k in values[f.id]))
    return ShapeCategory(objs,arrows,ids,comp)
