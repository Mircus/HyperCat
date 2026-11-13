# Higher Categories as Data Structures — reconciled with HyperCat (v0.4)

**Mirco A. Mannucci · HoloMathics, LLC · Higher Math for the Impatient**

This is an incremental research/teaching edition, not a second software library. Its source basis is the user-supplied `HyperCat-main.zip` audited for v0.3 and then modified in place for v0.4. No remote commit or live GitHub state is claimed.

## Book editions

| Edition | Contents | Reproducible sources |
| --- | --- | --- |
| 0.1 | Original October 2026 manuscript, 41 PDF pages | Only original PDF available; interior LaTeX was not supplied |
| 0.2 | First teaching extension, 52 pages | Cover and supplement TeX |
| 0.3 | Source-reconciled 53-page edition, finite spans, exact path certificates, truncated nerves | `HCDS_v03_cover.tex`, `HCDS_v03_supplement.tex`, archival PDF |
| **0.4** | **61-page research edition**: typed associator rotations, witness-string normal forms, a finite-span coherence theorem, pentagon as proof equality, naturality, certificate replay/tampering, complexity, six additional exercises and worked answers | **`HCDS_v04_cover.tex`, `HCDS_v04_supplement.tex`, `build_book.py`** |

The original 0.1 *interior pages* are retained without rewriting; the new cover and entire supplemental text are editable LaTeX. The cover and supplement have been compiled twice, assembled, and visually inspected. The original interior cannot be represented as editable text from the materials supplied.

## v0.4 code semantics

- `hypercat.higher.coherence.Rotation(address, direction)` — a typed local associator or inverse move on a binary bracketing tree.
- `all_bracketings(n)`, `right_comb(n)`, `normalizing_steps(T)` — enumerated Catalan trees and terminating positive-rotation normalization.
- `evaluate(spans, shape)` — concrete, witness-preserving nested fiber-product interpretation.
- `canonical_map(spans, start, finish)` — the bijective 2-cell preserving the **entire ordered tuple of atomic witnesses**, even when individual witness tags are themselves tuples.
- `certify_route(spans, start, steps)` — compile a specified path of reassociations, with endpoints and concrete apex map.
- `certify_reassociation(spans, start, finish)` — construct a path through the right-comb normal form.
- `ReassociationCertificate.from_json(payload).verify(spans)` — replay typed steps against supplied finite data; reject bad routes, altered witness mappings, wrong input, and malformed payloads.
- `check_associator_naturality(alpha, beta, gamma)` — compare both routes of the naturality square for span maps, including noninvertible ones.

Important: the correctness argument is a *finite-span* theorem. Neither equality of proof histories as higher cells nor arbitrary bicategory coherence nor unit insertion/elimination is implemented by this term language. A SHA-256 input digest is an integrity fingerprint, **not** a cryptographic signature. An explicit certificate grows with the number of full join witnesses.

## How to reproduce

From the top-level repository directory:

```bash
python -m pip install -e .
python -m pytest -q
python -m examples.hcds_v02.run_all
python -m examples.hcds_v04.coherence_demo --output proof.json
```

At this v0.4 archive state: **58 tests pass**, including the preexisting 42 and 16 new coherence tests. The example has 14 five-span bracketings, 33 compatible witness sequences, and two syntactically different pentagon routes with the same interpreted 2-cell.

To rebuild the PDF (requires `pdflatex` and Python package `pypdf`):

```bash
cd docs/higher_categories_as_data_structures
pdflatex -interaction=nonstopmode -halt-on-error HCDS_v04_cover.tex
pdflatex -interaction=nonstopmode -halt-on-error HCDS_v04_cover.tex
pdflatex -interaction=nonstopmode -halt-on-error HCDS_v04_supplement.tex
pdflatex -interaction=nonstopmode -halt-on-error HCDS_v04_supplement.tex
python build_book.py --version v0.4
```

**Research frontier:** next, extend the typed proof language with units, interchangers, controlled 3-cells or higher rewriting, and factored certificates that avoid explicit exponential witness enumeration. Do this *after* proving local typing and coherence for the chosen semantics.
