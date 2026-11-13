"""Serializable *exact* commutativity evidence for fully specified finite categories.

Certificates can be rechecked independently against the current category table.
They are not generic 2-cells, rewriting derivations, or cryptographic proofs.
"""
from dataclasses import dataclass
from typing import Tuple
import json

ArrowKey = Tuple[str, str, str]  # source name, arrow name, target name


def key_of(m):
    return (m.source.name, m.name, m.target.name)


@dataclass(frozen=True)
class ExactPathCertificate:
    category: str
    revision: int
    left: Tuple[ArrowKey, ...]
    right: Tuple[ArrowKey, ...]
    composite: ArrowKey

    def verify(self, category) -> bool:
        if (category.name != self.category or category._revision != self.revision
                or not category.validate_axioms()):
            return False
        lookup = {key_of(m): m for m in category.morphisms}
        try:
            left = [lookup[k] for k in self.left]
            right = [lookup[k] for k in self.right]
            comp = lookup[self.composite]
        except KeyError:
            return False
        if not left or not right:
            return False
        if left[0].source != right[0].source or left[-1].target != right[-1].target:
            return False
        return category.compose_path(left) == comp == category.compose_path(right)

    def to_json(self) -> str:
        return json.dumps({'type': 'exact-path-equality', 'category': self.category,
                           'revision': self.revision, 'left': self.left,
                           'right': self.right, 'composite': self.composite},
                          sort_keys=True)

    @classmethod
    def from_json(cls, raw: str):
        data = json.loads(raw)
        if data['type'] != 'exact-path-equality':
            raise ValueError('Wrong certificate type')
        return cls(data['category'], data['revision'],
                   tuple(tuple(a) for a in data['left']),
                   tuple(tuple(a) for a in data['right']),
                   tuple(data['composite']))
