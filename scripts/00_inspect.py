"""Inspect raw CMU eVTOL files."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))


def _fmt(value: object, digits: int = 3) -> str:
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _print_summary(summary: dict[str, object]) -> None:
    print(
        f"{summary['cell_id']}: "
        f"rows={summary['rows']}, "
        f"cycles={summary['total_cycles']} "
        f"({summary['cycle_min']}..{summary['cycle_max']}), "
        f"time_s={_fmt(summary['time_min_s'])}..{_fmt(summary['time_max_s'])}, "
        f"Ecell_V={_fmt(summary['voltage_min_v'])}..{_fmt(summary['voltage_max_v'])}, "
        f"I_mA={_fmt(summary['current_min_mA'])}..{_fmt(summary['current_max_mA'])}, "
        f"Temperature__C={_fmt(summary['temperature_min_c'])}.."
        f"{_fmt(summary['temperature_max_c'])}, "
        f"Ns_count={summary['segment_count']}, "
        f"impedance={'yes' if summary['has_impedance'] else 'no'}, "
        f"condition={summary['condition_label']}"
    )


def main() -> None:
    from evtol_features.config import EXPECTED_CELL_IDS, RAW_DATA_DIR
    from evtol_features.load import (
        list_missing_cycling_files,
        list_missing_impedance_files,
        summarize_cell,
    )

    print("CMU eVTOL raw data inspection")
    print(f"Raw data directory: {RAW_DATA_DIR}")
    print("Note: cycle counts use the recorded cycleNumber column from the raw files.")
    print()

    missing_cycling = list_missing_cycling_files()
    missing_impedance = list_missing_impedance_files()
    print(f"Missing cycling files: {missing_cycling or 'none'}")
    print(f"Missing impedance files: {missing_impedance or 'none'}")
    print()

    for cell_id in EXPECTED_CELL_IDS:
        _print_summary(summarize_cell(cell_id))


if __name__ == "__main__":
    main()
