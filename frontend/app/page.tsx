import { CategoricalBar, MiniPie, TrendChart } from "@/components/charts";
import { KpiTile } from "@/components/kpi-tile";
import { SectionCard } from "@/components/section-card";
import { ExecutiveOverview, fmtCurrency, fmtNumber, fmtPct, readDemoJson } from "@/lib/data";

export default async function HomePage() {
  const overview = await readDemoJson<ExecutiveOverview>("executive_overview.json");

  return (
    <div className="space-y-5">
      <section className="rounded-3xl bg-gradient-to-r from-ink via-slate-800 to-accent p-6 text-white shadow-panel">
        <p className="text-xs uppercase tracking-[0.2em] text-teal-100">Executive Overview</p>
        <h2 className="mt-2 text-3xl font-semibold" style={{ fontFamily: "var(--font-heading)" }}>
          Buyer Journey Engagement and Community Sales Outlook
        </h2>
        <p className="mt-2 max-w-3xl text-sm text-slate-200">
          This MVP converts gold datasets into near-real-time lead intent, upgrade opportunity, and monthly sales outlook indicators.
        </p>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <KpiTile label="Total Leads" value={fmtNumber(overview.kpis.total_leads)} subtitle="All scored records" />
        <KpiTile
          label="High Intent Leads"
          value={fmtNumber(overview.kpis.predicted_high_intent_leads)}
          subtitle={fmtPct(overview.kpis.predicted_high_intent_leads / Math.max(overview.kpis.total_leads, 1))}
        />
        <KpiTile label="Average Conversion Score" value={fmtPct(overview.kpis.average_conversion_score)} subtitle="Model-estimated intent" />
        <KpiTile
          label="Predicted Upgrade Revenue Opportunity"
          value={fmtCurrency(overview.kpis.predicted_upgrade_revenue_opportunity)}
          subtitle="Expected across active buyers"
        />
        <KpiTile label="Gold Dataset Freshness" value={overview.kpis.gold_dataset_freshness.slice(0, 10)} subtitle="Last pipeline build" />
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <SectionCard title="Lead Funnel Status Distribution" subtitle="Current status mix across captured leads">
          <MiniPie data={overview.lead_funnel_distribution} nameKey="status" valueKey="count" />
        </SectionCard>
        <SectionCard title="Trend by Month" subtitle="Leads, actual conversions, and high-intent signals">
          <TrendChart data={overview.monthly_trend} xKey="month" yKeys={["leads", "actual_conversions", "high_intent"]} />
        </SectionCard>
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <SectionCard title="Top 5 Communities by Forecast" subtitle="Next month sales proxy ranking">
          <CategoricalBar data={overview.top_communities_by_forecast} xKey="community_name" yKey="pred_forecast_sales" />
        </SectionCard>

        <SectionCard title="Lead Conversion Driver Signals" subtitle="Top model importance indicators">
          <CategoricalBar data={overview.lead_feature_importance.slice(0, 10)} xKey="feature" yKey="importance" />
        </SectionCard>
      </section>
    </div>
  );
}
