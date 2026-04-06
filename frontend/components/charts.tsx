"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

type Row = Record<string, number | string>;

const palette = ["#0f766e", "#ef6f52", "#f4b942", "#21658c", "#7f5539", "#2f855a"];

export function TrendChart({ data, xKey, yKeys }: { data: Row[]; xKey: string; yKeys: string[] }) {
  return (
    <div className="h-[290px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#d9e3e5" />
          <XAxis dataKey={xKey} />
          <YAxis />
          <Tooltip />
          {yKeys.map((key, i) => (
            <Line key={key} type="monotone" dataKey={key} stroke={palette[i % palette.length]} strokeWidth={2.5} dot={false} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export function CategoricalBar({ data, xKey, yKey }: { data: Row[]; xKey: string; yKey: string }) {
  return (
    <div className="h-[290px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#d9e3e5" />
          <XAxis dataKey={xKey} interval={0} angle={-20} textAnchor="end" height={70} />
          <YAxis />
          <Tooltip />
          <Bar dataKey={yKey} radius={[6, 6, 0, 0]}>
            {data.map((_, idx) => (
              <Cell key={`c-${idx}`} fill={palette[idx % palette.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function MiniPie({ data, nameKey, valueKey }: { data: Row[]; nameKey: string; valueKey: string }) {
  return (
    <div className="h-[290px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Tooltip />
          <Pie data={data} dataKey={valueKey} nameKey={nameKey} innerRadius={45} outerRadius={95} paddingAngle={2}>
            {data.map((_, idx) => (
              <Cell key={`p-${idx}`} fill={palette[idx % palette.length]} />
            ))}
          </Pie>
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
