# Source integration matrix — HyperCat v0.4 (November 2026)

This replaces the earlier v0.2 *unverified* matrix. All code-level statuses below refer to the **uploaded `HyperCat-main.zip` edited locally**, not to a GitHub commit or to a remote deployment.

| Mathematical construction | Repository implementation | Tested invariant | Boundary / status |
| --- | --- | --- | --- |
| Explicit finite category | `src/hypercat/core/core.py` | Hom, identities, pairwise closure, associativity, deterministic path digest | Strict finite composition table, **not free completion** |
| Strict 2-cell arithmetic | `src/hypercat/higher/twocategory.py` | Parallel boundaries, correctly typed vertical & horizontal target arrows, rejects conflicting composition | Explicit composition table, **not complete strict 2-category prover** |
| **Certified span coherence (v0.4)** | `src/hypercat/higher/coherence.py`; `examples/hcds_v04/coherence_demo.py` | All ordered binary bracketings, canonical apex-map transport, typed associator paths, replayable JSON certificates, tamper rejection, both pentagon routes, nontrivial associator naturality | **Finite span associativity only**; no unit proof-term grammar, general bicategory solver, or 3-cell syntax |
| Bicategory of spans | `src/hypercat/higher/bicategory.py` | Fiber products preserve duplicate witnesses; apex-map leg preservation, invertible associator/unitor, triangle and pentagon | A **single concrete bicategory**, not generic weak categories |
| Exact equality certificates | `src/hypercat/diagram/certificates.py` + enhanced checker | JSON round trip, independent verification, tamper detection, stale revision invalidation | Literal equality in an explicit finite category; **no arbitrary 2-cell** |
| Proof-relevant rewriting | `src/hypercat/higher/finite/ncat.py` + `examples/hcds_v02/rewrites.py` | Bounded word reductions and position-sensitive independent traces | Not a general weak n-category; declared 3-cells only |
| Globular and simplicial boundaries | `src/hypercat/higher/finite/globular.py`, `nsset.py` | Reject invalid sources/targets and broken simplicial identities | Validates finite truncation only |
| Strict nerve through dim 3 | `src/hypercat/higher/finite/nerve.py` | Total faces and degeneracies; simplicial identities on finite strict categories | No general quasi-category recognition |
| Lax 2-skeleton | `src/hypercat/higher/finite/duskin.py` | Correct 1- and 2-simplex boundaries and degeneracies | **Not** a full Duskin nerve |
| Operadic tree substitution | `examples/hcds_v02/trees.py` | Formal variable grafting and associativity on independent oracle | `algebraic/operad.py` is not yet a complete operadic computation engine |
| Groupoid homotopy pullback | `examples/hcds_v02/homotopy_pullback.py` | One strict component vs `|G|` iso-comma components in the terminal-to-`BG` case | Educational finite groupoid calculation only |
| Empirical model commutation | `src/hypercat/ml/transcat.py` | Finite ε test, sample digest, error bound, reject empty sample | **Not** a categorical natural transformation proof |

## Proof obligations not yet discharged

- A **generic** bicategory/2-category typed term language extending the newly implemented finite-span associator proof language, including unit moves and controlled 3-cell syntax.
- A complete verified finite-2-category checker that proves the interchange law globally rather than checking selected registered composites.
- Full 3-dimensional coherence of a Duskin nerve or inner-horn solver for arbitrary quasicategories.
- Natural transformation components and naturality squares for ML endofunctors.
- End-to-end Hyper-Transformer/ArchCat certificates or learned transformation architectures.

The ActionList remains a *roadmap*; passing 58 local tests does not satisfy all of its published acceptance criteria.
