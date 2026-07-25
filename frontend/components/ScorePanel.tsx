import { AlertTriangle, Check, X } from "lucide-react";
import type { Candidate } from "@/lib/api";

function tone(score: number): "good" | "warn" | "danger" {
  if (score >= 65) return "good";
  if (score > 0) return "warn";
  return "danger";
}

export function ScorePanel({ candidate }: { candidate: Candidate | null }) {
  if (!candidate) {
    return (
      <div className="card score-panel">
        <div className="banner banner-danger">
          <AlertTriangle size={16} />
          Could not fetch live data for this symbol.
        </div>
      </div>
    );
  }

  const isBuy = candidate.composite_score >= 65;
  const vcpDetected = Boolean(candidate.audit.vcp_detected);
  const checks = (candidate.audit.trend_checks as Record<string, boolean> | undefined) || {};
  const checkEntries = Object.entries(checks);
  const passed = checkEntries.filter(([, value]) => value).length;
  const scoreTone = tone(candidate.composite_score);

  return (
    <div className="card score-panel">
      <div className="score-panel-header">
        <div>
          <div className="score-panel-title">
            <strong>{candidate.symbol}</strong>
            {isBuy && <span className="badge good">Buy Signal</span>}
          </div>
          <p className="muted">{candidate.name} · {candidate.sector}</p>
        </div>
        <span className={`badge ${vcpDetected ? "good" : ""}`}>{vcpDetected ? "VCP" : candidate.setup}</span>
      </div>

      <div className="score-ring-row">
        <div className={`score-ring ${scoreTone}`}>{Math.round(candidate.composite_score)}</div>
        <div>
          <div className="muted small">Composite score</div>
          <div className={scoreTone}>{isBuy ? "Meets threshold" : "Below 65 threshold"}</div>
        </div>
      </div>

      <div className="factor-list">
        <div className="factor-row"><span>Relative strength · 35%</span><strong>{candidate.rs_score}/99</strong></div>
        <div className="factor-row"><span>SEPA trend · 25%</span><strong>{Math.round(candidate.trend_score * 100)}%</strong></div>
        <div className="factor-row"><span>VCP pattern · 25%</span><strong>{candidate.vcp_score.toFixed(2)}</strong></div>
        <div className="factor-row"><span>Fundamentals · 15%</span><strong>{candidate.fundamental_score.toFixed(2)}</strong></div>
      </div>

      {checkEntries.length > 0 && (
        <div className="checklist">
          <div className="checklist-header">
            <span>SEPA template</span>
            <span>{passed}/{checkEntries.length}</span>
          </div>
          <div className="checklist-grid">
            {checkEntries.map(([key, value]) => (
              <div key={key} className={value ? "check-pass" : "check-fail"}>
                {value ? <Check size={13} /> : <X size={13} />}
                {key.replaceAll("_", " ")}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
