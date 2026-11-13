"""Actual (n<=3) nerve of a finite *strict* category.

All simplices are composable strings (including identity arrows), with faces
and degeneracies induced by composition and identity insertion. This is not a
nerve of a weak n-category or an arbitrary quasicategory.
"""
from itertools import product
from .nsset import FiniteTruncatedSSet


def nerve_of_category(category, max_dim: int = 3) -> FiniteTruncatedSSet:
    if not 0 <= max_dim <= 3:
        raise ValueError("This finite implementation is intentionally truncated at 3")
    if not category.validate_axioms():
        raise ValueError("Input lacks total, associative finite composition")
    S = FiniteTruncatedSSet(max_dim)
    objs = sorted(category.objects, key=lambda o: o.name)
    arrs = sorted(category.morphisms, key=lambda m: (m.source.name, m.target.name, m.name))
    table = {}
    for o in objs:
        table[(0,o)] = S.add_simplex(0,o)
    for k in range(1,max_dim+1):
        for path in product(arrs, repeat=k):
            if all(a.target == b.source for a,b in zip(path,path[1:])):
                table[(k,path)] = S.add_simplex(k,path)

    def face_path(path, i):
        if i == 0:
            return path[1:]
        if i == len(path):
            return path[:-1]
        arr = list(path)
        arr[i-1:i+1] = [category.compose(arr[i-1], arr[i])]
        return tuple(arr)

    for k in range(1,max_dim+1):
        for (degree,path), x in table.items():
            if degree != k:
                continue
            for i in range(k+1):
                result = face_path(path,i)
                if k == 1:
                    vertex = path[0].target if i==0 else path[0].source
                    key = (0,vertex)
                else:
                    key = (k-1,result)
                S.set_face(k,i,x,table[key])

    for k in range(max_dim):
        for (degree,path), x in table.items():
            if degree != k:
                continue
            for i in range(k+1):
                vertex = path if k == 0 else (path[0].source if i==0 else path[i-1].target)
                identity = category.identities[vertex]
                result = (identity,) if k==0 else path[:i]+(identity,)+path[i:]
                S.set_degeneracy(k,i,x,table[(k+1,result)])
    if not S.validate():
        raise AssertionError("Bug in finite nerve construction")
    return S
