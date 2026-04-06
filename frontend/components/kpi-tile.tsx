import { ReactNode } from "react";

type KpiTileProps = {
  label: string;
  value: string;
  subtitle?: string;
  icon?: ReactNode;
};

export function KpiTile({ label, value, subtitle, icon }: KpiTileProps) {
  return (
    <div className="rounded-2xl bg-white/85 p-5 shadow-panel ring-1 ring-slate-200 backdrop-blur">
      <div className="mb-2 flex items-center justify-between">
        <p className="text-xs uppercase tracking-[0.15em] text-slate-500">{label}</p>
        {icon}
      </div>
      <p className="text-3xl font-semibold text-ink">{value}</p>
      {subtitle ? <p className="mt-1 text-sm text-slate-500">{subtitle}</p> : null}
    </div>
  );
}
