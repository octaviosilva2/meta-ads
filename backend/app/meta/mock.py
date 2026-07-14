"""Backend mock da Meta Marketing API.

Mantém um estado em memória (campanhas, anúncios e séries diárias de
métricas) compartilhado entre o dashboard e as tools do agente de IA —
uma campanha criada pelo chat aparece imediatamente no dashboard.
"""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
from itertools import count

VALID_OBJECTIVES = {
    "OUTCOME_TRAFFIC",
    "OUTCOME_SALES",
    "OUTCOME_LEADS",
    "OUTCOME_AWARENESS",
    "OUTCOME_ENGAGEMENT",
    "OUTCOME_APP_PROMOTION",
}
VALID_STATUSES = {"ACTIVE", "PAUSED"}

HISTORY_DAYS = 28


@dataclass
class Ad:
    id: str
    campaign_id: str
    name: str
    headline: str
    primary_text: str
    call_to_action: str
    status: str


@dataclass
class Campaign:
    id: str
    name: str
    objective: str
    status: str
    daily_budget: float  # BRL
    created_at: str
    ads: list[Ad] = field(default_factory=list)


def _empty_day(day: date) -> dict:
    return {
        "date": day.isoformat(),
        "impressions": 0,
        "clicks": 0,
        "spend": 0.0,
        "conversions": 0,
        "revenue": 0.0,
    }


