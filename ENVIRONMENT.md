# Tested Verification Environment (v1.0.2)

`requirements.txt` intentionally leaves Python package versions unpinned so students can install
easily across platforms. This file records the exact environment and commands used to verify
release **v1.0.2** (9 December 2026).

## Verification commands

```bash
# 1. Install Python dependencies (including pytest)
pip install -r requirements.txt

# 2. Run the Chapter 3 unit test example (from code/python/)
cd code/python && pytest && cd ../..

# 3. Run the repository regression & edge-case suite
pytest tests/

# 4. Run the cross-language example checker
#    Student mode (skips uninstalled languages):
python3 tools/check_examples.py
#    Release / CI mode (fails if any listed toolchain is missing):
python3 tools/check_examples.py --release python,c,cpp,fortran,java,javascript,r,julia,go,rust,sql,octave,csharp,bash

# 5. Execute the companion notebook headlessly
jupyter nbconvert --to notebook --execute --inplace notebooks/running_example.ipynb
```

## Recorded toolchain versions

### Local verification (Windows 11 + WSL Ubuntu 24.04, 9 December 2026)

| Family | Host / Runtime | Version |
|---|---|---|
| Python (Windows) | `uv` CPython | `3.13.x` (`numpy`, `scipy`, `matplotlib`, `pandas`, `sympy`, `pytest`, `nbconvert`) |
| Python (WSL) | Ubuntu CPython | `3.12.x` |
| C / C++ / Fortran | WSL GCC / G++ / GFortran | `gcc/g++/gfortran` (`-std=c11`, `-std=c++20`, `-O2 -Wall`) |
| Java | WSL OpenJDK | `21.0.13.1` |
| JavaScript | Windows Node.js | `v26.14.0` |
| R | Windows / WSL R | `4.6.1` (Windows), Ubuntu `r-base` (WSL) |
| Julia | Windows Julia | `1.13.4` |
| Wolfram Language | Windows WolframScript | `1.14.0` (`-format OutputForm`) |
| Automated CI | GitHub Actions `ubuntu-latest` | See `.github/workflows/ci.yml` (runs all free compilers/interpreters + TeX Live `latexmk`) |
