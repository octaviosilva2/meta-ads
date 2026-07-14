import { fmt } from "../theme";
import type { Totals } from "../types";

export function StatCards({ totals }: { totals: Totals }) {
  const cards = [
    { label: "Investimento", value: fmt.brl(totals.spend) },
    { label: "Receita", value: fmt.brl(totals.revenue) },
    { label: "ROAS", value: fmt.roas(totals.roas) },
    { label: "Conversões", value: fmt.int(totals.conversions) },
    { label: "CTR", value: fmt.pct(totals.ctr) },
    { label: "CPC", value: fmt.brl(totals.cpc) },
  ];
  return (
    <div className="stats">
      {cards.map((card) => (
        <div className="stat" key={card.label}>
          <div className="label">{card.label}</div>
          <div className="value">{card.value}</div>
        </div>
      ))}
    </div>
  );
}
