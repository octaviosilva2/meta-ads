import { fmt } from "../theme";
import type { Campaign } from "../types";

const OBJECTIVE_LABELS: Record<string, string> = {
  OUTCOME_SALES: "Vendas",
  OUTCOME_TRAFFIC: "Tráfego",
  OUTCOME_LEADS: "Leads",
  OUTCOME_AWARENESS: "Alcance",
  OUTCOME_ENGAGEMENT: "Engajamento",
  OUTCOME_APP_PROMOTION: "Promoção de app",
};

interface Props {
  campaigns: Campaign[];
  onToggleStatus: (campaign: Campaign) => void;
}

export function CampaignTable({ campaigns, onToggleStatus }: Props) {
  return (
    <div className="card">
      <h2>Campanhas — últimos 7 dias</h2>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Campanha</th>
              <th>Status</th>
              <th>Objetivo</th>
              <th className="num">Orçamento/dia</th>
              <th className="num">Investimento</th>
              <th className="num">CTR</th>
              <th className="num">CPC</th>
              <th className="num">Conversões</th>
              <th className="num">ROAS</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {campaigns.map((campaign) => {
              const totals = campaign.totals;
              const active = campaign.status === "ACTIVE";
              return (
                <tr key={campaign.id}>
                  <td>{campaign.name}</td>
                  <td>
                    <span className={`status-pill ${active ? "active" : "paused"}`}>
                      <span className="dot" />
                      {active ? "Ativa" : "Pausada"}
                    </span>
                  </td>
                  <td>{OBJECTIVE_LABELS[campaign.objective] ?? campaign.objective}</td>
                  <td className="num">{fmt.brl(campaign.daily_budget)}</td>
                  <td className="num">{totals ? fmt.brl(totals.spend) : "—"}</td>
                  <td className="num">{totals ? fmt.pct(totals.ctr) : "—"}</td>
                  <td className="num">{totals ? fmt.brl(totals.cpc) : "—"}</td>
                  <td className="num">{totals ? fmt.int(totals.conversions) : "—"}</td>
                  <td className="num">{totals ? fmt.roas(totals.roas) : "—"}</td>
                  <td>
                    <button className="link-btn" onClick={() => onToggleStatus(campaign)}>
                      {active ? "Pausar" : "Ativar"}
                    </button>
                  </td>
                </tr>
              );
            })}
            {campaigns.length === 0 && (
              <tr>
                <td colSpan={10} style={{ color: "var(--muted)" }}>
                  Nenhuma campanha ainda — peça ao assistente para criar uma.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
