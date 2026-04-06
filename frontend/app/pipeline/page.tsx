import { KpiTile } from "@/components/kpi-tile";
import { SectionCard } from "@/components/section-card";
import { readDemoJson } from "@/lib/data";

type PipelinePayload = {
  gold_dataset_freshness_utc: string;
  bronze_tables: string[];
  gold_tables: string[];
  quality_checks: Array<{ name: string; status: string; message: string }>;
};

type ModelMetricsPayload = {
  generated_at_utc: string;
  lead_conversion: Record<string, string | number>;
  upgrade_propensity: Record<string, Record<string, string | number>>;
  sales_forecast: Record<string, string | number>;
  dataset_sizes: Record<string, number>;
};

export default async function PipelinePage() {
  const pipeline = await readDemoJson<PipelinePayload>("pipeline_overview.json");
  const metrics = await readDemoJson<ModelMetricsPayload>("model_metrics.json");

  return (
    <div className="space-y-5">
      <section className="rounded-3xl bg-gradient-to-r from-slate-800 to-slate-600 p-6 text-white shadow-panel">
        <p className="text-xs uppercase tracking-[0.2em] text-slate-200">Data / Pipeline View</p>
        <h2 className="mt-2 text-3xl font-semibold" style={{ fontFamily: "var(--font-heading)" }}>
          Bronze to Gold Readiness and Model Pipeline Monitoring
        </h2>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <KpiTile label="Gold Freshness (UTC)" value={pipeline.gold_dataset_freshness_utc.slice(0, 10)} />
        <KpiTile label="Lead Rows" value={String(metrics.dataset_sizes.lead_rows)} />
        <KpiTile label="Upgrade Rows" value={String(metrics.dataset_sizes.upgrade_rows)} />
        <KpiTile label="Forecast Rows" value={String(metrics.dataset_sizes.forecast_rows)} />
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <SectionCard title="Bronze Layer Inputs" subtitle="Raw operational tables feeding feature engineering">
          <ul className="space-y-2 text-sm text-slate-700">
            {pipeline.bronze_tables.map((table) => (
              <li key={table} className="rounded-md bg-slate-50 px-3 py-2 ring-1 ring-slate-200">
                {table}
              </li>
            ))}
          </ul>
        </SectionCard>

        <SectionCard title="Gold Layer Outputs" subtitle="ML-ready tables used by the models and dashboards">
          <ul className="space-y-2 text-sm text-slate-700">
            {pipeline.gold_tables.map((table) => (
              <li key={table} className="rounded-md bg-teal-50 px-3 py-2 ring-1 ring-teal-100">
                {table}
              </li>
            ))}
          </ul>
        </SectionCard>
      </section>

      <SectionCard title="Pipeline Quality Checks" subtitle="Business-friendly health indicators">
        <div className="space-y-3">
          {pipeline.quality_checks.map((check) => (
            <div key={check.name} className="rounded-xl border border-slate-200 bg-white p-4">
              <p className="text-sm font-semibold text-ink">
                {check.name} <span className="ml-2 rounded bg-emerald-100 px-2 py-1 text-xs uppercase text-emerald-700">{check.status}</span>
              </p>
              <p className="mt-1 text-sm text-slate-600">{check.message}</p>
            </div>
          ))}
        </div>
      </SectionCard>

      <SectionCard title="Model Registry Snapshot" subtitle="Champion model per business use case">
        <div className="grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
            <p className="text-xs uppercase tracking-[0.1em] text-slate-500">Lead Conversion</p>
            <p className="mt-2 text-lg font-semibold">{String(metrics.lead_conversion.best_model)}</p>
            <p className="mt-1 text-sm text-slate-600">ROC-AUC: {Number(metrics.lead_conversion.roc_auc).toFixed(3)}</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
            <p className="text-xs uppercase tracking-[0.1em] text-slate-500">Upgrade Propensity</p>
            <p className="mt-2 text-lg font-semibold">Multi-target classifiers</p>
            <p className="mt-1 text-sm text-slate-600">Targets: {Object.keys(metrics.upgrade_propensity).length}</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
            <p className="text-xs uppercase tracking-[0.1em] text-slate-500">Sales Forecast</p>
            <p className="mt-2 text-lg font-semibold">{String(metrics.sales_forecast.best_model)}</p>
            <p className="mt-1 text-sm text-slate-600">RMSE: {Number(metrics.sales_forecast.rmse).toFixed(3)}</p>
          </div>
        </div>
      </SectionCard>
    </div>
  );
}
