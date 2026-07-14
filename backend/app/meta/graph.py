"""Backend real da Meta Marketing API (Graph API).

Ativado com META_MODE=graph + META_ACCESS_TOKEN + META_AD_ACCOUNT_ID.
Cobre leitura (campanhas e insights) e criação/pausa de campanhas; a
criação de anúncios completos (criativo + ad set + ad) fica a cargo do
agente com o meta-ads-mcp (AGENT_BACKEND=mcp), que já implementa esse
fluxo de múltiplas etapas.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import httpx

from ..config import Settings

GRAPH_HOST = "https://graph.facebook.com"

# Métricas pedidas à API de insights
INSIGHT_FIELDS = "impressions,clicks,spend,actions,action_values,date_start"

# action_types tratados como "conversão" no resumo do dashboard
CONVERSION_ACTIONS = {"purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase", "lead"}


class GraphMetaBackend:
    def __init__(self, settings: Settings) -> None:
        if not settings.meta_access_token or not settings.meta_ad_account_id:
            raise RuntimeError(
                "META_MODE=graph exige META_ACCESS_TOKEN e META_AD_ACCOUNT_ID no .env"
            )
        self._account = settings.meta_ad_account_id
        self._base = f"{GRAPH_HOST}/{settings.meta_api_version}"
        self._client = httpx.AsyncClient(
            params={"access_token": settings.meta_access_token}, timeout=30
        )

    async def _get(self, path: str, **params: Any) -> dict:
        response = await self._client.get(f"{self._base}/{path}", params=params)
        response.raise_for_status()
        return response.json()

    async def _post(self, path: str, **data: Any) -> dict:
        response = await self._client.post(f"{self._base}/{path}", data=data)
        response.raise_for_status()
        return response.json()

    # ── Leitura ───────────────────────────────────────────────────────

    async def list_campaigns(self) -> list[dict]:
        payload = await self._get(
            f"{self._account}/campaigns",
            fields="id,name,objective,status,daily_budget,created_time",
            limit=100,
        )
        campaigns = []
        for item in payload.get("data", []):
            campaigns.append(
                {
                    "id": item["id"],
                    "name": item["name"],
                    "objective": item.get("objective", ""),
                    "status": item.get("status", ""),
                    # A Graph API devolve orçamento em centavos da moeda da conta
                    "daily_budget": int(item.get("daily_budget", 0)) / 100,
                    "created_at": item.get("created_time", ""),
                    "ads_count": None,
                    "totals": None,
                }
            )
        return campaigns

    async def list_ads(self, campaign_id: str | None = None) -> list[dict]:
        node = campaign_id or self._account
        payload = await self._get(
            f"{node}/ads",
            fields="id,name,status,campaign_id,creative{title,body,call_to_action_type}",
            limit=100,
        )
        ads = []
        for item in payload.get("data", []):
            creative = item.get("creative", {})
            ads.append(
                {
                    "id": item["id"],
                    "campaign_id": item.get("campaign_id", ""),
                    "name": item["name"],
                    "headline": creative.get("title", ""),
                    "primary_text": creative.get("body", ""),
                    "call_to_action": creative.get("call_to_action_type", ""),
                    "status": item.get("status", ""),
                }
            )
        return ads

    async def campaign_insights(self, campaign_id: str, days: int = 28) -> dict:
        daily = await self._insights(campaign_id, days)
        return {
            "campaign_id": campaign_id,
            "campaign_name": campaign_id,
            "days": days,
            "daily": daily,
            "totals": _totals(daily, days),
        }

    async def account_insights(self, days: int = 28) -> dict:
        daily = await self._insights(self._account, days)
        return {"days": days, "daily": daily, "totals": _totals(daily, days)}

    async def _insights(self, node: str, days: int) -> list[dict]:
        since = (date.today() - timedelta(days=days)).isoformat()
        until = (date.today() - timedelta(days=1)).isoformat()
        payload = await self._get(
            f"{node}/insights",
            fields=INSIGHT_FIELDS,
            time_increment=1,
            time_range=f'{{"since":"{since}","until":"{until}"}}',
            limit=100,
        )
        daily = []
        for row in payload.get("data", []):
            conversions = _sum_actions(row.get("actions", []))
            revenue = _sum_actions(row.get("action_values", []), as_float=True)
            daily.append(
                {
                    "date": row.get("date_start", ""),
                    "impressions": int(row.get("impressions", 0)),
                    "clicks": int(row.get("clicks", 0)),
                    "spend": float(row.get("spend", 0)),
                    "conversions": int(conversions),
                    "revenue": round(revenue, 2),
                }
            )
        return sorted(daily, key=lambda r: r["date"])

    # ── Escrita ───────────────────────────────────────────────────────

    async def create_campaign(
        self,
        name: str,
        objective: str,
        daily_budget: float,
        status: str = "PAUSED",
    ) -> dict:
        payload = await self._post(
            f"{self._account}/campaigns",
            name=name,
            objective=objective,
            status=status,
            daily_budget=int(daily_budget * 100),  # centavos
            special_ad_categories="[]",
        )
        return {"id": payload["id"], "name": name, "objective": objective, "status": status}

    async def create_ad(self, *args: Any, **kwargs: Any) -> dict:
        raise NotImplementedError(
            "Criação de anúncio completo (criativo + ad set + ad) não é feita pelo "
            "backend graph do protótipo. Use o agente com AGENT_BACKEND=mcp, que "
            "cria o fluxo inteiro pelo meta-ads-mcp."
        )

    async def update_campaign_status(self, campaign_id: str, status: str) -> dict:
        await self._post(campaign_id, status=status)
        return {"id": campaign_id, "status": status}


def _sum_actions(actions: list[dict], as_float: bool = False) -> float:
    total = 0.0
    for action in actions:
        if action.get("action_type") in CONVERSION_ACTIONS:
            total += float(action.get("value", 0))
    return total if as_float else int(total)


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
