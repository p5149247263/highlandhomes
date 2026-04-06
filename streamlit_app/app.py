from __future__ import annotations

import subprocess
import sys
import importlib.util
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from scripts.preprocess import prepare_forecast_dataset, prepare_lead_dataset, prepare_upgrade_dataset
except ModuleNotFoundError:
    preprocess_path = ROOT_DIR / "scripts" / "preprocess.py"
    spec = importlib.util.spec_from_file_location("preprocess_fallback", preprocess_path)
    if spec is None or spec.loader is None:
        raise
    preprocess_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(preprocess_module)
    prepare_forecast_dataset = preprocess_module.prepare_forecast_dataset
    prepare_lead_dataset = preprocess_module.prepare_lead_dataset
    prepare_upgrade_dataset = preprocess_module.prepare_upgrade_dataset
from streamlit_app.utils import (
    FRONTEND_JSON_DIR,
    MODELS_DIR,
    OUTPUTS_DIR,
    PREDICTIONS_DIR,
    RAW_DIR,
    ROOT_DIR,
    available_raw_tables,
    load_csv,
    load_json,
    load_model_bundle,
    model_exists,
)

st.set_page_config(
    page_title="Highland Homes Analytics Lab",
    page_icon="🏡",
    layout="wide",
)

st.title("Highland Homes Decision Support Lab")
st.caption(
    "ML-ready analytics workbench for lead conversion, upgrade propensity, and community sales outlook."
)

if st.button("Run / Refresh Full Pipeline", type="primary"):
    proc = subprocess.run(
        [sys.executable, "-m", "scripts.run_pipeline"],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
    )
    if proc.returncode == 0:
        st.success("Pipeline completed and outputs refreshed.")
    else:
        st.error("Pipeline failed. See terminal output below.")
    st.code((proc.stdout or "") + "\n" + (proc.stderr or ""))

if not model_exists():
    st.warning(
        "No trained models found yet. Click 'Run / Refresh Full Pipeline' first to generate artifacts."
    )


tab_exec, tab_data, tab_lead, tab_upgrade, tab_forecast, tab_sandbox = st.tabs(
    [
        "Executive Snapshot",
        "Dataset Explorer",
        "Lead Model",
        "Upgrade Model",
        "Forecast Model",
        "Prediction Sandbox",
    ]
)

with tab_exec:
    st.subheader("Executive Snapshot")
    overview_path = FRONTEND_JSON_DIR / "executive_overview.json"
    if overview_path.exists():
        overview = load_json(overview_path)
        kpis = overview["kpis"]

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total Leads", f"{kpis['total_leads']:,}")
        c2.metric("Predicted High Intent Leads", f"{kpis['predicted_high_intent_leads']:,}")
        c3.metric("Avg Conversion Score", f"{kpis['average_conversion_score']:.3f}")
        c4.metric("Predicted Upgrade Revenue Opportunity", f"${kpis['predicted_upgrade_revenue_opportunity']:,.0f}")
        c5.metric("Gold Dataset Freshness", str(kpis["gold_dataset_freshness"])[:10])

        st.markdown("#### Top 5 Communities by Forecast")
        st.dataframe(pd.DataFrame(overview["top_communities_by_forecast"]), use_container_width=True)

        st.markdown("#### Lead Funnel / Status Distribution")
        funnel_df = pd.DataFrame(overview["lead_funnel_distribution"])
        st.bar_chart(funnel_df.set_index("status")["count"])

        st.markdown("#### Trend by Month")
        trend_df = pd.DataFrame(overview["monthly_trend"]).set_index("month")
        st.line_chart(trend_df[["leads", "actual_conversions", "high_intent"]])

        st.markdown("#### Lead Model Feature Importance")
        imp_df = pd.DataFrame(overview["lead_feature_importance"]).head(12)
        st.bar_chart(imp_df.set_index("feature")["importance"])
    else:
        st.info("Run pipeline to generate executive payloads.")

