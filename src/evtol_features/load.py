"""Data loading utilities for raw CMU eVTOL battery files.

The raw cycling CSVs use the column names supplied by the CMU KiltHub release.
The ``eol_cycle`` value reported here is the last recorded ``cycleNumber`` in the
raw file. Capacity-threshold EOL is computed later from extracted SOH features.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from evtol_features.config import (
    CYCLING_COLUMNS,
    EXPECTED_CELL_IDS,
    IMPEDANCE_COLUMNS,
    RAW_DATA_DIR,
)


@dataclass(frozen=True)
class OperatingCondition:
    """Manual operating-condition metadata transcribed from the dataset README."""

    condition_label: str
    condition_category: str
    cruise_length_s: int | None = None
    discharge_power_factor: float | None = None
    charge_current_rate_c: float | None = None
    cv_voltage_v: float | None = None
    chamber_temperature_c: float | None = None


@dataclass
class CellData:
    """Container for one cell's raw cycling data, impedance data, and metadata."""

    cell_id: str
    raw: pd.DataFrame
    impedance: pd.DataFrame | None
    metadata: dict[str, Any]


OPERATING_CONDITION_LOOKUP: dict[str, OperatingCondition] = {
    "VAH01": OperatingCondition("Baseline", "baseline"),
    "VAH02": OperatingCondition("Extended cruise (1000 sec)", "extended_cruise", 1000),
    "VAH05": OperatingCondition(
        "10% power reduction during discharge (flight)",
        "reduced_discharge_power",
        discharge_power_factor=0.90,
    ),
    "VAH06": OperatingCondition(
        "CC charge current reduced to C/2",
        "reduced_charge_current",
        charge_current_rate_c=0.50,
    ),
    "VAH07": OperatingCondition(
        "CV charge voltage reduced to 4.0 V",
        "reduced_cv_voltage",
        cv_voltage_v=4.0,
    ),
    "VAH09": OperatingCondition(
        "Thermal chamber temperature of 20 degrees C",
        "temperature",
        chamber_temperature_c=20.0,
    ),
    "VAH10": OperatingCondition(
        "Thermal chamber temperature of 30 degrees C",
        "temperature",
        chamber_temperature_c=30.0,
    ),
    "VAH11": OperatingCondition(
        "20% power reduction during discharge (flight)",
        "reduced_discharge_power",
        discharge_power_factor=0.80,
    ),
    "VAH12": OperatingCondition("Short cruise length (400 sec)", "short_cruise", 400),
    "VAH13": OperatingCondition("Short cruise length (600 sec)", "short_cruise", 600),
    "VAH15": OperatingCondition("Extended cruise (1000 sec)", "extended_cruise", 1000),
    "VAH16": OperatingCondition(
        "CC charge current reduced to 1.5C",
        "reduced_charge_current",
        charge_current_rate_c=1.50,
    ),
    "VAH17": OperatingCondition("Baseline", "baseline"),
    "VAH20": OperatingCondition(
        "Charge current reduced to 1.5C",
        "reduced_charge_current",
        charge_current_rate_c=1.50,
    ),
    "VAH22": OperatingCondition("Extended cruise (1000 sec)", "extended_cruise", 1000),
    "VAH23": OperatingCondition(
        "CV charge voltage reduced to 4.1 V",
        "reduced_cv_voltage",
        cv_voltage_v=4.1,
    ),
    "VAH24": OperatingCondition(
        "CC charge current reduced to C/2",
        "reduced_charge_current",
        charge_current_rate_c=0.50,
    ),
    "VAH25": OperatingCondition(
        "Thermal chamber temperature of 20 degrees C",
        "temperature",
        chamber_temperature_c=20.0,
    ),
    "VAH26": OperatingCondition("Short cruise length (600 sec)", "short_cruise", 600),
    "VAH27": OperatingCondition("Baseline", "baseline"),
    "VAH28": OperatingCondition(
        "10% power reduction during discharge (flight)",
        "reduced_discharge_power",
        discharge_power_factor=0.90,
    ),
    "VAH30": OperatingCondition(
        "Thermal chamber temperature of 35 degrees C",
        "temperature",
        chamber_temperature_c=35.0,
    ),
}

