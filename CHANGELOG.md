# Changelog

## 1.0.2 (9 December 2026)

Maintenance and verification release addressing all 46 findings from the independent v1.0.1 audit
plus 10 additional cross-platform and multi-toolchain findings.

- **Missing test files & dependencies:** Added `code/python/drag_lib.py`, `code/python/test_drag.py`,
  `code/python/gauss_solve.py` (+ `.out`), `pytest` in `requirements.txt`, `ENVIRONMENT.md`, and
  `code/bench/README.md`.
- **Engineering & numerical accuracy:**
  - Corrected Chapter 15 Section 15.4, `README.md`, and `ERRATA.md` to identify `1.999835503887444`
    (from exact $T_{100} = (\pi/100)\cot(\pi/200) = 1.999835503887443507\ldots$) as the correctly
    rounded discrete trapezoidal value.
  - Corrected Chapter 8 Exercise 8.3 to model interior convection and radiation in parallel
    ($1/[A(h_c + h_r)]$, $134.31\unit{W}$ vs. $132.38\unit{W}$ at $\varepsilon = 0$).
  - Qualified the Chapter 12 `tensile.R` linear regression interpretation ($R^2 \approx 0.0004$,
    synthetic data).
  - Updated `code/python/pipe_flow.py` and `code/others/friction_and_drag.bas` to return zero
    pressure drop at $Q = 0$, interpolate smoothly with a warning across $2300 \le \mathrm{Re} <
    4000$, and include a laminar check.
  - Fixed `code/python/numpy_speed.py` (`x.tolist()` built-in Python floats), `code/python/lj_md.py`
    (stop after printing step 2,000 without an extra update), `code/python/drag.py` (step
    divisibility check), and `notebooks/running_example.ipynb` (exact endpoint stepping and 45 s
    horizon for the 1,000 m height crossing).
