"""Plot the Chapter 15 benchmark times from code/bench/times.txt."""
from pathlib import Path
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
TIMES_FILE = HERE.parent / "code" / "bench" / "times.txt"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["TeX Gyre Pagella", "Palatino", "DejaVu Serif"],
    "font.size": 11,
})

with TIMES_FILE.open(encoding="utf-8") as fh:
    rows = [line.split() for line in fh if line.strip() and not line.startswith("#")]

labels = {
    "C#(Mono)": "C# (Mono)",
    "Python+NumPy": "Python + NumPy (vectorised)",
    "Python-loop": "Python (pure loop)",
    "Octave-vec": "Octave (vectorised)",
    "Octave-loop": "Octave (loop)",
    "R-vec": "R (vectorised)",
    "R-loop": "R (loop)",
}
rows.sort(key=lambda r: float(r[1]))
names = [labels.get(r[0], r[0]) for r in rows]
t = [float(r[1]) for r in rows]

fig, ax = plt.subplots(figsize=(6.4, 4.4))
colors = ["#c8922a" if "vectorised" in n else "#12497a" for n in names]
ax.barh(range(len(t)), t, color=colors, edgecolor="none")
ax.set_yticks(range(len(t)), names, fontsize=10)
ax.invert_yaxis()
ax.set_xscale("log")
ax.set_xlabel("run time (s), log scale")
for i, v in enumerate(t):
    ax.text(v * 1.08, i, f"{v:.2f} s", va="center", fontsize=9)
ax.set_xlim(0.03, 80)
ax.tick_params(direction="in", top=True, right=True, which="both")
fig.tight_layout()
fig.savefig(HERE / "benchmark.pdf")