REQUIRED_CYCLING_COLUMNS = frozenset(CYCLING_COLUMNS)
REQUIRED_IMPEDANCE_COLUMNS = frozenset(IMPEDANCE_COLUMNS)


def normalize_cell_id(cell_id: str) -> str:
    """Return a canonical ``VAH##`` cell identifier."""

    stripped = cell_id.strip().upper()
    if stripped.isdigit():
        stripped = f"VAH{int(stripped):02d}"
    if stripped not in EXPECTED_CELL_IDS:
        expected = ", ".join(EXPECTED_CELL_IDS)
        raise ValueError(f"Unknown cell_id {cell_id!r}. Expected one of: {expected}")
    return stripped


def cycling_file_path(cell_id: str, raw_data_dir: Path | None = None) -> Path:
    """Return the raw cycling CSV path for ``cell_id``."""

    directory = RAW_DATA_DIR if raw_data_dir is None else Path(raw_data_dir)
    return directory / f"{normalize_cell_id(cell_id)}.csv"


def impedance_file_path(cell_id: str, raw_data_dir: Path | None = None) -> Path:
    """Return the impedance CSV path for ``cell_id``."""

    directory = RAW_DATA_DIR if raw_data_dir is None else Path(raw_data_dir)
    return directory / f"{normalize_cell_id(cell_id)}_impedance.csv"


def list_missing_cycling_files(raw_data_dir: Path | None = None) -> list[str]:
    """Return expected cells whose raw cycling CSV is absent."""

    return [
        cell_id
        for cell_id in EXPECTED_CELL_IDS
        if not cycling_file_path(cell_id, raw_data_dir).is_file()
    ]


def list_missing_impedance_files(raw_data_dir: Path | None = None) -> list[str]:
    """Return expected cells whose impedance CSV is absent."""

    return [
        cell_id
        for cell_id in EXPECTED_CELL_IDS
        if not impedance_file_path(cell_id, raw_data_dir).is_file()
    ]


def _validate_columns(df: pd.DataFrame, required: frozenset[str], source: Path) -> None:
    missing = sorted(required.difference(df.columns))
    if missing:
        raise ValueError(f"{source} is missing required columns: {', '.join(missing)}")


def _condition_metadata(cell_id: str) -> dict[str, Any]:
    condition = OPERATING_CONDITION_LOOKUP[normalize_cell_id(cell_id)]
    return asdict(condition)


def _metadata_from_raw(
    cell_id: str,
    raw: pd.DataFrame,
    impedance: pd.DataFrame | None,
    *,
    metadata_is_partial: bool,
) -> dict[str, Any]:
    cycle_numbers = raw["cycleNumber"].dropna()
    return {
        "cell_id": cell_id,
        "total_cycles": int(cycle_numbers.nunique()) if not cycle_numbers.empty else 0,
        "eol_cycle": int(cycle_numbers.max()) if not cycle_numbers.empty else pd.NA,
        "eol_cycle_basis": "max recorded cycleNumber in raw file",
        "metadata_is_partial": metadata_is_partial,
        "has_impedance": impedance is not None,
        **_condition_metadata(cell_id),
    }


def load_cell(
    cell_id: str,
    *,
    raw_data_dir: Path | None = None,
    nrows: int | None = None,
) -> CellData:
    """Load one cell's cycling CSV and optional impedance CSV.

    Parameters
    ----------
    cell_id:
        Cell identifier such as ``"VAH01"``. Numeric strings such as ``"1"`` are
        normalized to ``"VAH01"``.
    raw_data_dir:
        Directory containing the raw CMU CSV files. Defaults to ``data/raw``.
    nrows:
        Optional row limit for fast inspection and unit tests. Leave as ``None``
        for production loading.
    """

    normalized = normalize_cell_id(cell_id)
    raw_path = cycling_file_path(normalized, raw_data_dir)
    if not raw_path.is_file():
        raise FileNotFoundError(f"Missing raw cycling file: {raw_path}")

    raw = pd.read_csv(raw_path, nrows=nrows)
    _validate_columns(raw, REQUIRED_CYCLING_COLUMNS, raw_path)

    impedance_path = impedance_file_path(normalized, raw_data_dir)
    impedance = None
    if impedance_path.is_file():
        impedance = pd.read_csv(impedance_path)
        _validate_columns(impedance, REQUIRED_IMPEDANCE_COLUMNS, impedance_path)

    metadata = _metadata_from_raw(
        normalized,
        raw,
        impedance,
        metadata_is_partial=nrows is not None,
    )
    return CellData(cell_id=normalized, raw=raw, impedance=impedance, metadata=metadata)


