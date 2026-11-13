# HyperCat: verified boundaries after the HCDS v0.4 coherence upgrade

**Source:** user-supplied `HyperCat-main.zip` reconciled in v0.3; v0.4 extends the actual edited repository archive locally (not a Git commit).  
**Run:** `python -m pip install -e .` then `python -m pytest -q`.

| API | Verification scope | Still not promised |
| --- | --- | --- |
| `core.core.Category` | Finite explicit composition table, identities, `get_hom`, `compose_path`, `validate_axioms`, deterministic typed path digest | Free-category completion, universal construction of missing composites |
| `higher.twocategory.TwoCategory` | Register 2-cells with parallel boundaries and check resulting vertical/horizontal boundaries | General automatic 2-cell proof search, total coherence solver |
| `higher.bicategory` | Bicategory **of finite set spans**: witness-preserving pullbacks, apex maps, associator, unitors, pentagon, triangle, horizontal 2-cell composition; nontrivial associator naturality | General-purpose weak bicategory engine |
| `higher.coherence` | Certified paths of local associator rotations, Catalan bracketings, deterministic witness-map replay, JSON/sha256 input binding, cross-route equality, tamper checks | Unit move language, general bicategory coherence, 3-cells, symbolic compression |
| `diagram.enhanced_diagram_checker` | `CommutativityChecker.check(Path,Path)` returns `(bool, ExactPathCertificate\|None)`, replayable table-equality certificate | Proof that *distinct* 1-cells are connected by an arbitrary 2-cell |
| `higher.finite.nsset` | Total faces/degeneracies, simplicial identities up to truncation | Recognition of an arbitrary quasi-category |
| `higher.finite.nerve` | Nerve of a **finite strict category** through dimension 3 | Nerve of general bicategories/weak categories |
| `higher.finite.duskin` | Consistent lax 2-dimensional skeleton for a strict 2-category | Full Duskin nerve/coherence in dim 3+ |
| `ml.transcat.EmpiricalCommutationCheck` | Finite sample max error, sample digest and epsilon bound | Mathematical naturality or universal model equivalence |
| `examples/hcds_v02` | Six independently testable educational fixtures | Replace the library's modules |

## Practical semantics

**Composition convention:** `compose(f,g)` denotes `g ∘ f`. If a nonidentity result was not registered, the method returns `None`. `validate_axioms()` demands that every composable pair has a result and checks strict finite associativity. Do not use an incomplete composition table as if it were a completed category.

**Commutativity:** Two different typed paths may have exactly the same prescribed composite. The checker can issue a certificate of this **table equality** and verify it after a JSON round trip. It is not a newly constructed, nonidentity 2-cell. Certificates carry a category revision so changes through public mutators invalidate them. This is a local revalidation mechanism, not a signed artifact.

**Span coherence:** Two differently parenthesized joins preserve different tuple-shaped witness keys. Their correspondence is a leg-preserving **isomorphism of spans**, not literal equality. Pentagon and triangle tests verify the finite constructions.

**ML:** The class `NaturalTransformation` under `hypercat.ml.transcat` is retained for compatibility, but that name is misleading. Its base `EmpiricalCommutationCheck` and report class `EmpiricalCertificate` only assess a finite set of model handles. The genuinely categorical `hypercat.core.core.NaturalTransformation` is a separate class with a different contract.

## What remains experimental

`InfinityCategory`, the broad `SimplicialSet` wrapper, the algebraic `Operad`, and the `FiniteWeakNCategory` presentation should not be marketed as comprehensive implementations of their mathematical names. The latter is useful for finite string rewriting and bounded proof traces, but it does not compute arbitrary weak n-categorical coherence. Further work should improve their explicit types and coherence semantics before using them as general mathematical engines.

v0.4 includes 58 passing tests (42 baseline + 16 coherence checks). The source code contains no new orchestration or LambdaCat logic. The ML research programme remains intentionally lightweight and backend-optional.
