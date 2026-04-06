import { CategoricalBar, TrendChart } from "@/components/charts";
import { KpiTile } from "@/components/kpi-tile";
import { SectionCard } from "@/components/section-card";
import { fmtNumber, readDemoJson } from "@/lib/data";

type ForecastPayload = {
  monthly_by_community: Array<Record<string, string | number>>;
  next_month_outlook: Array<Record<string, string | number>>;
  top_features: Array<{ feature: string; importance: number }>;
  metrics: {
    best_model: string;
    rmse: number;
    mae: number;
    r2: number;
  };
};

export default async function SalesForecastPage() {
  const data = await readDemoJson<ForecastPayload>("sales_forecast.json");

  const monthRollup = Object.values(
    data.monthly_by_community.reduce<Record<string, Record<string, string | number>>>((acc, row) => {
      const month = String(row.lead_month);
      if (!acc[month]) {
        acc[month] = { lead_month: month, actual: 0, predicted: 0 };
      }
      acc[month].actual = Number(acc[month].actual) + Number(row.forecast_next_month_sales_proxy || 0);
      acc[month].predicted = Number(acc[month].predicted) + Number(row.pred_forecast_sales || 0);
      return acc;
    }, {})
  ).sort((a, b) => String(a.lead_month).localeCompare(String(b.lead_month)));

  return (
    <div className="space-y-5">
      <section className="rounded-3xl bg-gradient-to-r from-sky-700 to-blue-500 p-6 text-white shadow-panel">
        <p className="text-xs uppercase tracking-[0.2em] text-sky-100">Sales Forecast</p>
        <h2 className="mt-2 text-3xl font-semibold" style={{ fontFamily: "var(--font-heading)" }}>
          Community Sales Outlook and Demand Trend Forecasting
        </h2>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <KpiTile label="Selected Model" value={data.metrics.best_model} />
        <KpiTile label="RMSE" value={data.metrics.rmse.toFixed(3)} subtitle="Lower is better" />
        <KpiTile label="MAE" value={data.metrics.mae.toFixed(3)} subtitle="Forecast error magnitude" />
        <KpiTile label="R²" value={data.metrics.r2.toFixed(3)} subtitle="Explained variance" />
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <SectionCard title="Portfolio Trend by Month" subtitle="Actual target vs predicted sales proxy">
          <TrendChart data={monthRollup} xKey="lead_month" yKeys={["actual", "predicted"]} />
        </SectionCard>

        <SectionCard title="Top Communities Next Month" subtitle="Predicted sales proxy leaderboard">
          <CategoricalBar data={data.next_month_outlook.slice(0, 10)} xKey="community_name" yKey="pred_forecast_sales" />
        </SectionCard>
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <SectionCard title="Forecast Driver Signals" subtitle="Top model importance features">
          <CategoricalBar data={data.top_features.slice(0, 10)} xKey="feature" yKey="importance" />
        </SectionCard>

        <SectionCard title="Community Sales Outlook Table" subtitle="Operational view for planning and staffing">
          <div className="max-h-[360px] overflow-auto rounded-xl border border-slate-200">
            <table className="min-w-full text-sm">
              <thead className="sticky top-0 bg-slate-100 text-left">
                <tr>
                  <th className="px-3 py-2">Community</th>
                  <th className="px-3 py-2">City</th>
                  <th className="px-3 py-2">Region</th>
                  <th className="px-3 py-2">Predicted Sales</th>
                </tr>
              </thead>
              <tbody>
                {data.next_month_outlook.slice(0, 30).map((row, idx) => (
                  <tr key={`${row.community_id}-${idx}`} className="border-t border-slate-100">
                    <td className="px-3 py-2">{String(row.community_name)}</td>
                    <td className="px-3 py-2">{String(row.city)}</td>
                    <td className="px-3 py-2">{String(row.region)}</td>
                    <td className="px-3 py-2">{fmtNumber(Math.round(Number(row.pred_forecast_sales || 0)))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </SectionCard>
      </section>
    </div>
  );
}