def load_all(*, raw_data_dir: Path | None = None) -> dict[str, CellData]:
    """Load all expected cells into memory."""

    return {cell_id: load_cell(cell_id, raw_data_dir=raw_data_dir) for cell_id in EXPECTED_CELL_IDS}


def get_metadata(*, raw_data_dir: Path | None = None) -> pd.DataFrame:
    """Return per-cell metadata from the README and observed raw cycle numbers.

    The returned frame includes ``cell_id``, ``total_cycles``, ``eol_cycle``, and
    operating-condition columns. ``eol_cycle`` is the maximum recorded
    ``cycleNumber`` at this stage, not a capacity-threshold EOL.
    """

    rows: list[dict[str, Any]] = []
    for cell_id in EXPECTED_CELL_IDS:
        raw_path = cycling_file_path(cell_id, raw_data_dir)
        if raw_path.is_file():
            cycles = pd.read_csv(raw_path, usecols=["cycleNumber"])["cycleNumber"].dropna()
            total_cycles = int(cycles.nunique()) if not cycles.empty else 0
            eol_cycle = int(cycles.max()) if not cycles.empty else pd.NA
        else:
            total_cycles = 0
            eol_cycle = pd.NA

        rows.append(
            {
                "cell_id": cell_id,
                "total_cycles": total_cycles,
                "eol_cycle": eol_cycle,
                "eol_cycle_basis": "max recorded cycleNumber in raw file",
                "has_cycling": raw_path.is_file(),
                "has_impedance": impedance_file_path(cell_id, raw_data_dir).is_file(),
                **_condition_metadata(cell_id),
            }
        )

    return pd.DataFrame(rows)


def summarize_cell(cell_id: str, *, raw_data_dir: Path | None = None) -> dict[str, Any]:
    """Scan one raw cycling file and return inspection statistics."""

    normalized = normalize_cell_id(cell_id)
    raw_path = cycling_file_path(normalized, raw_data_dir)
    if not raw_path.is_file():
        raise FileNotFoundError(f"Missing raw cycling file: {raw_path}")

    usecols = ["time_s", "Ecell_V", "I_mA", "Temperature__C", "cycleNumber", "Ns"]
    df = pd.read_csv(raw_path, usecols=usecols)
    _validate_columns(df, frozenset(usecols), raw_path)

    cycles = df["cycleNumber"].dropna()
    condition = OPERATING_CONDITION_LOOKUP[normalized]
    return {
        "cell_id": normalized,
        "condition_label": condition.condition_label,
        "rows": int(len(df)),
        "total_cycles": int(cycles.nunique()) if not cycles.empty else 0,
        "cycle_min": int(cycles.min()) if not cycles.empty else pd.NA,
        "cycle_max": int(cycles.max()) if not cycles.empty else pd.NA,
        "time_min_s": float(df["time_s"].min()),
        "time_max_s": float(df["time_s"].max()),
        "voltage_min_v": float(df["Ecell_V"].min()),
        "voltage_max_v": float(df["Ecell_V"].max()),
        "current_min_mA": float(df["I_mA"].min()),
        "current_max_mA": float(df["I_mA"].max()),
        "temperature_min_c": float(df["Temperature__C"].min()),
        "temperature_max_c": float(df["Temperature__C"].max()),
        "segment_count": int(df["Ns"].nunique(dropna=True)),
        "has_impedance": impedance_file_path(normalized, raw_data_dir).is_file(),
    }
