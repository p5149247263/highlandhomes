# Highland Homes ML & Analytics MVP

A full end-to-end, demo-ready MVP for a homebuilder analytics platform inspired by Highland Homes workflows.

This repository includes:
- a **Vercel-deployable Next.js executive dashboard**
- a **Streamlit analyst workbench**
- a **Python ML/data pipeline** that extracts data, trains models, evaluates metrics, saves artifacts, and publishes frontend-ready outputs

Business story:
> We built an ML-ready decision support platform for a homebuilder. It converts raw and gold data into predictions and executive insights for lead conversion, buyer upgrade behavior, and community sales outlook.

## MVP Use Cases
- Lead conversion prediction (`converted_to_contract`)
- Upgrade propensity prediction (`bought_kitchen`, `bought_flooring`, `bought_bath`, `bought_lighting`, `bought_smarthome`)
- Community sales forecasting (`forecast_next_month_sales_proxy`)
- Executive KPIs and decision visuals
- Bronze-to-gold data pipeline visibility

## Repository Structure

```text
highland-ml-mvp/
  data/
    raw/
      highland_mvp_data/
    interim/
    processed/
  models/
  outputs/
    metrics/
    predictions/
    frontend/
  scripts/
    config.py
    data_io.py
    preprocess.py
    modeling.py
    extract_data.py
    train_all.py
    run_pipeline.py
  frontend/
    app/
      page.tsx
      lead-conversion/page.tsx
      upgrade-propensity/page.tsx
      sales-forecast/page.tsx
      pipeline/page.tsx
    components/
    lib/
    public/data/
  streamlit_app/
    app.py
    utils.py
  requirements.txt
  README.md
```

## Data Inputs
Primary gold files used:
- `gold_lead_conversion_features.csv`
- `gold_upgrade_propensity_features.csv`
- `gold_sales_forecast_monthly.csv`
- `gold_customer_360.csv`

Expected zip at repo root:
- `highland_mvp_data.zip`

The pipeline auto-extracts this into `data/raw/highland_mvp_data/`.

## Model Approach

### 1) Lead conversion
- Baseline: Logistic Regression
- Additional: Gradient Boosting + XGBoost (if available)
- Selection: best model by ROC-AUC

### 2) Upgrade propensity
- One binary model per target category
- Baseline + boosted candidates
- Selection: best model by ROC-AUC per target

### 3) Sales forecast
- Regression model on monthly community rows
- Gradient boosting baseline + optional XGBoost regressor
- Selection: best model by RMSE

## Metrics Reported
- Classification: ROC-AUC, accuracy, precision, recall, F1
- Forecast regression: RMSE, MAE, R²

## Quick Start (Local)

## 1) Setup Python

```bash
cd /Users/ra20508781/Documents/highland-ml-mvp
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Place dataset zip
Copy `highland_mvp_data.zip` to repo root (already included in this build).

## 3) Run full pipeline

```bash
python -m scripts.run_pipeline
```

This generates:
- trained model artifacts in `models/`
- scored outputs in `outputs/predictions/`
- dashboard JSON payloads in `outputs/frontend/`
- synced payloads for Next.js in `frontend/public/data/`

## 4) Run Next.js executive app

```bash
cd frontend
npm install
npm run dev
```

Open: [http://localhost:3000](http://localhost:3000)

Routes:
- `/` Executive Overview
- `/lead-conversion`
- `/upgrade-propensity`
- `/sales-forecast`
- `/pipeline`

## 5) Run Streamlit app

```bash
cd /Users/ra20508781/Documents/highland-ml-mvp
source .venv/bin/activate
streamlit run streamlit_app/app.py
```

Open: [http://localhost:8501](http://localhost:8501)

Tabs:
- Executive Snapshot
- Dataset Explorer
- Lead Model
- Upgrade Model
- Forecast Model
- Prediction Sandbox

## Deployment

## GitHub Push

```bash
cd /Users/ra20508781/Documents/highland-ml-mvp
git init
git add .
git commit -m "Initial Highland Homes ML MVP"
git remote add origin <your-repo-url>
git push -u origin main
```

## Vercel (Next.js frontend)
1. In Vercel, import your GitHub repo.
2. Set **Root Directory** to `frontend`.
3. Build command: `npm run build`.
4. Output: default Next.js output.
5. Deploy.

## Streamlit Community Cloud (analyst app)
1. In Streamlit Community Cloud, create a new app from the same GitHub repo.
2. App file path: `streamlit_app/app.py`.
3. Python dependencies file: `requirements.txt` (repo root).
4. Deploy.

Note: Streamlit app is deployed separately from Vercel.

## Generated Output Artifacts (Key)
- `models/lead_conversion_model.joblib`
- `models/upgrade_bought_kitchen_model.joblib` (+ other upgrade targets)
- `models/sales_forecast_model.joblib`
- `outputs/predictions/lead_scored.csv`
- `outputs/predictions/upgrade_propensity_scored.csv`
- `outputs/predictions/sales_forecast_scored.csv`
- `outputs/predictions/sales_forecast_next_month.csv`
- `outputs/frontend/executive_overview.json`
- `outputs/frontend/lead_conversion.json`
- `outputs/frontend/upgrade_propensity.json`
- `outputs/frontend/sales_forecast.json`
- `outputs/frontend/pipeline_overview.json`
- `outputs/frontend/model_metrics.json`

## Notes
- All paths are local-file based (no cloud DB dependency).
- XGBoost is optional at runtime; code gracefully falls back if unavailable.
- The app wording and visuals are tuned for business-facing demos, not academic notebooks.
- Streamlit Cloud uses `runtime.txt` to pin Python to 3.12 for dependency compatibility.
