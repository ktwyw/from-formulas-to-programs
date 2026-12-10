"""Generate three synchronized two-panel animations (GIFs) for the README,
powered directly by the models and code of From Formulas to Programs and styled
with the Josey et al. (Nature 636, 635-639, 2024) 14-stop colormap.

Outputs (written to docs/images/):
    skydiver_euler.gif          Hero animation (Chapters 3-14): refining the explicit
                                Euler time step on the falling-skydiver ODE alongside
                                its O(dt) convergence against exact v_t tanh(g t / v_t).
    lj_molecular_dynamics.gif   Chapter 3.17 (code/python/lj_md.py): 25 Lennard-Jones
                                particles in a 2D periodic box coloured by speed next
                                to live kinetic, potential and conserved total energy.
    rosetta_newton_trap.gif     Chapter 15 Rosetta Stone (13 languages): Newton's
                                quadratic root-finding iterations alongside composite
                                trapezoidal refinement of int_0^pi sin(x) dx.

Run from the repository root:
    python tools/make_animations.py
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Polygon
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "images"

# 14-stop diverging colormap adapted from Josey, S. A. et al., Nature 636, 635-639 (2024)
JOSEY_STOPS = [
    (128 / 255,  46 / 255, 128 / 255),  # 0  deep purple
    ( 89 / 255,  51 / 255, 115 / 255),  # 1  dark violet
    ( 77 / 255,  51 / 255, 153 / 255),  # 2  indigo
    ( 77 / 255, 102 / 255, 179 / 255),  # 3  cobalt blue
    ( 77 / 255, 153 / 255, 191 / 255),  # 4  cerulean / teal
    (153 / 255, 204 / 255, 230 / 255),  # 5  sky blue
    (224 / 255, 236 / 255, 243 / 255),  # 6  pale ice blue
    (251 / 255, 229 / 255, 216 / 255),  # 7  pale peach
    (251 / 255, 204 / 255, 180 / 255),  # 8  light apricot
    (245 / 255, 170 / 255, 137 / 255),  # 9  warm salmon
    (228 / 255, 128 / 255, 102 / 255),  # 10 coral
    (208 / 255,  85 / 255,  72 / 255),  # 11 vermilion
    (184 / 255,  37 / 255,  49 / 255),  # 12 crimson
    (153 / 255,  26 / 255,  38 / 255),  # 13 deep red
]
JOSEY_CMAP = LinearSegmentedColormap.from_list("josey2024", JOSEY_STOPS, N=256)

# Semantic palette drawn directly from Josey 2024 stops
C_INK = "#1b2430"
C_BLUE = "#4d66b3"      # stop 3
C_TEAL = "#4d99bf"      # stop 4
C_SKY = "#99cce6"       # stop 5
C_INDIGO = "#4d3399"    # stop 2
C_PURPLE = "#802e80"    # stop 0
C_CORAL = "#e48066"     # stop 10
C_CRIMSON = "#b82531"   # stop 12
C_DEEPRED = "#991a26"   # stop 13
C_PALE_WARM = "#fbe5d8" # stop 7
C_PALE_ICE = "#e0ecf3"  # stop 6


def _apply_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.9,
        "font.family": "DejaVu Sans",
        "font.size": 9.2,
        "axes.titlesize": 10.2,
        "axes.labelsize": 9.5,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "figure.dpi": 125,
    })


def _fig_to_pil(fig) -> Image.Image:
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba())
    return Image.fromarray(rgba[:, :, :3].copy(), mode="RGB")


def _save_gif(
    frames: list[Image.Image],
    path: Path,
    duration_ms: int = 90,
    start_hold: int = 10,
    end_hold: int = 18,
    colors: int = 128,
) -> None:
    """Save crisp, speckle-free scientific GIF using a shared adaptive palette."""
    all_frames = [frames[0]] * start_hold + frames + [frames[-1]] * end_hold
    sample_idx = np.linspace(0, len(frames) - 1, min(14, len(frames)), dtype=int)
    w, h = frames[0].size
    strip = Image.new("RGB", (w, h * len(sample_idx)))
    for k, idx in enumerate(sample_idx):
        strip.paste(frames[int(idx)], (0, k * h))
    master_pal = strip.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    quantized = [f.quantize(palette=master_pal, dither=Image.Dither.NONE) for f in all_frames]
    quantized[0].save(
        path,
        save_all=True,
        append_images=quantized[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
    )
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1e3:.0f} kB, {len(all_frames)} frames, {w}x{h})")


# ---------------------------------------------------------------------------
# 1. Hero GIF: Falling skydiver Euler step refinement + O(dt) convergence
# ---------------------------------------------------------------------------
def _euler_drag(dt: float, t_end: float = 20.0, m: float = 80.0, c: float = 0.25, g: float = 9.81):
    t_list = [0.0]
    v_list = [0.0]
    t_curr = 0.0
    while t_curr < t_end - 1e-12:
        h = min(dt, t_end - t_curr)
        v_prev = v_list[-1]
        v_list.append(v_prev + h * (g - (c / m) * v_prev * v_prev))
        t_curr = min(t_end, t_curr + h)
        t_list.append(t_curr)
    t_arr = np.array(t_list)
    v_arr = np.array(v_list)
    vt = math.sqrt(m * g / c)
    ve = vt * np.tanh(g * t_arr / vt)
    return t_arr, v_arr, ve, float(np.max(np.abs(v_arr - ve)))


def _heun_drag(dt: float, t_end: float = 20.0, m: float = 80.0, c: float = 0.25, g: float = 9.81):
    def f(v):
        return g - (c / m) * v * v
    t_list = [0.0]
    v_list = [0.0]
    t_curr = 0.0
    while t_curr < t_end - 1e-12:
        h = min(dt, t_end - t_curr)
        vn = v_list[-1]
        k1 = f(vn)
        k2 = f(vn + h * k1)
        v_list.append(vn + 0.5 * h * (k1 + k2))
        t_curr = min(t_end, t_curr + h)
        t_list.append(t_curr)
    t_arr = np.array(t_list)
    v_arr = np.array(v_list)
    vt = math.sqrt(m * g / c)
    ve = vt * np.tanh(g * t_arr / vt)
    return float(np.max(np.abs(v_arr - ve)))


def make_skydiver_euler() -> None:
    _apply_style()
    m, c, g, t_end = 80.0, 0.25, 9.81, 20.0
    vt = math.sqrt(m * g / c)
    tf = np.linspace(0.0, t_end, 400)
    vf = vt * np.tanh(g * tf / vt)

    # Smooth log-spaced sweep from dt = 4.0 s down to dt = 0.0625 s, pausing nicely at book default dt = 0.5 s
    dts_hi = np.geomspace(4.0, 0.5, 22)
    dts_lo = np.geomspace(0.5, 0.0625, 20)[1:]
    dt_schedule = list(dts_hi) + [0.5] * 8 + list(dts_lo)

    # Reference convergence curves on clean grid
    dt_ref = np.geomspace(4.0, 0.05, 50)
    err_euler_ref = [_euler_drag(d)[3] for d in dt_ref]
    err_heun_ref = [_heun_drag(d) for d in dt_ref]

    # Exact book checkpoints
    book_dts = [0.5, 0.25, 0.125, 0.0625]
    book_errs = [_euler_drag(d)[3] for d in book_dts]

    # Color mapping for error magnitude (high error = crimson, low error = cobalt/teal)
    norm_log = Normalize(vmin=math.log10(0.0625), vmax=math.log10(4.0))

    # High-contrast ramp from cobalt blue -> deep purple -> crimson (avoids pale center on white bg)
    high_contrast_cmap = LinearSegmentedColormap.from_list(
        "josey_lines", [JOSEY_STOPS[3], JOSEY_STOPS[0], JOSEY_STOPS[11], JOSEY_STOPS[12]], N=256
    )

    frames: list[Image.Image] = []
    fig = plt.figure(figsize=(9.2, 4.15))
    gs = GridSpec(1, 2, width_ratios=[1.15, 1.0], wspace=0.28, left=0.075, right=0.975, top=0.84, bottom=0.145)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    for dt in dt_schedule:
        t_arr, v_arr, ve_arr, max_err = _euler_drag(dt)
        frac = norm_log(math.log10(dt))  # 1 at coarse dt=4, 0 at fine dt=0.0625
        col = high_contrast_cmap(frac)

        # ---- Left panel: v(t) Euler vs exact ----
        ax1.clear()
        ax1.axhline(vt, ls="--", color="#666666", lw=1.0, zorder=1)
        ax1.text(19.6, vt + 1.5, f"terminal speed $v_\\mathrm{{t}} = {vt:.2f}$ m/s",
                 ha="right", va="bottom", fontsize=8.2, color="#444444")

        # Shaded error envelope between Euler piecewise-linear and exact solution
        v_euler_interp = np.interp(tf, t_arr, v_arr)
        ax1.fill_between(tf, vf, v_euler_interp, color=col, alpha=0.22, zorder=2)
        ax1.plot(tf, vf, "-", color=C_INK, lw=2.0, label="exact $v_\\mathrm{t}\\tanh(gt/v_\\mathrm{t})$", zorder=3)

        # Thin stride of markers if very fine so markers stay crisp and clean
        stride = max(1, len(t_arr) // 36)
        ax1.plot(t_arr, v_arr, "-", color=col, lw=1.4, alpha=0.85, zorder=4)
        ax1.plot(t_arr[::stride], v_arr[::stride], "o", ms=4.6, mfc="white", mec=col, mew=1.5,
                 label=f"Euler ($\\Delta t = {dt:.3g}$ s)", zorder=5)

        ax1.set_xlim(0, 20.0)
        ax1.set_ylim(0, 67.5)
        ax1.set_xlabel("time $t$ (s)")
        ax1.set_ylabel("speed $v$ (m/s)")
        ax1.set_title("Running example (all 13 languages): $m\\,dv/dt = mg - cv^2$", pad=8)
        ax1.grid(True, ls=":", alpha=0.35)
        ax1.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=8.3)

        tag_text = f"$\\Delta t = {dt:.3g}$ s   ({len(t_arr)-1} steps)"
        if abs(dt - 0.5) < 1e-9:
            tag_text += "  [book default]"
        ax1.text(
            0.03, 0.94, tag_text, transform=ax1.transAxes, ha="left", va="top", fontsize=8.4,
            fontweight="bold", color=C_DEEPRED if dt > 1.0 else C_INK,
            bbox=dict(boxstyle="round,pad=0.32", facecolor=C_PALE_WARM if abs(dt - 0.5) < 1e-9 else "white",
                      edgecolor=col, lw=1.1),
        )

        # ---- Right panel: log-log convergence ----
        ax2.clear()
        ax2.loglog(dt_ref, err_euler_ref, "-", color=C_CRIMSON, lw=1.9, alpha=0.45,
                   label="Euler error $\\propto \\Delta t$ (1st order)")
        ax2.loglog(dt_ref, err_heun_ref, "--", color=C_TEAL, lw=1.5, alpha=0.75,
                   label="Heun error $\\propto \\Delta t^2$ (2nd order)")
        # Highlight traced portion down to current dt
        mask = dt_ref >= dt - 1e-9
        ax2.loglog(dt_ref[mask], np.array(err_euler_ref)[mask], "-", color=C_CRIMSON, lw=2.4)
        ax2.scatter(book_dts, book_errs, s=26, color=C_INK, zorder=4, alpha=0.65,
                    label="book checkpoints (Ch. 3)")
        ax2.scatter([dt], [max_err], s=78, color=col, edgecolor="white", linewidth=1.4, zorder=6)
        ax2.axvline(dt, color=col, ls=":", lw=1.0, alpha=0.7)

        ax2.set_xlim(0.045, 5.5)
        ax2.set_ylim(2e-4, 20.0)
        ax2.invert_xaxis()
        ax2.set_xlabel("time step $\\Delta t$ (s)  [coarser $\\rightarrow$ finer]")
        ax2.set_ylabel("max speed error $|v_\\mathrm{Euler} - v_\\mathrm{exact}|$ (m/s)")
        ax2.set_title("Halving $\\Delta t$ halves the Euler error", pad=8)
        ax2.grid(True, which="major", ls=":", alpha=0.4)
        ax2.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=8.0)

        ax2.text(
            0.96, 0.94, f"max error = {max_err:.3f} m/s",
            transform=ax2.transAxes, ha="right", va="top", fontsize=8.6, fontweight="bold",
            color=C_DEEPRED if max_err > 1.0 else C_BLUE,
            bbox=dict(boxstyle="round,pad=0.32", facecolor="white", edgecolor=col, lw=1.1),
        )

        frames.append(_fig_to_pil(fig))

    plt.close(fig)
    _save_gif(frames, OUT_DIR / "skydiver_euler.gif", duration_ms=90, start_hold=10, end_hold=20, colors=128)


# ---------------------------------------------------------------------------
# 2. Molecular Dynamics GIF: 25 Lennard-Jones particles (code/python/lj_md.py)
# ---------------------------------------------------------------------------
def make_lj_md() -> None:
    _apply_style()
    rng = np.random.default_rng(seed=1)
    n_side = 5
    N = n_side ** 2
    L = 7.5
    dt = 0.005
    n_steps = 2000

    grid = (np.arange(n_side) + 0.5) * (L / n_side)
    pos = np.array([[x, y] for x in grid for y in grid], dtype=float)
    vel = rng.normal(0.0, 1.0, size=(N, 2))
    vel -= vel.mean(axis=0)

    def forces_and_energy(p):
        d = p[:, None, :] - p[None, :, :]
        d -= L * np.round(d / L)
        r2 = np.sum(d ** 2, axis=2)
        np.fill_diagonal(r2, np.inf)
        inv6 = 1.0 / r2 ** 3
        U = 0.5 * np.sum(4.0 * (inv6 ** 2 - inv6))
        fmag = 24.0 * (2.0 * inv6 ** 2 - inv6) / r2
        F = np.sum(fmag[:, :, None] * d, axis=1)
        return F, float(U)

    F, U = forces_and_energy(pos)
    pos_hist, vel_hist, t_hist, K_hist, U_hist = [], [], [], [], []
    for step in range(n_steps + 1):
        K = 0.5 * float(np.sum(vel ** 2))
        if step % 25 == 0:
            pos_hist.append(pos.copy())
            vel_hist.append(vel.copy())
            t_hist.append(step * dt)
            K_hist.append(K)
            U_hist.append(U)
        if step == n_steps:
            break
        vel += 0.5 * dt * F
        pos += dt * vel
        pos %= L
        F, U = forces_and_energy(pos)
        vel += 0.5 * dt * F

    t_arr = np.array(t_hist)
    K_arr = np.array(K_hist)
    U_arr = np.array(U_hist)
    E_arr = K_arr + U_arr
    speeds = [np.linalg.norm(v, axis=1) for v in vel_hist]
    vmax = float(np.percentile(np.concatenate(speeds), 98))
    norm_v = Normalize(vmin=0.0, vmax=max(2.6, vmax))

    fig = plt.figure(figsize=(9.2, 4.15))
    ax1 = fig.add_axes([0.062, 0.145, 0.315, 0.70])
    cax = fig.add_axes([0.388, 0.145, 0.017, 0.70])
    ax2 = fig.add_axes([0.555, 0.145, 0.420, 0.70])

    # Static colorbar for particle speed
    sm = plt.cm.ScalarMappable(norm=norm_v, cmap=JOSEY_CMAP)
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label("particle speed $|\\mathbf{v}_i|$ (reduced)", fontsize=8.5, labelpad=6)
    cb.ax.tick_params(labelsize=8.0)

    frames: list[Image.Image] = []
    # Sample 54 frames across t = 0..10 for smooth, compact GIF
    frame_indices = np.linspace(0, len(t_arr) - 1, 54, dtype=int)
    for fi in frame_indices:
        p = pos_hist[fi]
        v = vel_hist[fi]
        sp = speeds[fi]

        # ---- Left panel: 2D periodic box ----
        ax1.clear()
        ax1.set_facecolor("#fafbfd")
        # Short fading trails (skip jumps across periodic boundaries)
        for trail_k in range(max(0, fi - 4), fi):
            p_a, p_b = pos_hist[trail_k], pos_hist[trail_k + 1]
            alpha = 0.14 + 0.14 * (trail_k - max(0, fi - 4))
            for i in range(N):
                if np.linalg.norm(p_b[i] - p_a[i]) < L * 0.45:
                    ax1.plot([p_a[i, 0], p_b[i, 0]], [p_a[i, 1], p_b[i, 1]],
                             color=JOSEY_CMAP(norm_v(sp[i])), lw=1.2, alpha=alpha, zorder=2)

        ax1.quiver(p[:, 0], p[:, 1], v[:, 0], v[:, 1], angles="xy", scale_units="xy", scale=3.2,
                   color="#334455", alpha=0.55, width=0.006, headwidth=3.5, zorder=3)
        ax1.scatter(p[:, 0], p[:, 1], c=sp, cmap=JOSEY_CMAP, norm=norm_v, s=165,
                    edgecolor=C_INK, linewidth=0.9, zorder=4)
        ax1.set_xlim(0, L)
        ax1.set_ylim(0, L)
        ax1.set_aspect("equal")
        ax1.set_xlabel("$x / \\sigma$")
        ax1.set_ylabel("$y / \\sigma$")
        ax1.set_title(f"2D Lennard-Jones fluid ($N=25$, $t = {t_arr[fi]:.2f}$)", pad=8)
        ax1.set_xticks([0, 2.5, 5.0, 7.5])
        ax1.set_yticks([0, 2.5, 5.0, 7.5])

        # ---- Right panel: live K, U, E energy traces ----
        ax2.clear()
        ax2.axhline(E_arr[0], color="#888888", ls=":", lw=0.9)
        ax2.plot(t_arr[:fi + 1], K_arr[:fi + 1], color=C_CRIMSON, lw=1.8, label="kinetic $K$")
        ax2.plot(t_arr[:fi + 1], U_arr[:fi + 1], color=C_BLUE, lw=1.8, label="potential $U$")
        ax2.plot(t_arr[:fi + 1], E_arr[:fi + 1], color=C_INK, lw=2.2, label="total $E = K + U$")
        ax2.scatter([t_arr[fi]] * 3, [K_arr[fi], U_arr[fi], E_arr[fi]],
                    c=[C_CRIMSON, C_BLUE, C_INK], s=36, zorder=5)
        ax2.axvline(t_arr[fi], color="#aaaaaa", ls="--", lw=0.8)

        ax2.set_xlim(0, 10.0)
        ax2.set_ylim(-44, 42)
        ax2.set_xlabel("reduced time $t$ ($\\Delta t = 0.005$, 2000 steps)")
        ax2.set_ylabel("energy (reduced units $\\varepsilon$)")
        ax2.set_title("Velocity Verlet conserves total energy $E = K + U$", pad=8)
        ax2.grid(True, ls=":", alpha=0.35)
        ax2.legend(loc="upper right", ncol=3, frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=8.0)

        drift = abs(E_arr[fi] - E_arr[0])
        ax2.text(
            0.03, 0.04,
            f"step {int(round(t_arr[fi]/dt)):4d}:  $E = {E_arr[fi]:+.4f}$   ($|\\Delta E| = {drift:.4f}$)",
            transform=ax2.transAxes, ha="left", va="bottom", fontsize=8.2, fontweight="bold",
            color=C_INK,
            bbox=dict(boxstyle="round,pad=0.28", facecolor=C_PALE_ICE, edgecolor=C_BLUE, lw=1.0),
        )

        frames.append(_fig_to_pil(fig))

    plt.close(fig)
    _save_gif(frames, OUT_DIR / "lj_molecular_dynamics.gif", duration_ms=85, start_hold=8, end_hold=16, colors=128)


# ---------------------------------------------------------------------------
# 3. Rosetta Stone GIF: Newton's method + Trapezoidal rule (Chapter 15)
# ---------------------------------------------------------------------------
def make_rosetta_newton_trap() -> None:
    _apply_style()

    # Exact Newton iterates for f(x) = x^3 - 2x - 5 from x0 = 2.0
    f = lambda x: x ** 3 - 2.0 * x - 5.0
    df = lambda x: 3.0 * x ** 2 - 2.0
    xs = [2.0]
    for _ in range(5):
        xs.append(xs[-1] - f(xs[-1]) / df(xs[-1]))
    root = xs[-1]

    # Paired stages (6 discrete teaching stages, held smoothly so students can read each iteration!)
    trap_ns = [2, 4, 8, 16, 32, 100]
    x_curve = np.linspace(1.78, 2.24, 300)
    s_curve = np.linspace(0.0, math.pi, 300)

    fig = plt.figure(figsize=(9.2, 4.15))
    gs = GridSpec(1, 2, width_ratios=[1.0, 1.05], wspace=0.25, left=0.07, right=0.975, top=0.84, bottom=0.145)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    frames: list[Image.Image] = []
    # Repeat each of the 6 stages cleanly (with sub-steps showing tangent draw + next iterate)
    for stage in range(6):
        # Sub-frame a: highlight current iterate; sub-frame b: draw tangent to next iterate
        for sub in range(2 if stage < 5 else 1):
            ax1.clear()
            ax1.axhline(0.0, color="#666666", lw=0.9)
            ax1.plot(x_curve, f(x_curve), color=C_INK, lw=2.0, label="$f(x) = x^3 - 2x - 5$")
            ax1.scatter([root], [0.0], marker="*", s=110, color=C_DEEPRED, zorder=6, label=f"root $x^* = {root:.6f}\\ldots$")

            # Draw previous iterations faintly
            for k in range(stage):
                xk, xnext = xs[k], xs[k + 1]
                ax1.plot([xk, xk], [0, f(xk)], ":", color=C_SKY, lw=1.0)
                ax1.plot([xk, xnext], [f(xk), 0], "-", color=C_SKY, lw=1.1, alpha=0.7)
                ax1.scatter([xk], [f(xk)], s=28, color=C_TEAL, alpha=0.65, zorder=4)

            xk = xs[stage]
            yk = f(xk)
            col_k = JOSEY_CMAP(0.18 + 0.14 * stage)
            ax1.plot([xk, xk], [0, yk], "--", color=col_k, lw=1.2)
            ax1.scatter([xk], [yk], s=64, color=col_k, edgecolor="white", linewidth=1.2, zorder=5)

            if stage < 5 and sub == 1:
                xnext = xs[stage + 1]
                ax1.plot([xk, xnext], [yk, 0.0], "-", color=C_CRIMSON, lw=1.9, label="tangent line")
                ax1.scatter([xnext], [0.0], s=58, color=C_CRIMSON, edgecolor="white", linewidth=1.1, zorder=6)

            ax1.set_xlim(1.80, 2.22)
            ax1.set_ylim(-2.6, 2.2)
            ax1.set_xlabel("$x$")
            ax1.set_ylabel("$f(x)$")
            ax1.set_title("Task 1 — Newton's method (5 iterations)", pad=8)
            ax1.grid(True, ls=":", alpha=0.35)
            ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=8.0)

            err_x = abs(xk - root)
            if err_x > 1e-15:
                exp_x = int(math.floor(math.log10(err_x)))
                man_x = err_x / (10.0 ** exp_x)
                err_line = f"$|x_{stage} - x^*| = {man_x:.2f} \\times 10^{{{exp_x}}}$"
            else:
                err_line = f"$|x_{stage} - x^*| < 10^{{-15}}$ (machine $\\varepsilon$)"
            ax1.text(
                0.97, 0.06,
                f"iter {stage}: $x_{stage} = {xk:.10f}$\n{err_line}",
                transform=ax1.transAxes, ha="right", va="bottom", fontsize=8.1, fontweight="bold",
                color=C_INK,
                bbox=dict(boxstyle="round,pad=0.32", facecolor=C_PALE_WARM if stage == 5 else "white",
                          edgecolor=C_CRIMSON if stage == 5 else C_BLUE, lw=1.0),
            )

            # ---- Right panel: Trapezoidal rule refinement ----
            n = trap_ns[stage]
            ax2.clear()
            ax2.plot(s_curve, np.sin(s_curve), color=C_INK, lw=2.1, label="exact $\\sin x$ ($\\int_0^\\pi = 2$)", zorder=5)

            x_nodes = np.linspace(0.0, math.pi, n + 1)
            y_nodes = np.sin(x_nodes)
            h = math.pi / n
            t_val = h * (0.5 * (y_nodes[0] + y_nodes[-1]) + float(np.sum(y_nodes[1:-1])))
            t_err = abs(t_val - 2.0)

            # Fill each trapezoid with a harmonious colour across the Josey colormap
            for j in range(n):
                xm = 0.5 * (x_nodes[j] + x_nodes[j + 1]) / math.pi
                poly = Polygon(
                    [(x_nodes[j], 0.0), (x_nodes[j], y_nodes[j]),
                     (x_nodes[j + 1], y_nodes[j + 1]), (x_nodes[j + 1], 0.0)],
                    closed=True,
                    facecolor=JOSEY_CMAP(0.18 + 0.68 * xm),
                    edgecolor="white" if n <= 32 else "none",
                    linewidth=0.8 if n <= 16 else 0.35,
                    alpha=0.78,
                    zorder=2,
                )
                ax2.add_patch(poly)
            if n <= 32:
                ax2.plot(x_nodes, y_nodes, "o-", ms=3.5 if n <= 16 else 2.2, color=C_DEEPRED, lw=0.9, zorder=4)

            ax2.set_xlim(0.0, math.pi)
            ax2.set_ylim(0.0, 1.18)
            ax2.set_xticks([0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi])
            ax2.set_xticklabels(["0", "$\\pi/4$", "$\\pi/2$", "$3\\pi/4$", "$\\pi$"])
            ax2.set_xlabel("$x$")
            ax2.set_ylabel("$\\sin x$")
            ax2.set_title(f"Task 2 — Trapezoidal rule ($n = {n}$ panels)", pad=8)
            ax2.grid(True, ls=":", alpha=0.35)
            ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=8.0)

            exp_t = int(math.floor(math.log10(t_err)))
            man_t = t_err / (10.0 ** exp_t)
            ax2.text(
                0.50, 0.14,
                f"$T_{{{n}}} = {t_val:.12f}$\nerror $|T_n - 2| = {man_t:.2f} \\times 10^{{{exp_t}}}$",
                transform=ax2.transAxes, ha="center", va="bottom", fontsize=8.3, fontweight="bold",
                color=C_INK,
                bbox=dict(boxstyle="round,pad=0.34", facecolor="white", edgecolor=C_INDIGO, lw=1.0, alpha=0.94),
            )

            # Hold each conceptual step long enough to read clearly
            repeat = 8 if stage < 5 else 14
            frame_img = _fig_to_pil(fig)
            frames.extend([frame_img] * repeat)

    plt.close(fig)
    _save_gif(frames, OUT_DIR / "rosetta_newton_trap.gif", duration_ms=100, start_hold=4, end_hold=12, colors=128)


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    make_skydiver_euler()
    make_lj_md()
    make_rosetta_newton_trap()
