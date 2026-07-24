import { ArmAlertsButton } from "@/components/ArmAlertsButton";
import { CandidateExplorer } from "@/components/CandidateExplorer";
import { Funnel } from "@/components/Funnel";
import { fallbackCandidates, safeGet, type Candidate } from "@/lib/api";

export default async function SignalsPage() {
  const candidates = await safeGet<Candidate[]>("/signals", fallbackCandidates());

  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>Buy Signals</h1>
          <p>Breakout and watchlist events ready for review and alerts.</p>
        </div>
        <ArmAlertsButton symbols={candidates.map((candidate) => candidate.symbol)} />
      </div>
      <Funnel candidates={candidates} />
      <CandidateExplorer candidates={candidates} />
    </>
  );
}
