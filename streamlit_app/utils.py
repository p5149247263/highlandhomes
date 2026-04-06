from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "data" / "raw" / "highland_mvp_data"
OUTPUTS_DIR = ROOT_DIR / "outputs"
PREDICTIONS_DIR = OUTPUTS_DIR / "predictions"
FRONTEND_JSON_DIR = OUTPUTS_DIR / "frontend"
MODELS_DIR = ROOT_DIR / "models"


@st.cache_data
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


@st.cache_data
def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fp:
        return json.load(fp)


@st.cache_resource
def load_model_bundle(path: Path) -> dict[str, Any]:
    return joblib.load(path)


def available_raw_tables() -> list[Path]:
    return sorted(RAW_DIR.glob("*.csv"))


def model_exists() -> bool:
    return (MODELS_DIR / "lead_conversion_model.joblib").exists()
