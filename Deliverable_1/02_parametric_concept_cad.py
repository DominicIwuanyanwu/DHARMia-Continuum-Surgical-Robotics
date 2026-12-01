"""DHARMia D01 - parametric CAD envelope for a SINGLE hollow bending section.

NOT a functional robot design; no SMA, joints, cables, insulation, medical materials,
or anatomical sizing. Example outer/inner diameters are placeholders only.

Run: python 02_parametric_concept_cad.py
Requires: cadquery, numpy, matplotlib
Writes: cad/D01_concept_45deg.step / .stl and figures/D01_concept_45deg.png
"""
from pathlib import Path
import numpy as np
import math
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parent
CAD=OUT/"cad"
FIGURES=OUT/"figures"
CAD.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)
SEGMENT_LENGTH_MM=30.0  # placeholder
BEND_ANGLE_DEG=45.0     # placeholder, prescribed shape not actuator outcome
OUTER_DIAMETER_MM=4.0   # placeholder, NOT verified surgical clearance
LUMEN_DIAMETER_MM=2.5   # placeholder, NOT a functional working channel

assert OUTER_DIAMETER_MM > LUMEN_DIAMETER_MM > 0
assert SEGMENT_LENGTH_MM > 0

def geometry_curve(s):
    theta=math.radians(BEND_ANGLE_DEG)
    if abs(theta) < 1e-12:
        return (s, 0.0)
    k=theta/SEGMENT_LENGTH_MM
    return math.sin(k*s)/k, (1-math.cos(k*s))/k

# Start tangent +x, so the YZ circle is orthogonal to centreline.
path_pts=[geometry_curve(float(s)) for s in np.linspace(0, SEGMENT_LENGTH_MM, 32)]
path=cq.Workplane("XY").spline(path_pts, includeCurrent=False)
section=cq.Workplane("YZ").circle(OUTER_DIAMETER_MM/2).circle(LUMEN_DIAMETER_MM/2)
solid=section.sweep(path, isFrenet=True, transition="transformed")
shape=solid.val()
assert shape.isValid(), "CAD sweep invalid"
assert shape.Volume()>0
cq.exporters.export(solid, str(CAD/"D01_concept_45deg.step"))
cq.exporters.export(solid, str(CAD/"D01_concept_45deg.stl"), tolerance=0.08, angularTolerance=0.12)
print(f"CAD concept valid. Volume {shape.Volume():.2f} mm3")
print("Wrote STEP + STL (illustrative single hollow segment, not manufactured/tested)")

# Technical illustration: surface of curved tube with visible centreline and end section
phi=np.linspace(0,2*math.pi, 50)
s=np.linspace(0, SEGMENT_LENGTH_MM, 75)
x0=np.zeros((len(s),len(phi))); y0=np.zeros_like(x0); z0=np.zeros_like(x0)
for i,ss in enumerate(s):
    px,py=geometry_curve(float(ss))
    direction=math.radians(BEND_ANGLE_DEG)*ss/SEGMENT_LENGTH_MM
    radial=OUTER_DIAMETER_MM/2
    # local cross-section: in-plane normal (-sin, cos) plus z normal
    x0[i]=px-radial*np.sin(direction)*np.cos(phi)
    y0[i]=py+radial*np.cos(direction)*np.cos(phi)
    z0[i]=radial*np.sin(phi)
fig=plt.figure(figsize=(8,5),dpi=180); ax=fig.add_subplot(111,projection="3d")
ax.plot_surface(x0,y0,z0,color="#5A9CA4",shade=True, alpha=.94, linewidth=0, antialiased=True)
centres=np.array([geometry_curve(float(ss)) for ss in s]); ax.plot(centres[:,0],centres[:,1],np.zeros(len(s)),color="#233F50",lw=1.8,linestyle="--")
ax.scatter([0],[0],[0],color="#D68A68",s=45)
ax.view_init(elev=27, azim=-67)
ax.set_xlabel('x (mm)', labelpad=4); ax.set_ylabel('y (mm)', labelpad=4); ax.set_zlabel('z (mm)', labelpad=4)
ax.set_title('Preliminary CAD envelope - hollow bent section',fontsize=12)
ax.set_box_aspect((32,18,7)); ax.set_xlim(-1,31); ax.set_ylim(-4,16); ax.set_zlim(-4,4)
fig.text(.5,.04,'L=30 mm | OD=4 mm | lumen=2.5 mm | bend=45° (all design placeholders)',ha='center',fontsize=8.4,color="#4C606D")
fig.tight_layout(rect=(0,.07,1,1));fig.savefig(FIGURES/"D01_concept_45deg.png",bbox_inches='tight',dpi=190)
plt.close(fig)
