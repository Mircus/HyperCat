"""Operadic (nonsymmetric) tree substitution in a small typed-free fragment."""
from dataclasses import dataclass
from typing import Tuple, Union

@dataclass(frozen=True)
class Leaf:
    name: str

@dataclass(frozen=True)
class Node:
    op: str
    children: Tuple['Tree',...]

Tree = Union[Leaf, Node]


def leaves(t: Tree):
    if isinstance(t, Leaf):
        return (t.name,)
    return tuple(name for child in t.children for name in leaves(child))


def graft(t: Tree, variable: str, replacement: Tree) -> Tree:
    if isinstance(t, Leaf):
        return replacement if t.name == variable else t
    return Node(t.op, tuple(graft(x, variable, replacement) for x in t.children))


def substitution_associative(t: Tree, x: str, u: Tree, y: str, v: Tree):
    """With y absent from t, grafting into u then t agrees with nested grafting."""
    if y in leaves(t):
        raise ValueError('y must be a fresh variable for the outer context')
    left = graft(graft(t,x,u),y,v)
    right = graft(t,x,graft(u,y,v))
    return left == right


def demo():
    t = Node('pair',(Leaf('x'),Leaf('z')))
    u = Node('f',(Leaf('y'),))
    v = Node('g',(Leaf('w'),))
    return {'associative': substitution_associative(t,'x',u,'y',v),
            'leaves':leaves(graft(t,'x',u))}

if __name__ == '__main__':
    print(demo())
