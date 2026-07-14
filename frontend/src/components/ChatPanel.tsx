import { FormEvent, useEffect, useRef, useState } from "react";
import { streamChat } from "../api";
import type { ChatBubble } from "../types";

const TOOL_LABELS: Record<string, string> = {
  list_campaigns: "Listando campanhas",
  get_campaign_insights: "Consultando métricas da campanha",
  get_account_insights: "Consultando métricas da conta",
  list_ads: "Listando anúncios",
  create_campaign: "Criando campanha",
  create_ad: "Criando anúncio",
  update_campaign_status: "Alterando status",
};

const SUGGESTIONS = [
  "Como estão minhas campanhas esta semana?",
  "Qual campanha tem o melhor ROAS?",
  "Crie uma campanha de vendas com R$ 100/dia para lançamento de tênis",
  "Crie um anúncio para a campanha de remarketing",
];

interface Props {
  onAgentDone: () => void;
}

export function ChatPanel({ onAgentDone }: Props) {
  const [bubbles, setBubbles] = useState<ChatBubble[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [activity, setActivity] = useState<string[]>([]);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [bubbles, activity, busy]);

  async function send(text: string) {
    const message = text.trim();
    if (!message || busy) return;

    const history: ChatBubble[] = [...bubbles, { role: "user", content: message }];
    setBubbles(history);
    setInput("");
    setBusy(true);
    setActivity([]);

    let usedTools = false;
    try {
      await streamChat(history, (event) => {
        if (event.type === "text") {
          setActivity([]);
          setBubbles((prev) => [...prev, { role: "assistant", content: event.text }]);
        } else if (event.type === "tool_use") {
          usedTools = true;
          const label = TOOL_LABELS[event.name] ?? event.name;
          setActivity((prev) => [...prev, label]);
          onAgentDone(); // dados podem ter mudado no meio do turno
        } else if (event.type === "error") {
          setBubbles((prev) => [
            ...prev,
            { role: "assistant", content: `⚠️ ${event.message}` },
          ]);
        }
      });
    } catch (error) {
      setBubbles((prev) => [
        ...prev,
        { role: "assistant", content: `⚠️ ${(error as Error).message}` },
      ]);
    } finally {
      setBusy(false);
      setActivity([]);
      if (usedTools) onAgentDone();
    }
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    void send(input);
  }

  return (
    <aside className="card chat">
      <h2>Assistente de campanhas</h2>
      <div className="messages" ref={scrollRef}>
        {bubbles.length === 0 && (
          <div>
            <p className="hint">
              Pergunte sobre resultados ou peça para criar campanhas e anúncios. Exemplos:
            </p>
            <div className="suggestions">
              {SUGGESTIONS.map((suggestion) => (
                <button key={suggestion} onClick={() => void send(suggestion)}>
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}
        {bubbles.map((bubble, index) => (
          <div key={index} className={`bubble ${bubble.role}`}>
            {bubble.content}
          </div>
        ))}
        {activity.map((label, index) => (
          <div key={`activity-${index}`} className="tool-chip">
            🔧 {label}
          </div>
        ))}
        {busy && <div className="tool-chip loading-dots">Pensando</div>}
      </div>
      <form onSubmit={handleSubmit}>
        <textarea
          value={input}
          placeholder="Ex.: crie uma campanha de leads com R$ 80/dia"
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault();
              void send(input);
            }
          }}
          disabled={busy}
        />
        <button type="submit" className="send" disabled={busy || !input.trim()}>
          Enviar
        </button>
      </form>
    </aside>
  );
}
