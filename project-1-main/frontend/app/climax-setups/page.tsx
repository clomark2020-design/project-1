import { ClimaxSetupList } from "@/components/ClimaxSetupList";
import { fallbackClimaxSetups, safeGet, type ClimaxSetup } from "@/lib/api";

export default async function ClimaxSetupsPage() {
  const setups = await safeGet<ClimaxSetup[]>("/climax-setups", fallbackClimaxSetups());

  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>Climax Setups</h1>
          <p>Volume-climax base breakouts: entry (resistance) and stop-loss levels per symbol.</p>
        </div>
      </div>
      <ClimaxSetupList setups={setups} />
    </>
  );
}
