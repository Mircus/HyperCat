# HyperCat / Higher Categories as Data Structures — integrated edition v0.3

Source: `HyperCat-main.zip` supplied on 9 November 2026. This is an edited source archive, not a commit, PR, or published release.

## Why both code and manuscript changed

The existing v0.2 teaching manuscript was mathematically careful but assumed upstream integration had not occurred. Comparing it with the actual repository exposed incorrect or incomplete executable contracts. The source now implements a bounded set of genuine higher-categorical structures; the manuscript now states and illustrates those precise semantics.

## Change summary

1. **Finite categories.** Completeness/law validation of explicit multiplication tables; homs, paths, deterministic digests, revision tracking; reject conflicting composite registrations. The old `compose(f,g)` convention is unchanged.
2. **2-categories.** Parallel 2-cell boundaries already existed; registration of vertical and horizontal compositions now verifies their *result* boundaries and rejects conflicts. Interchange can be tested on explicitly registered cells.
3. **Finite-span bicategory.** New actual library implementation of witness-preserving fiber products, apex maps (2-cells), invertibility, associator, unitors, horizontal and vertical composition, triangle and pentagon.
4. **Exact commutativity certificates.** The enhanced checker now offers `(ok, cert)` for equality verified in a finite category's composition table, plus replay/JSON and revision invalidation. Not a generic higher proof term.
5. **Simplicial/globular checks.** Explicit validation for total face/degeneracy maps and simplicial identities; category nerve through dimension 3; repaired 2-dimensional lax nerve skeleton; globular parallelism checking.
6. **ML terminology.** Introduced empirical report and correctly named finite epsilon checks while preserving the old `NaturalTransformation` import for backward compatibility. No universal categorical naturality is claimed.
7. **Publication.** Original 41-page manuscript kept; new compiled 53-page v0.3 edition discusses verified APIs, the strict-vs-homotopy pullback witness calculation, actual limits, and further research. Its editable addendum is supplied in LaTeX.
8. **Tests.** Existing 5 plus previous educational 16 plus integration 21 => **42 passing tests**.

## Installation, tests, and push

```bash
python -m pip install -e .
python -m pytest -q
python -m examples.hcds_v02.run_all
```

Then inspect `git diff`, commit, and push to `Mircus/HyperCat` yourself. No remote changes were made here. The original ZIP had no `.git` metadata: a commit hash cannot be inferred. Match it against your current GitHub branch before replacing any newer files.

## Explicit limits

The library is not a complete bicategory/theorem prover, a general Duskin nerve or quasi-category constructor, or an implementer of learned Hyper-Transformers. The independent finite groupoid homotopy-pullback experiment remains a small mathematical fixture, not a general homotopy-limit engine. The original v0.1 source was available only as a PDF, not editable LaTeX.
