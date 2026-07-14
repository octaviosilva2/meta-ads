export interface Totals {
  days: number;
  impressions: number;
  clicks: number;
  spend: number;
  conversions: number;
  revenue: number;
  ctr: number;
  cpc: number;
  cpm: number;
  cpa: number;
  roas: number;
}

export interface Campaign {
  id: string;
  name: string;
  objective: string;
  status: "ACTIVE" | "PAUSED";
  daily_budget: number;
  created_at: string;
  ads_count: number | null;
  totals: Totals | null;
}

export interface DailyRow {
  date: string;
  impressions: number;
  clicks: number;
  spend: number;
  conversions: number;
  revenue: number;
}

export interface AccountInsights {
  days: number;
  daily: DailyRow[];
  totals: Totals;
}

export type MetricKey = "spend" | "conversions" | "clicks" | "impressions";

export interface ChatBubble {
  role: "user" | "assistant";
  content: string;
  tools?: string[];
}

export type AgentEvent =
  | { type: "text"; text: string }
  | { type: "tool_use"; name: string; input: Record<string, unknown> }
  | { type: "done" }
  | { type: "error"; message: string };
