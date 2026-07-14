"""Tools locais do agente (AGENT_BACKEND=local).

Operam sobre o mesmo backend do dashboard, então tudo que o agente cria
ou altera aparece imediatamente na interface. Com AGENT_BACKEND=mcp
essas tools são substituídas pelas do servidor meta-ads-mcp.
"""

from __future__ import annotations

import json

from anthropic import beta_async_tool

from ..meta import get_backend


def _json(data) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


@beta_async_tool
async def list_campaigns() -> str:
    """Lista todas as campanhas da conta de anúncios, com status, objetivo,
    orçamento diário e um resumo de métricas dos últimos 7 dias.

    Chame esta tool sempre que precisar saber quais campanhas existem, seus
    IDs ou uma visão geral de desempenho antes de analisar ou alterar algo.
    """
    try:
        return _json(await get_backend().list_campaigns())
    except Exception as error:  # noqa: BLE001 — o modelo trata o erro e ajusta a rota
        return f"Erro: {error}"


@beta_async_tool
async def get_campaign_insights(campaign_id: str, days: int = 28) -> str:
    """Retorna as métricas diárias e os totais de uma campanha específica
    (impressões, cliques, investimento, conversões, receita, CTR, CPC, CPM,
    CPA e ROAS).

    Args:
        campaign_id: ID da campanha (ex.: camp_1001). Use list_campaigns para descobrir.
        days: Janela de análise em dias (1 a 28).
    """
    try:
        return _json(await get_backend().campaign_insights(campaign_id, days))
    except Exception as error:  # noqa: BLE001
        return f"Erro: {error}"


@beta_async_tool
async def get_account_insights(days: int = 28) -> str:
    """Retorna as métricas agregadas da conta inteira (todas as campanhas
    somadas), dia a dia e com totais no período.

    Chame quando o usuário perguntar sobre o desempenho geral da conta.

    Args:
        days: Janela de análise em dias (1 a 28).
    """
    try:
        return _json(await get_backend().account_insights(days))
    except Exception as error:  # noqa: BLE001
        return f"Erro: {error}"


@beta_async_tool
async def list_ads(campaign_id: str = "") -> str:
    """Lista os anúncios da conta, com título, texto principal e CTA.

    Args:
        campaign_id: Se informado, filtra pelos anúncios daquela campanha.
    """
    try:
        return _json(await get_backend().list_ads(campaign_id or None))
    except Exception as error:  # noqa: BLE001
        return f"Erro: {error}"


@beta_async_tool
async def create_campaign(
    name: str,
    objective: str,
    daily_budget: float,
    status: str = "PAUSED",
) -> str:
    """Cria uma nova campanha na conta de anúncios.

    Chame quando o usuário pedir para criar uma campanha. Salvo pedido
    explícito em contrário, crie com status PAUSED.

    Args:
        name: Nome da campanha.
        objective: Um de OUTCOME_TRAFFIC, OUTCOME_SALES, OUTCOME_LEADS,
            OUTCOME_AWARENESS, OUTCOME_ENGAGEMENT, OUTCOME_APP_PROMOTION.
        daily_budget: Orçamento diário em BRL (ex.: 100.0).
        status: PAUSED (padrão) ou ACTIVE.
    """
    try:
        return _json(await get_backend().create_campaign(name, objective, daily_budget, status))
    except Exception as error:  # noqa: BLE001
        return f"Erro: {error}"


@beta_async_tool
async def create_ad(
    campaign_id: str,
    name: str,
    headline: str,
    primary_text: str,
    call_to_action: str = "LEARN_MORE",
) -> str:
    """Cria um anúncio dentro de uma campanha existente. O anúncio nasce
    PAUSED por segurança.

    Args:
        campaign_id: ID da campanha que receberá o anúncio.
        name: Nome interno do anúncio.
        headline: Título exibido no anúncio (curto e direto).
        primary_text: Texto principal do anúncio.
        call_to_action: Ex.: LEARN_MORE, SHOP_NOW, SIGN_UP, CONTACT_US.
    """
    try:
        return _json(
            await get_backend().create_ad(campaign_id, name, headline, primary_text, call_to_action)
        )
    except Exception as error:  # noqa: BLE001
        return f"Erro: {error}"


@beta_async_tool
async def update_campaign_status(campaign_id: str, status: str) -> str:
    """Ativa ou pausa uma campanha existente.

    Só ative uma campanha se o usuário pediu isso de forma explícita.

    Args:
        campaign_id: ID da campanha.
        status: ACTIVE ou PAUSED.
    """
    try:
        return _json(await get_backend().update_campaign_status(campaign_id, status))
    except Exception as error:  # noqa: BLE001
        return f"Erro: {error}"


LOCAL_TOOLS = [
    list_campaigns,
    get_campaign_insights,
    get_account_insights,
    list_ads,
    create_campaign,
    create_ad,
    update_campaign_status,
]
