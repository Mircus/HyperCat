"""Five-span coherence computation; no third-party dependencies.

Run: python -m examples.hcds_v04.coherence_demo
Write a replayable proof: python -m examples.hcds_v04.coherence_demo --output proof.json
"""
import argparse
from pathlib import Path

from hypercat.higher.bicategory import FiniteSet, Span, Witness
from hypercat.higher.coherence import (
    ReassociationCertificate, Rotation, all_bracketings,
    certify_reassociation, certify_route, right_comb, same_coherence,
)


def example_spans():
    objects = [FiniteSet('X' + str(i), ('red', 'blue')) for i in range(6)]
    return tuple(
        Span(objects[i], objects[i + 1], (
            Witness(('red', i, 0), 'red', 'red'),
            Witness(('red', i, 1), 'red', 'red'),
            Witness(('blue', i), 'blue', 'blue'),
        ))
        for i in range(5)
    )


def run(output=None):
    chain = example_spans()
    source = all_bracketings(5)[-1]  # fully left-associated
    target = right_comb(5)          # fully right-associated
    proof = certify_reassociation(chain, source, target)
    reloaded = ReassociationCertificate.from_json(proof.to_json())
    assert proof.verify(chain) and reloaded.verify(chain)

    # Two different paths around Mac Lane's pentagon (four leading spans).
    first_four = chain[:4]
    start = (((0, 1), 2), 3)
    longer = certify_route(first_four, start,
                           [Rotation((0,), 'right'), Rotation((), 'right'),
                            Rotation((1,), 'right')])
    shorter = certify_route(first_four, start,
                            [Rotation((), 'right'), Rotation((), 'right')])
    assert same_coherence(longer, shorter, first_four)

    print('HCDS v0.4 | finite spans | proof-producing coherence')
    print('5 spans; 14 bracketings; 33 complete witness sequences')
    print('source:', source)
    print('target:', target)
    print('associator moves:', len(proof.steps))
    print('mapped witnesses:', len(proof.pairs))
    print('certificate replay:', reloaded.verify(chain))
    print('pentagon routes:', len(longer.steps), 'versus', len(shorter.steps))
    print('same interpreted 2-cell:', same_coherence(longer, shorter, first_four))
    print('note: proof histories remain distinct; equality is of span maps')
    if output is not None:
        filename = Path(output)
        filename.write_text(proof.to_json() + '\n', encoding='utf-8')
        print('wrote:', filename)
    return proof


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', help='Write a JSON certificate to this path')
    options = parser.parse_args()
    run(options.output)
