"""Shared project paths and constants."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
INTERIM_DATA_DIR = DATA_DIR / "interim"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
REPORTS_DIR = RESULTS_DIR / "reports"

CYCLING_COLUMNS = (
    "time_s",
    "Ecell_V",
    "I_mA",
    "EnergyCharge_W_h",
    "QCharge_mA_h",
    "EnergyDischarge_W_h",
    "QDischarge_mA_h",
    "Temperature__C",
    "cycleNumber",
    "Ns",
)

IMPEDANCE_COLUMNS = (
    "20%_1_second",
    "20%_30_second",
    "60%_1_second",
    "60%_30_second",
    "cycle numbers",
)

EXPECTED_CELL_IDS = (
    "VAH01",
    "VAH02",
    "VAH05",
    "VAH06",
    "VAH07",
    "VAH09",
    "VAH10",
    "VAH11",
    "VAH12",
    "VAH13",
    "VAH15",
    "VAH16",
    "VAH17",
    "VAH20",
    "VAH22",
    "VAH23",
    "VAH24",
    "VAH25",
    "VAH26",
    "VAH27",
    "VAH28",
    "VAH30",
)

KNOWN_MISSING_IMPEDANCE_CELL_IDS = ("VAH26",)

VOLTAGE_BOUNDS_V = (2.5, 4.3)
CURRENT_ABS_MAX_A = 30.0
TEMPERATURE_BOUNDS_C = (-20.0, 80.0)
