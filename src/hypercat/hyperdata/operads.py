"""Colored nonsymmetric operads and explicit rooted-tree data.

The free operad has no equations except units/substitution associativity. A
finite table operad can impose additional equalities and certify its laws.
"""
from dataclasses import dataclass
from types import MappingProxyType
import json


def _id(x):
    if not isinstance(x,str) or not x: raise ValueError('Expected nonempty string ID')
    return x


@dataclass(frozen=True)
class Operation:
    id: str
    inputs: tuple
    output: str

    def __post_init__(self):
        _id(self.id); _id(self.output)
        object.__setattr__(self,'inputs',tuple(self.inputs))
        for c in self.inputs: _id(c)


@dataclass(frozen=True)
class Tree:
    """A typed planar rooted tree, with leaves representing open input ports."""
    color: str
    operation: Operation = None
    children: tuple = ()

    def __post_init__(self):
        _id(self.color)
        object.__setattr__(self,'children',tuple(self.children))
        if self.operation is None:
            if self.children: raise ValueError('A leaf has no children')
        elif (self.color!=self.operation.output or
              tuple(t.color for t in self.children)!=self.operation.inputs):
            raise ValueError('Tree is not color-compatible')

    @classmethod
    def corolla(cls,op): return cls(op.output,op,tuple(cls(c) for c in op.inputs))

    @property
    def inputs(self):
        if self.operation is None: return (self.color,)
        return tuple(c for t in self.children for c in t.inputs)

    def graft(self,slot,other):
        """Substitute another tree at a zero-based open leaf, preserving order."""
        if type(slot) is not int or not 0<=slot<len(self.inputs): raise IndexError('Invalid leaf slot')
        if self.inputs[slot]!=other.color: raise ValueError('Graft color mismatch')
        if self.operation is None: return other
        for i,t in enumerate(self.children):
            n=len(t.inputs)
            if slot<n:
                return Tree(self.color,self.operation,self.children[:i]+(t.graft(slot,other),)+self.children[i+1:])
            slot-=n
        raise AssertionError('Unreachable')

    def subtree(self,address):
        t=self
        for i in address:
            if type(i) is not int or not 0<=i<len(t.children): raise IndexError('Bad tree address')
            t=t.children[i]
        return t

    def to_dict(self):
        return {'color':self.color,'operation':self.operation.id if self.operation else None,
                'children':[t.to_dict() for t in self.children]}


class FreeOperad:
    """Free colored nonsymmetric operad on a finite signature (possibly infinite terms)."""
    def __init__(self,colors,operations):
        colors,operations=tuple(colors),tuple(operations)
        self.colors=frozenset(_id(c) for c in colors)
        if len(self.colors)!=len(colors): raise ValueError('Duplicate color')
        self.operations=MappingProxyType({o.id:o for o in operations})
        if len(self.operations)!=len(operations): raise ValueError('Duplicate operation ID')
        if any(o.output not in self.colors or not set(o.inputs)<=self.colors for o in operations): raise ValueError('Unknown color')

    def unit(self,color):
        if color not in self.colors: raise ValueError('Unknown color')
        return Tree(color)

    def corolla(self,op): return Tree.corolla(self.operations[op])

    def validate(self,tree):
        if tree.color not in self.colors: return False
        if tree.operation is None: return not tree.children
        return self.operations.get(tree.operation.id)==tree.operation and all(self.validate(t) for t in tree.children)

    def substitute(self,outer,slot,inner):
        if not self.validate(outer) or not self.validate(inner): raise ValueError('Tree is not in signature')
        return outer.graft(slot,inner)

    def decode(self,d):
        op=d['operation']
        t=Tree(d['color'],None if op is None else self.operations[op],tuple(self.decode(c) for c in d['children']))
        if not self.validate(t): raise ValueError('Invalid tree')
        return t


class FiniteOperad(FreeOperad):
    """Finite *total* colored nonsymmetric operad, specified by partial-composition tables.

    Every well-typed slot must have a registered result. Validation checks units,
    nested and disjoint substitution laws exhaustively. A general free operad is
    not finite; use FreeOperad for that case.
    """
    def __init__(self,colors,operations,units,substitutions):
        super().__init__(colors,operations)
        self.units=MappingProxyType(dict(units)); self.substitutions=MappingProxyType(dict(substitutions))
        if not self.validate_laws(): raise ValueError('Invalid or incomplete finite operad')

    def compose(self,f,i,g): return self.substitutions[(f,i,g)]

    def validate_laws(self):
        O,U,S=self.operations,self.units,self.substitutions
        if set(U)!=self.colors: return False
        for c,u in U.items():
            if u not in O or (O[u].inputs,O[u].output)!=((c,),c): return False
        expected={(f.id,i,g.id) for f in O.values() for i,c in enumerate(f.inputs) for g in O.values() if g.output==c}
        if set(S)!=expected: return False
        for (f,i,g),h in S.items():
            if h not in O or (O[h].inputs,O[h].output)!=(O[f].inputs[:i]+O[g].inputs+O[f].inputs[i+1:],O[f].output): return False
        for f in O.values():
            if S[(U[f.output],0,f.id)]!=f.id: return False
            for i,c in enumerate(f.inputs):
                if S[(f.id,i,U[c])]!=f.id: return False
        for f,i,g in expected:
            fg=S[(f,i,g)]
            for j,c in enumerate(O[g].inputs):
                for h in O.values():
                    if h.output==c and S[(fg,i+j,h.id)]!=S[(f,i,S[(g,j,h.id)])]: return False
            for j in range(i+1,len(O[f].inputs)):
                for h in O.values():
                    if h.output==O[f].inputs[j] and S[(fg,j+len(O[g].inputs)-1,h.id)]!=S[(S[(f,j,h.id)],i,g)]: return False
        return True

    def evaluate(self,tree):
        if not self.validate(tree): raise ValueError('Unknown tree')
        if tree.operation is None: return self.units[tree.color]
        result=tree.operation.id
        # Right-to-left substitution keeps the slots of earlier inputs stable.
        for i in reversed(range(len(tree.children))):
            result=self.compose(result,i,self.evaluate(tree.children[i]))
        return result


