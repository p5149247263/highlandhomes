# Highland Homes Synthetic MVP Dataset Pack

This package contains realistic synthetic data for building a Highland-style ML/data platform MVP.

## Suggested primary MVP use cases
1. Lead conversion prediction
2. Upgrade propensity prediction
3. Monthly sales / demand forecasting
4. Executive dashboard / demo

## Folder contents
### Reference tables
- ref_communities.csv
- ref_floorplans.csv
- ref_upgrade_catalog.csv
- ref_sales_reps.csv

### Bronze-style raw tables
- bronze_customers.csv
- bronze_leads.csv
- bronze_web_events.csv
- bronze_design_center_events.csv
- bronze_upgrade_purchases.csv
- bronze_service_cases.csv

### Gold / ML-ready tables
- gold_customer_360.csv
- gold_lead_conversion_features.csv
- gold_upgrade_propensity_features.csv
- gold_sales_forecast_monthly.csv

## Recommended modeling targets
### Lead conversion
File: gold_lead_conversion_features.csv
Target: converted_to_contract

### Upgrade propensity
File: gold_upgrade_propensity_features.csv
Targets:
- bought_kitchen
- bought_flooring
- bought_bath
- bought_lighting
- bought_smarthome

### Sales forecasting
File: gold_sales_forecast_monthly.csv
Target:
- forecast_next_month_sales_proxy

## Suggested stack for MVP
- Python / FastAPI or Next.js API routes
- XGBoost / LightGBM / sklearn
- Plotly / Recharts for dashboarding
- Vercel frontend
- GitHub repo
- Codex for code generation

## Suggested demo tabs
1. Executive Overview
2. Lead Conversion Scoring
3. Upgrade Propensity Explorer
4. Community Sales Forecast
5. Data Quality / Pipeline View