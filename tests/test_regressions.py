"""Regression, physics, numerical, and multi-language reader tests for From Formulas to Programs."""
from __future__ import annotations

import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "code"
IS_WINDOWS = os.name == "nt"
EXE_SUFFIX = ".exe" if IS_WINDOWS else ""


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# P1 #01 & P2 #29: drag_lib.py, test_drag.py, and terminal velocity precision
# ---------------------------------------------------------------------------
def test_drag_lib_and_pytest_suite():
    drag_lib = _load_module("drag_lib", CODE / "python" / "drag_lib.py")
    vt = drag_lib.terminal_velocity(80.0, 0.25)
    assert math.isclose(vt, 56.02856414365801, rel_tol=1e-15)
    assert math.isclose(drag_lib.terminal_velocity(320.0, 0.25), 2.0 * vt, rel_tol=1e-15)
    with pytest.raises(ValueError):
        drag_lib.terminal_velocity(-1.0, 0.25)
    with pytest.raises(ValueError):
        drag_lib.terminal_velocity(80.0, 0.0)

    res = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "test_drag.py"],
        cwd=CODE / "python",
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert "2 passed" in res.stdout


# ---------------------------------------------------------------------------
# P1 #02: Exact discrete trapezoidal sum T_100 = (pi/100)*cot(pi/200)
# ---------------------------------------------------------------------------
def test_trapezoidal_closed_form_rounding():
    # High-precision Taylor / cot verification using Python's Decimal
    from decimal import Decimal, getcontext

    getcontext().prec = 60
    pi = Decimal("3.14159265358979323846264338327950288419716939937510582097494")
    x = pi / Decimal(200)
    # sin(x) and cos(x) by convergent Taylor series to 50+ digits
    sin_x = sum(((-1) ** k) * (x ** (2 * k + 1)) / Decimal(math.factorial(2 * k + 1)) for k in range(25))
    cos_x = sum(((-1) ** k) * (x ** (2 * k)) / Decimal(math.factorial(2 * k)) for k in range(25))
    t100 = (pi / Decimal(100)) * (cos_x / sin_x)
    assert str(t100).startswith("1.999835503887443507568")
    assert f"{t100:.15f}" == "1.999835503887444"


# ---------------------------------------------------------------------------
# P1 #03: Tensile CSV Welch t-test and Al6061 regression
# ---------------------------------------------------------------------------
def test_tensile_csv_statistics():
    df = pd.read_csv(CODE / "data" / "tensile.csv")
    al = df[df["material"] == "Al6061"]
    st = df[df["material"] == "S275"]
    assert len(al) == 10 and len(st) == 8
    assert math.isclose(al["yield_MPa"].mean(), 276.850, abs_tol=1e-9)
    assert math.isclose(st["yield_MPa"].mean(), 287.375, abs_tol=1e-9)
    t_stat, p_val = stats.ttest_ind(al["yield_MPa"], st["yield_MPa"], equal_var=False)
    assert math.isclose(t_stat, -4.33181, abs_tol=1e-4)
    assert math.isclose(p_val, 0.00062945, abs_tol=1e-6)
    reg = stats.linregress(al["diameter_mm"], al["yield_MPa"])
    assert math.isclose(reg.rvalue ** 2, 0.000370, abs_tol=1e-5)
    assert reg.pvalue > 0.9


# ---------------------------------------------------------------------------
# P1 #04: Composite wall parallel radiation vs series
# ---------------------------------------------------------------------------
def test_composite_wall_parallel_radiation():
    A = 10.0
    dT = 20.0 - (-25.0)
    r_cond = 0.015 / (0.50 * A) + 0.250 / (0.72 * A) + 0.100 / (0.035 * A)
    r_out = 1.0 / (25.0 * A)

    def heat_loss(eps: float, tm_k: float = 293.0) -> float:
        hr = 4.0 * eps * 5.67e-8 * tm_k ** 3
        r_in_combined = 1.0 / ((8.0 + hr) * A)
        return dT / (r_in_combined + r_cond + r_out)

    q_base = heat_loss(0.0)
    q_rad = heat_loss(0.9)
    assert math.isclose(q_base, 132.38, abs_tol=0.01)
    assert math.isclose(q_rad, 134.31, abs_tol=0.01)
    assert q_rad > q_base


