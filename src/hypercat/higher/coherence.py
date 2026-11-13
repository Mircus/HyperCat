"""Replayable associativity certificates for the bicategory of finite-set spans.

This is a *concrete* coherence checker for binary bracketings of a fixed,
composable list of spans. The only primitives are (whiskered) associators and
inverse associators. The computed 2-cells are maps of span witnesses, not mere
Boolean tests of equations.

A certificate is replayed against caller-supplied spans; its SHA-256 digest
binds it to the finite data and is *not* a digital signature. The implementation
makes no claim to be a coherence solver for arbitrary bicategories.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
import math
from typing import Any, Iterable, Tuple

from .bicategory import Span, SpanMap, compose, vertical


CERTIFICATE_VERSION = 1


def _leaves(shape):
    if isinstance(shape, int) and not isinstance(shape, bool) and shape >= 0:
        return (shape,)
    if isinstance(shape, tuple) and len(shape) == 2:
        return _leaves(shape[0]) + _leaves(shape[1])
    raise ValueError('A shape must be a binary tree of nonnegative leaf indices')


def validate_shape(shape, count):
    """Require exactly leaves 0, 1, ..., count-1, in that order."""
    if count < 1 or _leaves(shape) != tuple(range(count)):
        raise ValueError('Shape must contain each ordered span index exactly once')
    return shape


def _shape_json(shape):
    if isinstance(shape, int):
        return shape
    return [_shape_json(shape[0]), _shape_json(shape[1])]


def _shape_read(value):
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    if isinstance(value, list) and len(value) == 2:
        return (_shape_read(value[0]), _shape_read(value[1]))
    raise ValueError('Malformed shape')


def _label_json(value):
    """Safe, injective JSON encoding for a small explicit data vocabulary."""
    if isinstance(value, tuple):
        return ['tuple', [_label_json(v) for v in value]]
    if value is None:
        return ['none']
    if type(value) is bool:
        return ['bool', value]
    if type(value) is int:
        return ['int', str(value)]
    if type(value) is str:
        return ['str', value]
    if type(value) is float and math.isfinite(value):
        return ['float', value.hex()]
    raise TypeError('Serializable span values must be scalar JSON atoms or tuples')


def _label_read(value):
    if not isinstance(value, list) or not value or not isinstance(value[0], str):
        raise ValueError('Malformed tagged label')
    tag = value[0]
    if tag == 'none' and len(value) == 1:
        return None
    if tag == 'tuple' and len(value) == 2 and isinstance(value[1], list):
        return tuple(_label_read(v) for v in value[1])
    if len(value) != 2:
        raise ValueError('Malformed tagged label')
    x = value[1]
    if tag == 'bool' and type(x) is bool:
        return x
    if tag == 'str' and type(x) is str:
        return x
    if tag == 'int' and type(x) is str and (x == '0' or (x.lstrip('-').isdigit() and not x.startswith('0') and not x.startswith('-0'))):
        return int(x)
    if tag == 'float' and type(x) is str:
        try:
            f = float.fromhex(x)
        except (ValueError, OverflowError) as exc:
            raise ValueError('Invalid finite float encoding') from exc
        if math.isfinite(f) and f.hex() == x:
            return f
    raise ValueError('Unsupported or malformed tagged label')


def _digest(spans):
    """Data fingerprint: includes names, boundary values, records and order."""
    data = []
    for s in spans:
        data.append({
            'left': [s.left.name, [_label_json(x) for x in s.left.elements]],
            'right': [s.right.name, [_label_json(x) for x in s.right.elements]],
            'rows': [[_label_json(r.label), _label_json(r.left), _label_json(r.right)]
                     for r in s.rows],
        })
    raw = json.dumps(data, ensure_ascii=True, sort_keys=True, separators=(',', ':'))
    return sha256(raw.encode('utf-8')).hexdigest()


def evaluate(spans, shape):
    """Interpret a shape as a fully witness-preserving iterated span composite."""
    validate_shape(shape, len(spans))
    return _eval(spans, shape)


def _eval(spans, shape):
    if isinstance(shape, int):
        return spans[shape]
    return compose(_eval(spans, shape[0]), _eval(spans, shape[1]))


def _flatten(shape, witness_label):
    """Flatten just the composite tree; atomic labels may themselves be tuples."""
    if isinstance(shape, int):
        return (witness_label,)
    if not isinstance(witness_label, tuple) or len(witness_label) != 2:
        raise ValueError('Composite witness does not match shape')
    return _flatten(shape[0], witness_label[0]) + _flatten(shape[1], witness_label[1])


def canonical_map(spans, source_shape, target_shape):
    """Canonical isomorphism from preserving every *ordered atomic witness*.

    This does not quotient path evidence; both distinct parenthesizations and
    the actual mapping of their apex rows survive as a typed SpanMap.
    """
    validate_shape(source_shape, len(spans))
    validate_shape(target_shape, len(spans))
    source = _eval(spans, source_shape)
    target = _eval(spans, target_shape)
    by_atomic = {_flatten(target_shape, w.label): w.label for w in target.rows}
    if len(by_atomic) != len(target.rows):
        raise ValueError('Target witness flattening is not injective')
    pairs = []
    for witness in source.rows:
        key = _flatten(source_shape, witness.label)
        if key not in by_atomic:
            raise ValueError('Corresponding witness missing in target')
        pairs.append((witness.label, by_atomic[key]))
    if len(pairs) != len(target.rows):
        raise ValueError('Different numbers of witnesses under reassociation')
    result = SpanMap(source, target, tuple(pairs))
    result.inverse()  # ensure the result really is an invertible 2-cell
    return result


@dataclass(frozen=True)
class Rotation:
    """One local instance of ((ab)c) -> (a(bc)), or its inverse."""
    address: Tuple[int, ...]
    direction: str = 'right'

    def __post_init__(self):
        if self.direction not in ('right', 'left'):
            raise ValueError('Rotation direction must be left or right')
        if any(type(i) is not int or i not in (0, 1) for i in self.address):
            raise ValueError('A rotation address contains only 0 and 1')


def rotate(shape, step):
    """Apply exactly one associator at the specified subtree."""
    if not isinstance(step, Rotation):
        raise TypeError('Expected a Rotation')

    def walk(tree, address):
        if address:
            if isinstance(tree, int):
                raise ValueError('Rotation address descends through a leaf')
            i = address[0]
            return (walk(tree[0], address[1:]), tree[1]) if i == 0 else (tree[0], walk(tree[1], address[1:]))
        if isinstance(tree, int):
            raise ValueError('Cannot rotate a leaf')
        a, b = tree
        if step.direction == 'right':
            if isinstance(a, int):
                raise ValueError('Right rotation needs a left-nested subtree')
            return (a[0], (a[1], b))
        if isinstance(b, int):
            raise ValueError('Left rotation needs a right-nested subtree')
        return ((a, b[0]), b[1])
    return walk(shape, step.address)


def _first_positive_rotation(shape, address=()):
    if isinstance(shape, int):
        return None
    if not isinstance(shape[0], int):
        return Rotation(address, 'right')
    for i in (0, 1):
        found = _first_positive_rotation(shape[i], address + (i,))
        if found is not None:
            return found
    return None


def right_comb(n):
    if n < 1:
        raise ValueError('A bracketing requires at least one leaf')
    result = n - 1
    for i in range(n - 2, -1, -1):
        result = (i, result)
    return result


def normalizing_steps(shape):
    """Orient local rotations toward the right comb; finite terminating walk."""
    n = len(_leaves(shape))
    validate_shape(shape, n)
    steps = []
    state = shape
    # A simple bound catches a programming error rather than looping forever.
    for _ in range(n * n + 1):
        if state == right_comb(n):
            return tuple(steps)
        step = _first_positive_rotation(state)
        if step is None:
            raise AssertionError('Non-canonical shape has no positive rotation')
        steps.append(step)
        state = rotate(state, step)
    raise AssertionError('Positive associator normalization did not terminate')


def _identity_map(span):
    return SpanMap(span, span, tuple((w.label, w.label) for w in span.rows))


def _replay(spans, start, steps):
    validate_shape(start, len(spans))
    state = start
    total = _identity_map(_eval(spans, start))
    for step in steps:
        next_state = rotate(state, step)
        local = canonical_map(spans, state, next_state)
        total = vertical(total, local)
        state = next_state
    return state, total


@dataclass(frozen=True)
class ReassociationCertificate:
    """A finite span-coherence proof: typed associator moves plus apex map.

    Replay against the original atomic spans is mandatory for verification.
    The digest is for integrity/change detection, not authentication.
    """
    start: Any
    finish: Any
    steps: Tuple[Rotation, ...]
    pairs: tuple
    spans_digest: str

    def verify(self, spans):
        try:
            if _digest(spans) != self.spans_digest:
                return False
            end, calculation = _replay(spans, self.start, self.steps)
            if end != self.finish or calculation.pairs != self.pairs:
                return False
            # A separate direct normal-form computation independently checks
            # that the interpreted 2-cell equals canonical reassociation.
            canonical = canonical_map(spans, self.start, self.finish)
            return calculation == canonical
        except (ValueError, TypeError, KeyError, IndexError):
            return False

    def to_json(self):
        record = {
            'version': CERTIFICATE_VERSION,
            'kind': 'finite-span-reassociation',
            'start': _shape_json(self.start),
            'finish': _shape_json(self.finish),
            'steps': [{'address': list(s.address), 'direction': s.direction}
                      for s in self.steps],
            'pairs': [[_label_json(a), _label_json(b)] for a, b in self.pairs],
            'spans_digest': self.spans_digest,
        }
        return json.dumps(record, sort_keys=True, separators=(',', ':'))

    @classmethod
    def from_json(cls, raw):
        try:
            record = json.loads(raw)
            if not isinstance(record, dict) or set(record) != {
                'version', 'kind', 'start', 'finish', 'steps', 'pairs', 'spans_digest'
            } or record['version'] != CERTIFICATE_VERSION or record['kind'] != 'finite-span-reassociation':
                raise ValueError('Unrecognized certificate version or schema')
            if not isinstance(record['spans_digest'], str) or len(record['spans_digest']) != 64 or any(c not in '0123456789abcdef' for c in record['spans_digest']):
                raise ValueError('Malformed data digest')
            if not isinstance(record['steps'], list) or not isinstance(record['pairs'], list):
                raise ValueError('Malformed step or pair array')
            steps = []
            for s in record['steps']:
                if not isinstance(s, dict) or set(s) != {'address', 'direction'} or not isinstance(s['address'], list):
                    raise ValueError('Malformed rotation')
                steps.append(Rotation(tuple(s['address']), s['direction']))
            pairs = []
            for p in record['pairs']:
                if not isinstance(p, list) or len(p) != 2:
                    raise ValueError('Malformed witness pair')
                pairs.append((_label_read(p[0]), _label_read(p[1])))
            return cls(_shape_read(record['start']), _shape_read(record['finish']),
                       tuple(steps), tuple(pairs), record['spans_digest'])
        except (KeyError, TypeError, json.JSONDecodeError) as exc:
            raise ValueError('Invalid reassociation certificate') from exc


def certify_route(spans, start, steps):
    """Compile a user-supplied path in the associahedron into a proof object."""
    spans = tuple(spans)
    steps = tuple(steps)
    finish, span_map = _replay(spans, start, steps)
    proof = ReassociationCertificate(start, finish, steps,
                                     span_map.pairs, _digest(spans))
    if not proof.verify(spans):
        raise AssertionError('Compiler produced an unverifiable proof')
    return proof


def certify_reassociation(spans, start, finish):
    """Find a path between two binary bracketings via a right-comb normal form."""
    spans = tuple(spans)
    n = len(spans)
    validate_shape(start, n)
    validate_shape(finish, n)
    direct = normalizing_steps(start)
    reverse = normalizing_steps(finish)
    steps = direct + tuple(Rotation(x.address, 'left') for x in reversed(reverse))
    return certify_route(spans, start, steps)


def same_coherence(proof_a, proof_b, spans):
    """Compare two replayed routes, not their syntax or unvalidated claims."""
    return (proof_a.verify(spans) and proof_b.verify(spans) and
            proof_a.start == proof_b.start and proof_a.finish == proof_b.finish and
            proof_a.pairs == proof_b.pairs)


@lru_cache(None)
def all_bracketings(n):
    """All ordered full binary tree shapes on n leaves (Catalan n-1)."""
    if n < 1:
        raise ValueError('Need at least one span')

    def build(lo, hi):
        if hi == lo + 1:
            return (lo,)
        return tuple((a, b) for m in range(lo + 1, hi)
                     for a in build(lo, m) for b in build(m, hi))
    return build(0, n)
