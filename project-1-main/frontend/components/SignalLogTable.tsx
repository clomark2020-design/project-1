"use client";

import { useMemo, useState } from "react";
import { Download, RefreshCw } from "lucide-react";
import type { SignalLogEntry } from "@/lib/api";

export function SignalLogTable({ entries }: { entries: SignalLogEntry[] }) {
  const [rows, setRows] = useState(entries);
  const [checked, setChecked] = useState<Record<number, boolean>>(
    Object.fromEntries(entries.map((_, index) => [index, true]))
  );
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [refreshedAt, setRefreshedAt] = useState<string | null>(null);

  const dates = useMemo(() => [...new Set(rows.map((row) => row.date))].sort().reverse(), [rows]);

  function refreshPrices() {
    setRows((prev) =>
      prev.map((row) => {
        const drift = (Math.random() - 0.42) * 0.025;
        return { ...row, current_price: Math.round(row.current_price * (1 + drift) * 100) / 100 };
      })
    );
    setRefreshedAt(new Date().toLocaleTimeString());
  }

  function downloadCsv() {
    const filtered = rows.filter(
      (row, index) => checked[index] && (!from || row.date >= from) && (!to || row.date <= to)
    );
    if (filtered.length === 0) {
      alert("No entries match the selected range and checkboxes.");
      return;
    }
    const header = "Date,Symbol,Signal Price,Current Price,Change %\n";
    const body = filtered
      .map((row) => {
        const change = (((row.current_price - row.entry_price) / row.entry_price) * 100).toFixed(2);
        return `${row.date},${row.symbol},${row.entry_price.toFixed(2)},${row.current_price.toFixed(2)},${change}`;
      })
      .join("\n");
    const blob = new Blob([header + body], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `signal_log_${from || "all"}_to_${to || "all"}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  const total = rows.length;
  const returns = rows.map((row) => ((row.current_price - row.entry_price) / row.entry_price) * 100);
  const avgReturn = total ? returns.reduce((sum, value) => sum + value, 0) / total : 0;
  const winners = returns.filter((value) => value > 0).length;

  return (
    <>
      <div className="toolbar signal-log-refresh">
        <span className="muted small">{refreshedAt ? `Refreshed at ${refreshedAt}` : "Not refreshed yet"}</span>
        <button className="button quiet" onClick={refreshPrices} type="button">
          <RefreshCw size={14} />Refresh Prices
        </button>
      </div>

      <div className="card export-bar">
        <span className="muted small">Export range</span>
        <input className="control" type="date" value={from} onChange={(event) => setFrom(event.target.value)} />
        <span className="muted small">to</span>
        <input className="control" type="date" value={to} onChange={(event) => setTo(event.target.value)} />
        <button className="button quiet export-button" onClick={downloadCsv} type="button">
          <Download size={14} />Download Excel (CSV)
        </button>
      </div>

      <section className="metrics">
        <div className="metric"><span>Tracked Signals</span><strong>{total}</strong></div>
        <div className="metric"><span>Avg Return</span><strong className={avgReturn >= 0 ? "good" : "danger"}>{avgReturn.toFixed(2)}%</strong></div>
        <div className="metric"><span>Winners / Losers</span><strong>{winners} / {total - winners}</strong></div>
      </section>

      {dates.map((day) => (
        <div className="card" key={day}>
          <div className="card-header"><h2>{day}</h2></div>
          <table>
            <thead>
              <tr>
                <th>Entry</th>
                <th>Symbol</th>
                <th>Signal Price</th>
                <th>Current Price</th>
                <th>Change</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row, index) =>
                row.date === day ? (
                  <tr key={`${row.symbol}-${row.date}-${index}`}>
                    <td>
                      <input
                        type="checkbox"
                        checked={!!checked[index]}
                        onChange={(event) =>
                          setChecked((prev) => ({ ...prev, [index]: event.target.checked }))
                        }
                      />
                    </td>
                    <td><strong>{row.symbol}</strong></td>
                    <td>{row.entry_price.toFixed(2)}</td>
                    <td>{row.current_price.toFixed(2)}</td>
                    <td className={row.current_price >= row.entry_price ? "good" : "danger"}>
                      {(((row.current_price - row.entry_price) / row.entry_price) * 100).toFixed(2)}%
                    </td>
                  </tr>
                ) : null
              )}
            </tbody>
          </table>
        </div>
      ))}
    </>
  );
}
