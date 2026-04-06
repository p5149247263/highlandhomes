import { promises as fs } from "fs";
import path from "path";

export type ExecutiveOverview = {
  kpis: {
    total_leads: number;
    predicted_high_intent_leads: number;
    average_conversion_score: number;
    predicted_upgrade_revenue_opportunity: number;
    gold_dataset_freshness: string;
  };
  top_communities_by_forecast: Array<Record<string, string | number>>;
  lead_funnel_distribution: Array<{ status: string; count: number }>;
  monthly_trend: Array<Record<string, string | number>>;
  lead_feature_importance: Array<{ feature: string; importance: number }>;
};

export async function readDemoJson<T>(fileName: string): Promise<T> {
  const fullPath = path.join(process.cwd(), "public", "data", fileName);
  const raw = await fs.readFile(fullPath, "utf8");
  return JSON.parse(raw) as T;
}

export function fmtPct(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

export function fmtCurrency(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0
  }).format(value);
}

export function fmtNumber(value: number): string {
  return new Intl.NumberFormat("en-US").format(value);
}
