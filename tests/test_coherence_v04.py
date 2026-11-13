"""v0.4 certificates: replay, adversarial mutation, coherence, naturality."""
import json
from dataclasses import replace
from hashlib import sha256

import pytest

from hypercat.higher.bicategory import (
    FiniteSet, Span, SpanMap, Witness, associator, check_associator_naturality,
    horizontal, vertical, whisker_left, whisker_right,
)
from hypercat.higher.coherence import (
    ReassociationCertificate, Rotation, _digest, all_bracketings,
    canonical_map, certify_reassociation, certify_route, evaluate,
    normalizing_steps, right_comb, rotate, same_coherence, validate_shape,
)


def spans(n, multiple=True):
    objs = [FiniteSet('v' + str(k), (0, 1)) for k in range(n + 1)]
    return tuple(Span(objs[k], objs[k + 1], (
        Witness(('w',k,0), 0, 0),
        Witness(('w',k,1), 0, 0),
        Witness(('w',k,2), 1, 1),
    ) if multiple else (Witness(('w',k), 0, 0),)) for k in range(n))


def test_all_bracketings_have_correct_catalan_counts():
    assert [len(all_bracketings(n)) for n in range(1, 8)] == [1, 1, 2, 5, 14, 42, 132]
    for n in range(1, 8):
        for shape in all_bracketings(n):
            validate_shape(shape, n)
            assert all_bracketings(n).count(shape) == 1


def test_normalization_terminates_for_all_132_bracketings():
    for n in range(1, 8):
        for shape in all_bracketings(n):
            state = shape
            for step in normalizing_steps(shape):
                assert step.direction == 'right'
                state = rotate(state, step)
            assert state == right_comb(n)


def test_rebracketing_of_nontrivial_witness_multiplicities():
    chain = spans(5)
    # 2 witnesses over 0 and 1 witness over 1 at each stage: 2^5 + 1 = 33
    for shape in all_bracketings(5):
        composite = evaluate(chain, shape)
        assert len(composite.rows) == 33
        assert {w.left for w in composite.rows} == {0, 1}
    cert = certify_reassociation(chain, all_bracketings(5)[-1], all_bracketings(5)[0])
    assert cert.verify(chain)
    restored = ReassociationCertificate.from_json(cert.to_json())
    assert restored == cert and restored.verify(chain)
    assert all(isinstance(a, tuple) and isinstance(b, tuple) for a, b in restored.pairs)


def test_exhaustive_pairwise_coherence_for_four_spans():
    chain = spans(4)
    for lhs in all_bracketings(4):
        for rhs in all_bracketings(4):
            p = certify_reassociation(chain, lhs, rhs)
            assert p.start == lhs and p.finish == rhs
            assert p.verify(chain)
            assert dict(p.pairs) == dict(canonical_map(chain, lhs, rhs).pairs)


def test_route_pentagon_two_paths_are_equal_as_witness_maps():
    chain = spans(4)
    start = (((0, 1), 2), 3)
    # Long route of 3 local associators: ((ab)c)d -> (a(bc))d
    # -> a((bc)d) -> a(b(cd)).
    long = certify_route(chain, start, [
        Rotation((0,), 'right'), Rotation((), 'right'), Rotation((1,), 'right')
    ])
    # Short route: ((ab)c)d -> (ab)(cd) -> a(b(cd)).
    short = certify_route(chain, start, [Rotation((), 'right'), Rotation((), 'right')])
    assert long.finish == short.finish == (0, (1, (2, 3)))
    assert same_coherence(long, short, chain)
    assert long.steps != short.steps  # proof histories are retained
    assert len(long.pairs) == 17  # 2^4 + 1 records


def test_coherence_for_nontrivial_long_roundtrip():
    chain = spans(6, multiple=False)
    source = all_bracketings(6)[17]
    target = all_bracketings(6)[41]
    there = certify_reassociation(chain, source, target)
    back = certify_reassociation(chain, target, source)
    replay = certify_route(chain, source, there.steps + back.steps)
    assert replay.finish == source and replay.verify(chain)
    assert dict(replay.pairs) == dict(canonical_map(chain, source, source).pairs)


def test_replay_rejects_forged_even_leg_preserving_witness_swaps():
    chain = spans(3)
    source, target = all_bracketings(3)
    cert = certify_reassociation(chain, source, target)
    record = json.loads(cert.to_json())
    # Two witnesses over 0 have identical endpoints. Swapping their images
    # produces a legitimate SpanMap but not the canonical associator.
    record['pairs'][0][1], record['pairs'][1][1] = record['pairs'][1][1], record['pairs'][0][1]
    forged = ReassociationCertificate.from_json(json.dumps(record))
    assert not forged.verify(chain)
    assert SpanMap(evaluate(chain, source), evaluate(chain, target), forged.pairs)


def test_replay_rejects_bad_digest_missing_step_and_wrong_end():
    chain = spans(4)
    start = (((0, 1), 2), 3)
    cert = certify_reassociation(chain, start, right_comb(4))
    assert cert.verify(chain)
    assert not replace(cert, spans_digest='0' * 64).verify(chain)
    assert not replace(cert, steps=cert.steps[:-1]).verify(chain)
    assert not replace(cert, finish=start).verify(chain)
    changed = list(chain)
    s = changed[1]
    changed[1] = Span(s.left, s.right, s.rows[:-1])
    assert not cert.verify(changed)


