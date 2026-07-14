import { useEffect, useState } from "react";

/**
 * Paleta de referência da skill de dataviz (validada nos dois modos).
 * Recharts recebe cores como atributos SVG, então os valores ficam em JS
 * e trocam junto com prefers-color-scheme.
 */
const light = {
  series1: "#2a78d6",
  surface: "#fcfcfb",
  textPrimary: "#0b0b0b",
  textSecondary: "#52514e",
  muted: "#898781",
  gridline: "#e1e0d9",
  baseline: "#c3c2b7",
};

const dark = {
  series1: "#3987e5",
  surface: "#1a1a19",
  textPrimary: "#ffffff",
  textSecondary: "#c3c2b7",
  muted: "#898781",
  gridline: "#2c2c2a",
  baseline: "#383835",
};

export type ChartTheme = typeof light;

export function useChartTheme(): ChartTheme {
  const [isDark, setIsDark] = useState(
    () => window.matchMedia("(prefers-color-scheme: dark)").matches,
  );

  useEffect(() => {
    const query = window.matchMedia("(prefers-color-scheme: dark)");
    const listener = (event: MediaQueryListEvent) => setIsDark(event.matches);
    query.addEventListener("change", listener);
    return () => query.removeEventListener("change", listener);
  }, []);

  return isDark ? dark : light;
}

const brl = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const compact = new Intl.NumberFormat("pt-BR", { notation: "compact", maximumFractionDigits: 1 });
const plain = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 0 });

export const fmt = {
  brl: (value: number) => brl.format(value),
  compact: (value: number) => compact.format(value),
  int: (value: number) => plain.format(value),
  pct: (value: number) => `${value.toLocaleString("pt-BR", { maximumFractionDigits: 2 })}%`,
  roas: (value: number) => `${value.toLocaleString("pt-BR", { maximumFractionDigits: 2 })}x`,
  shortDate: (iso: string) => {
    const [, month, day] = iso.split("-");
    return `${day}/${month}`;
  },
};
