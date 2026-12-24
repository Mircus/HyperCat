<p align="center">
  <img src="./HyperCat_logo.png" alt="HyperCat Logo" width="450"/>
</p>

# 🐾 HyperCat

> **A Python library for representing, manipulating and verifying hyperdata.**

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## HyperCat v0.6 research preview

**[Read the 69-page book](docs/higher_categories_as_data_structures/HyperCat_Book_Preview.pdf)** · [New chapter only](docs/higher_categories_as_data_structures/Hyperdata.pdf) · [Square notebook](examples/hyperdata_v06/square.ipynb)

The second-edition preview of *Higher Categories as Data Structures* preserves the 61-page v0.4 edition. The new chapter starts on PDF page 62 and runs through page 69.

- **Geometric queries.** `match(P, X)` enumerates natural transformations of finite presheaves. Matches preserve shapes and restrictions and can identify cells.
- **Extensions.** `extend(D, P, X, b, along=i)` finds maps from P to X whose composite with i equals b. It searches existing cells.
- **Cubical data.** `cube_shapes(n)` supports ordered cubes through dimension three with faces and degeneracies.
- **[HyperDen](src/hypercat/hyperden.py).** Store validated snapshots in SQLite and retrieve comparison witnesses through an index of faces.

### Run the new examples

From the repository root with Python 3.12 in a virtual environment, run

```sh
python -m pip install -e .
python -m examples.hyperdata_v06.lab
python -m examples.hyperdata_v06.benchmark
python -m pytest -q
```

The lab reopens two archive revisions and compares their witnesses. It then finds zero fillers for the prescribed boundary in the rim and one in the full square. The [benchmark](examples/hyperdata_v06/benchmark.py) compares a single ordered-pair lookup with two specialized indexes. The [sample timings](docs/HyperDen_timings.csv) exclude index construction.

The v0.6 label identifies a research preview. The Python package metadata remains at 0.1.0.

## 🧭 HyperCat: higher categories as computational data structures

**HyperCat is a library for hyperdata, not an encyclopedia of higher category theory.** Hyperdata is information with explicitly typed higher-dimensional relationships, branching composition, incidence, and checkable transformations. Different data geometries are valuable for different tasks: categorical paths for sequential histories, globular cells for higher comparisons, simplicial cells for multiway incidence, and operadic trees for many-to-one assembly and substitution.

HyperCat provides application-independent primitives. Coherentia is a planned downstream research workhorse for decision, process and architectural coherence; its domain semantics, constraints and repair strategies belong outside HyperCat. We will develop additional mathematical structures when their computational value is demonstrated, not merely to broaden a list of mathematical names.

### The v0.5 hyperdata foundation

- `hypercat.hyperdata`: checked finite shape categories and finite presheaves, stable cell IDs, immutable JSON payloads, typed restrictions, queries, cofaces, restriction-closed extraction and validated JSON interchange.
- Globular and truncated simplex shape categories; retain the earlier finite globular/simplicial tools and category nerves.
- Colored nonsymmetric free operads on finite signatures and finite table operads with checked units and substitution laws; typed planar trees, grafting, subtree extraction, treewise operadic nerve decorations, explicit unit insertion, inner-edge contraction in finite table operads. These are the first operadic hyperdata primitives, not a full dendroidal or opetopic theory.
- Directed typed histories and bounded rewriting, with replayable certificates and explicit valid/invalid/unknown/stale statuses.
- Preserve the finite-span bicategory and proof-producing reassociation calculus; index the witness join without changing its ordered output.
- Tighten finite functor, naturality, universal property and strict 2-category checks. Legacy placeholders remain available at their old explicit import paths for migration, but unsupported verification raises rather than fabricating success.

```python
from hypercat.hyperdata import FreeOperad, Operation, OperadicTreeSet

p = FreeOperad(['input', 'component', 'assembly'], [
    Operation('assemble', ('input', 'component'), 'assembly'),
    Operation('build', ('input', 'input'), 'component'),
])
data = OperadicTreeSet(p)
data.add('outer', p.corolla('assemble'))
data.add('inner', p.corolla('build'))
result = data.graft('assembled', 'outer', 1, 'inner')
assert result.inputs == ('input', 'input', 'input')
assert result.color == 'assembly'
```

