import { AlertTriangle, TrendingUp } from "lucide-react";
import type { ClimaxSetup } from "@/lib/api";

export function ClimaxSetupList({ setups }: { setups: ClimaxSetup[] }) {
  if (setups.length === 0) {
    return (
      <div className="card">
        <div className="banner">
          <AlertTriangle size={16} />
          No volume-climax base setups found in the current universe as of today.
        </div>
        <div className="list-row">
          <span>What this screen looks for</span>
          <strong>Volume climax → tightening base → breakout above base high</strong>
        </div>
        <div className="list-row">
          <span>Why it is empty right now</span>
          <strong>Fixture price series do not contain a real volume spike</strong>
        </div>
      </div>
    );
  }

  return (
    <div className="grid">
      {setups.map((setup) => (
        <div className="card" key={setup.symbol}>
          <div className="card-header">
            <h2>{setup.symbol}</h2>
            <span className={`badge ${setup.detected ? "good" : ""}`}>
              {setup.detected ? "Base valid" : "Not yet valid"}
            </span>
          </div>
          <div className="list">
            <div className="list-row">
              <span>Climax date</span>
              <strong>{setup.climax_date ?? "-"}</strong>
            </div>
            <div className="list-row">
              <span>Climax volume ratio</span>
              <strong>{setup.climax_volume_ratio ? `${setup.climax_volume_ratio}x avg` : "-"}</strong>
            </div>
            <div className="list-row">
              <span>Base days</span>
              <strong>{setup.base_days}</strong>
            </div>
            <div className="list-row">
              <span>Entry (resistance)</span>
              <strong>{setup.resistance ?? "-"}</strong>
            </div>
            <div className="list-row">
              <span>Trigger price</span>
              <strong className="good">{setup.trigger_price ?? "-"}</strong>
            </div>
            <div className="list-row">
              <span>Stop loss</span>
              <strong className="danger">{setup.stop_loss ?? "-"}</strong>
            </div>
            <div className="list-row">
              <span>Breakout today</span>
              <strong className={setup.breakout_today ? "good" : ""}>
                {setup.breakout_today ? <TrendingUp size={14} /> : "No"}
              </strong>
            </div>
          </div>
          {setup.notes.length > 0 && (
            <div className="list-row">
              <span>Notes</span>
              <strong>{setup.notes.join(", ")}</strong>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
