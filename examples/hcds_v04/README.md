# HCDS v0.4 — proof-producing coherence in finite spans

From the repository root (after `pip install -e .`, or with `PYTHONPATH=src`):

```bash
python -m examples.hcds_v04.coherence_demo --output /tmp/hcds-proof.json
python -m pytest -q tests/test_coherence_v04.py
```

The JSON proof records its source and target parenthesization trees, a sequence of **typed local associator rotations**, the complete map between apex witnesses, and a SHA-256 digest of the original atomic spans. `ReassociationCertificate.from_json(...)` does *not* trust these claims: `verify(spans)` reconstructs each step and checks it against the canonical witness-preserving isomorphism. It detects a forged witness permutation even if that permutation still commutes with the span legs.

The formal mathematical content is for binary reassociation of a **fixed finite composable chain of spans** (no unit insertion/elimination or arbitrary 2-cells in the term language). This is not a coherence decision procedure for an arbitrary bicategory, and its digest is not a digital signature. An evaluator can reproduce the entire proof locally using only the declared finite spans. Witness enumeration can grow exponentially, so this is not intended to process enormous joins.
