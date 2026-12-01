# DHARMia — Continuum Surgical Robotics

**Early-stage modelling and CAD research for a flexible robotic instrument**  
MSc Robotics & Artificial Intelligence | Queen Mary University of London

![Simulated 3D continuum robot](Deliverable_2/figures/D02_integrated_pose.png)

> **Research status:** This is a public record of the work completed for **Deliverables 1 and 2**. The models are computational demonstrations with illustrative dimensions and assumptions. No physical medical robot or clinical testing is presented here. Subsequent research developments are not published in this repository.

## Project overview

DHARMia stands for **Distributed Hybrid Actuation for Robotic Minimally invasive Endoluminal Intervention**. The broader research explores flexible instruments that could navigate narrow, curved passages encountered in some head and neck procedures. Long-term concepts include controlled bending, adjustable stiffness and tissue-contact awareness.

My contribution in these first two deliverables focused on the **shape and movement of flexible robot sections**, preliminary CAD geometry and exploratory shape-memory alloy (SMA) actuation models.

## Deliverable 1 — Initial bending model and CAD concept

I developed a **2D constant-curvature model** of one flexible section. The model calculates its centreline, bending radius and tip position at different bend angles. I also made a preliminary hollow curved-tube CAD envelope as a geometry concept.

**Python scripts:** [`01_single_segment_geometry.py`](Deliverable_1/01_single_segment_geometry.py) · [`02_parametric_concept_cad.py`](Deliverable_1/02_parametric_concept_cad.py)  
**Outputs:** [All figures](Deliverable_1/figures) · [CSV results](Deliverable_1/data/D01_results.csv) · [STEP model](Deliverable_1/cad/D01_concept_45deg.step) · [STL model](Deliverable_1/cad/D01_concept_45deg.stl)

![Single-section bending simulation](Deliverable_1/figures/D01_shape_curves.png)

*Figure 1. Predicted bending for a 30 mm example section at 0°, 15°, 30° and 45°.*

![Preliminary hollow CAD shape](Deliverable_1/figures/D01_concept_45deg.png)

*Figure 2. Preliminary curved-tube CAD envelope. Dimensions are illustrative only.*

For a 30 mm example section at 45°, the geometric model gives a **27.01 mm** forward tip position, **11.19 mm** sideways offset and **38.20 mm** bending radius. These are computed values, not measured robot performance.

[Read the Deliverable 1 summary](Deliverable_1/README.md)

## Deliverable 2 — Variable curvature, SMA actuation and 3D pose

I extended the model to **three locally bending sections** to explore why it matters where along the robot a bend takes place. I compared piecewise-constant and smooth assumed curvature profiles, built an exploratory mapping from SMA activation input to spring pitch change, and connected local pitch changes to 3D tip position and orientation.

**Python script:** [`03_variable_curvature_and_maps.py`](Deliverable_2/03_variable_curvature_and_maps.py)  
**Outputs:** [All figures](Deliverable_2/figures) · [Pose CSV](Deliverable_2/data/D02_pose_results.csv) · [Rotation matrix CSV](Deliverable_2/data/D02_tip_rotation_matrix.csv)

![Comparison of bend distributions](Deliverable_2/figures/D02_local_angles.png)

*Figure 3. Different bend distributions can produce different tip positions even with the same overall bending angle.*

![SMA current-time exploratory mapping](Deliverable_2/figures/D02_actuation_map.png)

*Figure 4. Hypothetical actuation map; not a measured response or a set of hardware operating instructions.*

![Integrated 3D pose](Deliverable_2/figures/D02_integrated_pose.png)

*Figure 5. An illustrative 3D model predicting the backbone and tip direction from assumed local pitch changes.*

For the 30 mm example with a total bend of 45°, the sideways tip position ranged from about **5.42 mm** to **16.45 mm** depending on where the bending occurred. A separate simulated 3D example predicted a tip at **(27.30, 8.28, 3.66) mm**.

[Read the Deliverable 2 summary](Deliverable_2/README.md)

## Folder structure

```text
DHARMia-Continuum-Surgical-Robotics/
├── README.md
├── requirements.txt
├── requirements-cad.txt
├── Deliverable_1/
│   ├── README.md
│   ├── 01_single_segment_geometry.py
│   ├── 02_parametric_concept_cad.py
│   ├── figures/                  # Generated plots + concept image
│   ├── data/                     # Geometry calculation CSV
│   └── cad/                      # STEP and STL models
└── Deliverable_2/
    ├── README.md
    ├── 03_variable_curvature_and_maps.py
    ├── figures/                  # Plots and 3D simulations
    └── data/                     # Pose and rotation CSV outputs
```

## Run the simulations

You will need Python 3 and the dependencies in `requirements.txt`. From the repository's top-level folder on Windows (PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Deliverable_1/01_single_segment_geometry.py
.\.venv\Scripts\python.exe Deliverable_2/03_variable_curvature_and_maps.py
```

On macOS or Linux, use `python3 -m venv .venv`, then substitute `.venv/bin/python` for `.\.venv\Scripts\python.exe`.

The **optional CAD generator** requires CadQuery, which can be installed from `requirements-cad.txt`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-cad.txt
.\.venv\Scripts\python.exe Deliverable_1/02_parametric_concept_cad.py
```

Scripts save results into the relevant `figures`, `data` and `cad` subfolders. The existing outputs are already included, so you can browse them without running Python.

## Scope and limitations

- The values shown come from assumed geometries and computational models; **they are not measurements of a physical surgical robot**.
- The current-to-pitch model is exploratory and based partly on assumptions. It is **not validated** for variable-current heating, cooling, repeated actuation or safe device operation.
- The CAD model shows an illustrative curved hollow section, not a tested or manufactured surgical device.
- No clinical performance, patient safety or medical benefit has been demonstrated.

## Literature starting points

- Sonaike et al. (2020), *Exploiting the Morphology of a Shape Memory Spring as the Active Backbone of a Highly Dexterous Tendril Robot*. [DOI](https://doi.org/10.1109/IROS45743.2020.9341692)
- Sadati et al. (2018), *Three-Dimensional-Printable Thermoactive Helical Interface With Decentralized Morphological Stiffness Control for Continuum Manipulators*. [DOI](https://doi.org/10.1109/LRA.2018.2805163)
- Blanc, Delchambre & Lambert (2017), *Flexible Medical Devices: Review of Controllable Stiffness Solutions*. [DOI](https://doi.org/10.3390/act6030023)

*The published models and research papers are reference material; their results are not experimental validation of the DHARMia concepts presented here.*