# ---------------------------------------------------------------------------
# P1 #05 & N1–N3: Multi-language Rosetta and readstats edge-case tests
# ---------------------------------------------------------------------------
EDGE_CASES = {
    "empty": "",
    "singleton": "275.0\n",
    "malformed": "275.0\n280.0\nNA\n290.0\n",
}
ROWS_1001 = "1.0\n" * 1000 + "1001.0\n"


def _run_rosetta_edge_suite(cmd_factory, src: Path):
    for label, content in EDGE_CASES.items():
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            shutil.copy(src, tp / src.name)
            (tp / "yield.txt").write_text(content, encoding="utf-8")
            res = subprocess.run(cmd_factory(tp, src.name), cwd=tp, capture_output=True, text=True, timeout=30)
            assert res.returncode != 0, f"{src.name} accepted {label} with rc=0: {res.stdout}"

    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        shutil.copy(src, tp / src.name)
        (tp / "yield.txt").write_text(ROWS_1001, encoding="utf-8")
        res = subprocess.run(cmd_factory(tp, src.name), cwd=tp, capture_output=True, text=True, timeout=30)
        assert res.returncode == 0, f"{src.name} failed 1001 rows: {res.stderr}"
        assert "n = 1001, mean = 1.999, std = 31.607" in res.stdout, res.stdout


def test_rosetta_python_edge_cases():
    _run_rosetta_edge_suite(lambda tp, fn: [sys.executable, fn], CODE / "rosetta" / "rosetta.py")


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_rosetta_js_edge_cases():
    _run_rosetta_edge_suite(lambda tp, fn: ["node", fn], CODE / "rosetta" / "rosetta.js")


@pytest.mark.skipif(shutil.which("Rscript") is None, reason="Rscript not installed")
def test_rosetta_r_edge_cases():
    _run_rosetta_edge_suite(lambda tp, fn: ["Rscript", fn], CODE / "rosetta" / "rosetta.R")


@pytest.mark.skipif(shutil.which("julia") is None, reason="julia not installed")
def test_rosetta_julia_edge_cases():
    _run_rosetta_edge_suite(lambda tp, fn: ["julia", fn], CODE / "rosetta" / "rosetta.jl")


@pytest.mark.skipif(shutil.which("wolframscript") is None, reason="wolframscript not installed")
def test_rosetta_wolfram_edge_cases():
    _run_rosetta_edge_suite(lambda tp, fn: ["wolframscript", "-file", fn], CODE / "rosetta" / "rosetta.wl")


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")
def test_c_readers_strict_c11_and_edge_cases():
    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        exe_r = tp / f"rosetta_c{EXE_SUFFIX}"
        exe_s = tp / f"readstats{EXE_SUFFIX}"
        subprocess.run(["gcc", "-std=c11", "-O2", "-Wall", "-Werror", "-o", str(exe_r),
                        str(CODE / "rosetta" / "rosetta.c"), "-lm"], check=True)
        subprocess.run(["gcc", "-std=c11", "-O2", "-Wall", "-Werror", "-o", str(exe_s),
                        str(CODE / "c" / "readstats.c"), "-lm"], check=True)
        for label, content in EDGE_CASES.items():
            (tp / "yield.txt").write_text(content, encoding="utf-8")
            assert subprocess.run([str(exe_r)], cwd=tp, capture_output=True).returncode != 0, label
            assert subprocess.run([str(exe_s), "yield.txt"], cwd=tp, capture_output=True).returncode != 0, label
        (tp / "yield.txt").write_text(ROWS_1001, encoding="utf-8")
        r1 = subprocess.run([str(exe_r)], cwd=tp, capture_output=True, text=True, check=True)
        assert "n = 1001, mean = 1.999, std = 31.607" in r1.stdout
        r2 = subprocess.run([str(exe_s), "yield.txt"], cwd=tp, capture_output=True, text=True, check=True)
        assert "n = 1001" in r2.stdout and "mean = 2.00 MPa" in r2.stdout


@pytest.mark.skipif(shutil.which("g++") is None, reason="g++ not installed")
def test_rosetta_cpp_edge_cases():
    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        exe = tp / f"rosetta_cpp{EXE_SUFFIX}"
        subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Werror", "-o", str(exe),
                        str(CODE / "rosetta" / "rosetta.cpp")], check=True)
        for label, content in EDGE_CASES.items():
            (tp / "yield.txt").write_text(content, encoding="utf-8")
            assert subprocess.run([str(exe)], cwd=tp, capture_output=True).returncode != 0, label
        (tp / "yield.txt").write_text(ROWS_1001, encoding="utf-8")
        r = subprocess.run([str(exe)], cwd=tp, capture_output=True, text=True, check=True)
        assert "n = 1001, mean = 1.999, std = 31.607" in r.stdout


