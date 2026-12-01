"""DHARMia Deliverable 01 - initial single-segment geometry study.

Educational kinematics baseline, NOT a physical or clinically validated robot.
All dimensions, angles and design variations are EXAMPLES until agreed with supervisor.

Uses the planar constant-curvature assumption. This describes geometry only:
there is NO actuator force, SMA heating, stiffness, tissue contact or safety model.

Run:
    python 01_single_segment_geometry.py
Dependencies:
    numpy, matplotlib
Files written in the figures/ and data/ folders:
    D01_shape_curves.png, D01_length_sensitivity.png, D01_results.csv
"""
from pathlib import Path
import csv
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
FIGURES = OUT / "figures"
DATA = OUT / "data"
FIGURES.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)
REFERENCE_LENGTH_MM = 30.0  # hypothetical illustration, not surgical specification
BEND_ANGLES_DEG = (0, 15, 30, 45)
LENGTHS_FOR_SENSITIVITY_MM = (20.0, 30.0, 40.0)


def backbone_points(length_mm: float, bend_deg: float, n: int = 240):
    """One circular arc, with its base at (0, 0) pointing along +x."""
    if length_mm <= 0:
        raise ValueError("Length must be greater than zero.")
    s = np.linspace(0.0, length_mm, n)
    theta = math.radians(bend_deg)
    if abs(theta) < 1e-12:
        return s, np.zeros_like(s)
    kappa = theta / length_mm  # signed curvature in 1/mm
    return np.sin(kappa * s) / kappa, (1.0 - np.cos(kappa * s)) / kappa


def kinematics(length_mm: float, bend_deg: float):
    """Return arc curvature, radius, tip x/y and angle; radius inf for straight."""
    x, y = backbone_points(length_mm, bend_deg)
    theta = math.radians(bend_deg)
    return {
        "length_mm": length_mm,
        "bend_deg": bend_deg,
        "curvature_per_mm": theta / length_mm,
        "radius_mm": length_mm / abs(theta) if abs(theta) > 1e-12 else math.inf,
        "tip_x_mm": float(x[-1]),
        "tip_y_mm": float(y[-1]),
        "tip_direction_deg": bend_deg,
    }


def test_geometry():
    """Simple reproducibility checks; not experimental validation."""
    s = kinematics(30.0, 0.0)
    assert abs(s["tip_x_mm"] - 30.0) < 1e-10
    assert abs(s["tip_y_mm"]) < 1e-10
    v = kinematics(30.0, 45.0)
    assert math.isclose(v["radius_mm"], 30 / math.radians(45), rel_tol=1e-9)
    assert math.isclose(v["tip_x_mm"], v["radius_mm"] * math.sin(math.radians(45)), rel_tol=1e-9)
    assert math.isclose(v["tip_y_mm"], v["radius_mm"] * (1-math.cos(math.radians(45))), rel_tol=1e-9)
    print("Geometric self-checks: PASS (analytical identities, not physical tests)")


def make_shape_figure():
    fig, ax = plt.subplots(figsize=(8.6, 5.3), dpi=150)
    colors = ["#7B8790", "#4A8E97", "#2F6279", "#D38B69"]
    for angle, c in zip(BEND_ANGLES_DEG, colors):
        x, y = backbone_points(REFERENCE_LENGTH_MM, angle)
        ax.plot(x, y, lw=3, color=c, label=f"{angle}°")
        ax.scatter(x[-1], y[-1], s=35, color=c, edgecolors="white", zorder=5)
    ax.scatter(0, 0, marker="s", s=42, color="#273644", label="Fixed base", zorder=6)
    ax.set_xlim(-1, 32); ax.set_ylim(-1.0, 16)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("Forward distance x (mm)")
    ax.set_ylabel("Sideways distance y (mm)")
    ax.set_title("One-section bending: constant-curvature baseline", fontsize=13, pad=14)
    ax.grid(alpha=0.16); ax.legend(frameon=False, ncol=5, loc="upper left", fontsize=9)
    fig.text(.5,.015,"L = 30 mm (illustrative). Geometric prediction only - no actuation or contact model.", ha="center", fontsize=8.4, color="#52636E")
    fig.tight_layout(rect=[0,.035,1,1]); fig.savefig(FIGURES / "D01_shape_curves.png", dpi=210, bbox_inches="tight")
    plt.close(fig)


def make_sensitivity_figure():
    fig, ax = plt.subplots(figsize=(8.6, 5.0), dpi=150)
    sweep = np.linspace(0, 60, 121)
    for length, color in zip(LENGTHS_FOR_SENSITIVITY_MM, ["#7D8D9B", "#2C7287", "#D58B6A"]):
        yy = [kinematics(length, float(a))["tip_y_mm"] for a in sweep]
        ax.plot(sweep, yy, label=f"L = {length:.0f} mm", color=color, lw=2.5)
        at45 = kinematics(length, 45)["tip_y_mm"]
        ax.scatter([45],[at45],color=color,s=36,zorder=4)
        ax.annotate(f"{at45:.1f} mm", (45,at45), xytext=(5,4),textcoords="offset points", fontsize=8.5)
    ax.set_xlabel("Bend angle (degrees)"); ax.set_ylabel("Sideways tip deflection y (mm)")
    ax.set_title("Sensitivity: length changes tip deflection", fontsize=13, pad=12)
    ax.grid(alpha=.16); ax.legend(frameon=False)
    fig.text(.5,.015,"Illustrative lengths - not anatomy, not forces, not measured prototype behaviour.", ha="center", fontsize=8.4,color="#52636E")
    fig.tight_layout(rect=[0,.035,1,1]); fig.savefig(FIGURES / "D01_length_sensitivity.png", dpi=210, bbox_inches="tight")
    plt.close(fig)


def main():
    test_geometry()
    rows = [kinematics(REFERENCE_LENGTH_MM,a) for a in BEND_ANGLES_DEG]
    rows += [kinematics(L,45.0) for L in LENGTHS_FOR_SENSITIVITY_MM if L != REFERENCE_LENGTH_MM]
    with (DATA / "D01_results.csv").open("w",newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    make_shape_figure(); make_sensitivity_figure()
    print("Angle (deg)   Tip x (mm)   Tip y (mm)   Radius (mm)")
    for rec in rows[:len(BEND_ANGLES_DEG)]:
        radius = "inf" if math.isinf(rec["radius_mm"]) else f'{rec["radius_mm"]:.2f}'
        print(f'{rec["bend_deg"]:11.1f}  {rec["tip_x_mm"]:11.2f}  {rec["tip_y_mm"]:11.2f}  {radius:>11}')
    print("Saved D01_results.csv, D01_shape_curves.png, D01_length_sensitivity.png")

if __name__ == "__main__":
    main()