with tab_data:
    st.subheader("Dataset Explorer")

    tables = available_raw_tables()
    if not tables:
        st.warning(f"No tables found in {RAW_DIR}")
    else:
        selected = st.selectbox("Select a table", tables, format_func=lambda p: p.name)
        df = load_csv(selected)

        c1, c2, c3 = st.columns(3)
        c1.metric("Rows", f"{len(df):,}")
        c2.metric("Columns", f"{len(df.columns):,}")
        c3.metric("Missing Cells", f"{int(df.isna().sum().sum()):,}")

        st.dataframe(df.head(200), use_container_width=True)

        st.markdown("#### Column Profile")
        profile = pd.DataFrame(
            {
                "column": df.columns,
                "dtype": [str(df[c].dtype) for c in df.columns],
                "missing": [int(df[c].isna().sum()) for c in df.columns],
                "unique": [int(df[c].nunique(dropna=True)) for c in df.columns],
            }
        )
        st.dataframe(profile, use_container_width=True)

    st.markdown("#### Raw vs Gold Comparison")
    comparison = [
        {"layer": "raw", "table": "bronze_leads.csv", "purpose": "Lead capture events"},
        {
            "layer": "gold",
            "table": "gold_lead_conversion_features.csv",
            "purpose": "ML-ready lead conversion features",
        },
        {"layer": "raw", "table": "bronze_customers.csv", "purpose": "Customer profile base"},
        {
            "layer": "gold",
            "table": "gold_upgrade_propensity_features.csv",
            "purpose": "ML-ready upgrade propensity features",
        },
        {
            "layer": "gold",
            "table": "gold_sales_forecast_monthly.csv",
            "purpose": "Monthly community forecast grain",
        },
    ]
    st.dataframe(pd.DataFrame(comparison), use_container_width=True)

with tab_lead:
    st.subheader("Lead Conversion Model")

    payload_path = FRONTEND_JSON_DIR / "lead_conversion.json"
    if payload_path.exists():
        payload = load_json(payload_path)

        cols = st.columns(6)
        metric_items = payload["metrics"]
        cols[0].metric("Selected Model", metric_items["best_model"])
        cols[1].metric("ROC-AUC", f"{metric_items['roc_auc']:.3f}")
        cols[2].metric("Accuracy", f"{metric_items['accuracy']:.3f}")
        cols[3].metric("Precision", f"{metric_items['precision']:.3f}")
        cols[4].metric("Recall", f"{metric_items['recall']:.3f}")
        cols[5].metric("F1", f"{metric_items['f1']:.3f}")

        st.markdown("#### Conversion Score Distribution")
        dist_df = pd.DataFrame(payload["score_distribution"])
        st.bar_chart(dist_df.set_index("bucket")["count"])

        st.markdown("#### Community Conversion View")
        by_comm = pd.DataFrame(payload["by_community"])
        st.dataframe(by_comm.head(30), use_container_width=True)

        st.markdown("#### Top Drivers")
        top_features = pd.DataFrame(payload["top_features"]).head(12)
        st.bar_chart(top_features.set_index("feature")["importance"])
    else:
        st.info("Run pipeline to generate lead model outputs.")

with tab_upgrade:
    st.subheader("Upgrade Propensity Model")

    payload_path = FRONTEND_JSON_DIR / "upgrade_propensity.json"
    if payload_path.exists():
        payload = load_json(payload_path)

        st.markdown("#### Category-Level Average Propensity")
        cat_df = pd.DataFrame(payload["overall_category_propensity"])
        st.bar_chart(cat_df.set_index("category")["avg_propensity"])

        st.markdown("#### Buyer Type x Category Heatmap Data")
        heatmap_df = pd.DataFrame(payload["heatmap"])
        pivot = heatmap_df.pivot_table(
            index="buyer_type",
            columns="category",
            values="avg_propensity",
            aggfunc="mean",
        )
        st.dataframe(pivot.style.format("{:.3f}"), use_container_width=True)

        st.markdown("#### Model Metrics by Target")
        metrics_df = pd.DataFrame(payload["metrics"]).T
        st.dataframe(metrics_df, use_container_width=True)

        target = st.selectbox("Feature Importance Target", list(payload["top_features"].keys()))
        fi_df = pd.DataFrame(payload["top_features"][target]).head(12)
        st.bar_chart(fi_df.set_index("feature")["importance"])

        st.markdown("#### Top Expected Upgrade Revenue Accounts")
        st.dataframe(pd.DataFrame(payload["top_expected_revenue_customers"]), use_container_width=True)
    else:
        st.info("Run pipeline to generate upgrade outputs.")

with tab_forecast:
    st.subheader("Sales Forecast Model")
    payload_path = FRONTEND_JSON_DIR / "sales_forecast.json"

    if payload_path.exists():
        payload = load_json(payload_path)
        metric_items = payload["metrics"]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Selected Model", metric_items["best_model"])
        c2.metric("RMSE", f"{metric_items['rmse']:.3f}")
        c3.metric("MAE", f"{metric_items['mae']:.3f}")
        c4.metric("R²", f"{metric_items['r2']:.3f}")

        monthly = pd.DataFrame(payload["monthly_by_community"])
        community = st.selectbox("Community", sorted(monthly["community_name"].dropna().unique().tolist()))
        filtered = monthly[monthly["community_name"] == community].copy()
        filtered = filtered.sort_values("lead_month").set_index("lead_month")
        st.line_chart(filtered[["forecast_next_month_sales_proxy", "pred_forecast_sales"]])

        st.markdown("#### Next Month Community Sales Outlook")
        st.dataframe(pd.DataFrame(payload["next_month_outlook"]), use_container_width=True)

        st.markdown("#### Forecast Feature Importance")
        fi_df = pd.DataFrame(payload["top_features"]).head(12)
        st.bar_chart(fi_df.set_index("feature")["importance"])
    else:
        st.info("Run pipeline to generate forecast outputs.")

