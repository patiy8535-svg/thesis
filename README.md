# eVTOL Battery Diagnostic Feature Extraction

This project extracts diagnostic health indicators from the Carnegie Mellon University eVTOL
Battery Dataset for a Master's thesis section on predictive maintenance.

The repository is organized as a script-driven Python package. Notebooks are not part of the
critical path; each phase is intended to be reproducible from source files, tests, and command
line scripts.

## Dependency manager

This scaffold uses `uv` with a standard `pyproject.toml`.

I chose `uv` because it keeps the project lightweight, installs pinned Python dependencies quickly,
and does not require Poetry-specific metadata. The dependency versions are pinned directly in
`pyproject.toml` for reproducibility.

## Current Phase

Phase 1 is the project scaffold. Later phases will add data loading, cleaning, segmentation,
feature extraction, trajectory analysis, feature selection, plots, and the thesis-ready markdown
report.

## Setup

1. Install Python 3.11.
2. Install `uv`.
3. Create the environment:

```powershell
uv venv --python 3.11
uv pip install -e ".[dev]"
```

4. Place the CMU eVTOL CSV files in `data/raw/`.

## Planned Pipeline

The phase scripts will be implemented incrementally:

```powershell
python scripts/00_inspect.py
python scripts/01_clean.py
python scripts/02_extract_features.py
python scripts/03_analyze.py
python scripts/04_report.py
```

## Data Source

Bills, A., Sripad, S., Fredericks, W. L., Guttenberg, M., Charles, N., Frank, E.,
and Viswanathan, V. (2023). eVTOL Battery Dataset. Scientific Data, 10, 344.
https://kilthub.cmu.edu/articles/dataset/eVTOL_Battery_Dataset/14226830