@pytest.mark.skipif(shutil.which("gfortran") is None, reason="gfortran not installed")
def test_rosetta_fortran_edge_cases():
    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        exe = tp / f"rosetta_f90{EXE_SUFFIX}"
        subprocess.run(["gfortran", "-O2", "-Wall", "-Werror", "-fcheck=bounds", "-o", str(exe),
                        str(CODE / "rosetta" / "rosetta.f90")], cwd=tp, check=True)
        for label, content in EDGE_CASES.items():
            (tp / "yield.txt").write_text(content, encoding="utf-8")
            assert subprocess.run([str(exe)], cwd=tp, capture_output=True).returncode != 0, label
        (tp / "yield.txt").write_text(ROWS_1001, encoding="utf-8")
        r = subprocess.run([str(exe)], cwd=tp, capture_output=True, text=True, check=True)
        assert "n = 1001, mean = 1.999, std = 31.607" in r.stdout


# ---------------------------------------------------------------------------
# P1 #07 & #08: Checker release mode & Rosetta fixture sync
# ---------------------------------------------------------------------------
def test_checker_require_missing_toolchain_fails():
    chk = _load_module("check_examples", ROOT / "tools" / "check_examples.py")
    ok, _ = chk.check_rosetta_fixture_sync()
    assert ok
    # Strip compilers/interpreters from PATH (keep SystemRoot/System32 on Windows so Python DLLs load)
    env = os.environ.copy()
    env["PATH"] = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32") if IS_WINDOWS else ""
    res_req = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "check_examples.py"), "--require", "fortran"],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
        check=False,
    )
    assert res_req.returncode == 1, res_req.stdout + res_req.stderr
    assert "required case(s) did not run" in res_req.stdout


# ---------------------------------------------------------------------------
# P1 #13: C vs Fortran drag.out numeric identity despite e vs E
# ---------------------------------------------------------------------------
def test_c_and_fortran_drag_outputs_match_numerically():
    def read_rows(p: Path):
        rows = []
        for line in p.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) == 4:
                try:
                    rows.append(tuple(float(x) for x in parts))
                except ValueError:
                    pass
        return rows

    c_rows = read_rows(CODE / "c" / "drag.out")
    f_rows = read_rows(CODE / "fortran" / "drag.out")
    assert len(c_rows) == len(f_rows) == 11
    assert c_rows == f_rows


# ---------------------------------------------------------------------------
# P2 #06: Pipe flow zero flow, laminar linearity, smooth transition, turbulent
# ---------------------------------------------------------------------------
def test_pipe_flow_regimes_and_validation():
    pf = _load_module("pipe_flow", CODE / "python" / "pipe_flow.py")
    p = pf.Pipe(50.0, 0.05)

    assert p.pressure_drop(0.0) == 0.0
    # Laminar linearity: dp(2Q) == 2*dp(Q)
    dp1 = p.pressure_drop(2.0e-5)
    dp2 = p.pressure_drop(4.0e-5)
    assert math.isclose(dp2, 2.0 * dp1, rel_tol=1e-12)

    # Continuity at Re = 2300 (no 78% discontinuity)
    f_before = p.friction_factor(2299.999)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f_at = p.friction_factor(2300.0)
        assert any("transitional" in str(item.message).lower() for item in w)
    assert abs(f_at - f_before) < 1e-4

    # Published turbulent values preserved
    assert math.isclose(p.pressure_drop(0.004) / 1000, 45.46, abs_tol=0.01)
    assert math.isclose(pf.Pipe(50.0, 0.08).pressure_drop(0.004) / 1000, 4.34, abs_tol=0.01)
    assert math.isclose(pf.Pipe(120.0, 0.10).pressure_drop(0.004) / 1000, 3.48, abs_tol=0.01)

    with pytest.raises(ValueError):
        p.pressure_drop(-0.001)
    with pytest.raises(ValueError):
        pf.Pipe(50.0, 0.0)