class MockMetaBackend:
    """Implementação em memória com dados plausíveis e determinísticos."""

    def __init__(self, seed: int = 42) -> None:
        self._rng = random.Random(seed)
        self._ids = count(1001)
        self._campaigns: dict[str, Campaign] = {}
        self._insights: dict[str, list[dict]] = {}
        self._seed_data()

    # ── Setup ─────────────────────────────────────────────────────────

    def _seed_data(self) -> None:
        seeds = [
            ("Coleção Verão — Vendas", "OUTCOME_SALES", 150.0, "ACTIVE", 1.0),
            ("Promo Frete Grátis — Tráfego", "OUTCOME_TRAFFIC", 80.0, "ACTIVE", 0.8),
            ("Leads Consultoria B2B", "OUTCOME_LEADS", 120.0, "ACTIVE", 0.6),
            ("Remarketing Carrinho Abandonado", "OUTCOME_SALES", 60.0, "ACTIVE", 1.4),
            ("Institucional — Alcance", "OUTCOME_AWARENESS", 40.0, "PAUSED", 0.3),
        ]
        for name, objective, budget, status, performance in seeds:
            campaign = self._new_campaign(
                name, objective, budget, status, created_days_ago=HISTORY_DAYS
            )
            self._insights[campaign.id] = self._generate_series(budget, performance, status)
            campaign.ads.append(
                Ad(
                    id=f"ad_{next(self._ids)}",
                    campaign_id=campaign.id,
                    name=f"{name} — Criativo 01",
                    headline="Aproveite antes que acabe",
                    primary_text="Oferta por tempo limitado para novos clientes.",
                    call_to_action="SHOP_NOW",
                    status=status,
                )
            )

    def _new_campaign(
        self,
        name: str,
        objective: str,
        daily_budget: float,
        status: str,
        created_days_ago: int = 0,
    ) -> Campaign:
        campaign = Campaign(
            id=f"camp_{next(self._ids)}",
            name=name,
            objective=objective,
            status=status,
            daily_budget=daily_budget,
            created_at=(date.today() - timedelta(days=created_days_ago)).isoformat(),
        )
        self._campaigns[campaign.id] = campaign
        return campaign

    def _generate_series(self, budget: float, performance: float, status: str) -> list[dict]:
        """Série diária dos últimos HISTORY_DAYS dias, coerente com o orçamento."""
        rows: list[dict] = []
        today = date.today()
        for offset in range(HISTORY_DAYS, 0, -1):
            day = today - timedelta(days=offset)
            if status == "PAUSED" and offset < 10:
                rows.append(_empty_day(day))  # pausada há 10 dias
                continue
            weekday_boost = 1.15 if day.weekday() >= 5 else 1.0
            spend = budget * self._rng.uniform(0.82, 1.0) * weekday_boost
            cpm = self._rng.uniform(18.0, 32.0) / performance
            impressions = int(spend / cpm * 1000)
            ctr = self._rng.uniform(0.010, 0.028) * performance
            clicks = max(1, int(impressions * ctr))
            conv_rate = self._rng.uniform(0.02, 0.07) * performance
            conversions = int(clicks * conv_rate)
            revenue = conversions * self._rng.uniform(90.0, 180.0)
            rows.append(
                {
                    "date": day.isoformat(),
                    "impressions": impressions,
                    "clicks": clicks,
                    "spend": round(spend, 2),
                    "conversions": conversions,
                    "revenue": round(revenue, 2),
                }
            )
        return rows

    # ── Leitura ───────────────────────────────────────────────────────

    async def list_campaigns(self) -> list[dict]:
        result = []
        for campaign in self._campaigns.values():
            data = asdict(campaign)
            data["ads_count"] = len(campaign.ads)
            data.pop("ads")
            data["totals"] = self._totals(self._insights.get(campaign.id, [])[-7:], days=7)
            result.append(data)
        return result

    async def list_ads(self, campaign_id: str | None = None) -> list[dict]:
        ads: list[dict] = []
        for campaign in self._campaigns.values():
            if campaign_id and campaign.id != campaign_id:
                continue
            ads.extend(asdict(ad) for ad in campaign.ads)
        return ads

    async def campaign_insights(self, campaign_id: str, days: int = 28) -> dict:
        campaign = self._require(campaign_id)
        series = self._insights.get(campaign_id, [])[-days:]
        return {
            "campaign_id": campaign.id,
            "campaign_name": campaign.name,
            "days": days,
            "daily": series,
            "totals": self._totals(series, days),
        }

    async def account_insights(self, days: int = 28) -> dict:
        by_date: dict[str, dict] = {}
        for series in self._insights.values():
            for row in series[-days:]:
                agg = by_date.setdefault(row["date"], _empty_day(date.fromisoformat(row["date"])))
                for key in ("impressions", "clicks", "spend", "conversions", "revenue"):
                    agg[key] = round(agg[key] + row[key], 2)
        daily = sorted(by_date.values(), key=lambda r: r["date"])
        return {"days": days, "daily": daily, "totals": self._totals(daily, days)}

    # ── Escrita ───────────────────────────────────────────────────────

    async def create_campaign(
        self,
        name: str,
        objective: str,
        daily_budget: float,
        status: str = "PAUSED",
    ) -> dict:
        if objective not in VALID_OBJECTIVES:
            raise ValueError(
                f"Objetivo inválido: {objective!r}. Use um de: {sorted(VALID_OBJECTIVES)}"
            )
        if status not in VALID_STATUSES:
            raise ValueError(f"Status inválido: {status!r}. Use ACTIVE ou PAUSED.")
        if daily_budget <= 0:
            raise ValueError("daily_budget deve ser maior que zero (em BRL).")
        campaign = self._new_campaign(name, objective, daily_budget, status)
        self._insights[campaign.id] = []  # campanha nova ainda não tem métricas
        data = asdict(campaign)
        data.pop("ads")
        return data

    async def create_ad(
        self,
        campaign_id: str,
        name: str,
        headline: str,
        primary_text: str,
        call_to_action: str = "LEARN_MORE",
    ) -> dict:
        campaign = self._require(campaign_id)
        ad = Ad(
            id=f"ad_{next(self._ids)}",
            campaign_id=campaign.id,
            name=name,
            headline=headline,
            primary_text=primary_text,
            call_to_action=call_to_action,
            status="PAUSED",  # anúncios novos nascem pausados por segurança
        )
        campaign.ads.append(ad)
        return asdict(ad)

    async def update_campaign_status(self, campaign_id: str, status: str) -> dict:
        if status not in VALID_STATUSES:
            raise ValueError(f"Status inválido: {status!r}. Use ACTIVE ou PAUSED.")
        campaign = self._require(campaign_id)
        campaign.status = status
        data = asdict(campaign)
        data.pop("ads")
        return data

    # ── Internos ──────────────────────────────────────────────────────

    def _require(self, campaign_id: str) -> Campaign:
        campaign = self._campaigns.get(campaign_id)
        if campaign is None:
            raise ValueError(
                f"Campanha {campaign_id!r} não encontrada. "
                f"IDs existentes: {list(self._campaigns)}"
            )
        return campaign

    @staticmethod
    def _totals(series: list[dict], days: int) -> dict:
        impressions = sum(r["impressions"] for r in series)
        clicks = sum(r["clicks"] for r in series)
        spend = round(sum(r["spend"] for r in series), 2)
        conversions = sum(r["conversions"] for r in series)
        revenue = round(sum(r["revenue"] for r in series), 2)
        return {
            "days": days,
            "impressions": impressions,
            "clicks": clicks,
            "spend": spend,
            "conversions": conversions,
            "revenue": revenue,
            "ctr": round(clicks / impressions * 100, 2) if impressions else 0.0,
            "cpc": round(spend / clicks, 2) if clicks else 0.0,
            "cpm": round(spend / impressions * 1000, 2) if impressions else 0.0,
            "cpa": round(spend / conversions, 2) if conversions else 0.0,
            "roas": round(revenue / spend, 2) if spend else 0.0,
        }
