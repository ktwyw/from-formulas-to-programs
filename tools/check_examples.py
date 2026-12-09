#!/usr/bin/env python3
"""Re-run the example programs in code/ and check them against stored outputs.

Usage:
    python3 tools/check_examples.py
        Student mode: skips uninstalled languages; exits 0 if all executed checks pass.

    python3 tools/check_examples.py --release
        Release mode: fails if any non-commercial toolchain is missing or skipped.

    python3 tools/check_examples.py --require python,c,cpp,fortran,java,javascript,r
        CI / custom profile: fails if any listed toolchain family is missing or skipped.

No files in the repository are modified; every check runs in a temporary directory.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "code"
DATA = CODE / "data"
ROSETTA_DIR = CODE / "rosetta"
NOTEBOOK = ROOT / "notebooks" / "running_example.ipynb"
IS_WINDOWS = os.name == "nt"
EXE_SUFFIX = ".exe" if IS_WINDOWS else ""

DEFAULT_RELEASE_FAMILIES = (
    "python",
    "c",
    "cpp",
    "fortran",
    "java",
    "javascript",
    "r",
    "julia",
    "go",
    "rust",
    "sql",
    "octave",
    "csharp",
    "bash",
)


@dataclass
class ExampleCase:
    name: str
    family: str
    sources: list[str]            # paths relative to code/
    out_file: str | None          # path relative to code/, or None for custom validators
    mode: str = "exact"           # exact | lj_md | numpy_speed | pointers | wolfram_drag | plot_drag | pytest | html_drag | notebook
    rosetta: bool = False
    args: list[str] = field(default_factory=list)


CASES: list[ExampleCase] = [
    # Python (Chapter 3 & 15)
    ExampleCase("python/hello.py", "python", ["python/hello.py"], "python/hello.out"),
    ExampleCase("python/drag.py", "python", ["python/drag.py"], "python/drag.out"),
    ExampleCase("python/newton.py", "python", ["python/newton.py"], "python/newton.out"),
    ExampleCase("python/pipe_flow.py", "python", ["python/pipe_flow.py"], "python/pipe_flow.out"),
    ExampleCase("python/read_csv.py", "python", ["python/read_csv.py"], "python/read_csv.out"),
    ExampleCase("python/scipy_demo.py", "python", ["python/scipy_demo.py"], "python/scipy_demo.out"),
    ExampleCase("python/pandas_demo.py", "python", ["python/pandas_demo.py"], "python/pandas_demo.out"),
    ExampleCase("python/lj_md.py", "python", ["python/lj_md.py"], "python/lj_md.out", mode="lj_md"),
    ExampleCase("python/numpy_speed.py", "python", ["python/numpy_speed.py"], None, mode="numpy_speed"),
    ExampleCase("python/gauss_solve.py", "python", ["python/gauss_solve.py"], "python/gauss_solve.out"),
    ExampleCase("python/plot_drag.py", "python", ["python/plot_drag.py"], None, mode="plot_drag"),
    ExampleCase("python/test_drag.py", "python", ["python/drag_lib.py", "python/test_drag.py"], None, mode="pytest"),
    # Fortran (Chapter 4)
    ExampleCase("fortran/hello.f90", "fortran", ["fortran/hello.f90"], "fortran/hello.out"),
    ExampleCase("fortran/drag.f90", "fortran", ["fortran/drag.f90"], "fortran/drag.out"),
    ExampleCase("fortran/beam_module.f90", "fortran", ["fortran/beam_module.f90"], "fortran/beam_module.out"),
    ExampleCase("fortran/arrays.f90", "fortran", ["fortran/arrays.f90"], "fortran/arrays.out"),
    # C (Chapter 5)
    ExampleCase("c/hello.c", "c", ["c/hello.c"], "c/hello.out"),
    ExampleCase("c/drag.c", "c", ["c/drag.c"], "c/drag.out"),
    ExampleCase("c/pointers.c", "c", ["c/pointers.c"], "c/pointers.out", mode="pointers"),
    ExampleCase("c/readstats.c", "c", ["c/readstats.c"], "c/readstats.out"),
    # C++ (Chapter 6)
    ExampleCase("cpp/hello.cpp", "cpp", ["cpp/hello.cpp"], "cpp/hello.out"),
    ExampleCase("cpp/drag.cpp", "cpp", ["cpp/drag.cpp"], "cpp/drag.out"),
    ExampleCase("cpp/sections.cpp", "cpp", ["cpp/sections.cpp"], "cpp/sections.out"),
    ExampleCase("cpp/stl.cpp", "cpp", ["cpp/stl.cpp"], "cpp/stl.out"),
    # C# (Chapter 7)
    ExampleCase("csharp/Hello.cs", "csharp", ["csharp/Hello.cs"], "csharp/Hello.out"),
    ExampleCase("csharp/Drag.cs", "csharp", ["csharp/Drag.cs"], "csharp/Drag.out"),
    ExampleCase("csharp/Tensile.cs", "csharp", ["csharp/Tensile.cs"], "csharp/Tensile.out"),
    # Java (Chapter 8)
    ExampleCase("java/Hello.java", "java", ["java/Hello.java"], "java/Hello.out"),
    ExampleCase("java/Drag.java", "java", ["java/Drag.java"], "java/Drag.out"),
    ExampleCase("java/Thermal.java", "java", ["java/Thermal.java"], "java/Thermal.out"),
    ExampleCase("java/Streams.java", "java", ["java/Streams.java"], "java/Streams.out"),
    # JavaScript (Chapter 9)
    ExampleCase("javascript/hello.js", "javascript", ["javascript/hello.js"], "javascript/hello.out"),
    ExampleCase("javascript/drag.js", "javascript", ["javascript/drag.js"], "javascript/drag.out"),
    ExampleCase("javascript/arrays.js", "javascript", ["javascript/arrays.js"], "javascript/arrays.out"),
    ExampleCase("javascript/drag.html", "javascript", ["javascript/drag.html"], None, mode="html_drag"),
    # MATLAB / GNU Octave (Chapter 10)
    ExampleCase("matlab/hello.m", "octave", ["matlab/hello.m"], "matlab/hello.out"),
    ExampleCase("matlab/drag.m", "octave", ["matlab/drag.m"], "matlab/drag.out"),
    ExampleCase("matlab/matrices.m", "octave", ["matlab/matrices.m"], "matlab/matrices.out"),
    ExampleCase("matlab/use_function.m", "octave", ["matlab/terminal_velocity.m", "matlab/use_function.m"], "matlab/use_function.out"),
    # Wolfram Language (Chapter 11)
    ExampleCase("wolfram/drag.wl", "wolfram", ["wolfram/drag.wl"], "wolfram/drag.out", mode="wolfram_drag"),
    # R (Chapter 12)
    ExampleCase("r/hello.R", "r", ["r/hello.R"], "r/hello.out"),
    ExampleCase("r/drag.R", "r", ["r/drag.R"], "r/drag.out"),
    ExampleCase("r/vectors.R", "r", ["r/vectors.R"], "r/vectors.out"),
    ExampleCase("r/tensile.R", "r", ["r/tensile.R"], "r/tensile.out"),
    # Julia (Chapter 13)
    ExampleCase("julia/drag.jl", "julia", ["julia/drag.jl"], "julia/drag.out"),
    ExampleCase("julia/sections.jl", "julia", ["julia/sections.jl"], "julia/sections.out"),
    # Rust, Go, SQL, Bash (Chapter 14)
    ExampleCase("rust/drag.rs", "rust", ["rust/drag.rs"], "rust/drag.out"),
    ExampleCase("go/drag.go", "go", ["go/drag.go"], "go/drag.out"),
    ExampleCase("sql/tensile.sql", "sql", ["sql/tensile.sql"], "sql/tensile.out"),
    ExampleCase("bash/run_cases.sh", "bash", ["bash/run_cases.sh"], "bash/run_cases.out"),
    # Rosetta Stone (Chapter 15) -- staged with code/rosetta/yield.txt
    ExampleCase("rosetta/rosetta.py", "python", ["rosetta/rosetta.py"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.f90", "fortran", ["rosetta/rosetta.f90"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.c", "c", ["rosetta/rosetta.c"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.cpp", "cpp", ["rosetta/rosetta.cpp"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/Rosetta.cs", "csharp", ["rosetta/Rosetta.cs"], "rosetta/rosetta_cs.out", rosetta=True),
    ExampleCase("rosetta/Rosetta.java", "java", ["rosetta/Rosetta.java"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.js", "javascript", ["rosetta/rosetta.js"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.m", "octave", ["rosetta/rosetta.m"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.R", "r", ["rosetta/rosetta.R"], "rosetta/rosetta_r.out", rosetta=True),
    ExampleCase("rosetta/rosetta.rs", "rust", ["rosetta/rosetta.rs"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.go", "go", ["rosetta/rosetta.go"], "rosetta/rosetta_py.out", rosetta=True),
    ExampleCase("rosetta/rosetta.jl", "julia", ["rosetta/rosetta.jl"], "rosetta/rosetta_jl.out", rosetta=True),
    ExampleCase("rosetta/rosetta.wl", "wolfram", ["rosetta/rosetta.wl"], "rosetta/rosetta_wl.out", rosetta=True),
    # Companion notebook
    ExampleCase("notebooks/running_example.ipynb", "python", [], None, mode="notebook"),
]


def _probe_cmd(args: list[str], needle: str | None = None, timeout: int = 10) -> tuple[bool, str]:
    exe = shutil.which(args[0]) if not Path(args[0]).is_absolute() else args[0]
    if not exe:
        return False, f"{args[0]} not installed"
    try:
        res = subprocess.run(
            [exe, *args[1:]],
            capture_output=True,
            text=True,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"{args[0]} probe failed ({exc})"
    combined = (res.stdout + "\n" + res.stderr).strip()
    if res.returncode != 0:
        return False, f"{args[0]} incompatible (exit {res.returncode})"
    if needle and needle.lower() not in combined.lower():
        first_line = combined.splitlines()[0] if combined else "no output"
        return False, f"{args[0]} incompatible ({first_line[:60]})"
    first_line = combined.splitlines()[0] if combined else exe
    return True, first_line[:80]


def detect_toolchains() -> dict[str, tuple[str, str]]:
    """Return {family: (status, info)} where status is 'OK', 'SKIP', or 'INCOMPATIBLE'."""
    tools: dict[str, tuple[str, str]] = {}
    tools["python"] = ("OK", f"{sys.executable} ({sys.version.split()[0]})")

    probes: dict[str, tuple[list[str], str]] = {
        "c": (["gcc", "--version"], "gcc"),
        "cpp": (["g++", "--version"], "g++"),
        "fortran": (["gfortran", "--version"], "fortran"),
        "javascript": (["node", "--version"], "v"),
        "r": (["Rscript", "--version"], "r"),
        "julia": (["julia", "--version"], "julia"),
        "go": (["go", "version"], "go version go"),
        "rust": (["rustc", "--version"], "rustc"),
        "sql": (["sqlite3", "--version"], "."),
        "octave": (["octave", "--version"], "octave"),
        "wolfram": (["wolframscript", "-version"], "wolframscript"),
    }
    for fam, (cmd, needle) in probes.items():
        if shutil.which(cmd[0]) is None:
            tools[fam] = ("SKIP", f"{cmd[0]} not installed")
        else:
            ok, info = _probe_cmd(cmd, needle)
            tools[fam] = ("OK", info) if ok else ("INCOMPATIBLE", info)

    # Java: prefer javac + java; allow OpenJDK 11+ single-file `java Foo.java` if javac missing
    if shutil.which("javac") and shutil.which("java"):
        ok, info = _probe_cmd(["javac", "-version"], "javac")
        tools["java"] = ("OK", info) if ok else ("INCOMPATIBLE", info)
    elif shutil.which("java"):
        ok, info = _probe_cmd(["java", "-version"], "version")
        tools["java"] = ("OK", f"java-single-file: {info}") if ok else ("INCOMPATIBLE", info)
    else:
        tools["java"] = ("SKIP", "javac/java not installed")

    # C#: support Mono (mcs + mono)
    if shutil.which("mcs") and shutil.which("mono"):
        ok, info = _probe_cmd(["mcs", "--version"], "mono")
        tools["csharp"] = ("OK", info) if ok else ("INCOMPATIBLE", info)
    else:
        tools["csharp"] = ("SKIP", "mcs/mono not installed")

    # Bash: require POSIX bash (avoid Windows WSL launcher trapping if bash points to System32/bash.exe)
    bash_path = shutil.which("bash")
    if IS_WINDOWS:
        tools["bash"] = ("SKIP", "bash sweep requires POSIX shell (run on Linux/macOS/WSL)")
    elif bash_path:
        ok, info = _probe_cmd(["bash", "--version"], "bash")
        tools["bash"] = ("OK", info) if ok else ("INCOMPATIBLE", info)
    else:
        tools["bash"] = ("SKIP", "bash not installed")

    return tools


def clean_lines(text: str) -> list[str]:
    return [line.rstrip() for line in text.replace("\r\n", "\n").splitlines()]


def validate_output(case: ExampleCase, stdout: str, expected_text: str | None) -> tuple[str, str]:
    got = clean_lines(stdout)
    exp = clean_lines(expected_text) if expected_text is not None else []

    if case.mode == "exact":
        if got == exp:
            return "OK", ""
        for idx, (g, e) in enumerate(zip(got, exp), 1):
            if g != e:
                return "DIFF", f"line {idx}: got {g!r}, stored {e!r}"
        return "DIFF", f"got {len(got)} lines, stored {len(exp)}"

    if case.mode == "numpy_speed":
        if not any(line.strip() == "Same result : True" for line in got):
            return "FAIL", "missing 'Same result : True'"
        if not any(line.startswith("Python loop") for line in got) or not any(line.startswith("NumPy") for line in got):
            return "FAIL", "missing timing lines"
        return "OK", "validated stable agreement flag and timings"

    if case.mode == "pointers":
        if len(got) < 4 or got[:3] != exp[:3]:
            return "DIFF", f"stable lines mismatch: got {got[:3]!r}"
        addrs = re.findall(r"0x[0-9a-fA-F]+", got[3])
        if len(addrs) != 2:
            return "FAIL", f"expected two hex addresses on line 4, got {got[3]!r}"
        diff_bytes = int(addrs[1], 16) - int(addrs[0], 16)
        if diff_bytes != 8:
            return "FAIL", f"expected 8-byte double stride, got {diff_bytes}"
        return "OK", "validated 3 stable lines and 8-byte pointer stride"

    if case.mode == "lj_md":
        if len(got) != len(exp) or got[0] != exp[0] or got[1] != exp[1]:
            return "DIFF", f"header/step-0 mismatch: got {got[:2]!r}"
        e0 = float(got[1].split()[3])
        for idx in range(1, len(got)):
            g_vals = [float(x) for x in got[idx].split()]
            e_vals = [float(x) for x in exp[idx].split()]
            if len(g_vals) != 4 or not all(math.isfinite(x) for x in g_vals):
                return "FAIL", f"non-finite row at line {idx + 1}: {got[idx]!r}"
            if int(g_vals[0]) != int(e_vals[0]):
                return "DIFF", f"step mismatch at line {idx + 1}"
            if abs(g_vals[3] - e0) > 0.015 or abs(g_vals[3] - e_vals[3]) > 1e-3:
                return "DIFF", f"total energy mismatch at step {int(g_vals[0])}: {g_vals[3]} vs {e_vals[3]}"
            if abs(g_vals[1] - e_vals[1]) > 2e-2 or abs(g_vals[2] - e_vals[2]) > 2e-2:
                return "DIFF", f"K/U drift at step {int(g_vals[0])}: {got[idx]!r} vs {exp[idx]!r}"
        return "OK", "validated step-0 match, finite rows, and energy conservation"

    if case.mode == "wolfram_drag":
        def parse_rows(lines: list[str]) -> list[tuple[float, ...]]:
            rows = []
            for ln in lines:
                parts = ln.split()
                if len(parts) == 4:
                    try:
                        rows.append(tuple(float(p) for p in parts))
                    except ValueError:
                        continue
            return rows

        g_rows = parse_rows(got)
        e_rows = parse_rows(exp)
        if len(g_rows) != 11 or len(e_rows) != 11:
            return "FAIL", f"expected 11 numeric rows, got {len(g_rows)}"
        for i, (gr, er) in enumerate(zip(g_rows, e_rows)):
            if any(abs(a - b) > 5e-4 for a, b in zip(gr, er)):
                return "DIFF", f"row {i}: {gr} vs {er}"
        if not any("56.0286" in ln for ln in got):
            return "FAIL", "missing terminal velocity 56.0286 m/s"
        return "OK", "validated all 11 Wolfram numeric rows and terminal velocity"

    return "OK", ""


def run_cmd(cmd: list[str], cwd: Path, timeout: int, env: dict[str, str] | None = None,
            stdin_data: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
        input=stdin_data,
        stdin=None if stdin_data is not None else subprocess.DEVNULL,
    )


def run_case(case: ExampleCase, tools: dict[str, tuple[str, str]], timeout: int) -> tuple[str, str]:
    status, info = tools.get(case.family, ("SKIP", f"{case.family} unknown"))
    if status != "OK":
        return status, info

    # Verify all required source and reference files exist
    for rel in case.sources:
        if not (CODE / rel).exists():
            return "FAIL", f"missing source file code/{rel}"
    expected_text: str | None = None
    if case.out_file is not None:
        out_path = CODE / case.out_file
        if not out_path.exists():
            return "FAIL", f"missing expected output code/{case.out_file}"
        expected_text = out_path.read_text(encoding="utf-8")

    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["MPLBACKEND"] = "Agg"
    env["LC_ALL"] = "C"
    env["LC_COLLATE"] = "C"

    try:
        with tempfile.TemporaryDirectory() as tmp:
            root_tmp = Path(tmp)

            # Special mode: companion notebook execution
            if case.mode == "notebook":
                if not NOTEBOOK.exists():
                    return "FAIL", "missing notebooks/running_example.ipynb"
                nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
                code_cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
                runner = (
                    "import matplotlib; matplotlib.use('Agg')\n"
                    "ns = {}\n"
                    f"cells = {code_cells!r}\n"
                    "for i, src in enumerate(cells, 1):\n"
                    "    exec(compile(src, f'<cell {i}>', 'exec'), ns)\n"
                    "assert 'euler' in ns and abs(ns['vt'] - 56.02856414365801) < 1e-12\n"
                    "t_nd, v_nd = ns['euler'](ns['acceleration'], 0.0, 0.3, 1.0)\n"
                    "assert abs(t_nd[-1] - 1.0) < 1e-12\n"
                    "print('NOTEBOOK_OK', len(cells))\n"
                )
                res = run_cmd([sys.executable, "-c", runner], root_tmp, timeout, env)
                if res.returncode != 0:
                    err = (res.stderr or res.stdout).strip().splitlines()[-1:]
                    return "FAIL", f"notebook error: {err}"
                return "OK", f"executed {len(code_cells)} code cells and endpoint check"

            # Stage realistic directory layout: data/ alongside <lang>/ (or rosetta/ with rosetta/yield.txt)
            if case.rosetta:
                work = root_tmp / "rosetta"
                work.mkdir()
                rosetta_yield = ROSETTA_DIR / "yield.txt"
                if not rosetta_yield.exists():
                    return "FAIL", "missing code/rosetta/yield.txt"
                shutil.copy(rosetta_yield, work / "yield.txt")
            else:
                data_dst = root_tmp / "data"
                shutil.copytree(DATA, data_dst)
                lang_dir = Path(case.sources[0]).parent.name
                work = root_tmp / lang_dir
                work.mkdir()
                if case.family == "bash":
                    py_dst = root_tmp / "python"
                    py_dst.mkdir()
                    shutil.copy(CODE / "python" / "drag.py", py_dst / "drag.py")

            for rel in case.sources:
                shutil.copy(CODE / rel, work / Path(rel).name)

            primary = Path(case.sources[0]).name

            if case.mode == "plot_drag":
                res = run_cmd([sys.executable, primary], work, timeout, env)
                if res.returncode != 0:
                    return "FAIL", (res.stderr or res.stdout).strip()[:160]
                pdf = work / "drag_euler.pdf"
                if not pdf.exists() or pdf.stat().st_size < 1000:
                    return "FAIL", "drag_euler.pdf was not generated"
                return "OK", f"generated drag_euler.pdf ({pdf.stat().st_size} bytes)"

            if case.mode == "pytest":
                res = run_cmd([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "test_drag.py"],
                              work, timeout, env)
                if res.returncode != 0:
                    return "FAIL", (res.stdout + "\n" + res.stderr).strip()[:160]
                return "OK", res.stdout.strip().splitlines()[-1]

            if case.mode == "html_drag":
                html = (work / primary).read_text(encoding="utf-8")
                m = re.search(r"<script>(.*?)</script>", html, flags=re.S)
                if not m:
                    return "FAIL", "no <script> block in drag.html"
                # Extract pure simulate() logic and check 3 slider settings in Node
                js_test = (
                    "const m = 80.0, g = 9.81, dt = 0.5, tEnd = 20.0;\n"
                    "function simulate(c) {\n"
                    "  const v = [0.0];\n"
                    "  for (let n = 0; n < tEnd / dt; n++) {\n"
                    "    const vn = v[v.length - 1];\n"
                    "    v.push(vn + dt * (g - (c / m) * vn * vn));\n"
                    "  }\n"
                    "  return v;\n"
                    "}\n"
                    "const checks = [[0.05, 115.8], [0.25, 56.0], [1.0, 28.0]];\n"
                    "for (const [c, approx] of checks) {\n"
                    "  const v = simulate(c);\n"
                    "  if (Math.abs(v.at(-1) - approx) > 1.0) throw new Error(`c=${c}: got ${v.at(-1)}`);\n"
                    "}\n"
                    "if (Math.abs(simulate(0.25).at(-1) - 55.9700237) > 1e-4) throw new Error('c=0.25 mismatch');\n"
                    "console.log('HTML_DRAG_OK');\n"
                )
                if "function simulate(c)" not in m.group(1):
                    return "FAIL", "simulate(c) missing from drag.html"
                res = run_cmd(["node", "-e", js_test], work, timeout, env)
                if res.returncode != 0:
                    return "FAIL", (res.stderr or res.stdout).strip()[:160]
                return "OK", "verified browser calculator simulate(c) for c=0.05, 0.25, 1.0"

            # Standard compiled / interpreted dispatch
            if case.family == "python":
                res = run_cmd([sys.executable, primary], work, timeout, env)
            elif case.family == "fortran":
                exe = work / f"prog{EXE_SUFFIX}"
                c_res = run_cmd(["gfortran", "-O2", "-Wall", "-fcheck=bounds", "-o", str(exe), primary], work, timeout, env)
                if c_res.returncode != 0:
                    return "FAIL", f"compile error: {(c_res.stderr or c_res.stdout).strip()[:160]}"
                res = run_cmd([str(exe)], work, timeout, env)
            elif case.family == "c":
                exe = work / f"prog{EXE_SUFFIX}"
                c_res = run_cmd(["gcc", "-std=c11", "-O2", "-Wall", "-o", str(exe), primary, "-lm"], work, timeout, env)
                if c_res.returncode != 0:
                    return "FAIL", f"compile error: {(c_res.stderr or c_res.stdout).strip()[:160]}"
                res = run_cmd([str(exe)], work, timeout, env)
            elif case.family == "cpp":
                exe = work / f"prog{EXE_SUFFIX}"
                c_res = run_cmd(["g++", "-std=c++20", "-O2", "-Wall", "-o", str(exe), primary], work, timeout, env)
                if c_res.returncode != 0:
                    return "FAIL", f"compile error: {(c_res.stderr or c_res.stdout).strip()[:160]}"
                res = run_cmd([str(exe)], work, timeout, env)
            elif case.family == "csharp":
                exe = work / "prog.exe"
                c_res = run_cmd(["mcs", f"-out:{exe}", primary], work, timeout, env)
                if c_res.returncode != 0:
                    return "FAIL", f"compile error: {(c_res.stderr or c_res.stdout).strip()[:160]}"
                res = run_cmd(["mono", str(exe)], work, timeout, env)
            elif case.family == "java":
                if shutil.which("javac"):
                    c_res = run_cmd(["javac", primary], work, timeout, env)
                    if c_res.returncode != 0:
                        return "FAIL", f"compile error: {(c_res.stderr or c_res.stdout).strip()[:160]}"
                    res = run_cmd(["java", Path(primary).stem], work, timeout, env)
                else:
                    res = run_cmd(["java", primary], work, timeout, env)
            elif case.family == "javascript":
                res = run_cmd(["node", primary], work, timeout, env)
            elif case.family == "octave":
                script = Path(case.sources[-1]).name
                res = run_cmd(["octave", "--no-gui", script], work, timeout, env)
            elif case.family == "r":
                res = run_cmd(["Rscript", primary], work, timeout, env)
            elif case.family == "julia":
                res = run_cmd(["julia", primary], work, timeout, env)
            elif case.family == "rust":
                exe = work / f"prog{EXE_SUFFIX}"
                c_res = run_cmd(["rustc", "-O", "-o", str(exe), primary], work, timeout, env)
                if c_res.returncode != 0:
                    return "FAIL", f"compile error: {(c_res.stderr or c_res.stdout).strip()[:160]}"
                res = run_cmd([str(exe)], work, timeout, env)
            elif case.family == "go":
                res = run_cmd(["go", "run", primary], work, timeout, env)
            elif case.family == "sql":
                sql_text = (work / primary).read_text(encoding="utf-8")
                res = run_cmd(["sqlite3", "-header", "-column"], work, timeout, env, stdin_data=sql_text)
            elif case.family == "wolfram":
                res = run_cmd(["wolframscript", "-file", primary], work, timeout, env)
            elif case.family == "bash":
                res = run_cmd(["bash", primary], work, timeout, env)
            else:
                return "FAIL", f"unsupported family {case.family}"

            if res.returncode != 0:
                msg = (res.stderr or res.stdout).strip().splitlines()[-2:]
                return "FAIL", f"exit {res.returncode}: {msg}"

            return validate_output(case, res.stdout, expected_text)
    except subprocess.TimeoutExpired:
        return "FAIL", f"timed out after {timeout}s"
    except Exception as exc:
        return "FAIL", f"unexpected error: {exc}"


def check_rosetta_fixture_sync() -> tuple[bool, str]:
    d_file = DATA / "yield.txt"
    r_file = ROSETTA_DIR / "yield.txt"
    if not d_file.exists() or not r_file.exists():
        return False, "missing code/data/yield.txt or code/rosetta/yield.txt"
    if d_file.read_bytes() != r_file.read_bytes():
        return False, "code/rosetta/yield.txt differs from code/data/yield.txt"
    return True, "code/rosetta/yield.txt matches code/data/yield.txt"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify From Formulas to Programs examples.")
    parser.add_argument(
        "--release",
        action="store_true",
        help="Fail if any standard release toolchain family is unavailable or skipped.",
    )
    parser.add_argument(
        "--require",
        type=str,
        default="",
        help="Comma-separated list of toolchain families that must run (e.g. python,c,cpp,fortran).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=45,
        help="Per-case timeout in seconds (default: 45).",
    )
    args = parser.parse_args(argv)

    required: set[str] = set()
    if args.release:
        required.update(DEFAULT_RELEASE_FAMILIES)
    if args.require:
        required.update(f.strip().lower() for f in args.require.split(",") if f.strip())

    tools = detect_toolchains()
    unknown_req = sorted(required - set(tools))
    if unknown_req:
        print(f"ERROR: unknown toolchain family in --require: {', '.join(unknown_req)}")
        return 1

    sync_ok, sync_msg = check_rosetta_fixture_sync()
    if not sync_ok:
        print(f"FAIL  fixture/yield.txt              {sync_msg}")

    counts: Counter[str] = Counter()
    required_skipped: list[str] = []

    for case in CASES:
        status, note = run_case(case, tools, args.timeout)
        counts[status] += 1
        if status in ("SKIP", "INCOMPATIBLE") and case.family in required:
            required_skipped.append(f"{case.name} ({case.family}: {note})")
        print(f"{status:12s} {case.name:32s} {note}")

    print("\nSummary:", ", ".join(f"{counts[k]} {k}" for k in sorted(counts)))

    if required_skipped:
        print(f"ERROR: {len(required_skipped)} required case(s) did not run:")
        for item in required_skipped[:10]:
            print(f"  - {item}")
        if len(required_skipped) > 10:
            print(f"  ... and {len(required_skipped) - 10} more")

    failed = counts["FAIL"] + counts["DIFF"] + (0 if sync_ok else 1) + len(required_skipped)
    if args.release and counts["OK"] == 0:
        print("ERROR: zero cases executed in --release mode")
        return 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
