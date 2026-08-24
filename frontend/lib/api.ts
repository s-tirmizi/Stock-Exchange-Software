// Thin fetch client for the FastAPI backend. All PSX data flows through
// here -- the frontend never talks to any market-data source directly
// (MASTER PROMPT #7: no browser polling of PSX itself).

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body?.detail?.message || body?.detail || res.statusText);
  }
  return res.json();
}

async function post<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, { method: "POST", cache: "no-store" });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body?.detail?.message || body?.detail || res.statusText);
  }
  return res.json();
}

export const api = {
  systemStatus: () => get("/api/system/status"),
  banks: () => get("/api/banks"),
  bank: (symbol: string) => get(`/api/banks/${symbol}`),
  quote: (symbol: string) => get(`/api/banks/${symbol}/quote`),
  orderBook: (symbol: string) => get(`/api/banks/${symbol}/orderbook`),
  trades: (symbol: string) => get(`/api/banks/${symbol}/trades`),
  history: (symbol: string, period = "1Y") => get(`/api/banks/${symbol}/history?period=${period}`),
  technicals: (symbol: string) => get(`/api/banks/${symbol}/technicals`),
  fundamentals: (symbol: string) => get(`/api/banks/${symbol}/fundamentals`),
  kpis: (symbol: string) => get(`/api/banks/${symbol}/kpis`),
  risk: (symbol: string) => get(`/api/banks/${symbol}/risk`),
  score: (symbol: string) => get(`/api/banks/${symbol}/score`),
  aiResearch: (symbol: string) => get(`/api/banks/${symbol}/ai-research`),
  forecast: (symbol: string) => get(`/api/banks/${symbol}/forecast`),
  sectorOverview: () => get("/api/banks/sector/overview"),
  ranking: () => get("/api/banks/ranking"),
  screener: (params: Record<string, string | number>) =>
    get(`/api/banks/screener?${new URLSearchParams(params as any).toString()}`),
  compare: (symbols: string[]) => get(`/api/banks/compare?symbols=${symbols.join(",")}`),
  news: (symbol?: string) => get(`/api/banks/news${symbol ? `?symbol=${symbol}` : ""}`),
  backtest: (params: Record<string, string | number>) =>
    post(`/api/backtest?${new URLSearchParams(params as any).toString()}`),
};