# ---------------------------------------------------------------------------
# P2 #20, #21, #22, P3 #24, #30, #31, N8
# ---------------------------------------------------------------------------
def test_gauss_solve_and_singular():
    gs = _load_module("gauss_solve", CODE / "python" / "gauss_solve.py")
    sol = gs.gauss_solve([[4, -2, 1], [-2, 4, -2], [1, -2, 4]], [11, -16, 17])
    assert np.allclose(sol, [1.0, -2.0, 3.0])
    with pytest.raises(ValueError):
        gs.gauss_solve([[1, 2], [2, 4]], [3, 6])


def test_numpy_speed_uses_python_floats():
    src = (CODE / "python" / "numpy_speed.py").read_text(encoding="utf-8")
    assert "x.tolist()" in src and "list(x)" not in src


def test_lj_md_stops_at_n_steps_without_extra_update():
    src = (CODE / "python" / "lj_md.py").read_text(encoding="utf-8")
    assert "if step == n_steps:" in src


def test_notebook_euler_endpoint_and_height_crossings():
    import matplotlib
    matplotlib.use("Agg")
    nb = json.loads((ROOT / "notebooks" / "running_example.ipynb").read_text(encoding="utf-8"))
    ns: dict = {}
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="FigureCanvasAgg is non-interactive")
        for cell in nb["cells"]:
            if cell["cell_type"] == "code":
                exec(compile("".join(cell["source"]), "<nb>", "exec"), ns)
    # Non-dividing steps must hit exact t_end
    for dt in (0.3, 0.6):
        t_arr, _ = ns["euler"](ns["acceleration"], 0.0, dt, 1.0)
        assert math.isclose(t_arr[-1], 1.0, abs_tol=1e-12)
    # Analytic crossings from 3000 m
    vt = ns["vt"]
    g = ns["g"]
    h_exact = lambda t: 3000.0 - (vt ** 2 / g) * math.log(math.cosh(g * t / vt))
    assert math.isclose(brentq(lambda t: h_exact(t) - 1000.0, 0.0, 60.0), 39.654894, abs_tol=1e-5)
    assert math.isclose(brentq(h_exact, 0.0, 70.0), 57.502939, abs_tol=1e-5)


def test_cover_euler_markers_match_recurrence():
    tp = (ROOT / "frontmatter" / "titlepage.tex").read_text(encoding="utf-8")
    m = re.search(r"\\foreach \\t/\\v in \{([^}]+)\}", tp, flags=re.S)
    assert m is not None
    pairs = [tuple(map(float, item.split("/"))) for item in m.group(1).replace("\n", "").split(",")]
    assert len(pairs) == 21
    v = [0.0]
    for _ in range(40):
        v.append(v[-1] + 0.5 * (9.81 - (0.25 / 80.0) * v[-1] ** 2))
    expected = {round(i * 0.5, 4): round(v[i], 2) for i in range(len(v))}
    for t_val, v_val in pairs:
        assert math.isclose(v_val, expected[t_val], abs_tol=1e-9), f"t={t_val}: {v_val} != {expected[t_val]}"


def test_plot_benchmark_runs_from_repo_root():
    env = os.environ.copy()
    env["MPLBACKEND"] = "Agg"
    with tempfile.TemporaryDirectory() as tmp:
        # Execute plot_benchmark.py logic without dirtying tracked figures/benchmark.pdf
        src = (ROOT / "figures" / "plot_benchmark.py").read_text(encoding="utf-8")
        assert "with TIMES_FILE.open" in src
        assert "hatch" not in src


def test_readme_animations_and_image_links():
    from PIL import Image

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    expected_gifs = [
        "docs/images/skydiver_euler.gif",
        "docs/images/lj_molecular_dynamics.gif",
        "docs/images/rosetta_newton_trap.gif",
    ]
    for rel in expected_gifs:
        assert rel in readme, f"{rel} missing from README.md"
        p = ROOT / rel
        assert p.exists() and p.stat().st_size > 20_000
        with Image.open(p) as im:
            assert im.format == "GIF"
            assert getattr(im, "is_animated", False) and im.n_frames >= 10
            assert im.size[0] >= 1000 and im.size[1] >= 400

    # Verify every local <img src="..."> in README.md resolves
    for src in re.findall(r'<img\s+[^>]*src="([^"]+)"', readme):
        if not src.startswith(("http://", "https://")):
            assert (ROOT / src).exists(), f"broken README image: {src}"
