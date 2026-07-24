"use client";

import { useState, useTransition } from "react";
import Link from "next/link";
import type { Candidate } from "@/lib/api";
import { removeWatchlistSymbolAction } from "@/lib/actions";
import { ScorePanel } from "./ScorePanel";

export function CandidateExplorer({
  candidates,
  allowRemove = false
}: {
  candidates: Candidate[];
  allowRemove?: boolean;
}) {
  const [selected, setSelected] = useState(candidates[0]?.symbol);
  const [isPending, startTransition] = useTransition();
  const active = candidates.find((candidate) => candidate.symbol === selected) || candidates[0] || null;

  function handleRemove(event: React.MouseEvent, symbol: string) {
    event.stopPropagation();
    startTransition(() => {
      removeWatchlistSymbolAction(symbol);
    });
  }

  return (
    <section className="explorer">
      <div className="explorer-list">
        {candidates.map((candidate) => {
          const isBuy = candidate.composite_score >= 65;
          return (
            <div
              key={candidate.symbol}
              className={`explorer-row ${candidate.symbol === active?.symbol ? "active" : ""}`}
              onClick={() => setSelected(candidate.symbol)}
              onKeyDown={(event) => {
                if (event.key === "Enter" || event.key === " ") setSelected(candidate.symbol);
              }}
              role="button"
              tabIndex={0}
            >
              <div>
                <div className="explorer-row-title">
                  <strong>{candidate.symbol}</strong>
                  {isBuy && <span className="badge good">Buy Signal</span>}
                </div>
                <span className="muted small">{candidate.sector}</span>
              </div>
              <div className="explorer-row-score">
                <strong className={isBuy ? "good" : ""}>{candidate.composite_score}</strong>
                <span className="muted small">{candidate.last_close.toFixed(2)}</span>
              </div>
              {allowRemove && (
                <button
                  className="button quiet"
                  disabled={isPending}
                  onClick={(event) => handleRemove(event, candidate.symbol)}
                  type="button"
                >
                  Remove
                </button>
              )}
            </div>
          );
        })}
        {candidates.length === 0 && <p className="muted">No candidates match this view.</p>}
      </div>
      <div className="explorer-detail">
        <ScorePanel candidate={active} />
        {active && (
          <Link className="button" href={`/stocks/${active.symbol}`}>
            Open full stock detail
          </Link>
        )}
      </div>
    </section>
  );
}