class OperadicTreeSet:
    """Finite collection of named tree decorations, with checked data operations.

    This is a bounded data model, NOT a complete dendroidal presheaf. For an
    actual presheaf over a supplied finite tree-shape category use Hyperdata.
    """
    def __init__(self,operad): self.operad=operad; self._trees={}
    @property
    def trees(self): return MappingProxyType(self._trees)
    def add(self,id,tree):
        _id(id)
        if id in self.trees or not self.operad.validate(tree): raise ValueError('Duplicate ID or invalid decoration')
        self._trees[id]=tree; return tree
    def query(self,output=None,inputs=None):
        return tuple((i,t) for i,t in sorted(self.trees.items()) if (output is None or t.color==output) and (inputs is None or t.inputs==tuple(inputs)))
    def graft(self,id,outer,slot,inner): return self.add(id,self.operad.substitute(self.trees[outer],slot,self.trees[inner]))
    def extract(self,id,tree,address): return self.add(id,self.trees[tree].subtree(address))
    def contract(self,id,tree,address,slot):
        """Contract one inner edge in a finite table operad, retaining all open ports."""
        if not isinstance(self.operad,FiniteOperad): raise ValueError('Contraction requires explicit composition semantics')
        if type(slot) is not int or slot<0: raise IndexError('Invalid child slot')
        def go(t,addr):
            if addr:
                i=addr[0]
                if type(i) is not int or not 0<=i<len(t.children): raise IndexError('Bad address')
                return Tree(t.color,t.operation,t.children[:i]+(go(t.children[i],addr[1:]),)+t.children[i+1:])
            if t.operation is None or slot>=len(t.children) or t.children[slot].operation is None: raise ValueError('Not an inner edge')
            child=t.children[slot]
            op=self.operad.operations[self.operad.compose(t.operation.id,slot,child.operation.id)]
            return Tree(t.color,op,t.children[:slot]+child.children+t.children[slot+1:])
        return self.add(id,go(self.trees[tree],tuple(address)))
    def to_json(self):
        return json.dumps({'version':1,'trees':{i:t.to_dict() for i,t in self.trees.items()}},sort_keys=True)
    @classmethod
    def from_json(cls,operad,raw):
        d=json.loads(raw)
        if d['version']!=1: raise ValueError('Unsupported version')
        out=cls(operad)
        for i,t in d['trees'].items(): out.add(i,operad.decode(t))
        return out


@dataclass(frozen=True)
class TreeShape:
    """Planar rooted shape: an edge (children=None) or a vertex, possibly nullary."""
    children: tuple = None
    def __post_init__(self):
        if self.children is not None:
            object.__setattr__(self,'children',tuple(self.children))
            if any(not isinstance(t,TreeShape) for t in self.children): raise ValueError('Expected tree shapes')
    @classmethod
    def of(cls,tree):
        return cls() if tree.operation is None else cls(tuple(cls.of(c) for c in tree.children))


def decorations(operad,shape,output=None):
    """Lazily enumerate all color-compatible decorations of a fixed finite tree shape.

    With FiniteOperad this is the treewise object set of the planar operadic
    nerve. This function does not implement every morphism of the tree category.
    """
    from itertools import product
    if shape.children is None:
        for c in sorted(operad.colors):
            if output is None or output==c: yield Tree(c)
        return
    for o in sorted(operad.operations.values(),key=lambda op:op.id):
        if len(o.inputs)!=len(shape.children) or (output is not None and o.output!=output): continue
        for children in product(*(decorations(operad,s,c) for s,c in zip(shape.children,o.inputs))):
            yield Tree(o.output,o,children)


def insert_unit(operad,tree,address):
    """Insert an explicit unary unit at a selected edge of a decorated tree."""
    if not isinstance(operad,FiniteOperad) or not operad.validate(tree): raise ValueError('Expected a finite table operad and valid tree')
    def go(t,a):
        if not a: return Tree(t.color,operad.operations[operad.units[t.color]],(t,))
        i=a[0]
        if type(i) is not int or not 0<=i<len(t.children): raise IndexError('Bad tree address')
        return Tree(t.color,t.operation,t.children[:i]+(go(t.children[i],a[1:]),)+t.children[i+1:])
    return go(tree,tuple(address))
