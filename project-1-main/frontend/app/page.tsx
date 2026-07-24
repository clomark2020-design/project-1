import { RefreshCw } from "lucide-react";
import { ActionButton } from "@/components/ActionButton";
import { CandidateExplorer } from "@/components/CandidateExplorer";
import { Funnel } from "@/components/Funnel";
import { runScanAction } from "@/lib/actions";
import { fallbackCandidates, safeGet, type Candidate } from "@/lib/api";

export default async function DashboardPage() {
  const candidates = await safeGet<Candidate[]>("/rankings", fallbackCandidates());

  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>Dashboard</h1>
          <p>NSE/BSE SEPA scan for 2026-01-23 with auditable composite scoring.</p>
        </div>
        <form action={runScanAction} className="toolbar">
          <span className="muted small">Updated just now</span>
          <ActionButton pendingLabel="Running..." className="button quiet">
            <RefreshCw size={14} />Run Scan
          </ActionButton>
        </form>
      </div>
      <Funnel candidates={candidates} />
      <CandidateExplorer candidates={candidates} />
    </>
  );
}