See [the v0.5 scope and migration notes](docs/HYPERDATA_V05.md) for the stable/legacy boundary, limitations and test commands. The earlier HCDS v0.4 verified results and research materials remain part of the project. Its 58-test historical baseline is not a claim that all current or legacy modules are verified.

## 🌌 A new chapter: Higher Categories as Data Structures

HyperCat began as a broad, exploratory Python toolkit for **computational category theory**: categories, functors, natural transformations, diagrams, operads, and higher-categorical constructions. **That original purpose remains.** Its recent work adds a more focused research question:

> **Can the evidence that two computations agree become a typed, composable, independently checkable data object?**

Ordinary data structures record objects and relations; categories also record composition. Higher categories invite us to retain *transformations between transformations* and, eventually, the coherence relating alternative proofs. In this sense, **coherence itself becomes computational data**.

| Dimension | Mathematical structure | Possible computational reading¹ |
| --- | --- | --- |
| **0-cell** | Object | Type, schema, state space |
| **1-cell** | Morphism | Computation, conversion, process |
| **2-cell** | Morphism between parallel 1-cells | Adaptation, proof, witness of compatibility |
| **3-cell** | Comparison of parallel 2-cells | Coherence between two proofs or transformations |

¹ These are *model-dependent examples*, not universal semantics: a cell in `Cat`, a rewriting system, or the bicategory of spans has a different precise meaning.

This is the research program of **[Higher Categories as Data Structures](docs/higher_categories_as_data_structures/HyperCat_Book_Preview.pdf)** (*Higher Mathematics for the Impatient*, Mirco A. Mannucci, HoloMathics, LLC). The booklet and the repository are intended to evolve together: **the book explains the mathematics; the code tests what can actually be computed and certified.**

The v0.4 achievement is concrete and deliberately bounded: a **proof-producing associator calculus for finite-set spans**, not a universal higher-category solver. It extends rather than replaces HyperCat's earlier categorical library and educational examples.

---

## ✨ Historical feature inventory (not a stable-API guarantee)

- 📦 **Core Structures**: Objects, morphisms, categories with explicitly defined composition tables and finite law validation
- 🔄 **Functors**: Map between categories while preserving structure
- 🌀 **Natural Transformations**: Morphisms between functors with naturality checking
- 2️⃣ **Higher Categories**: a checked strict 2-category presentation, a concrete finite-span bicategory, and finite/truncated simplicial constructions (other broad wrappers are experimental)
- 🧮 **Advanced Constructions**: Monoidal, braided, enriched categories, and toposes
- 🔧 **Algebraic Structures**: Operads and algebras
- 📊 **Diagram Tools**: Automated commutativity checking
- 🏗️ **Standard Categories**: Pre-built categories (terminal, initial, discrete, etc.)

---

## 🧠 Original research motivation

**HyperCat** brings the mathematical elegance of category theory to Python, designed for:

- 📐 Research in pure and applied category theory  
- 🧮 Computational modeling of categorical structures  
- 🧠 Algebraic topology and homotopy theory
- 🤖 Categorical foundations for functional programming and type theory
- 🔬 Mathematical foundations for machine learning and AI systems

---

## 🛠️ Installation

### From Source (Recommended)

```bash
git clone https://github.com/Mircus/HyperCat.git

cd HyperCat
pip install -e .
```

### Requirements

- Python 3.8 or higher
- Dependencies: `networkx`, `matplotlib`, `jupyter`, `pytest`


### Verified finite-span coherence (HCDS v0.4)

A typed, replayable kernel for associativity **in the bicategory of finite spans**,
not arbitrary bicategories. It preserves concrete join witnesses under
rebracketing, emits JSON proof objects, and rejects a forged witness map even
if its endpoint legs still commute.

```bash
python -m examples.hcds_v04.coherence_demo --output proof.json
python -m pytest -q tests/test_coherence_v04.py
```

Python:

```python
from hypercat.higher.coherence import certify_reassociation, right_comb, all_bracketings
from examples.hcds_v04.coherence_demo import example_spans

chain = example_spans()
proof = certify_reassociation(chain, all_bracketings(5)[-1], right_comb(5))
assert proof.verify(chain) and len(proof.pairs) == 33
```

See [the book and scope notes](docs/higher_categories_as_data_structures/README.md)
for the historical 61-page edition.

### What the v0.4 certificate actually proves

