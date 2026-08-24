// Shared types mirroring backend/app/providers/base.py dataclasses and the
// API response shapes in backend/app/api/routes.py.

export type DataStatus = "LIVE" | "DELAYED" | "HISTORICAL" | "DEMO" | "UNAVAILABLE";

export interface BankConstituent {
  symbol: string;
  name: string;
  sector: string;
  listed: boolean;
  shares_outstanding: number | null;
}

export interface Quote {
  symbol: string;
  price: number | null;
  change: number | null;
  change_pct: number | null;
  volume: number | null;
  open: number | null;
  high: number | null;
  low: number | null;
  prev_close: number | null;
  market_cap: number | null;
  status: DataStatus;
  as_of: string | null;
  source: string;
}

export interface OrderBookLevel {
  price: number;
  size: number;
}

export interface OrderBook {
  symbol: string;
  bids: OrderBookLevel[];
  asks: OrderBookLevel[];
  status: DataStatus;
  as_of: string | null;
  source: string;
  available: boolean;
  unavailable_reason: string | null;
}

export interface TechnicalSnapshot {
  price: number | null;
  rsi_14: number | null;
  macd: number | null;
  macd_signal: number | null;
  macd_hist: number | null;
  sma20: number | null;
  sma50: number | null;
  sma200: number | null;
  ema20: number | null;
  bb_upper: number | null;
  bb_mid: number | null;
  bb_lower: number | null;
  stoch_k: number | null;
  stoch_d: number | null;
  atr_14: number | null;
  volume_sma20: number | null;
  relative_volume: number | null;
  momentum_20d: number | null;
  volatility_annualized: number | null;
  max_drawdown: number | null;
  sharpe_ratio: number | null;
  trend_strength: number | null;
}

export interface BankingKPIs {
  nim: number | null;
  casa_ratio: number | null;
  deposit_growth: number | null;
  advances_growth: number | null;
  advances_to_deposits: number | null;
  npl_ratio: number | null;
  npl_coverage_ratio: number | null;
  cost_to_income: number | null;
  roe: number | null;
  roa: number | null;
  liquid_assets_ratio: number | null;
  capital_adequacy_ratio: number | null;
}

export interface ValuationMetrics {
  pe: number | null;
  pb: number | null;
  dividend_yield: number | null;
  market_cap: number | null;
  eps: number | null;
}

export interface RiskFactor {
  category: string;
  score: number | null;
  metric_name: string;
  metric_value: number | null;
  trend: string | null;
  explanation: string;
  source: string;
  as_of: string | null;
}

export interface ScoreComponents {
  technical: number | null;
  fundamental: number | null;
  asset_quality: number | null;
  profitability: number | null;
  valuation: number | null;
  momentum: number | null;
  risk: number | null;
  dividend: number | null;
}

export interface ScoreResult {
  overall: number | null;
  components: ScoreComponents;
  weights: Record<string, number>;
  label: string;
}

export interface BankProfile {
  symbol: string;
  quote: Quote;
  technicals: TechnicalSnapshot | null;
  fundamentals: any;
  kpis: BankingKPIs;
  valuation: ValuationMetrics;
  risk_factors: RiskFactor[];
  risk_score: number | null;
  score: ScoreResult;
  positive_factors: string[];
  negative_factors: string[];
  data_status: DataStatus;
}

export interface RankingRow {
  rank: number;
  symbol: string;
  bank: string;
  price: number | null;
  daily_pct: number | null;
  volume: number | null;
  market_cap: number | null;
  rsi: number | null;
  volatility: number | null;
  technical_score: number | null;
  fundamental_score: number | null;
  valuation_score: number | null;
  risk_score: number | null;
  dividend_score: number | null;
  overall_score: number | null;
  signal: string;
}

export interface SectorOverview {
  breadth: { advancing: number; declining: number; unchanged: number };
  sector_performance_pct: number | null;
  sector_volume: number | null;
  active_banks: number;
  top_performer: Quote | null;
  weakest_performer: Quote | null;
  quotes: Quote[];
}

export interface SystemStatus {
  mode: string;
  demo_fallback: boolean;
  market_status: {
    session_state: string;
    status: DataStatus;
    as_of: string | null;
    connection_ok: boolean;
  };
}
