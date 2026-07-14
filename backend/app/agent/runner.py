"""Loop agêntico do chat: Claude + tool runner.

Dois modos, escolhidos por AGENT_BACKEND:
  local — tools locais (tools.py) sobre o backend do dashboard (mock/graph)
  mcp   — spawna o servidor meta-ads-mcp via uvx (stdio) e converte as
          tools dele para o formato da API da Anthropic
"""

from __future__ import annotations

import os
from typing import AsyncIterator

from anthropic import AsyncAnthropic

from ..config import get_settings
from .tools import LOCAL_TOOLS

SYSTEM_PROMPT = """Você é um gestor de tráfego sênior especializado em Meta Ads, \
operando dentro de um painel de gerenciamento de anúncios.

Regras:
- Responda sempre em português do Brasil, de forma objetiva.
- Use as tools para consultar dados reais antes de afirmar qualquer número; \
cite as métricas relevantes (investimento, CTR, CPC, CPA, ROAS) ao analisar desempenho.
- Ao criar campanhas ou anúncios, crie com status PAUSED, a menos que o usuário \
peça explicitamente para ativar. Depois de criar, informe o ID e o que foi configurado.
- Antes de ativar ou pausar algo que já existe, confirme que entendeu qual campanha \
o usuário quer alterar (pelo nome ou ID).
- Se o usuário pedir algo genérico ("crie um anúncio pra minha loja"), proponha nome, \
objetivo, orçamento e copy adequados e siga em frente — não faça um interrogatório.
- Valores monetários são em BRL (R$).
"""


async def stream_agent(messages: list[dict]) -> AsyncIterator[dict]:
    """Executa o agente e emite eventos: text, tool_use, done, error."""
    settings = get_settings()
    # A chave pode vir do .env (via Settings) ou do ambiente/perfil do SDK
    client = AsyncAnthropic(api_key=settings.anthropic_api_key or None)
    if settings.agent_backend == "mcp":
        async for event in _run_mcp(client, messages):
            yield event
    else:
        async for event in _run(client, LOCAL_TOOLS, messages):
            yield event


async def _run(client: AsyncAnthropic, tools: list, messages: list[dict]) -> AsyncIterator[dict]:
    settings = get_settings()
    runner = client.beta.messages.tool_runner(
        model=settings.anthropic_model,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        tools=tools,
        messages=messages,
    )
    async for message in runner:
        for block in message.content:
            if block.type == "text" and block.text:
                yield {"type": "text", "text": block.text}
            elif block.type == "tool_use":
                yield {"type": "tool_use", "name": block.name, "input": block.input}
    yield {"type": "done"}


async def _run_mcp(client: AsyncAnthropic, messages: list[dict]) -> AsyncIterator[dict]:
    """Conecta ao meta-ads-mcp por stdio e usa as tools dele no runner."""
    from anthropic.lib.tools.mcp import async_mcp_tool
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    settings = get_settings()
    env = {**os.environ}
    if settings.pipeboard_api_token:
        env["PIPEBOARD_API_TOKEN"] = settings.pipeboard_api_token
    if settings.meta_access_token:
        env["META_ACCESS_TOKEN"] = settings.meta_access_token

    args = ["meta-ads-mcp"]
    if settings.meta_ad_account_id:
        args += ["--account-id", settings.meta_ad_account_id]

    server = StdioServerParameters(command="uvx", args=args, env=env)
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as mcp_session:
            await mcp_session.initialize()
            tools_result = await mcp_session.list_tools()
            tools = [async_mcp_tool(t, mcp_session) for t in tools_result.tools]
            async for event in _run(client, tools, messages):
                yield event
