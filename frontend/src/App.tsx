import { useCallback, useEffect, useState } from "react";
import { fetchAccountInsights, fetchCampaigns, updateCampaignStatus } from "./api";
import { CampaignTable } from "./components/CampaignTable";
import { ChatPanel } from "./components/ChatPanel";
import { PerformanceChart } from "./components/PerformanceChart";
import { StatCards } from "./components/StatCards";
import type { AccountInsights, Campaign, MetricKey } from "./types";

export default function App() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [insights, setInsights] = useState<AccountInsights | null>(null);
  const [metric, setMetric] = useState<MetricKey>("spend");
  const [days, setDays] = useState(28);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [campaignData, insightData] = await Promise.all([
        fetchCampaigns(),
        fetchAccountInsights(days),
      ]);
      setCampaigns(campaignData);
      setInsights(insightData);
      setError(null);
    } catch (err) {
      setError((err as Error).message);
    }
  }, [days]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function toggleStatus(campaign: Campaign) {
    const next = campaign.status === "ACTIVE" ? "PAUSED" : "ACTIVE";
    await updateCampaignStatus(campaign.id, next);
    void refresh();
  }

  return (
    <div className="layout">
      <main className="main">
        <div className="topbar">
          <h1>Meta Ads Manager</h1>
          <span className="mode">protótipo · dados dos últimos {days} dias</span>
        </div>
        {error && (
          <div className="card" style={{ color: "var(--status-critical)" }}>
            Não foi possível carregar os dados: {error}. O backend está rodando na porta 8000?
          </div>
        )}
        {insights && <StatCards totals={insights.totals} />}
        {insights && (
          <PerformanceChart
            daily={insights.daily}
            metric={metric}
            onMetricChange={setMetric}
            days={days}
            onDaysChange={setDays}
          />
        )}
        <CampaignTable campaigns={campaigns} onToggleStatus={toggleStatus} />
      </main>
      <ChatPanel onAgentDone={() => void refresh()} />
    </div>
  );
}