A finite span `A ← S → B` retains its *individual witness records* in `S`. A chain of spans may be composed by pullback; its different binary bracketings generate different nested witness labels, though those composites are canonically isomorphic as spans. The new `hypercat.higher.coherence` module:

- generates and validates ordered binary bracketings and local associator/inverse-associator moves;
- records a *route* of moves (the **proof history**) and an explicit map between source and target witnesses;
- serializes a certificate as JSON and replays it against the original chain;
- checks both its typed boundaries and the induced canonical witness correspondence; and
- detects forged witness mappings, even when endpoint legs alone would not reveal the substitution.

The familiar four-span pentagon has two distinct routes of reassociation; the verified finite-span model checks that both induce the **same canonical witness map**. The five-span demonstration has **14 bracketings** and **33 complete witness sequences**.

```python
from hypercat.higher.coherence import ReassociationCertificate, certify_reassociation, right_comb, all_bracketings
from examples.hcds_v04.coherence_demo import example_spans

spans = example_spans()
certificate = certify_reassociation(spans, all_bracketings(5)[-1], right_comb(5))
replayed = ReassociationCertificate.from_json(certificate.to_json())
assert replayed.verify(spans)
assert len(replayed.pairs) == 33
```

**Scope, not hype:** this is an exact finite-span isomorphism certificate. Its input digest checks *data consistency*, not cryptographic authorship. Distinct proof histories are recorded, but there are not yet first-class **3-cells** between those histories. Finite-sample ML compatibility checks are a separate, empirical notion; they are not proofs of naturality or model equivalence.

---

## 📚 Quick Start

### Basic Usage

```python
import hypercat
from hypercat import Category, Object, Morphism, Functor

# Create a category
cat = Category("Sets")

# Add objects
A = Object("A")
B = Object("B")
cat.add_object(A)
cat.add_object(B)

# Add morphisms
f = Morphism("f", A, B)
cat.add_morphism(f)

# Compose morphisms
g = Morphism("g", B, A)
cat.add_morphism(g)
h = Morphism("g_after_f", A, A)
cat.add_morphism(h)
cat.set_composition(f, g, h)  # explicit table entry: g after f
assert cat.compose(f, g) == h

print(f"Composed morphism: {h}")
```

### Functors

```python
# Create another category
cat2 = Category("Groups")
cat2.add_object(A)
cat2.add_object(B)
cat2.add_morphism(f)

# Create a functor
F = Functor("F", cat, cat2)
F.map_object(A, A)
F.map_object(B, B)
F.map_morphism(f, f)

# Check functor laws
print(f"Preserves composition: {F.is_functor()}")
```

### Natural Transformations

```python
from hypercat import NaturalTransformation

# Create two functors F, G: cat → cat2
G = Functor("G", cat, cat2)
# ... set up G's mappings ...

# Create natural transformation η: F ⇒ G
eta = NaturalTransformation("η", F, G)
# ... set up components ...

# Verify naturality
print(f"Is natural: {eta.is_natural()}")
```

### Standard Categories

```python
from hypercat import StandardCategories

# Pre-built categories
terminal = StandardCategories.terminal_category()  # Single object, single morphism
initial = StandardCategories.initial_category()    # Empty category
discrete = StandardCategories.discrete_category(["X", "Y", "Z"])  # Only identity morphisms
```

---

## 📖 Documentation

### Interactive Examples

Start with our interactive Jupyter notebooks in the `examples/` directory:

- **[00_quickstart.ipynb](examples/00_quickstart.ipynb)**: Complete introduction to HyperCat
- **[HyperCatDemo.ipynb](examples/HyperCatDemo.ipynb)**: Advanced features demonstration
- **[hypercat_algebraic_topology_demo.ipynb](examples/hypercat_algebraic_topology_demo.ipynb)**: Algebraic topology applications
- **[HCDS v0.4](docs/higher_categories_as_data_structures/README.md)**: Proof-producing coherence certificates, book, and tests

### Module Structure

```
hypercat/
├── core/           # Core classes: Category, Object, Morphism, Functor
├── categories/     # Specialized categories: Monoidal, Braided, Enriched, Topos
├── higher/         # Higher categories: 2-categories, ∞-categories
├── diagram/        # Diagram and commutativity checking tools
└── algebraic/      # Operads and algebraic structures
```

