"""An explicitly finite, two-dimensional lax nerve of a strict 2-category.

A 2-simplex is a composable (f01, f12), a diagonal f02, and a
2-cell f02 => f12*f01. This computes only the 2-skeleton and imposes no
3-dimensional tetrahedron coherence; it is not a full Duskin nerve.
"""
from .nsset import FiniteTruncatedSSet


def nerve2_from_two_category(B):
    if not B.validate_axioms():
        raise ValueError("Underlying 1-category must have finite total composition")
    S = FiniteTruncatedSSet(n=2)
    objs = sorted(B.objects,key=lambda x:x.name)
    arrows = sorted(B.morphisms,key=lambda x:(x.source.name,x.target.name,x.name))
    oi = {a:S.add_simplex(0,a) for a in objs}
    fi = {f:S.add_simplex(1,f) for f in arrows}
    for f, idx in fi.items():
        S.set_face(1,0,idx,oi[f.target]);S.set_face(1,1,idx,oi[f.source])
    # Include identity 2-cells on every 1-cell, even if not previously registered.
    for f in arrows:
        B.identity_two_cell(f)
    triangles = {}
    for f in arrows:
        for g in arrows:
            c = B.compose(f,g)
            if c is None: continue
            for alpha in sorted(B.two_cells,key=lambda x:x.name):
                if alpha.target != c: continue
                label=(f,g,alpha)
                ix=S.add_simplex(2,label)
                triangles[label]=ix
                S.set_face(2,0,ix,fi[g])
                S.set_face(2,1,ix,fi[alpha.source])
                S.set_face(2,2,ix,fi[f])
    for a in objs:
        S.set_degeneracy(0,0,oi[a],fi[B.identities[a]])
    for f in arrows:
        id_src=B.identities[f.source]
        id_dst=B.identities[f.target]
        s0 = (id_src, f, B.identity_two_cell(f))
        s1 = (f, id_dst, B.identity_two_cell(f))
        S.set_degeneracy(1,0,fi[f],triangles[s0])
        S.set_degeneracy(1,1,fi[f],triangles[s1])
    if not S.validate():
        raise AssertionError("Bug in 2-skeleton construction")
    return S
