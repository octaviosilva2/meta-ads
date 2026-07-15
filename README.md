# Meta Ads Manager

> 🚧 **Prototype under active development** — not a finished product. Built to
> explore agentic AI over a real third-party API (Meta Marketing API).

[🇺🇸 English](#english) · [🇧🇷 Português](#português)

---

## English

## Project snapshot

| Item | Information |
|---|---|
| **Status** | Prototype (active development) |
| **My role** | Product thinking, agent + Meta API integration, implementation and validation |
| **Collaboration** | Pair-built with Kauan (partner) |
| **Outcome** | Working agentic prototype: reads real campaign metrics and executes actions (create / pause campaigns and ads) through the Meta Marketing API — with mock and real Graph API modes |
| **Stack** | Python · FastAPI · Anthropic SDK (tool runner) · MCP · React 19 · Vite · Recharts |
| **Privacy** | No client ad traffic; no production-ready auth; mock mode by default. Published as a history-free snapshot. |

### What it is

A dashboard for managing Meta Ads (Facebook/Instagram) traffic: campaign
metrics on one side, an AI chat that can *act* on the account on the other —
create campaigns, create ads, pause/activate — by calling the Meta Marketing
API (or a mock of it) as tools.

### Problem it addresses

Running paid traffic day-to-day means switching between Meta's Ads Manager
(to read metrics) and a separate mental workflow to decide and execute changes
(new campaign, new creative, pause an underperformer). This prototype puts
both in one place: ask the assistant in plain language, it looks at real
numbers before answering, and it can execute the action itself instead of
just describing what to click.

### Architecture

```
frontend (React + Vite + Recharts)  ──proxy /api──▶  backend (FastAPI)
                                                        │
                              ┌─────────────────────────┼──────────────────────────┐
                              ▼                         ▼                          ▼
                      Dashboard (data)            AI Agent (chat)             config (.env)
                      MetaBackend:                 Claude claude-opus-4-8
                       • mock  (in-memory)          + tool runner:
                       • graph (real Graph API)     • local → tools over MetaBackend
                                                     • mcp   → meta-ads-mcp server (uvx, stdio)
```

- **`META_MODE=mock`** (default): simulated data in memory. The agent's tools
  operate on the **same store** — a campaign created via chat shows up
  immediately on the dashboard.
- **`META_MODE=graph`**: dashboard reads from the real Meta Graph API (needs a
  token).
- **`AGENT_BACKEND=mcp`**: the chat uses the real
  [meta-ads-mcp](https://github.com/pipeboard-co/meta-ads-mcp) server via
  `uvx` (auth via `PIPEBOARD_API_TOKEN` or `META_ACCESS_TOKEN`) instead of the
  local tools — the agent then creates real campaigns/ads through it.

### Stack

- **Backend**: Python, FastAPI, `httpx`, `anthropic` SDK (tool runner,
  MCP client), Pydantic Settings.
- **Frontend**: React 19, TypeScript, Vite, Recharts.
- **AI**: Claude (`claude-opus-4-8` by default), tool calling over a real
  external API via [MCP](https://modelcontextprotocol.io/).

### Running it

Requirements: Python 3.12+, Node 20+, an Anthropic API key.

**1. Backend** (port 8000):

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # first time
# edit .env and set ANTHROPIC_API_KEY=sk-ant-...
.venv/bin/uvicorn app.main:app --reload --port 8000
```

**2. Frontend** (port 5173):

```bash
cd frontend
npm install        # first time
npm run dev
```

Open http://localhost:5173. The dashboard loads with mock data; the chat
works as soon as `ANTHROPIC_API_KEY` is set in `backend/.env`.

Things to try in the chat:

- "How are my campaigns doing this week?"
- "Which campaign has the best ROAS? Worth raising the budget?"
- "Create a sales campaign at R$100/day for a sneaker launch, with an
  attention-grabbing ad copy" → the campaign shows up on the dashboard once
  it's done.

### Switching to real data

1. Create an app on [developers.facebook.com](https://developers.facebook.com)
   with **Marketing API** access, and generate a token with `ads_read` (read)
   and `ads_management` (write) scopes.
2. In `backend/.env`:
   - `META_MODE=graph`, `META_ACCESS_TOKEN=...`, `META_AD_ACCOUNT_ID=act_...`
     → dashboard with real data;
   - `AGENT_BACKEND=mcp` → the agent creates real campaigns/ads through
     meta-ads-mcp (alternative auth: a [Pipeboard](https://pipeboard.co)
     `PIPEBOARD_API_TOKEN`, no need for your own app).
3. The prototype's safety habit is kept either way: **everything is created
   PAUSED** unless the user explicitly asks to activate it — enforced by the
   agent's system prompt.

### How Claude Code was used (CASE)

- **Context** — the goal wasn't "another Meta Ads dashboard," it was testing
  whether an AI agent could reliably *act* on a real advertising API — not
  just summarize metrics, but decide on objective/budget/copy and actually
  create the campaign, with the same safety habits a human trafficker would
  follow (e.g., new items always start `PAUSED`).
- **AI-Workflow** — built with Claude Code through iterative prompting rather
  than a fixed pipeline. One concrete, verifiable use: the chart color palette
  in [`frontend/src/theme.ts`](frontend/src/theme.ts) was produced with
  Claude Code's `dataviz` skill (see the code comment there), validated for
  both light and dark mode. The core agentic behavior — the part this project
  is meant to showcase — is the tool-calling loop itself: the backend uses the
  Anthropic SDK's `tool_runner` ([`backend/app/agent/runner.py`](backend/app/agent/runner.py))
  to let Claude call tools directly against the ads backend, and can swap those
  local tools for a real [MCP](https://modelcontextprotocol.io/) server
  (`meta-ads-mcp`) that operates on the actual Meta Marketing API — so the
  same chat that works against mock data in development can, with a token
  swapped in, create and manage real campaigns.
- **Architecture** — dual-mode design on both axes (`mock`/`graph` for data,
  `local`/`mcp` for the agent) was a deliberate choice: develop and demo
  without needing real ad-account credentials, then flip two env vars to go
  live. Kept as a FastAPI + Vite split (not a monolith) so the agent's tool
  layer and the dashboard's read layer share one backend/state without the
  frontend needing to know which mode is active.
- **Evidence** — still a prototype: no production traffic or real client
  account behind it yet. What's verifiable today is the working agentic loop
  end-to-end against Meta's real Graph API and the real `meta-ads-mcp`
  server, gated behind an explicit env flag.

### Authorship

Built in collaboration with **Kauan**, pair-building the agent/API
integration side together.

### Known limitations (prototype)

- Mock state lives in memory: restarting the backend resets it to the seed
  data.
- In `graph` mode, creating a **complete ad** (creative + ad set + ad) isn't
  implemented in the backend — use `AGENT_BACKEND=mcp`, which covers that
  flow.
- Chat history is kept client-side only (the API is stateless).
- No user authentication — don't expose the backend publicly with a real
  token configured.

---

## Português

### O que é

Um dashboard para gerenciar tráfego pago no Meta Ads (Facebook/Instagram):
métricas de campanhas de um lado, um chat com IA que consegue *agir* sobre a
conta do outro — criar campanhas, criar anúncios, pausar/ativar — chamando a
API de Marketing da Meta (ou um mock dela) como ferramentas.

### Problema que resolve

Gerenciar tráfego pago no dia a dia significa alternar entre o Ads Manager da
Meta (para ler métricas) e um fluxo mental separado para decidir e executar
mudanças (nova campanha, novo criativo, pausar o que está performando mal).
Este protótipo junta as duas coisas: pergunte ao assistente em linguagem
natural, ele consulta números reais antes de responder, e pode executar a ação
diretamente em vez de só descrever o que clicar.

### Arquitetura

```
frontend (React + Vite + Recharts)  ──proxy /api──▶  backend (FastAPI)
                                                        │
                              ┌─────────────────────────┼──────────────────────────┐
                              ▼                         ▼                          ▼
                      Dashboard (dados)          Agente de IA (chat)         config (.env)
                      MetaBackend:                 Claude claude-opus-4-8
                       • mock  (memória)            + tool runner:
                       • graph (Graph API real)      • local → tools sobre o MetaBackend
                                                      • mcp   → servidor meta-ads-mcp (uvx, stdio)
```

- **`META_MODE=mock`** (padrão): dados simulados em memória. As tools do
  agente operam **no mesmo store** — uma campanha criada pelo chat aparece na
  hora no dashboard.
- **`META_MODE=graph`**: dashboard lê da Meta Graph API real (exige token).
- **`AGENT_BACKEND=mcp`**: o chat passa a usar o servidor
  [meta-ads-mcp](https://github.com/pipeboard-co/meta-ads-mcp) real via
  `uvx` (auth por `PIPEBOARD_API_TOKEN` ou `META_ACCESS_TOKEN`) em vez das
  tools locais — o agente passa então a criar campanhas/anúncios reais por
  meio dele.

### Stack

- **Backend**: Python, FastAPI, `httpx`, SDK `anthropic` (tool runner, cliente
  MCP), Pydantic Settings.
- **Frontend**: React 19, TypeScript, Vite, Recharts.
- **IA**: Claude (`claude-opus-4-8` por padrão), tool calling sobre uma API
  externa real via [MCP](https://modelcontextprotocol.io/).

### Rodando

Pré-requisitos: Python 3.12+, Node 20+, uma chave da API da Anthropic.

**1. Backend** (porta 8000):

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # primeira vez
# edite .env e preencha ANTHROPIC_API_KEY=sk-ant-...
.venv/bin/uvicorn app.main:app --reload --port 8000
```

**2. Frontend** (porta 5173):

```bash
cd frontend
npm install        # primeira vez
npm run dev
```

Abra http://localhost:5173. O dashboard carrega com dados mock; o chat
funciona assim que a `ANTHROPIC_API_KEY` estiver no `backend/.env`.

Coisas para experimentar no chat:

- "Como estão minhas campanhas esta semana?"
- "Qual campanha tem o melhor ROAS? Vale aumentar o orçamento?"
- "Crie uma campanha de vendas com R$ 100/dia para lançamento de tênis e um
  anúncio com copy chamativa" → a campanha aparece no dashboard ao final.

### Passando para dados reais

1. Crie um app em [developers.facebook.com](https://developers.facebook.com)
   com acesso à **Marketing API** e gere um token com os escopos
   `ads_read` (leitura) e `ads_management` (criação).
2. No `backend/.env`:
   - `META_MODE=graph`, `META_ACCESS_TOKEN=...`, `META_AD_ACCOUNT_ID=act_...`
     → dashboard com dados reais;
   - `AGENT_BACKEND=mcp` → o agente cria campanhas/anúncios reais pelo
     meta-ads-mcp (alternativa de auth: `PIPEBOARD_API_TOKEN` do
     [Pipeboard](https://pipeboard.co), sem precisar de app próprio).
3. O hábito de segurança do protótipo se mantém nos dois casos: **tudo nasce
   PAUSED**, a menos que o usuário peça explicitamente para ativar — o system
   prompt do agente já impõe isso.

### Como o Claude Code foi usado (CASE)

- **Context** — o objetivo não era "mais um dashboard de Meta Ads", era testar
  se um agente de IA conseguia *agir* de forma confiável sobre uma API real de
  anúncios — não só resumir métricas, mas decidir objetivo/orçamento/copy e de
  fato criar a campanha, com os mesmos hábitos de segurança que um gestor de
  tráfego humano seguiria (ex.: tudo nasce `PAUSED`).
- **AI-Workflow** — construído com Claude Code por meio de prompting
  iterativo, sem uma pipeline fixa de etapas. Um uso concreto e verificável: a
  paleta de cores dos gráficos em
  [`frontend/src/theme.ts`](frontend/src/theme.ts) foi produzida com a skill
  `dataviz` do Claude Code (ver comentário no próprio código), validada para
  os modos claro e escuro. O comportamento agêntico central — a parte que
  este projeto existe para mostrar — é o loop de tool calling em si: o backend
  usa o `tool_runner` do SDK da Anthropic
  ([`backend/app/agent/runner.py`](backend/app/agent/runner.py)) para deixar
  o Claude chamar ferramentas diretamente sobre o backend de anúncios, e
  consegue trocar essas tools locais por um servidor
  [MCP](https://modelcontextprotocol.io/) real (`meta-ads-mcp`) que opera
  sobre a API de Marketing de verdade da Meta — ou seja, o mesmo chat que
  funciona sobre dados mock em desenvolvimento, trocando um token, cria e
  gerencia campanhas reais.
- **Architecture** — o desenho dual-mode nos dois eixos (`mock`/`graph` para
  dados, `local`/`mcp` para o agente) foi uma escolha deliberada: dá para
  desenvolver e demonstrar sem precisar de credenciais reais da conta de
  anúncios, e depois trocar duas variáveis de ambiente para ir ao ar. Mantido
  como FastAPI + Vite separados (não um monólito) para que a camada de tools
  do agente e a camada de leitura do dashboard compartilhem um único
  backend/estado sem o frontend precisar saber qual modo está ativo.
- **Evidence** — ainda é um protótipo: sem tráfego em produção ou conta de
  cliente real por trás ainda. O que é verificável hoje é o loop agêntico
  funcionando de ponta a ponta contra a Graph API real da Meta e o servidor
  `meta-ads-mcp` real, atrás de uma flag de ambiente explícita.

### Autoria

Construído em parceria com **Kauan**, com a parte de integração agente/API
feita em dupla.

### Limitações conhecidas (protótipo)

- Estado mock vive em memória: reiniciar o backend restaura os dados de
  exemplo.
- No modo `graph`, a criação de **anúncio completo** (criativo + ad set + ad)
  não é feita pelo backend — use `AGENT_BACKEND=mcp`, que cobre esse fluxo.
- O histórico do chat é mantido só no navegador (a API é stateless).
- Sem autenticação de usuários — não exponha o backend publicamente com um
  token real configurado.
