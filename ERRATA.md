# Errata and notes — *From Formulas to Programs*

**Author:** Yanwei Wang, Nazarbayev University

This file records corrections across releases of *From Formulas to Programs*. Thank you to
everyone who reviews the text and reports issues.

---

## Corrections included in version 1.0.2 (9 December 2026)

Following an independent technical audit of version 1.0.1, the following engineering, code,
verification, and editorial issues were resolved in the source files, examples, notebook, and
LaTeX manuscript:

### Critical (P1) corrections

- **Chapter 3, p. 53 (`drag_lib.py` & `test_drag.py`):** Added the missing importable module
  `code/python/drag_lib.py` and unit-test file `code/python/test_drag.py`, included both via
  `\codefile`, and added `pytest` to `requirements.txt` with explicit run instructions.
- **Chapter 15, Section 15.4 (trapezoidal last digit):** Corrected the accuracy interpretation in
  Chapter 15, `README.md`, and this errata file. The exact discrete trapezoidal sum
  $T_{100} = (\pi/100)\cot(\pi/200) = 1.999835503887443507568\ldots$ rounds to
  **`1.999835503887444`** (not `…443`). Sequential loops land $+6.98\times10^{-17}$ above
  $T_{100}$ (`…444`), whereas `math.fsum`, R, and Wolfram sum already-rounded binary64 samples and
  multiply by binary64 $h$, landing $-1.52\times10^{-16}$ below $T_{100}$ (`…443`).
- **Chapter 12, p. 138 (`tensile.R` regression):** Revised the conclusion for the synthetic Al6061
  subset ($R^2 \approx 0.00037$, $p = 0.96$) so it reports little observed linear association with
  diameter and explains that repeat measurements are needed to separate material variability from
  measurement error.
- **Chapter 8, Exercise 8.3 (composite wall radiation):** Specified the interior surface boundary
  conditions ($T_\mathrm{air} = T_\mathrm{surr} = 20\,^\circ\mathrm{C}$, $T_m = 293\unit{K}$) and
  corrected the circuit topology to parallel convection + radiation ($R_\mathrm{in,comb} =
  1/[A(h_c + h_r)]$), where $\varepsilon = 0$ recovers $132.38\unit{W}$ and $\varepsilon = 0.9$
  increases heat loss to $134.31\unit{W}$ (not $125.20\unit{W}$ in series).
- **Chapters 5 and 15 (data readers & ISO C11 / WolframScript):**
  - Hardened `code/c/readstats.c` and the Rosetta readers (`rosetta.c`, `rosetta.cpp`,
    `rosetta.f90`, `rosetta.go`, `rosetta.js`, `rosetta.R`, `rosetta.jl`, `rosetta.py`,
    `rosetta.rs`, `Rosetta.java`, `Rosetta.cs`, `rosetta.m`, `rosetta.wl`) to reject malformed
    rows and inputs with fewer than 2 observations, and removed the fixed 1,000-element limit in C
    and Fortran (which previously truncated in C and crashed out-of-bounds in Fortran at 1,001
    rows).
  - Replaced non-standard POSIX `M_PI` with ISO C11 `acos(-1.0)` in `code/rosetta/rosetta.c` (and
    `code/bench/b.c`) so `gcc -std=c11 -O2 -Wall` compiles cleanly.
  - Wrapped `NumberForm` and `TableForm` in `ToString[..., OutputForm]` (with `{Infinity, d}`) in
    `code/rosetta/rosetta.wl` and `code/wolfram/drag.wl` so `wolframscript -file` prints formatted
    text rather than raw `InputForm` expressions.
- **Chapters 5, 13, and 14 (Exercise 14.3, C vs. Fortran `diff`):** Clarified that C prints
  lowercase `e` where Fortran prints uppercase `E` across all 11 data rows while the numerical
  values match identically; updated Exercise 14.3 to explain the `diff` output and compare parsed
  numeric columns.
- **Verification harness (`tools/check_examples.py`):** Added `--release` / `--require` modes so
  skipped required toolchains fail the exit code; staged the actual student file
  `code/rosetta/yield.txt` (plus byte-equality check against `code/data/yield.txt`); added
  cross-platform Windows support, tool-identity probes, per-case timeouts, invariant checks on
  variable/chaotic outputs (`numpy_speed.py`, `pointers.c`, `lj_md.py`, `wolfram/drag.wl`), and
  coverage for `bash/run_cases.sh`, `plot_drag.py`, `test_drag.py`, `drag.html`, and the notebook.

### Notable maintenance and editorial improvements

- Fixed `code/python/pipe_flow.py` and `code/others/friction_and_drag.bas` for zero flow ($Q = 0$)
  and transitional flow ($2300 \le \mathrm{Re} < 4000$); added a laminar check case.
