from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
INTERIM_DIR = DATA_DIR / "interim"

DATASET_FOLDER = RAW_DIR / "highland_mvp_data"
ZIP_PATH = ROOT_DIR / "highland_mvp_data.zip"

MODELS_DIR = ROOT_DIR / "models"
OUTPUTS_DIR = ROOT_DIR / "outputs"
METRICS_DIR = OUTPUTS_DIR / "metrics"
PREDICTIONS_DIR = OUTPUTS_DIR / "predictions"
FRONTEND_OUTPUTS_DIR = OUTPUTS_DIR / "frontend"

FRONTEND_PUBLIC_DIR = ROOT_DIR / "frontend" / "public" / "data"

GOLD_FILES = {
    "lead": "gold_lead_conversion_features.csv",
    "upgrade": "gold_upgrade_propensity_features.csv",
    "forecast": "gold_sales_forecast_monthly.csv",
    "customer_360": "gold_customer_360.csv",
}

UPGRADE_TARGETS = [
    "bought_kitchen",
    "bought_flooring",
    "bought_bath",
    "bought_lighting",
    "bought_smarthome",
]

LEAD_TARGET = "converted_to_contract"
FORECAST_TARGET = "forecast_next_month_sales_proxy"

SEED = 42


def ensure_directories() -> None:
    for path in [
        DATA_DIR,
        RAW_DIR,
        PROCESSED_DIR,
        INTERIM_DIR,
        MODELS_DIR,
        OUTPUTS_DIR,
        METRICS_DIR,
        PREDICTIONS_DIR,
        FRONTEND_OUTPUTS_DIR,
        FRONTEND_PUBLIC_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)
