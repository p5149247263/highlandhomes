import { CategoricalBar } from "@/components/charts";
import { KpiTile } from "@/components/kpi-tile";
import { SectionCard } from "@/components/section-card";
import { fmtCurrency, fmtPct, readDemoJson } from "@/lib/data";

type UpgradePayload = {
  overall_category_propensity: Array<{ category: string; avg_propensity: number }>;
  heatmap: Array<{ buyer_type: string; category: string; avg_propensity: number }>;
  top_expected_revenue_customers: Array<Record<string, string | number>>;
  metrics: Record<
    string,
    {
      best_model: string;
      roc_auc: number;
      accuracy: number;
      precision: number;
      recall: number;
      f1: number;
    }
  >;
  top_features: Record<string, Array<{ feature: string; importance: number }>>;
};

export default async function UpgradePropensityPage() {
  const data = await readDemoJson<UpgradePayload>("upgrade_propensity.json");

  const totalExpected = data.top_expected_revenue_customers
    .slice(0, 200)
    .reduce((sum, row) => sum + Number(row.expected_upgrade_revenue || 0), 0);

  return (
    <div className="space-y-5">
      <section className="rounded-3xl bg-gradient-to-r from-coral to-amber-500 p-6 text-white shadow-panel">
        <p className="text-xs uppercase tracking-[0.2em] text-amber-50">Upgrade Propensity</p>
        <h2 className="mt-2 text-3xl font-semibold" style={{ fontFamily: "var(--font-heading)" }}>
          Predicted Upgrade Revenue Opportunity by Buyer Segment
        </h2>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <KpiTile label="Upgrade Categories" value={String(data.overall_category_propensity.length)} />
        <KpiTile label="Buyer Segment Groups" value={String(new Set(data.heatmap.map((h) => h.buyer_type)).size)} />
        <KpiTile label="Top-200 Expected Opportunity" value={fmtCurrency(totalExpected)} />
        <KpiTile
          label="Best ROC-AUC"
          value={Math.max(...Object.values(data.metrics).map((m) => m.roc_auc)).toFixed(3)}
          subtitle="Across propensity models"
        />
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <SectionCard title="Average Propensity by Upgrade Category" subtitle="Portfolio level prediction intensity">
          <CategoricalBar data={data.overall_category_propensity} xKey="category" yKey="avg_propensity" />
        </SectionCard>

        <SectionCard title="Top Feature Signals (Kitchen Model)" subtitle="Most influential upgrade drivers">
          <CategoricalBar data={(data.top_features["bought_kitchen"] || []).slice(0, 10)} xKey="feature" yKey="importance" />
        </SectionCard>
      </section>

      <SectionCard title="Buyer Type x Category Propensity Heatmap" subtitle="Values shown as mean predicted probability">
        <div className="max-h-[380px] overflow-auto rounded-xl border border-slate-200">
          <table className="min-w-full text-sm">
            <thead className="sticky top-0 bg-slate-100 text-left">
              <tr>
                <th className="px-3 py-2">Buyer Type</th>
                <th className="px-3 py-2">Category</th>
                <th className="px-3 py-2">Avg Propensity</th>
              </tr>
            </thead>
            <tbody>
              {data.heatmap.map((row, idx) => (
                <tr key={`${row.buyer_type}-${row.category}-${idx}`} className="border-t border-slate-100">
                  <td className="px-3 py-2">{row.buyer_type}</td>
                  <td className="px-3 py-2">{row.category}</td>
                  <td className="px-3 py-2">{fmtPct(row.avg_propensity)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </SectionCard>

      <SectionCard title="Top Customers by Expected Upgrade Revenue" subtitle="Opportunity shortlist for advisor outreach">
        <div className="max-h-[420px] overflow-auto rounded-xl border border-slate-200">
          <table className="min-w-full text-sm">
            <thead className="sticky top-0 bg-slate-100 text-left">
              <tr>
                <th className="px-3 py-2">Customer</th>
                <th className="px-3 py-2">Buyer Type</th>
                <th className="px-3 py-2">Preferred Channel</th>
                <th className="px-3 py-2">Expected Revenue</th>
              </tr>
            </thead>
            <tbody>
              {data.top_expected_revenue_customers.slice(0, 40).map((row, idx) => (
                <tr key={`${row.customer_id}-${idx}`} className="border-t border-slate-100">
                  <td className="px-3 py-2">{String(row.customer_id)}</td>
                  <td className="px-3 py-2">{String(row.buyer_type)}</td>
                  <td className="px-3 py-2">{String(row.preferred_channel)}</td>
                  <td className="px-3 py-2">{fmtCurrency(Number(row.expected_upgrade_revenue || 0))}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </SectionCard>
    </div>
  );
}