def test_malformed_proofs_and_shapes_fail_closed():
    chain = spans(3)
    for s in [(0, (0, 2)), (1, (0, 2)), (0, 1), -1, True, (0, 1, 2)]:
        with pytest.raises((ValueError, TypeError)):
            evaluate(chain, s)
    for shape, rotation in [((0, (1, 2)), Rotation((0,), 'right')),
                            (((0, 1), 2), Rotation((), 'left'))]:
        with pytest.raises(ValueError):
            rotate(shape, rotation)
    with pytest.raises(ValueError):
        rotate((0, (1, 2)), Rotation((0, 0), 'right'))
    with pytest.raises(ValueError):
        Rotation((5,), 'right')
    with pytest.raises(ValueError):
        Rotation((), 'backward')
    for malformed in ['{', '{}', '{"version": 1}', 'null', '[]']:
        with pytest.raises(ValueError):
            ReassociationCertificate.from_json(malformed)


def test_certificate_schema_and_label_types_are_strict():
    chain = spans(3)
    cert = certify_reassociation(chain, (0, (1, 2)), ((0, 1), 2))
    record = json.loads(cert.to_json())
    for k, v in [('version', 2), ('kind', 'other'), ('start', [1, 2, 3]),
                 ('steps', [{'address': [2], 'direction': 'right'}]),
                 ('spans_digest', 'aaa')]:
        modified = dict(record)
        modified[k] = v
        try:
            bad = ReassociationCertificate.from_json(json.dumps(modified))
        except ValueError:
            continue
        assert not bad.verify(chain)
    modified = dict(record)
    modified['extra'] = 'not permitted'
    with pytest.raises(ValueError):
        ReassociationCertificate.from_json(json.dumps(modified))


def test_atomic_tuple_labels_stay_distinct_from_composition_tuples():
    x, y, z = (FiniteSet(c, ('a',)) for c in 'xyz')
    a = Span(x, y, (Witness(('t', (0, 1)), 'a', 'a'),))
    b = Span(y, z, (Witness(('t', (1, 2)), 'a', 'a'),))
    assert certify_reassociation((a, b), (0, 1), (0, 1)).verify((a, b))


def test_empty_apex_admits_unique_empty_rebracketing():
    objs = [FiniteSet(str(i), (0,)) for i in range(4)]
    chain = (Span(objs[0], objs[1], ()),
             Span(objs[1], objs[2], (Witness('yes', 0, 0),)),
             Span(objs[2], objs[3], (Witness('yes2', 0, 0),)))
    cert = certify_reassociation(chain, ((0, 1), 2), (0, (1, 2)))
    assert cert.verify(chain) and cert.pairs == ()


def test_associator_naturality_for_nonidentity_2cells():
    objs = [FiniteSet(str(i), (0,)) for i in range(4)]
    left, right = [], []
    for i in range(3):
        a = Span(objs[i], objs[i+1], (Witness((i, 'p'), 0, 0), Witness((i, 'q'), 0, 0)))
        b = Span(objs[i], objs[i+1], (Witness((i, 'z'), 0, 0),))
        left.append(a); right.append(b)
    maps = [SpanMap(a, b, tuple((w.label, b.rows[0].label) for w in a.rows))
            for a, b in zip(left, right)]
    assert check_associator_naturality(*maps)
    assert len(horizontal(maps[0], maps[1]).pairs) == 4


def test_atomic_span_order_and_name_is_bound_to_certificate():
    chain = spans(3)
    cert = certify_reassociation(chain, ((0, 1), 2), (0, (1, 2)))
    assert not cert.verify(tuple(reversed(chain)))
    renamed = list(chain)
    s = renamed[0]
    new_left = FiniteSet('renamed', s.left.elements)
    renamed[0] = Span(new_left, s.right, s.rows)
    assert not cert.verify(renamed)


def test_local_rotations_agree_with_explicit_whiskered_associator():
    from hypercat.higher.bicategory import compose
    chain = spans(4)
    a, b, c, d = chain
    start = (((0, 1), 2), 3)
    root_move = certify_route(chain, start, [Rotation((), 'right')])
    assert root_move.pairs == associator(compose(a, b), c, d).pairs
    nested_move = certify_route(chain, start, [Rotation((0,), 'right')])
    assert nested_move.pairs == whisker_right(associator(a, b, c), d).pairs
    right_nested = (0, ((1, 2), 3))
    other = certify_route(chain, right_nested, [Rotation((1,), 'right')])
    assert other.pairs == whisker_left(a, associator(b, c, d)).pairs


def test_example_script_produces_replayable_certificate(tmp_path):
    from examples.hcds_v04.coherence_demo import example_spans, run
    destination = tmp_path / 'proof.json'
    proof = run(destination)
    loaded = ReassociationCertificate.from_json(destination.read_text(encoding='utf-8'))
    assert loaded == proof
    assert loaded.verify(example_spans())