### Key Classes

- **`Category`**: The fundamental structure with objects and morphisms
- **`Functor`**: Structure-preserving mappings between categories
- **`NaturalTransformation`**: Morphisms between functors
- **`TwoCategory`**: Registered 2-cells and checked composition boundaries (finite table, not a general 2-category solver)
- **`MonoidalCategory`**: Categories with tensor products
- **`Topos`**: legacy descriptor; not a verified topos implementation

## 🧭 Architecture and verification boundaries

The original category-theory API remains central. The newer kernels add typed, replayable constructions where the mathematical semantics can be made precise.

| Area | Shipped and testable in v0.4 | What is **not** yet claimed |
| --- | --- | --- |
| **Core categories** (`src/hypercat/core/`) | Explicit finite composition tables, hom-sets, category-law validation, typed paths | General automatic completion of partial category data |
| **Strict 2-category fragment** (`higher/twocategory.py`) | Registered 2-cells and checked horizontal/vertical boundaries | Arbitrary 2-cell proof search |
| **Finite-span bicategory** (`higher/bicategory.py`) | Witness-preserving pullbacks, span maps, associators, unitors, pentagon/triangle checks | A generic bicategory implementation |
| **Coherence** (`higher/coherence.py`) | Binary bracketings, associator routes, canonical span maps, JSON proof replay | A unit-move proof language, native 3-cells, or general weak higher-category coherence |
| **Diagrams** (`diagram/`) | Finite path-composite equalities and re-verifiable certificates | Producing arbitrary 2-cells between different 1-cells |
| **Simplicial tools** (`higher/finite/`) | Truncated simplicial identities and the finite strict-category nerve through dimension 3 | General quasi-category recognition or full higher nerves |
| **ML experiments** (`ml/`) | Sample-scoped numerical commutation checks | Proofs of categorical naturality or neural-model equivalence |
| **Other legacy modules** | Functors, natural transformations, monoidal/enriched and algebraic experiments | Uniform maturity or mathematical completeness for every named construction |

See **[verified implementation scope](docs/HYPERCAT_STATUS.md)** and **[the v0.4 book-to-code guide](docs/higher_categories_as_data_structures/README.md)** for definitions, limitations, and runnable experiments. The archived edition is available here: **[Higher Categories as Data Structures, v0.4 (PDF)](docs/higher_categories_as_data_structures/Higher_Categories_as_Data_Structures_v0.4.pdf)**.

A useful distinction is between the Python package version (`hypercat 0.1.0` in the current package metadata) and the **HCDS v0.4 research milestone**. The latter names the verified coherence work and the accompanying booklet; it is not a new PyPI release number.

---

## 🧪 Testing

Run the test suite:

```bash
pytest
```

## 🧬 From mathematical certificates to Hyper-Transformers

One possible downstream application is **proof-aware model transformation**. When models undergo pruning, quantization, adapter insertion, or changes of representation, different transformation paths may be compared. Some comparisons are *exact*; others are only *approximately compatible under a specified metric, dataset, and tolerance*. The evidence must say which claim is being made.

The **Hyper-Transformer** direction explores architecture-level transformations and evidence-bearing comparisons, but **v0.4 does not certify neural-network equivalence**. Its finite-span results are a rigorous mathematical laboratory for the more general idea. HyperCat focuses on mathematical structures, transformations, and certificates; agent or pipeline orchestration belongs outside this repository (notably in the separate LambdaCat program).

The next mathematical frontier is a **typed pasting language** with unit moves and interchange, followed by explicit **3-cell objects** that relate different proof histories, and more compact symbolic certificates. These are **research goals**, not already shipped features.

---

## 🔭 Roadmap

See [ROADMAP.md](./ROADMAP.md) for planned features:

- Universal properties and (co)limits
- Kan extensions
- Model categories
- Higher topos theory
- Categorical logic
- Integration with proof assistants

---

## 🔭 What's Next?

Check out our [ROADMAP.md](./ROADMAP.md) for upcoming features, including:

- (Co)limits and universal constructions
- Functorial logic and transformation categories


---

## 🤝 Contribute

We welcome contributions! See [CONTRIBUTING.md](./CONTRIBUTING.md) for how to get started.

---

## 🧵 Motto

<p align="center">
  <em>"The fabric of higher structures"</em>
</p>
