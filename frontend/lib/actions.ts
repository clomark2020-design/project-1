"use server";

import { revalidatePath } from "next/cache";
import { apiDelete, apiPost } from "@/lib/api";

export async function runScanAction() {
  const today = new Date().toISOString().slice(0, 10);
  await apiPost("/scans", { as_of: today, min_rs_score: 1, require_vcp: false, sectors: [] });
  revalidatePath("/");
}

export async function addWatchlistSymbolAction(formData: FormData) {
  const symbol = String(formData.get("symbol") || "").trim();
  if (!symbol) return;
  await apiPost(`/watchlist/${encodeURIComponent(symbol)}`, {});
  revalidatePath("/watchlist");
}

export async function removeWatchlistSymbolAction(symbol: string) {
  await apiDelete(`/watchlist/${encodeURIComponent(symbol)}`).catch(() => undefined);
  revalidatePath("/watchlist");
}

export async function armAlertsAction(symbols: string[]) {
  await Promise.all(
    symbols.map((symbol) =>
      apiPost("/alerts", {
        symbol,
        channel: "email",
        trigger: "breakout_confirmed",
        target: `${symbol.toLowerCase()}-alerts@example.com`,
        active: true
      })
    )
  );
  return { armed: symbols.length };
}

export async function createAlertAction(symbol: string, lastClose: number) {
  await apiPost("/alerts", {
    symbol,
    channel: "email",
    trigger: `price_above_${lastClose.toFixed(2)}`,
    target: `${symbol.toLowerCase()}-alerts@example.com`,
    active: true
  });
  return { armed: true };
}