- Made `code/java/*.java`, `code/csharp/*.cs`, `code/rosetta/Rosetta.{java,cs}`, and
  `code/r/vectors.R` locale-independent (`Locale.ROOT`, `CultureInfo.InvariantCulture`, explicit
  factor levels); moved `public class Thermal` first in `Thermal.java` so `java Thermal.java` runs
  on OpenJDK 21.
- Fixed `code/python/numpy_speed.py` (`x.tolist()`), `code/python/lj_md.py` (no extra 2,001st
  update), `code/bash/run_cases.sh` (`mktemp` + per-sweep count), `notebooks/running_example.ipynb`
  (exact endpoint stepping and 45 s horizon for the 1,000 m height task), and
  `frontmatter/titlepage.tex` (six corrected cover Euler markers).
- Fixed terminal-speed REPL transcripts (`56.02856414365801` in Chs. 3 and 13), Julia broadcast
  syntax (`T .+ 273.15` in Ch. 1), IEC 61131-3:2025 PLC summary (Ch. 14), Table 15.1 & Table R2
  accuracy and upright `pdflscape` orientation, `pdflang={en-GB}`, `microtype`/`enumitem`
  warnings, Chapter 3 study route, and added keyed self-check answers for Chapters 6, 7, 9, 13,
  and 14.

---

## Earlier corrections included in version 1.0.1 (18 November 2026)

Version 1.0.0 was a review copy read before release. All corrections below were included in
version 1.0.1 (page numbers refer to the 1.0.0 review copy).

### 1. Characters changed by the typesetting

In a few tables and sentences the font replaced doubled characters or straight quotes in
code by typographic symbols. Code must always be typed with plain ASCII characters.

| Page | Location | Printed in 1.0.0 | Correct |
| :--- | :--- | :--- | :--- |
| 10 | Table 1.1 (C++) | `std::cout « "Hello, world!\n";` | `std::cout << "Hello, world!\n";` |
| 10 | Table 1.1 (MATLAB, SQL) | curly quotes `’Hello, world!’` | straight quotes `'Hello, world!'` |
| 29 | Section 3.2 | prompt shown as `»>` | `>>>` |
| 80 | Section 6.2 | insertion operator `«` | `<<` |
| 157 | Section 14.12 (Dart) | curly quotes | straight quotes `'Hello, world!'` |
| 190 | Installation guide | `wsl –install` | `wsl --install` (two hyphens) |

The dashes that stood for "not applicable" in three tables now read "n/a".

### 2. Where the programs look for the data files

The data files `tensile.csv` and `yield.txt` are in `code/data/`.

- From version 1.0.1 every program that reads a data file looks for it in `../data/`, so
  run each program from inside its own language folder. In 1.0.0, `c/readstats.c`,
  `csharp/Tensile.cs`, `java/Streams.java` and `r/tensile.R` looked in the current folder
  instead.
- The programs in `code/rosetta/` read `yield.txt` from the current folder. A copy of the
  file is kept in `code/rosetta/`, so they run there without changes.

### 3. Corrections by chapter in 1.0.1

- **Chapter 1, Figure 1.3.** Separated overlapping labels "Mathematica" and "C#".
- **Chapter 8, Exercise 8.3.** Added $\sigma$, $\varepsilon$, and kelvin reminder (further
  corrected in 1.0.2 to parallel radiation + convection).
- **Chapter 11, Section 11.7 (`drag.wl`).** Wrapped `TableForm[...]` in `Print[...]` (further
  improved in 1.0.2 with `ToString[..., OutputForm]`).
- **Chapter 13, Section 13.7.** Set both `reltol=1e-10, abstol=1e-10`.
- **Chapter 14, Section 14.6 (`TankControl`).** Tested `EmergencyStop OR LevelHigh` before
  `LevelLow`.
- **Chapter 14, Section 14.8 (`FallingBody`).** Added `fixed = true` on `v` and `h`.
- **Chapter 15 (`newton`, `rosetta.wl`, Figure 15.1).** Added non-convergence checks in C,
  MATLAB, and Wolfram; added `NumberPadding` and folder lookup in `rosetta.wl`; noted why Julia
  was absent and Mono was timed in Figure 15.1. *(Note: the 1.0.1 note stating that `…443` was the
  exact rounded sum was erroneous and has been corrected in 1.0.2 above.)*
- **Back matter & reading aids.** Renumbered Tables R1 and R2, fixed straight/curly quotes,
  updated Answer 3.8, added Chapter 4–14 orientation notes, and explained broadcasting in Section
  3.17.
