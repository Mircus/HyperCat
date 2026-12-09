# HyperCat v0.5 — hyperdata foundation

Research milestone (package version unchanged pending integration). HyperCat is a reusable library of data geometries and typed manipulations; Coherentia is a separate downstream application. The target is not comprehensive higher-category theory.

## Stable candidates and scope

| Interface | Computational guarantee / scope |
|---|---|
| `ShapeCategory` | Explicit finite composition, identities, associativity and arrow boundaries validated at construction |
| `Hyperdata` | Finite contravariant set-valued functor: total restrictions and composition checked; construction can be partial until validation |
| `globe_shapes(n)` | Finite globe category with globular relations; do not infer composition of higher cells |
| `simplex_shapes(n)` | Full finite subcategory of Delta up to n=3, including degeneracies; no horn-filling claims |
| `FreeOperad` | Finite colored nonsymmetric signature, arbitrary finite planar terms; typed grafting, units represented by leaves |
| `FiniteOperad` | Finite total substitution table; verifies nested/disjoint substitution, typing and units; no symmetric actions yet |
| `OperadicTreeSet` | Explicit finite collection of decorated trees; graft, query, subtree extraction, inner-edge contraction with a finite table, JSON round trip with supplied signature |
| `TreeShape`, `decorations`, `insert_unit` | Fixed-tree nerve object sets, explicit unit insertion; **not** all tree-category morphisms or full dendroidal presheaf |
| `RewriteSystem` | Directed free histories, typed parallel-path rewrites, bounded search and independent replay; no claim of general confluence |
| existing finite spans, coherence, globular/simplicial implementations | Preserved, aside from indexed span composition with identical witness order |

For a finite supplied tree-shape category with specified morphisms, `Hyperdata` can represent an actual finite presheaf on it. A full implementation of the planar dendroidal category, symmetric operads, cubical shapes and opetopic shapes remains future work. A shape presheaf does not automatically supply categorical composition or coherence fillers. No claim of implementing HoTT.

## Legacy policy: archive gently

No existing source files are deleted or moved; existing explicit import paths remain. Placeholder names are removed from selected `__all__` lists and marked legacy here. Incomplete `Topos`, `InfinityCategory`, `HomotopyType`, broad `SimplicialSet`, `Adjunction`, symmetry checks, general enriched/monoidal wrappers, original `Operad`, and `FunctorCategory` are not recommended for new work. Unsupported checks changed by this upgrade raise `NotImplementedError`. The original operad descriptor remains importable; use `hypercat.hyperdata.FreeOperad` or `FiniteOperad` for computation. The old ML, examples, notebooks, docs, and verified v0.4 algorithms remain in place. `core/analysis.py`, `core/usabilitylayer.py`, `core/constructor.py`, `categories/standard.py`, duplicate rewriting interfaces and all other legacy experimental modules remain historical/experimental; their imports and heuristics are not comprehensively repaired in this change. Do not treat their positive checks as certificates.

Finite core hardening is deliberately local: exact universal properties by exhaustive finite enumeration, identity images inferred only when forced, full naturality, finite strict 2-category validation with explicit identity/composition tables, and terminal/initial uniqueness including endomorphisms. Old name-based `Object`/`Morphism` identity is preserved for compatibility; use stable `Cell.id`/`Arrow.id` in new hyperdata. Migrating the old kernel to immutable IDs and consolidating the legacy APIs requires separate compatibility tests. Existing certificates keep their original format. No global certificate decorator or indexed context-transport engine is shipped yet; build those after integration, guided by Coherentia. No runtime benchmarks are claimed.

## Run

```sh
python -m pip install -e .
python -m pytest -q
python examples/hyperdata_v05/demo.py
```

Run the new unit tests independently with `PYTHONPATH=src python -m pytest -q tests/test_hyperdata_v05.py`. Integration regressions are in `tests/test_hypercat_integrity_v05.py`. Verify the complete old and new test suite and quickstart notebooks before merging. A failing integration check is a release blocker, not a reason to weaken validation.
