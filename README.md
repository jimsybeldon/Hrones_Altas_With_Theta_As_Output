# Four-Bar Linkage Synthesis

This project explores planar four-bar linkages, their coupler-point paths, and
how closely those paths pass through selected precision points. It includes a
single-linkage synthesis example, a separate multi-seed atlas experiment, and
tools for motion analysis and visualization.

## Quick start (Windows PowerShell)

Run these commands from the project root. Python 3.11 or newer is required.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install scipy PyYAML
New-Item -ItemType Directory -Force -Path .\results\logs | Out-Null
.\.venv\Scripts\python.exe main.py
```

Use an installed Python version of 3.11 or newer if `py -3.11` is unavailable.
The extra install is needed because the current `requirements.txt` does not
list SciPy or PyYAML, although the main program imports them. NumPy,
Matplotlib, and their listed dependencies are installed from that file.

The program logs progress and the best parameters to
[`results/logs/universe.log`](results/logs/); it does not print the results to
the console. After refinement, a Matplotlib window displays the best refined
trajectory and the target points. Close the window to finish. Refining ten
candidates can take several minutes.

For a non-interactive run, set `$env:MPLBACKEND = "Agg"` before running the
program; the plot will not be displayed or saved. The log directory must
exist because the logging setup does not create it.

Open [`fourbar_pipeline_example.ipynb`](fourbar_pipeline_example.ipynb) for an
interactive walkthrough of synthesis, refinement, motion checks, and the
JSON-driven atlas. Install `ipykernel` in the project environment and select
that environment as the notebook kernel.

## Main example: inputs and geometry

Edit [`main.py`](main.py) to change `precision_pts` and the initial `A`, `B`,
and `C` values. The fixed input length `INPUT_LEN` is in
[`fourbar_synthesis/config.py`](fourbar_synthesis/config.py).

```text
       moving B o-----------o moving C
                \   A       /
     input_len   \         / B
                  \       /
       fixed A_pt  o-----o  fixed D_pt
                      C
```

In the main example, `A` is the coupler length, `B` is the rocker length,
and `C` is the distance between fixed pivots `(0, 0)` and `(C, 0)`. These
uppercase length names are distinct from the pivot names used inside
`trajectory.py`. A candidate coupler point `(cx, cy)` is expressed in a
local coordinate frame at moving pivot B, with its x-axis along the coupler.
Precision points are `[x, y]` pairs in global coordinates. Use consistent
length units throughout.

## Main program flow

```mermaid
flowchart TD
    M["main.py: points, lengths"] --> U["universe.evaluate_linkage"]
    Y["settings.yaml: logging"] --> M
    K["config.py: INPUT_LEN"] --> M
    U --> F["classification: Grashof / input filter"]
    F --> G["coupler_grid: candidate points"]
    G --> T["trajectory: sample crank rotation"]
    T --> C["closure: circle intersections and continuity"]
    T --> E["evaluation: nearest-point error"]
    E --> R["rank and return up to 10 candidates"]
    R --> O["refinement: SciPy least_squares"]
    O --> T
    O --> P["regenerate best path and plot"]
    M --> L["results/logs/universe.log"]
```

1. `evaluate_linkage` filters the input geometry and creates a grid of local
   coupler points. For each point, `generate_trajectory` samples the crank
   over one revolution and computes the moving joint with circle
   intersections. It selects the next intersection nearest the previous one.
2. `trajectory_error` sums the squared distances from each precision point
   to its nearest **sampled** path point. The lowest-error candidates are
   returned as `(error, coupler_point, trajectory)` tuples.
3. `refine_candidate` varies `A`, `B`, `C`, `cx`, and `cy` using SciPy
   least squares; the input length stays fixed. Its reported `cost` is one
   half of the sum of squared residuals, so it is half the equivalent
   `trajectory_error`, not the same numerical quantity.
4. `main.py` selects the lowest-cost result, logs its parameters, regenerates
   its trajectory, and plots it against the precision points.

The default path has 360 samples, including both endpoints of the revolution.
The current grid uses 0.5 spacing, with x sampled from -2 up to `A + 2` and y
from -2 through 2. These values come from the code, not `settings.yaml`.

## Multi-seed atlas and inferred angles

The atlas script is a separate workflow; it does **not** run when `main.py`
is run.

```powershell
.\.venv\Scripts\python.exe -m scripts.generate_universe
```

When prompted, enter `2` to use precision points 1 and 3, or `3` to use all
three. The script loads the following files from the project root:

| File | Contents and use |
| --- | --- |
| [`data/precision_task.json`](data/precision_task.json) | `precision_points` is a list of global `[x, y]` pairs. `theta_deg` is read and converted to radians, but is not used to constrain the current fit. |
| [`data/atlas_seeds.json`](data/atlas_seeds.json) | List of seeds with `name`, input length `a`, coupler length `b`, rocker length `c`, and fixed-pivot separation `AD`. |

```mermaid
flowchart LR
    PP["precision_task.json"] --> AT["generate_universe.py"]
    SE["atlas_seeds.json"] --> AT
    AT --> GD["coupler grid per seed"]
    AT --> ST["FK stress test / motion type"]
    GD --> PA["sample coupler path: 720 steps"]
    PA --> NN["nearest sample per precision point"]
    NN --> TH["inferred theta_star and fit error"]
    ST --> RK["rank candidates across seeds"]
    TH --> RK
    RK --> V["console diagnostics, plots, animations"]
