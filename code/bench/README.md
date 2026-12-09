# Chapter 15 Speed Benchmark Provenance

The fourteen bars in Figure 15.1 (`figures/benchmark.pdf`) come from the single-core timings
recorded in `times.txt` on a 2.1 GHz Intel Xeon Linux server (November 2026). Each variant
evaluates the composite trapezoidal rule for $\int_0^\pi \sin x\,dx$ with $n = 10^7$ intervals
(numerical checksum: `2.000000000000` to twelve decimal places).

## Source-to-bar mapping and commands

| Bar in `times.txt` | Source file | Build / run command | Archived best-of-3 time (s) |
|---|---|---|---:|
| `C` | `b.c` | `gcc -O2 -o b_c b.c -lm && ./b_c` | `0.0591` |
| `C++` | `b.c` (compiled as C++) | `g++ -O2 -x c++ -o b_cpp b.c -lm && ./b_cpp` | `0.0607` |
| `Fortran` | `b.f90` | `gfortran -O2 -o b_f90 b.f90 && ./b_f90` | `0.0570` |
| `Rust` | `b.rs` | `rustc -O -o b_rs b.rs && ./b_rs` | `0.0588` |
| `Go` | `b.go` | `go build -o b_go b.go && ./b_go` | `0.0695` |
| `Java` | `B.java` | `javac B.java && java B` | `0.1956` |
| `JavaScript` | `b.js` | `node b.js` | `0.0737` |
| `C#(Mono)` | `B.cs` | `mcs B.cs && mono B.exe` | `0.4088` |
| `Python+NumPy` | `bnp.py` | `python3 bnp.py` | `0.1122` |
| `Python-loop` | `b.py` | `python3 b.py` | `0.8526` |
| `Octave-vec` | `bvec.m` | `octave --no-gui bvec.m` | `0.1532` |
| `Octave-loop` | `bloop.m` | `octave --no-gui bloop.m` | `23.6632` |
| `R-vec` | `bvec.R` | `Rscript bvec.R` | `0.3448` |
| `R-loop` | `bloop.R` | `Rscript bloop.R` | `0.3811` |

## Limitations of the archived record

- **C++ source:** The `C++` entry compiled `b.c` directly with `g++ -O2` rather than a separate
  `b.cpp` file; there are 13 source files for 14 bars.
- **Individual repetitions:** Only the best of three runs was saved in `times.txt`; per-repetition
  spreads and separate JIT warm-up measurements were not archived.
- **Portability:** Run times depend strongly on hardware, compiler version, math library (`libm`),
  and runtime (e.g., modern .NET vs. Mono 6.8; MATLAB JIT vs. GNU Octave 8.4). Treat the ratios
  as illustrative measurements for this kernel on one machine, not universal language rankings.
