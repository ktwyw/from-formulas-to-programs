<div align="center">

# From Formulas to Programs

**How engineers compute in Python, Fortran, C, MATLAB and more — a book for first-year engineering
students, with every example program provided as a file and verified against automated checks.**

[![Book: 227 pages](https://img.shields.io/badge/book-227%20pages-blue.svg)](From_Formulas_to_Programs.pdf)
[![Programs: 86 files](https://img.shields.io/badge/programs-86%20files-brightgreen.svg)](code)
[![CI](https://github.com/ktwyw/from-formulas-to-programs/actions/workflows/ci.yml/badge.svg)](https://github.com/ktwyw/from-formulas-to-programs/actions/workflows/ci.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-green.svg)](LICENSE)
[![Text: CC BY 4.0](https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey.svg)](DATA_LICENSE.md)

<img src="docs/images/skydiver_euler.gif" width="820" alt="Falling skydiver ODE solved by the explicit Euler method as the time step refines from 4 s down to 0.0625 s alongside first-order O(dt) convergence against exact v_t tanh(g t / v_t)">

*The running example in motion (Chapters 3–14): solving $m\,dv/dt = mg - cv^2$ for a falling skydiver across all 13 languages of the book. As the explicit Euler time step refines from $\Delta t = 4\text{ s}$ through the book's default $0.5\text{ s}$ down to $0.0625\text{ s}$, the piecewise trajectory snaps onto $v_\mathrm{t}\tanh(gt/v_\mathrm{t})$ and the maximum speed error drops linearly with $\Delta t$ (`tools/make_animations.py`).*

</div>

You learn to program in one language and then meet many others: a solver written in Fortran, a
MATLAB script from a colleague, a controller programmed in Structured Text, a dashboard in
JavaScript. This book is a map of that landscape for engineering students. It is the reading
material for **ENG 101 Programming for Engineers** at Nazarbayev University, where the main language
is Python. Each chapter introduces one language: where it came from, what engineers use it for, how
to write and run a first program, and what it is good and bad at. The same small problem, a falling
skydiver with air drag solved by the Euler method, is programmed in every language, so the
languages can be compared line by line.

## Start in 60 seconds

```bash
git clone https://github.com/ktwyw/from-formulas-to-programs.git
cd from-formulas-to-programs
pip install -r requirements.txt
cd code/python && python3 drag.py && pytest
```

Or open the 227-page book directly at [`From_Formulas_to_Programs.pdf`](From_Formulas_to_Programs.pdf),
or browse the executed companion notebook
[`notebooks/running_example.ipynb`](notebooks/running_example.ipynb) right here on GitHub.

## Why this book?

- **One problem, many languages.** The falling-skydiver calculation appears in Python, Fortran, C,
  C++, C#, Java, JavaScript, MATLAB, the Wolfram Language, R, Julia, Rust and Go.
- **Every complete printed program is a file.** Complete programs live in [`code/`](code), one
  folder per language, and every file-titled listing in the book is included directly from `code/`
  when the PDF is built.
- **Written for beginners.** No knowledge beyond the first weeks of a Python course is assumed.
  Each chapter opens with a question and its learning outcomes, and ends with exercises and
  selected self-check answers across all 16 chapters.
- **Honest about what was tested.** See [What the checks show](#what-the-checks-show) and
  [Scope and limitations](#scope-and-limitations).

## What the checks show

The script [`tools/check_examples.py`](tools/check_examples.py) runs in both **student mode**
(skipping uninstalled languages) and **release/CI mode** (`--release` or `--require`, failing if
any required toolchain is missing). Regression and edge-case tests live in
[`tests/test_regressions.py`](tests/test_regressions.py), and GitHub Actions
([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs all free compilers, interpreters,
unit tests, notebook execution and zero-warning LaTeX builds on every push.

| Check | Result |
|---|---|
| Euler table for the skydiver in all 13 chapters (Python, Fortran, C, C++, C#, Java, JavaScript, Octave, Wolfram, R, Julia, Rust, Go) | all 11 numeric rows agree at printed precision (Fortran prints uppercase `E` in the error column) |
| Speed after 10 s with SciPy's adaptive solver | 52.749607 m/s; exact 52.749607 m/s |
| Newton's method for $x^3 - 2x - 5 = 0$ in all 13 languages of Chapter 15 | 2.094551481542327 after 5 iterations (C# under Mono prints the last digits as `330`) |
| Trapezoidal rule for $\int_0^\pi \sin x\,dx$, $n = 100$ | exact discrete sum $T_{100} = (\pi/100)\cot(\pi/200) = 1.999835503887443507\ldots$ rounds to **`1.999835503887444`**; R and Wolfram print `…443` due to sample-rounding vs. summation cancellation (Chapter 15 explains why) |
| Automated checker inventory (`tools/check_examples.py`, 64 cases) | **56** exact `.out` comparisons, **8** validated/invariant checks (`numpy_speed.py`, `pointers.c`, `lj_md.py`, `wolfram/drag.wl`, `plot_drag.py`, `test_drag.py`, `drag.html`, `running_example.ipynb`) covering **65** of the **86** files under `code/`; the remaining **21** files are the **13** timing sources in `code/bench/` (documented in [`code/bench/README.md`](code/bench/README.md)) and **8** hand-checked specialist fragments in `code/others/` |

## Computing in motion

<p align="center">
<img src="docs/images/lj_molecular_dynamics.gif" width="820" alt="2D Lennard-Jones molecular dynamics simulation of 25 particles coloured by speed alongside kinetic, potential, and conserved total energy">
</p>

*Chapter 3 in motion ([`code/python/lj_md.py`](code/python/lj_md.py)): 25 Lennard-Jones particles in a 2D periodic box integrated over 2,000 velocity-Verlet steps ($\Delta t = 0.005$) in 50 lines of vectorised NumPy. Particles are coloured by instantaneous speed $|{\mathbf v}_i|$ while kinetic energy $K$ and potential energy $U$ trade back and forth around a flat, conserved total energy $E = K + U \approx 0.626$ (`tools/make_animations.py`).*

<p align="center">
<img src="docs/images/rosetta_newton_trap.gif" width="820" alt="Chapter 15 Rosetta Stone numerical tasks: Newton's method converging quadratically to the cubic root alongside composite trapezoidal panels refining the integral of sin(x) from 0 to pi">
</p>

*Chapter 15 in motion ([`code/rosetta/`](code/rosetta)): the two core numerical tasks implemented side by side in all 13 languages. Left: Newton's method on $x^3 - 2x - 5 = 0$ reaches machine precision ($|x_5 - x^*| < 10^{-15}$) in five iterations. Right: refining the composite trapezoidal rule from $n = 2$ to $n = 100$ panels shrinks the discretisation error $|T_n - 2|$ quadratically to $1.64 \times 10^{-4}$ (`tools/make_animations.py`).*

## Gallery

| | |
|---|---|
| <img src="docs/images/cover.png" width="360" alt="Cover of From Formulas to Programs: title, one Euler step in six languages, and the falling-skydiver speed curve"> | <img src="docs/images/sample_page.png" width="360" alt="Chapter 3 opener page: title, guiding question, Python fact sheet, and learning outcomes"> |
| Book cover ([`From_Formulas_to_Programs.pdf`](From_Formulas_to_Programs.pdf), 227 pages) | Sample chapter opener (Chapter 3: Python) |
| <img src="docs/images/drag_euler.png" width="400" alt="Speed of a falling skydiver against time: exact solution, Euler method with dt = 0.5 s, and terminal velocity"> | <img src="docs/images/benchmark.png" width="400" alt="Bar chart of run times of the same numerical loop across fourteen language variants on a logarithmic axis"> |
| Running example: Euler ($\Delta t = 0.5\text{ s}$) vs. exact solution | Chapter 15: 14-variant timing benchmark (log scale) |

## Installation and verification

Nothing needs to be installed to read the book. To run the Python programs, unit tests, animations and notebook:

```bash
pip install -r requirements.txt     # NumPy, SciPy, Matplotlib, pandas, SymPy, JupyterLab, pytest
pytest tests/                       # repository physics, numerical & multi-language edge-case tests
python3 tools/check_examples.py     # student mode: re-runs installed languages, skips missing ones
```

See [`ENVIRONMENT.md`](ENVIRONMENT.md) for the recorded verification environment and release-mode
commands, and "Installing and Running the Languages" at the back of the book for free compilers and
interpreters for all other languages.

## What's inside

| Chapter | Topic |
|---|---|
| 1–2 | What a programming language is; how code runs; how numbers are stored |
| 3 | Python, the main language of the course, including NumPy, Matplotlib, SciPy, pandas and `pytest` |
| 4–8 | Fortran, C, C++, C# and Java |
| 9 | JavaScript and TypeScript |
| 10–13 | MATLAB and GNU Octave, the Wolfram Language, R and Julia |
| 14 | Rust, Go, SQL, Bash, Excel and VBA, PLC languages (IEC 61131-3:2025), VHDL and Verilog, Modelica, G-code and others |
| 15 | A Rosetta Stone: three numerical tasks in thirteen languages, Gaussian elimination, and a speed comparison |
| 16 | Choosing a language; version control, testing, documentation, AI assistants, licences |
| Epilogue | The past and future of the languages of engineering |
| Back matter | Installation guide, Python quick reference, numerical functions across languages, glossary, answers to selected exercises, index |

## The `code` folder

| Folder | Contents |
|---|---|
| `python/` | 13 programs: the running example, `drag_lib.py` + `test_drag.py`, `gauss_solve.py`, Newton's method, a class for pipes, file reading, NumPy, SciPy and pandas examples, a small molecular dynamics simulation, and the plotting script |
| `fortran/`, `c/`, `cpp/`, `csharp/`, `java/`, `javascript/`, `matlab/`, `r/` | the running example and the other programs of each language chapter |
| `julia/`, `wolfram/` | the programs of Chapters 13 and 11 (verified in Julia 1.13 and Mathematica / WolframScript 1.14) |
| `rust/`, `go/`, `sql/`, `bash/` | the verified examples of Chapter 14 |
| `others/` | 8 hand-checked specialist fragments: VBA, Structured Text, Verilog, VHDL, Modelica, G-code, Arduino, TypeScript |
| `rosetta/` | the three tasks of Chapter 15 in thirteen languages, with input validation and `yield.txt` |
| `bench/` | the 13 timing sources behind the 14 bars of Figure 15.1, with `times.txt` and `README.md` |
| `data/` | two small data files with invented teaching values |

Each `name.out` file is the stored output of the program beside it.

## Repository layout

```
From_Formulas_to_Programs.pdf   the book (227 pages; rebuilt via latexmk -pdf main.tex / CI)
main.tex, metadata.tex,         LaTeX source of the book
booksetup.tex, codebook.tex,      (compile with: latexmk -pdf main.tex,
frontmatter/, chapters/,           or open in Overleaf with main.tex and pdfLaTeX)
backmatter/, figures/
code/                           all 86 example programs, their outputs and data
notebooks/                      an executed companion notebook for the running example
tools/check_examples.py         re-runs the examples, unit tests and notebook checks
tools/make_animations.py        regenerates the three README physics & numerical GIFs
tests/test_regressions.py       physics, numerical, edge-case, GIF and checker regression suite
.github/workflows/ci.yml        multi-toolchain verification and automated TeX Live book build
docs/images/                    animated GIFs, cover, sample page and figures used in this README
ENVIRONMENT.md                  dated verification environment and commands
ERRATA.md, CHANGELOG.md         corrections and version history
```

Every numbered listing carrying a file name in its title bar is included directly from `code/` when
compiling the PDF so those listings cannot drift from the distributed files; unlabelled code boxes
in prose are short illustrative snippets.

## Suggested references

Each language chapter ends with a short "Further reading" list of free tutorials and standard
textbooks for that language.

## Companion books

- [engtransport](https://github.com/ktwyw/engtransport): transport phenomena with Python.
- [engcfd](https://github.com/ktwyw/engcfd): computational fluid dynamics from scratch in Python.
- [engsim](https://github.com/ktwyw/engsim): molecular and stochastic simulations in Python.
- [sheet-die-design](https://github.com/ktwyw/sheet-die-design): polymer sheet-die flow and thermal design.
- [melt-printing](https://github.com/ktwyw/melt-printing): physics and modelling of polymer melt extrusion 3D printing.
- [onsager-variational-methods](https://github.com/ktwyw/onsager-variational-methods): variational methods in soft matter.
- [math-perturbation-methods](https://github.com/ktwyw/math-perturbation-methods): perturbation methods for differential equations.
- [math-asymptotic-methods](https://github.com/ktwyw/math-asymptotic-methods): asymptotic expansions of integrals and sums.
- [error-analysis](https://github.com/ktwyw/error-analysis): evaluating, propagating and reporting uncertainty.

## Scope and limitations

- The book is an overview. It does not replace a course or a textbook in any of the languages.
- All 65 runnable example programs, unit tests and the notebook are verified automatically via
  `tools/check_examples.py` and `pytest`. The 8 specialist fragments in `code/others/` (VBA,
  Structured Text, Verilog, VHDL, Modelica, G-code, Arduino, TypeScript) were checked by hand and
  are not executed by the checker. Please report any error.
- MATLAB examples were run in GNU Octave 8.4 and C# examples with Mono 6.8 (see the back-matter
  guide for .NET 8 and .NET 10 commands). Their formatting in commercial MATLAB or modern .NET may
  differ slightly.
- The speed comparison of Chapter 15 was measured once on one Xeon server (best of three runs;
  individual repetitions were not archived; see `code/bench/README.md`).
- The popularity table of Chapter 1 is a snapshot of the TIOBE index for November 2026.
- Parameter values and data files are assumed or invented for teaching; no experimental data are
  included.
- Version numbers, product names and book editions were correct to the author's knowledge in
  December 2026 and will age.
- The part of the Epilogue that looks ahead is opinion.
- The book was prepared with AI assistance in drafting, programming and typesetting. The author
  reviewed it and is responsible for its content.

## Roadmap

- **Part I–III (Chapters 1–16, Epilogue, Reference Guides & Answers):** complete (v1.0.2).
- **Ongoing:** corrections and classroom feedback from ENG 101; full tagged-PDF accessibility
  evaluation in future TeX Live releases.

## Author

**Yanwei Wang**, Department of Chemical and Materials Engineering, School of Engineering, Nazarbayev
University, Astana, Kazakhstan · [yanwei.wang@nu.edu.kz](mailto:yanwei.wang@nu.edu.kz) ·
ORCID [0000-0002-8488-9833](https://orcid.org/0000-0002-8488-9833) ·
[GitHub @ktwyw](https://github.com/ktwyw)

## Citing

If you use this book or its code, please cite it using [`CITATION.cff`](CITATION.cff) or the
BibTeX entry below:

```bibtex
@book{wang2026formulas,
  author    = {Wang, Yanwei},
  title     = {From Formulas to Programs: How Engineers Compute in Python, Fortran, C, MATLAB and More},
  year      = {2026},
  version   = {1.0.2},
  publisher = {Nazarbayev University, School of Engineering},
  url       = {https://github.com/ktwyw/from-formulas-to-programs}
}
```

## License

- **Code** (`code/`, `tools/`, `tests/`, `figures/plot_benchmark.py`, and notebook code cells):
  [MIT License](LICENSE).
- **Text, figures, book PDF, and notebook outputs** (including LaTeX sources and `From_Formulas_to_Programs.pdf`):
  [CC BY 4.0](DATA_LICENSE.md).
