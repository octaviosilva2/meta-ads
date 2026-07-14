import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { fmt, useChartTheme } from "../theme";
import type { DailyRow, MetricKey } from "../types";

const METRICS: { key: MetricKey; label: string; money: boolean }[] = [
  { key: "spend", label: "Investimento", money: true },
  { key: "conversions", label: "Conversões", money: false },
  { key: "clicks", label: "Cliques", money: false },
  { key: "impressions", label: "Impressões", money: false },
];

interface Props {
  daily: DailyRow[];
  metric: MetricKey;
  onMetricChange: (metric: MetricKey) => void;
  days: number;
  onDaysChange: (days: number) => void;
}

export function PerformanceChart({ daily, metric, onMetricChange, days, onDaysChange }: Props) {
  const theme = useChartTheme();
  const meta = METRICS.find((m) => m.key === metric)!;
  const formatValue = (value: number) => (meta.money ? fmt.brl(value) : fmt.int(value));

  return (
    <div className="card">
      <h2>Desempenho diário — {meta.label}</h2>
      <div className="controls">
        <div className="segmented" role="tablist" aria-label="Métrica">
          {METRICS.map((m) => (
            <button
              key={m.key}
              className={m.key === metric ? "active" : ""}
              onClick={() => onMetricChange(m.key)}
            >
              {m.label}
            </button>
          ))}
        </div>
        <div className="segmented" role="tablist" aria-label="Período">
          {[7, 14, 28].map((d) => (
            <button key={d} className={d === days ? "active" : ""} onClick={() => onDaysChange(d)}>
              {d} dias
            </button>
          ))}
        </div>
      </div>
      <ResponsiveContainer width="100%" height={260}>
        <AreaChart data={daily} margin={{ top: 8, right: 8, bottom: 0, left: 8 }}>
          <defs>
            <linearGradient id="metric-fill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={theme.series1} stopOpacity={0.25} />
              <stop offset="100%" stopColor={theme.series1} stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke={theme.gridline} strokeWidth={1} vertical={false} />
          <XAxis
            dataKey="date"
            tickFormatter={fmt.shortDate}
            tick={{ fill: theme.muted, fontSize: 12 }}
            axisLine={{ stroke: theme.baseline }}
            tickLine={false}
            minTickGap={24}
          />
          <YAxis
            tickFormatter={(value: number) => (meta.money ? `R$${fmt.compact(value)}` : fmt.compact(value))}
            tick={{ fill: theme.muted, fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            width={56}
          />
          <Tooltip
            cursor={{ stroke: theme.baseline, strokeWidth: 1 }}
            contentStyle={{
              background: theme.surface,
              border: `1px solid ${theme.gridline}`,
              borderRadius: 8,
              color: theme.textPrimary,
              fontSize: 13,
            }}
            labelStyle={{ color: theme.textSecondary }}
            labelFormatter={(label) => fmt.shortDate(String(label))}
            formatter={(value) => [formatValue(Number(value)), meta.label]}
          />
          <Area
            type="monotone"
            dataKey={metric}
            stroke={theme.series1}
            strokeWidth={2}
            fill="url(#metric-fill)"
            activeDot={{ r: 4, fill: theme.series1, stroke: theme.surface, strokeWidth: 2 }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