```

For each target, the inferred `theta_star` is the sampled crank angle whose
coupler point is closest to that target. The angles are reported in radians;
they are inferred independently rather than imposed from `theta_deg`. The
script prints the global top ten and opens multiple plots and animations;
close each plot window to advance. It does not write atlas JSON. Files with
`copy` in their names under `data/` are alternative snapshots and are not
automatically loaded.

## Motion reports and dashboards

The report workflow uses example geometries hard-coded in its script, not the
two atlas input files. From the project root:

```powershell
.\.venv\Scripts\python.exe -m scripts.generate_motion_reports
.\.venv\Scripts\python.exe -m scripts.atlas_summary_exporter
.\.venv\Scripts\python.exe -m scripts.atlas_dashboard
```

```text
hard-coded example geometries
  -> stress_test + motion_report
  -> results/motion_reports/*.json
       -> atlas_summary_exporter -> results/atlas_summary.json
       -> atlas_dashboard        -> results/plots/*_dashboard.png + windows
       -> ranking_dashboard      -> ranking plot window
```

Reports include closure rate and intervals, motion type, continuity and
geometry-error measurements, trajectory data, and singularity indicators.
Running these commands can overwrite existing reports, the atlas summary, or
dashboard images with the same names. `scripts.save_motion_reports` is an
alternative that also writes a CSV summary. Other scripts under `scripts/`
provide specialized checks and visualizations.

## Project structure

```text
.
├── main.py                         # Single-linkage synthesis example
├── pyproject.toml                  # Project metadata and Python version
├── requirements.txt                # Pinned dependencies (see quick start)
├── settings.yaml                   # Logging configuration and other settings
├── data/
│   ├── precision_task.json         # Atlas target points and design angles
│   ├── atlas_seeds.json            # Atlas seed linkage geometries
│   └── *copy*.json                 # Alternate data snapshots
├── fourbar_synthesis/
│   ├── classification.py          # Grashof/input filter
│   ├── coupler_grid.py             # Coupler-point sampling
│   ├── closure.py                  # Circle intersections and branch selection
│   ├── trajectory.py               # Forward kinematics and coupler paths
│   ├── universe.py                 # Candidate evaluation and ranking
│   ├── evaluation.py               # Precision-point path error
│   ├── refinement.py               # Least-squares refinement
│   ├── stress_test.py              # Motion sampling and geometry checks
│   ├── motion_report.py            # Motion report construction
│   ├── closure_intervals.py, motion_type.py, reentry.py
│   ├── continuity_metrics.py       # Analysis helpers
│   ├── config.py, logging_config.py, visualization.py
│   └── linkage_models/            # Other linkage-model placeholders
├── scripts/                        # Atlas, reports, dashboards, experiments
├── tests/                          # Python tests
├── results/                        # Existing and generated reports/plots
└── docs/                           # Development notes and references
```

`settings.yaml` contains several parameters, but the main workflow currently
reads only its `logging` section. In particular, changing its `input_length`,
`angle_steps`, grid, or sweep values does not configure `main.py`; use the
corresponding code or function arguments instead.

## Tests

Pytest is not in the current requirements file. Install it separately, then
run the tests from the project root:

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests
```

## Limitations

- The input filter checks the Grashof inequality and rejects an input length
  equal to the largest link; it is not a proof of full-cycle closure.
- If the initial angle cannot close, `generate_trajectory` returns zeros. If
  closure is lost later, it repeats the previous path point. Review closure
  and motion reports rather than treating every generated path as valid.
- Refinement is unconstrained and does not explicitly enforce positive lengths,
  full-cycle closure, or input-crank behavior. Inspect the resulting geometry
  before using it as a design. The nearest-sample objective also depends on
  the angular sampling resolution.
- The package's `__main__.py` is empty; use `main.py` or the explicit script
  commands above rather than `python -m fourbar_synthesis`.

## License

See [`LICENSE`](LICENSE) for the GNU General Public License, version 3.