- **Multi-language robustness, ISO C11, WolframScript & locales:**
  - Replaced POSIX `M_PI` with ISO C11 `acos(-1.0)` in `code/rosetta/rosetta.c` and `code/bench/b.c`.
  - Wrapped `NumberForm`/`TableForm` in `ToString[..., OutputForm]` (`{Infinity, d}`) in
    `code/rosetta/rosetta.wl` and `code/wolfram/drag.wl` so `wolframscript -file` matches `.out`.
  - Hardened `code/c/readstats.c` and Rosetta readers (C, C++, Fortran, Go, JS, R, Julia, Python,
    Rust, Java, C#, MATLAB/Octave, Wolfram) against empty/singleton/malformed inputs and removed
    fixed 1,000-row limits (fixing C silent truncation and Fortran out-of-bounds crashes).
  - Added explicit locale invariance (`Locale.ROOT` in Java, `CultureInfo.InvariantCulture` in C#,
    explicit factor levels in `code/r/vectors.R`) and placed `public class Thermal` first in
    `code/java/Thermal.java` so `java Thermal.java` runs directly on OpenJDK 21.
  - Hardened `code/bash/run_cases.sh` (`mktemp`, per-sweep result count) and cleaned up dead code
    and relative paths in `figures/plot_benchmark.py`.
- **Verification harness, regression tests & CI:**
  - Upgraded `tools/check_examples.py` with `--release` / `--require` modes, cross-platform Windows
    support, tool identity verification, authoritative `code/rosetta/yield.txt` staging, per-case
    timeouts, invariant checks (`numpy_speed.py`, `pointers.c`, `lj_md.py`, `wolfram/drag.wl`), and
    coverage for Bash, `plot_drag.py`, `test_drag.py`, `drag.html`, and the notebook (64 cases).
  - Added `tests/test_regressions.py` and `.github/workflows/ci.yml` (multi-toolchain test matrix
    plus automated TeX Live book build).
- **Book prose, tables, answers & accessibility:**
  - Fixed terminal-speed REPL digits (`56.02856414365801`), six cover Euler coordinates, Ch. 1
    Julia broadcast (`T .+ 273.15`) and TIOBE Ex. 1.7, Ch. 2 tolerances/precision/exceptions,
    Ch. 5 C capacity/hosted notes, Ch. 9 JS `Number`/`BigInt`, Ch. 14 IEC 61131-3:2025, Ex. 14.3
    (`e` vs. `E`) and Ex. 14.6 (60 s horizon), Ch. 15 benchmark qualifications & Table 15.1, Ch. 16
    Git workflow, and back-matter C#/.NET guide & Table R2 edge cases.
  - Replaced inline duplicates of distributed files (`hello.py`, `drag_lib.py`, `test_drag.py`,
    `gauss_solve.py`, `sections.jl`, `drag.wl`, and all 8 `code/others/` files) with `\codefile`.
  - Added keyed self-check answers for Chapters 6, 7, 9, 13, and 14 (plus Answer 1.7 & 8.3) and a
    Chapter 3 first-pass study route.
  - Added `pdflang={en-GB}`, switched Table 15.1 and Table R2 to `pdflscape` upright landscape
    pages, and resolved `microtype` (`\DisableLigatures`) and `enumitem` build warnings.

## 1.0.1 (18 November 2026)

First version shared with students. It includes all corrections from the review of version 1.0.0; the full list is in `ERRATA.md`.

- Code set outside listings no longer shows font ligatures or curly quotes.
- All programs that read a data file now look in `../data/`.
- Safer order of tests in the Structured Text tank controller; `fixed = true` in the Modelica model.
- `rosetta.c`, `rosetta.m` and `rosetta.wl` now report non-convergence; `rosetta.wl` keeps trailing zeros.
- `drag.wl` prints its table when run as a script; both tolerances set in the Julia ODE example.
- Exercise 8.3 gives the constants to use; overlapping labels in Figure 1.3 separated.
- Reference-guide tables renumbered R1 and R2; Table R2 set as a landscape page so that it is readable.
- Answer 3.8 describes what actually happens with a large time step (the run ends in `nan`).
- Orientation note under the opening question of Chapters 4–14; a short reading path and a pointer to WSL for Windows users in "How to Use These Notes".
- Two-paragraph explanation of the broadcasting line in the molecular dynamics example (Section 3.17).
- Straight quotes restored in Table R2; curly quotes restored in the caption of the syntax table (Chapter 15).
- Subject index: common-noun entries in lower case.
- `drag.wl` run in Mathematica: output stored in `code/wolfram/drag.out` and printed in Section 11.7; it agrees with the other languages to the six digits shown.
- `drag.jl` run in Julia 1.13: output identical to Python's, stored in `code/julia/drag.out` and printed in Section 13.4.
- `rosetta.wl` now finds `yield.txt` in its own folder when run in a notebook, and stops with a message if it cannot; Section 15.4 explains why R and the Wolfram Language print …443 for the trapezoidal rule.
- `rosetta.wl` run in Mathematica after the fix; output stored in `code/rosetta/rosetta_wl.out`.
- `sections.jl` run in Julia 1.13; output stored in `code/julia/sections.out` and printed in Section 13.6.
- `rosetta.jl` run in Julia 1.13; output identical to Python's, stored in `code/rosetta/rosetta_jl.out`. Every complete program in the book has now been run.
- The book is now 216 pages (208 numbered); `code/` holds 51 stored outputs (46 in 1.0.0, plus the five Julia and Mathematica runs).

## 1.0.0 (18 November 2026)

Review copy, checked before release; it was not distributed to students.

- Book of 16 chapters, an epilogue, four reference guides and answers to selected exercises (212 pages).
- 83 program files under `code/`, with 46 stored outputs from real runs.
- `tools/check_examples.py` re-runs every example and compares it with the stored output.
- One executed companion notebook, `notebooks/running_example.ipynb`.
