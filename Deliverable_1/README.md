# Deliverable 1 — Single-section bending and CAD concept

This deliverable contains a constant-curvature model of a single flexible section and an illustrative hollow-tube CAD envelope. It represents early computational research, not a physical robot.

## Scripts
- [`01_single_segment_geometry.py`](01_single_segment_geometry.py) calculates section geometry and creates bending plots.
- [`02_parametric_concept_cad.py`](02_parametric_concept_cad.py) creates a preliminary hollow-tube CAD concept (requires CadQuery).

## Figures
![Bending model](figures/D01_shape_curves.png)
![Effect of length](figures/D01_length_sensitivity.png)
![CAD envelope](figures/D01_concept_45deg.png)

## Results and CAD files
- [Geometry results CSV](data/D01_results.csv)
- [STEP CAD model](cad/D01_concept_45deg.step)
- [STL mesh](cad/D01_concept_45deg.stl)

All dimensions are illustrative, not validated anatomical or device requirements.
