# Deliverable 2 — Variable curvature and SMA actuation modelling

This deliverable extends the initial single-section example to three independently bending sections and explores pitch-driven 3D geometry. These are research simulations, not experiments.

**Script:** [`03_variable_curvature_and_maps.py`](03_variable_curvature_and_maps.py)

## Simulation figures
![Local bending distributions](figures/D02_local_angles.png)
![Smooth and piecewise curvature comparison](figures/D02_smooth_curvature.png)
![Hypothetical SMA actuation map](figures/D02_actuation_map.png)
![3D tip pose](figures/D02_integrated_pose.png)

## Data
- [Pose results CSV](data/D02_pose_results.csv)
- [Rotation matrix CSV](data/D02_tip_rotation_matrix.csv)

The actuation model has not been calibrated for real hardware; synthetic curves should not be used as electrical operating instructions.
