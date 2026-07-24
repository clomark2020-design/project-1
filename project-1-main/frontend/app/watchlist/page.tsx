import { Star } from "lucide-react";
import { ActionButton } from "@/components/ActionButton";
import { CandidateExplorer } from "@/components/CandidateExplorer";
import { Funnel } from "@/components/Funnel";
import { addWatchlistSymbolAction } from "@/lib/actions";
import { fallbackCandidates, safeGet, type Candidate } from "@/lib/api";

export default async function WatchlistPage() {
  const candidates = await safeGet<Candidate[]>("/watchlist", fallbackCandidates());

  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>Watchlist</h1>
          <p>Reviewed names with pivot proximity, dry-up status, and notes.</p>
        </div>
        <form action={addWatchlistSymbolAction} className="toolbar">
          <input className="control" name="symbol" placeholder="e.g. INFY" required />
          <ActionButton pendingLabel="Adding...">
            <Star size={16} />Add Symbol
          </ActionButton>
        </form>
      </div>
      <Funnel candidates={candidates} />
      <CandidateExplorer candidates={candidates} allowRemove />
    </>
  );
}