with tab_sandbox:
    st.subheader("Prediction Sandbox")
    st.caption("Interactive what-if scoring with saved models.")

    model_type = st.radio("Model", ["Lead Conversion", "Upgrade Propensity", "Sales Forecast"], horizontal=True)

    if model_type == "Lead Conversion":
        model_path = MODELS_DIR / "lead_conversion_model.joblib"
        lead_data_path = RAW_DIR / "gold_lead_conversion_features.csv"

        if model_path.exists() and lead_data_path.exists():
            bundle = load_model_bundle(model_path)
            model = bundle["model"]
            feature_cols = bundle["feature_cols"]
            lead_df = load_csv(lead_data_path)

            idx = st.slider("Select Lead Record", 0, len(lead_df) - 1, 0)
            row = lead_df.iloc[[idx]].copy()

            row["web_events_90d"] = st.number_input("Web Events (90d)", value=float(row.iloc[0]["web_events_90d"]))
            row["appointment_clicks"] = st.number_input("Appointment Clicks", value=float(row.iloc[0]["appointment_clicks"]))
            row["design_events_count"] = st.number_input("Design Events Count", value=float(row.iloc[0]["design_events_count"]))

            row_prepped = prepare_lead_dataset(row)
            score = float(model.predict_proba(row_prepped[feature_cols])[0][1])
            st.metric("Predicted Conversion Probability", f"{score:.3f}")
            st.write("High Intent" if score >= 0.65 else "Moderate / Low Intent")
        else:
            st.info("Lead model artifacts not available. Run pipeline first.")

    if model_type == "Upgrade Propensity":
        targets = [
            "bought_kitchen",
            "bought_flooring",
            "bought_bath",
            "bought_lighting",
            "bought_smarthome",
        ]
        target = st.selectbox("Upgrade Target", targets)
        model_path = MODELS_DIR / f"upgrade_{target}_model.joblib"
        data_path = RAW_DIR / "gold_upgrade_propensity_features.csv"

        if model_path.exists() and data_path.exists():
            bundle = load_model_bundle(model_path)
            model = bundle["model"]
            feature_cols = bundle["feature_cols"]
            df = load_csv(data_path)

            idx = st.slider("Select Customer Record", 0, len(df) - 1, 0)
            row = df.iloc[[idx]].copy()
            row["design_quotes"] = st.number_input("Design Quotes", value=float(row.iloc[0]["design_quotes"]))
            row["total_quote_amount"] = st.number_input("Total Quote Amount", value=float(row.iloc[0]["total_quote_amount"]))
            row["virtual_tours"] = st.number_input("Virtual Tours", value=float(row.iloc[0]["virtual_tours"]))

            row_prepped = prepare_upgrade_dataset(row)
            score = float(model.predict_proba(row_prepped[feature_cols])[0][1])
            st.metric("Predicted Upgrade Propensity", f"{score:.3f}")
        else:
            st.info("Upgrade model artifacts not available. Run pipeline first.")

    if model_type == "Sales Forecast":
        model_path = MODELS_DIR / "sales_forecast_model.joblib"
        data_path = RAW_DIR / "gold_sales_forecast_monthly.csv"

        if model_path.exists() and data_path.exists():
            bundle = load_model_bundle(model_path)
            model = bundle["model"]
            feature_cols = bundle["feature_cols"]
            df = load_csv(data_path)

            idx = st.slider("Select Community-Month Record", 0, len(df) - 1, 0)
            row = df.iloc[[idx]].copy()
            row["leads"] = st.number_input("Leads", value=float(row.iloc[0]["leads"]))
            row["conversions"] = st.number_input("Conversions", value=float(row.iloc[0]["conversions"]))
            row["inventory_pressure"] = st.number_input(
                "Inventory Pressure", value=float(row.iloc[0]["inventory_pressure"]), min_value=0.0, max_value=1.0
            )

            row_prepped = prepare_forecast_dataset(row)
            pred = float(model.predict(row_prepped[feature_cols])[0])
            st.metric("Predicted Next Month Sales Proxy", f"{pred:.2f}")
        else:
            st.info("Forecast model artifacts not available. Run pipeline first.")

st.caption("Tip: deploy this folder as a separate Streamlit app entrypoint (streamlit_app/app.py).")
