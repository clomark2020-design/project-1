import { CandidateExplorer } from "@/components/CandidateExplorer";
import { Funnel } from "@/components/Funnel";
import { fallbackCandidates, safeGet, type Candidate } from "@/lib/api";

export default async function RankingsPage() {
  const candidates = await safeGet<Candidate[]>("/rankings", fallbackCandidates());

  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>Rankings</h1>
          <p>Composite SEPA ranking with RS, trend, VCP, and fundamentals.</p>
        </div>
        <div className="toolbar">
          <select className="control" defaultValue="all">
            <option value="all">All sectors</option>
            <option value="Healthcare">Healthcare</option>
            <option value="IT">IT</option>
          </select>
        </div>
      </div>
      <Funnel candidates={candidates} />
      <CandidateExplorer candidates={candidates} />
    </>
  );
}
