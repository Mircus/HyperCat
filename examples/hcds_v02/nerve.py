"""The nerve N([r]) of a finite ordinal poset, including degeneracies.

An n-simplex is a monotone map [n] -> [r]: a weakly increasing tuple.
This is a special finite fixture, NOT an arbitrary quasi-category solver.
"""
from itertools import combinations_with_replacement


def simplices(r: int, n: int):
    if r < 0 or n < 0:
        raise ValueError('r and n must be nonnegative')
    return tuple(combinations_with_replacement(range(r+1),n+1))


def face(simplex, i: int):
    if len(simplex) < 2 or not (0 <= i < len(simplex)):
        raise ValueError('invalid face')
    return simplex[:i] + simplex[i+1:]


def degeneracy(simplex, i: int):
    if not (0 <= i < len(simplex)):
        raise ValueError('invalid degeneracy')
    return simplex[:i+1] + (simplex[i],) + simplex[i+1:]


def face_identities(r=3, max_dim=4):
    for n in range(2,max_dim+1):
        for sigma in simplices(r,n):
            for i in range(n):
                for j in range(i+1,n+1):
                    if face(face(sigma,j),i) != face(face(sigma,i),j-1):
                        return False
    return True


def simplicial_identities(r=3,max_dim=3):
    # d_i s_j, d_{j+1} s_j are identities, and s_i s_j identities.
    for n in range(0,max_dim+1):
        for sigma in simplices(r,n):
            for j in range(n+1):
                enlarged = degeneracy(sigma,j)
                if face(enlarged,j) != sigma or face(enlarged,j+1) != sigma:
                    return False
                for i in range(j):
                    if face(enlarged,i) != degeneracy(face(sigma,i),j-1) if n>0 else False:
                        return False
                for i in range(j+2,n+2):
                    if face(enlarged,i) != degeneracy(face(sigma,i-1),j):
                        return False
            for j in range(n+1):
                for i in range(j+1):
                    if degeneracy(degeneracy(sigma,j),i) != degeneracy(degeneracy(sigma,i),j+1):
                        return False
    return face_identities(r,max_dim)


def inner_two_horn_fillers(r: int, edge01, edge12):
    # d_2 sigma = edge01; d_0 sigma = edge12
    return tuple(sigma for sigma in simplices(r,2)
                 if face(sigma,2)==edge01 and face(sigma,0)==edge12)


def demo():
    return {'simplicial_identities':simplicial_identities(),
            'inner_2_horn_fillers':inner_two_horn_fillers(2,(0,1),(1,2)),
            '3_simplices_N2':len(simplices(2,3))}

if __name__ == '__main__':
    print(demo())
