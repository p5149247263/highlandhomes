from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from scripts.config import (
    FORECAST_TARGET,
    FRONTEND_OUTPUTS_DIR,
    FRONTEND_PUBLIC_DIR,
    LEAD_TARGET,
    METRICS_DIR,
    MODELS_DIR,
    PREDICTIONS_DIR,
    UPGRADE_TARGETS,
    ensure_directories,
)
from scripts.data_io import copy_to_frontend, extract_dataset, load_gold_table, load_table, save_json
from scripts.modeling import score_probabilities, train_binary_classifier, train_regressor
from scripts.preprocess import (
    build_preprocessor,
    prepare_forecast_dataset,
    prepare_lead_dataset,
    prepare_upgrade_dataset,
    select_feature_columns,
    split_feature_types,
)


def _top_features(frame: pd.DataFrame, n: int = 12) -> list[dict[str, float | str]]:
    return frame.head(n).round(6).to_dict(orient="records")


def _safe_float(value: float) -> float:
    if isinstance(value, (np.floating, np.integer)):
        return float(value)
    return float(value)


def _save_model_bundle(path: Path, model, feature_cols: list[str], target: str) -> None:
    payload = {
        "model": model,
        "feature_cols": feature_cols,
        "target": target,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(payload, path)


def _build_pipeline_overview(lead_df: pd.DataFrame, upgrade_df: pd.DataFrame, forecast_df: pd.DataFrame) -> dict:
    dataset_root = extract_dataset()
    freshness = datetime.fromtimestamp(dataset_root.stat().st_mtime, tz=timezone.utc).isoformat()

    checks = [
        {
            "name": "Lead Gold Coverage",
            "status": "pass",
            "message": f"{len(lead_df):,} lead records available for scoring.",
        },
        {
            "name": "Upgrade Gold Coverage",
            "status": "pass",
            "message": f"{len(upgrade_df):,} buyer profiles available for propensity modeling.",
        },
        {
            "name": "Forecast Grain",
            "status": "pass",
            "message": f"{len(forecast_df):,} monthly community rows available.",
        },
    ]

    return {
        "gold_dataset_freshness_utc": freshness,
        "bronze_tables": [
            "bronze_customers.csv",
            "bronze_leads.csv",
            "bronze_web_events.csv",
            "bronze_design_center_events.csv",
            "bronze_upgrade_purchases.csv",
            "bronze_service_cases.csv",
        ],
        "gold_tables": [
            "gold_customer_360.csv",
            "gold_lead_conversion_features.csv",
            "gold_upgrade_propensity_features.csv",
            "gold_sales_forecast_monthly.csv",
        ],
        "quality_checks": checks,
    }


def train() -> dict:
    ensure_directories()
    extract_dataset()

    lead_raw = load_gold_table("lead")
    upgrade_raw = load_gold_table("upgrade")
    forecast_raw = load_gold_table("forecast")
    customer_360 = load_gold_table("customer_360")

    ref_communities = load_table("ref_communities.csv")

    lead_df = prepare_lead_dataset(lead_raw)
    lead_feature_cols = select_feature_columns(
        lead_df,
        LEAD_TARGET,
        extra_drop={"lead_id", "customer_id", "lead_created_at", "contract_date", "close_date", "days_to_contract"},
    )
    lead_numeric, lead_categorical = split_feature_types(lead_df, lead_feature_cols)
    lead_preprocessor = build_preprocessor(lead_numeric, lead_categorical)
    lead_result = train_binary_classifier(lead_df, lead_feature_cols, LEAD_TARGET, lead_preprocessor)

    lead_scores = score_probabilities(lead_result.best_model, lead_df[lead_feature_cols])
    lead_scored = lead_raw.copy()
    lead_scored["pred_conversion_score"] = lead_scores
    lead_scored["pred_high_intent"] = (lead_scores >= 0.65).astype(int)

    _save_model_bundle(MODELS_DIR / "lead_conversion_model.joblib", lead_result.best_model, lead_feature_cols, LEAD_TARGET)
    lead_scored.to_csv(PREDICTIONS_DIR / "lead_scored.csv", index=False)

    upgrade_df = prepare_upgrade_dataset(upgrade_raw)
    upgrade_scores = pd.DataFrame({"customer_id": upgrade_raw["customer_id"]})
    upgrade_metrics: dict[str, dict] = {}
    upgrade_feature_cards: dict[str, list[dict]] = {}

    upgrade_drop_common = set(UPGRADE_TARGETS) | {"customer_id", "created_at"}

    avg_upgrade_value = {
        "bought_kitchen": 18500,
        "bought_flooring": 9200,
        "bought_bath": 11500,
        "bought_lighting": 5400,
        "bought_smarthome": 7600,
    }

    for target in UPGRADE_TARGETS:
        feature_cols = select_feature_columns(upgrade_df, target, extra_drop=upgrade_drop_common - {target})
        numeric_cols, categorical_cols = split_feature_types(upgrade_df, feature_cols)
        preprocessor = build_preprocessor(numeric_cols, categorical_cols)

        result = train_binary_classifier(upgrade_df, feature_cols, target, preprocessor)
        _save_model_bundle(MODELS_DIR / f"upgrade_{target}_model.joblib", result.best_model, feature_cols, target)

        probs = score_probabilities(result.best_model, upgrade_df[feature_cols])
        pred_col = target.replace("bought_", "propensity_")
        upgrade_scores[pred_col] = probs

        upgrade_metrics[target] = {
            "best_model": result.best_name,
            **{k: _safe_float(v) for k, v in result.metrics.items()},
        }
        upgrade_feature_cards[target] = _top_features(result.feature_importance)

    opportunity = np.zeros(len(upgrade_scores), dtype=float)
    for target, avg_value in avg_upgrade_value.items():
        pred_col = target.replace("bought_", "propensity_")
        opportunity += upgrade_scores[pred_col].to_numpy() * avg_value
    upgrade_scores["expected_upgrade_revenue"] = opportunity

    upgrade_scored = upgrade_raw[["customer_id", "buyer_type", "household_income_band", "preferred_channel"]].copy()
    upgrade_scored = upgrade_scored.merge(upgrade_scores, on="customer_id", how="left")
    upgrade_scored.to_csv(PREDICTIONS_DIR / "upgrade_propensity_scored.csv", index=False)

    forecast_df = prepare_forecast_dataset(forecast_raw)
    forecast_feature_cols = select_feature_columns(
        forecast_df,
        FORECAST_TARGET,
        extra_drop={"lead_month"},
    )
    numeric_cols, categorical_cols = split_feature_types(forecast_df, forecast_feature_cols)
    forecast_preprocessor = build_preprocessor(numeric_cols, categorical_cols)
    forecast_result = train_regressor(forecast_df, forecast_feature_cols, FORECAST_TARGET, forecast_preprocessor)
    _save_model_bundle(MODELS_DIR / "sales_forecast_model.joblib", forecast_result.best_model, forecast_feature_cols, FORECAST_TARGET)

    forecast_scored = forecast_raw.copy()
    forecast_scored["pred_forecast_sales"] = forecast_result.best_model.predict(forecast_df[forecast_feature_cols])
    forecast_scored.to_csv(PREDICTIONS_DIR / "sales_forecast_scored.csv", index=False)

    recent_month = pd.to_datetime(forecast_scored["lead_month"]).max()
    latest = forecast_scored[pd.to_datetime(forecast_scored["lead_month"]) == recent_month].copy()
    next_month = recent_month + pd.offsets.MonthBegin(1)
    next_month_rows = latest.copy()
    next_month_rows["lead_month"] = next_month.strftime("%Y-%m-%d")

    next_month_features = prepare_forecast_dataset(next_month_rows)
    next_month_preds = forecast_result.best_model.predict(next_month_features[forecast_feature_cols])
    next_month_rows["pred_forecast_sales"] = next_month_preds
    next_month_rows = next_month_rows.merge(ref_communities[["community_id", "community_name", "city", "region"]], on="community_id", how="left")
    next_month_rows.sort_values("pred_forecast_sales", ascending=False, inplace=True)
    next_month_rows.to_csv(PREDICTIONS_DIR / "sales_forecast_next_month.csv", index=False)

    lead_status = (
        lead_raw["current_status"]
        .value_counts(dropna=False)
        .rename_axis("status")
        .reset_index(name="count")
        .to_dict(orient="records")
    )

    lead_monthly = lead_scored.copy()
    lead_monthly["lead_created_at"] = pd.to_datetime(lead_monthly["lead_created_at"], errors="coerce")
    lead_monthly["month"] = lead_monthly["lead_created_at"].dt.to_period("M").astype(str)
    trend = (
        lead_monthly.groupby("month", as_index=False)
        .agg(
            leads=("lead_id", "count"),
            actual_conversions=("converted_to_contract", "sum"),
            avg_conversion_score=("pred_conversion_score", "mean"),
            high_intent=("pred_high_intent", "sum"),
        )
        .sort_values("month")
    )

    community_forecast = next_month_rows[["community_id", "community_name", "city", "region", "pred_forecast_sales"]].copy()

    executive_payload = {
        "kpis": {
            "total_leads": int(len(lead_scored)),
            "predicted_high_intent_leads": int(lead_scored["pred_high_intent"].sum()),
            "average_conversion_score": _safe_float(lead_scored["pred_conversion_score"].mean()),
            "predicted_upgrade_revenue_opportunity": _safe_float(upgrade_scored["expected_upgrade_revenue"].sum()),
            "gold_dataset_freshness": datetime.fromtimestamp(extract_dataset().stat().st_mtime).isoformat(),
        },
        "top_communities_by_forecast": community_forecast.head(5).round(3).to_dict(orient="records"),
        "lead_funnel_distribution": lead_status,
        "monthly_trend": trend.round(4).to_dict(orient="records"),
        "lead_feature_importance": _top_features(lead_result.feature_importance),
    }

    lead_payload = {
        "score_distribution": (
            lead_scored.assign(bucket=lambda d: pd.cut(d["pred_conversion_score"], bins=[0, 0.2, 0.4, 0.6, 0.8, 1.0], include_lowest=True))
            .groupby("bucket", observed=False)
            .size()
            .reset_index(name="count")
            .assign(bucket=lambda d: d["bucket"].astype(str))
            .to_dict(orient="records")
        ),
        "by_community": (
            lead_scored.groupby("community_id", as_index=False)
            .agg(
                leads=("lead_id", "count"),
                avg_score=("pred_conversion_score", "mean"),
                high_intent=("pred_high_intent", "sum"),
                converted=("converted_to_contract", "sum"),
            )
            .merge(ref_communities[["community_id", "community_name", "city"]], on="community_id", how="left")
            .sort_values("avg_score", ascending=False)
            .round(4)
            .to_dict(orient="records")
        ),
        "top_features": _top_features(lead_result.feature_importance),
        "metrics": {
            "best_model": lead_result.best_name,
            **{k: _safe_float(v) for k, v in lead_result.metrics.items()},
        },
    }

    upgrade_long = []
    for target in UPGRADE_TARGETS:
        pred_col = target.replace("bought_", "propensity_")
        category = target.replace("bought_", "").replace("smarthome", "smart_home")
        grouped = (
            upgrade_scored.groupby("buyer_type", as_index=False)[pred_col]
            .mean()
            .rename(columns={pred_col: "propensity"})
        )
        for row in grouped.itertuples(index=False):
            upgrade_long.append(
                {
                    "buyer_type": row.buyer_type,
                    "category": category,
                    "avg_propensity": _safe_float(row.propensity),
                }
            )

    upgrade_payload = {
        "overall_category_propensity": [
            {
                "category": target.replace("bought_", "").replace("smarthome", "smart_home"),
                "avg_propensity": _safe_float(upgrade_scored[target.replace("bought_", "propensity_")].mean()),
            }
            for target in UPGRADE_TARGETS
        ],
        "heatmap": upgrade_long,
        "top_expected_revenue_customers": (
            upgrade_scored.sort_values("expected_upgrade_revenue", ascending=False)
            .head(25)
            .round(2)
            .to_dict(orient="records")
        ),
        "metrics": upgrade_metrics,
        "top_features": upgrade_feature_cards,
    }

    forecast_payload = {
        "monthly_by_community": (
            forecast_scored.merge(ref_communities[["community_id", "community_name"]], on="community_id", how="left")
            .sort_values(["community_name", "lead_month"])
            .round(4)
            .to_dict(orient="records")
        ),
        "next_month_outlook": next_month_rows.head(15).round(3).to_dict(orient="records"),
        "top_features": _top_features(forecast_result.feature_importance),
        "metrics": {
            "best_model": forecast_result.best_name,
            **{k: _safe_float(v) for k, v in forecast_result.metrics.items()},
        },
    }

    pipeline_payload = _build_pipeline_overview(lead_raw, upgrade_raw, forecast_raw)

    metrics_payload = {
        "generated_at_utc": datetime.now(tz=timezone.utc).isoformat(),
        "lead_conversion": {
            "best_model": lead_result.best_name,
            **{k: _safe_float(v) for k, v in lead_result.metrics.items()},
        },
        "upgrade_propensity": upgrade_metrics,
        "sales_forecast": {
            "best_model": forecast_result.best_name,
            **{k: _safe_float(v) for k, v in forecast_result.metrics.items()},
        },
        "dataset_sizes": {
            "lead_rows": int(len(lead_raw)),
            "upgrade_rows": int(len(upgrade_raw)),
            "forecast_rows": int(len(forecast_raw)),
            "customer_360_rows": int(len(customer_360)),
        },
    }

    output_files = {
        "executive_overview.json": executive_payload,
        "lead_conversion.json": lead_payload,
        "upgrade_propensity.json": upgrade_payload,
        "sales_forecast.json": forecast_payload,
        "pipeline_overview.json": pipeline_payload,
        "model_metrics.json": metrics_payload,
    }

    for file_name, payload in output_files.items():
        out_path = FRONTEND_OUTPUTS_DIR / file_name
        save_json(out_path, payload)
        copy_to_frontend(out_path, FRONTEND_PUBLIC_DIR / file_name)

    save_json(METRICS_DIR / "all_model_metrics.json", metrics_payload)

    manifest = {
        "models_dir": str(MODELS_DIR),
        "predictions_dir": str(PREDICTIONS_DIR),
        "frontend_payload_dir": str(FRONTEND_OUTPUTS_DIR),
        "frontend_public_dir": str(FRONTEND_PUBLIC_DIR),
        "files": sorted([p.name for p in FRONTEND_OUTPUTS_DIR.glob("*.json")]),
    }
    save_json(FRONTEND_OUTPUTS_DIR / "manifest.json", manifest)
    copy_to_frontend(FRONTEND_OUTPUTS_DIR / "manifest.json", FRONTEND_PUBLIC_DIR / "manifest.json")

    return metrics_payload


if __name__ == "__main__":
    metrics = train()
    print(json.dumps(metrics, indent=2))
