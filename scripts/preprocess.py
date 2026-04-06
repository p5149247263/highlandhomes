from __future__ import annotations

from collections.abc import Iterable

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


ID_LIKE = {
    "lead_id",
    "customer_id",
    "community_id",
    "floorplan_id",
    "sales_rep_id",
}

DATE_LIKE = {
    "lead_created_at",
    "created_at",
    "contract_date",
    "close_date",
    "lead_month",
}


def add_time_features(df: pd.DataFrame, col: str, prefix: str) -> pd.DataFrame:
    out = df.copy()
    parsed = pd.to_datetime(out[col], errors="coerce")
    out[f"{prefix}_year"] = parsed.dt.year
    out[f"{prefix}_month"] = parsed.dt.month
    out[f"{prefix}_quarter"] = parsed.dt.quarter
    out[f"{prefix}_weekday"] = parsed.dt.weekday
    return out


def select_feature_columns(df: pd.DataFrame, target: str, extra_drop: Iterable[str] | None = None) -> list[str]:
    drop_cols = set(extra_drop or []) | {target}
    feature_cols = []
    for col in df.columns:
        if col in drop_cols:
            continue
        if col in {"contract_date", "close_date", "days_to_contract"}:
            continue
        feature_cols.append(col)
    return feature_cols


def split_feature_types(df: pd.DataFrame, feature_cols: list[str]) -> tuple[list[str], list[str]]:
    numeric_cols: list[str] = []
    categorical_cols: list[str] = []

    for col in feature_cols:
        if pd.api.types.is_numeric_dtype(df[col]):
            numeric_cols.append(col)
        else:
            categorical_cols.append(col)

    return numeric_cols, categorical_cols


def build_preprocessor(numeric_cols: list[str], categorical_cols: list[str]) -> ColumnTransformer:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    try:
        encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        encoder = OneHotEncoder(handle_unknown="ignore", sparse=False)

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", encoder),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, numeric_cols),
            ("cat", categorical_pipeline, categorical_cols),
        ],
        remainder="drop",
    )


def prepare_lead_dataset(df: pd.DataFrame) -> pd.DataFrame:
    out = add_time_features(df, "lead_created_at", "lead_created")
    out["site_visit_scheduled"] = out["site_visit_scheduled"].fillna(0)
    return out


def prepare_upgrade_dataset(df: pd.DataFrame) -> pd.DataFrame:
    return add_time_features(df, "created_at", "profile_created")


def prepare_forecast_dataset(df: pd.DataFrame) -> pd.DataFrame:
    out = add_time_features(df, "lead_month", "lead_month")
    out["lead_month"] = pd.to_datetime(out["lead_month"], errors="coerce")
    out = out.sort_values(["community_id", "lead_month"]).reset_index(drop=True)
    return out
