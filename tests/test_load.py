import pytest

from evtol_features.config import (
    CYCLING_COLUMNS,
    EXPECTED_CELL_IDS,
    IMPEDANCE_COLUMNS,
    KNOWN_MISSING_IMPEDANCE_CELL_IDS,
    RAW_DATA_DIR,
)
from evtol_features.load import (
    OPERATING_CONDITION_LOOKUP,
    list_missing_cycling_files,
    list_missing_impedance_files,
    load_cell,
    normalize_cell_id,
)


def test_expected_cell_ids_are_defined() -> None:
    assert len(EXPECTED_CELL_IDS) == 22


def test_all_expected_cycling_files_are_found() -> None:
    assert RAW_DATA_DIR.is_dir()
    assert list_missing_cycling_files() == []


def test_missing_impedance_files_match_known_dataset_gap() -> None:
    assert list_missing_impedance_files() == list(KNOWN_MISSING_IMPEDANCE_CELL_IDS)


def test_operating_condition_lookup_covers_expected_cells() -> None:
    assert set(OPERATING_CONDITION_LOOKUP) == set(EXPECTED_CELL_IDS)


def test_load_cell_has_expected_columns() -> None:
    cell = load_cell("VAH01", nrows=10)

    assert cell.cell_id == "VAH01"
    assert set(CYCLING_COLUMNS).issubset(cell.raw.columns)
    assert cell.impedance is not None
    assert set(IMPEDANCE_COLUMNS).issubset(cell.impedance.columns)
    assert cell.metadata["condition_category"] == "baseline"
    assert cell.metadata["metadata_is_partial"] is True


@pytest.mark.parametrize("cell_id", EXPECTED_CELL_IDS)
def test_each_cell_loads_at_least_one_cycle(cell_id: str) -> None:
    cell = load_cell(cell_id, nrows=50)

    assert not cell.raw.empty
    assert cell.raw["cycleNumber"].nunique() >= 1


def test_normalize_cell_id_accepts_numeric_strings() -> None:
    assert normalize_cell_id("1") == "VAH01"
