import type { AccountInsights, AgentEvent, Campaign, ChatBubble } from "./types";

export async function fetchCampaigns(): Promise<Campaign[]> {
  const response = await fetch("/api/campaigns");
  if (!response.ok) throw new Error(`Falha ao carregar campanhas (${response.status})`);
  return response.json();
}

export async function fetchAccountInsights(days: number): Promise<AccountInsights> {
  const response = await fetch(`/api/account/insights?days=${days}`);
  if (!response.ok) throw new Error(`Falha ao carregar métricas (${response.status})`);
  return response.json();
}

export async function updateCampaignStatus(id: string, status: string): Promise<void> {
  const response = await fetch(`/api/campaigns/${id}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!response.ok) throw new Error(`Falha ao atualizar status (${response.status})`);
}

/** Envia o histórico ao agente e consome o stream SSE de eventos. */
export async function streamChat(
  history: ChatBubble[],
  onEvent: (event: AgentEvent) => void,
): Promise<void> {
  const messages = history
    .filter((bubble) => bubble.content.trim().length > 0)
    .map((bubble) => ({ role: bubble.role, content: bubble.content }));

  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages }),
  });
  if (!response.ok || !response.body) {
    throw new Error(`Falha no chat (${response.status})`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const chunks = buffer.split("\n\n");
    buffer = chunks.pop() ?? "";
    for (const chunk of chunks) {
      const line = chunk.trim();
      if (!line.startsWith("data: ")) continue;
      onEvent(JSON.parse(line.slice(6)) as AgentEvent);
    }
  }
}
