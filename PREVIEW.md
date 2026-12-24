# HyperCat | v0.6 development preview 2

Local work based on Mircus/HyperCat commit caa3e5c13a0ca13440b7381cdae1e101450be2d7.
No upstream push or package version change. Run from this directory in Python 3.12.
The ZIP contains the complete source snapshot without Git metadata or caches.
For an existing checkout use only the patch at the ZIP root. Check it with
`git apply --check HyperCat.patch` before applying it with `git apply HyperCat.patch`.
The patch contains the LaTeX and assembly script. Generated PDFs are in the ZIP.

## Reproduce

Install development requirements with `python -m pip install -e .` in a fresh environment.
Use these commands from the root, or set PYTHONPATH to src if dependencies are present.

    python -m pytest -q
    python -m examples.hyperdata_v06.comparisons
    python -m examples.hyperdata_v05.demo
    python -m examples.hcds_v04.coherence_demo --output proof.json

The review example returns two records for f to g, one for g to h, zero for
g to f and zero for f to h. See docs/higher_categories_as_data_structures/Hyperdata.pdf.
Rebuild there with pdflatex Hyperdata.tex and python assemble_preview.py (requires pypdf).
The assembled PDF retains the original 61 pages and appends eight separately numbered pages.

## Findings

The upstream suite passed 79 tests with PYTHONPATH=src. The v0.4 proof demo
produced JSON and the v0.5 demo ran. The quickstart omitted both the target
composite and the image of the source composite. Both functor checks printed
False. The new notebook regression failed against that example. The corrected
cells pass both functor checks and verify naturality. The notebook was validated
with nbformat and run cell by cell with IPython. A separate Jupyter kernel run
could not complete in this environment. Other legacy notebooks remain unaudited.

The updated suite passes 98 tests. It includes exhaustive comparison with a
brute-force oracle for all 256 ordered pairs of directed graphs on two named
vertices with at most one edge per ordered pair, loops allowed. Additional cases
cover simplex endomorphisms, the Yoneda correspondence on truncated Delta up
to dimension one, malformed inputs, repeated faces, empty patterns and pins.
One warning from anyio concerns a future pytest API change.

## Extensions, cubes and HyperDen

    python -m examples.hyperdata_v06.lab
    python -m examples.hyperdata_v06.benchmark

See examples/hyperdata_v06/square.ipynb. The lab checks archive revisions and a cubical
boundary with zero versus one filler. The benchmark reports median microseconds
over 11 repeats. docs/HyperDen_timings.csv records one run. The graph and SQLite
indexes are specialized to a two-face query. The general matcher validates its
inputs on every call. Timings exclude index creation. See the book's last three pages.

match(P,X,fixed=...) enumerates possibly noninjective natural transformations.
extend(D,P,X,b,along=i) supports arbitrary finite maps on the same named shape
category. It tests structural compatibility, ignores payloads, and does not
generate new cells or check policy. Worst-case enumeration is exponential.
cube_shapes(n) supports dimensions 0 through 3 with faces and degeneracies.
HyperDen stores full validated snapshots and a SQLite index of restrictions.
comparisons() assumes standard globe arrow names. This is an experimental local
store without incremental updates, multiuser access controls or query planning.
The unchanged packaging version 0.1.0 is distinct from the research milestone.
