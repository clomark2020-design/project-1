import { SignalLogTable } from "@/components/SignalLogTable";
import { fallbackSignalLog, safeGet, type SignalLogEntry } from "@/lib/api";

export default async function SignalLogPage() {
  const entries = await safeGet<SignalLogEntry[]>("/signal-log", fallbackSignalLog());

  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>Signal Log</h1>
          <p>Buy signals recorded per day, entry price versus refreshed current price.</p>
        </div>
      </div>
      <SignalLogTable entries={entries} />
    </>
  );
}
