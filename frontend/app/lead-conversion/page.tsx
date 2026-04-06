import { CategoricalBar, TrendChart } from "@/components/charts";
import { KpiTile } from "@/components/kpi-tile";
import { SectionCard } from "@/components/section-card";
import { fmtPct, readDemoJson } from "@/lib/data";

type LeadPayload = {
  score_distribution: Array<{ bucket: string; count: number }>;
  by_community: Array<Record<string, string | number>>;
  top_features: Array<{ feature: string; importance: number }>;
  metrics: {
    best_model: string;
    roc_auc: number;
    accuracy: number;
    precision: number;
    recall: number;
    f1: number;
  };
};

export default async function LeadConversionPage() {
  const data = await readDemoJson<LeadPayload>("lead_conversion.json");

  return (
    <div className="space-y-5">
      <section className="rounded-3xl bg-gradient-to-r from-accent/90 to-cyan-700 p-6 text-white shadow-panel">
        <p className="text-xs uppercase tracking-[0.2em] text-cyan-100">Lead Conversion</p>
        <h2 className="mt-2 text-3xl font-semibold" style={{ fontFamily: "var(--font-heading)" }}>
          High Intent Leads and Conversion Distribution
        </h2>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-6">
        <KpiTile label="Selected Model" value={data.metrics.best_model} subtitle="Champion classifier" />
        <KpiTile label="ROC-AUC" value={data.metrics.roc_auc.toFixed(3)} />
        <KpiTile label="Accuracy" value={fmtPct(data.metrics.accuracy)} />
        <KpiTile label="Precision" value={fmtPct(data.metrics.precision)} />
        <KpiTile label="Recall" value={fmtPct(data.metrics.recall)} />
        <KpiTile label="F1" value={fmtPct(data.metrics.f1)} />
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <SectionCard title="Predicted Conversion Distribution" subtitle="Score bucket spread across all leads">
          <CategoricalBar data={data.score_distribution} xKey="bucket" yKey="count" />
        </SectionCard>
        <SectionCard title="Lead Conversion Drivers" subtitle="Most influential model features">
          <CategoricalBar data={data.top_features.slice(0, 10)} xKey="feature" yKey="importance" />
        </SectionCard>
      </section>

      <SectionCard title="Community Conversion Benchmark" subtitle="Average score and converted volume by community">
        <div className="max-h-[420px] overflow-auto rounded-xl border border-slate-200">
          <table className="min-w-full text-sm">
            <thead className="sticky top-0 bg-slate-100 text-left">
              <tr>
                <th className="px-3 py-2">Community</th>
                <th className="px-3 py-2">City</th>
                <th className="px-3 py-2">Leads</th>
                <th className="px-3 py-2">Avg Score</th>
                <th className="px-3 py-2">High Intent</th>
                <th className="px-3 py-2">Converted</th>
              </tr>
            </thead>
            <tbody>
              {data.by_community.slice(0, 30).map((row, idx) => (
                <tr key={`${row.community_id}-${idx}`} className="border-t border-slate-100">
                  <td className="px-3 py-2">{String(row.community_name ?? row.community_id)}</td>
                  <td className="px-3 py-2">{String(row.city ?? "")}</td>
                  <td className="px-3 py-2">{String(row.leads)}</td>
                  <td className="px-3 py-2">{Number(row.avg_score).toFixed(3)}</td>
                  <td className="px-3 py-2">{String(row.high_intent)}</td>
                  <td className="px-3 py-2">{String(row.converted)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </SectionCard>
    </div>
  );
}
