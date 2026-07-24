export type Candidate = {
  symbol: string;
  name: string;
  sector: string;
  last_close: number;
  rs_score: number;
  trend_score: number;
  vcp_score: number;
  fundamental_score: number;
  composite_score: number;
  setup: string;
  audit: Record<string, string | number | boolean | Record<string, boolean> | null>;
};

export type PriceBar = {
  symbol: string;
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  adjusted_close?: number;
};

// This is only ever called from Server Components, so a server-only env var
// (read fresh at request time) is correct here -- a NEXT_PUBLIC_ var would be
// baked in at `next build` time and break container-to-container networking.
const API_BASE = process.env.API_BASE_URL || "http://localhost:8000";

export async function apiGet<T>(path: string): Promise<T> {
  // cache: "no-store" is deliberate, not an oversight: with ISR-style
  // revalidation, Next.js statically prerenders these pages at `next build`
  // time. Inside a Docker build stage the backend isn't reachable yet, so
  // that would permanently bake the fallback data into the image. This is a
  // live scan dashboard, not marketing content -- always fetch fresh.
  const response = await fetch(`${API_BASE}/api${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }
  return response.json();
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${API_BASE}/api${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }
  return response.json();
}

export async function apiDelete<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}/api${path}`, { method: "DELETE" });
  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }
  return response.json();
}

export function fallbackCandidates(): Candidate[] {
  return [
    {
      symbol: "SUNPHARMA",
      name: "Sun Pharmaceutical",
      sector: "Healthcare",
      last_close: 1812.5,
      rs_score: 95,
      trend_score: 0.9,
      vcp_score: 0.82,
      fundamental_score: 1,
      composite_score: 91.4,
      setup: "VCP breakout watch",
      audit: { trend_passed: true, vcp_detected: true, pivot: 1840, volume_dry_up: true }
    },
    {
      symbol: "TCS",
      name: "Tata Consultancy Services",
      sector: "IT",
      last_close: 4210.2,
      rs_score: 86,
      trend_score: 0.8,
      vcp_score: 0.65,
      fundamental_score: 0.5,
      composite_score: 76.8,
      setup: "SEPA candidate",
      audit: { trend_passed: true, vcp_detected: false, pivot: 4290, volume_dry_up: true }
    }
  ];
}

export type ClimaxSetup = {
  symbol: string;
  as_of: string;
  detected: boolean;
  climax_date: string | null;
  climax_volume_ratio: number | null;
  base_start: string | null;
  base_days: number;
  base_low: number | null;
  resistance: number | null;
  trigger_price: number | null;
  stop_loss: number | null;
  breakout_today: boolean;
  notes: string[];
};

export function fallbackClimaxSetups(): ClimaxSetup[] {
  return [];
}

export type SignalLogEntry = {
  date: string;
  symbol: string;
  entry_price: number;
  current_price: number;
};

export function fallbackSignalLog(): SignalLogEntry[] {
  return [
    { date: "2026-01-21", symbol: "TCS", entry_price: 4165.0, current_price: 4210.2 },
    { date: "2026-01-22", symbol: "SUNPHARMA", entry_price: 1788.0, current_price: 1812.5 }
  ];
}

export async function safeGet<T>(path: string, fallback: T): Promise<T> {
  try {
    return await apiGet<T>(path);
  } catch {
    return fallback;
  }
}
