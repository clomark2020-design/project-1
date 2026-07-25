"use client";

import { useState, useTransition } from "react";
import { BellRing, Check } from "lucide-react";
import { armAlertsAction } from "@/lib/actions";

export function ArmAlertsButton({ symbols }: { symbols: string[] }) {
  const [armed, setArmed] = useState(false);
  const [isPending, startTransition] = useTransition();

  function handleClick() {
    startTransition(async () => {
      await armAlertsAction(symbols);
      setArmed(true);
      setTimeout(() => setArmed(false), 3000);
    });
  }

  return (
    <button className="button primary" disabled={isPending || symbols.length === 0} onClick={handleClick} type="button">
      {armed ? <Check size={16} /> : <BellRing size={16} />}
      {isPending ? "Arming..." : armed ? `Armed ${symbols.length} Alert${symbols.length === 1 ? "" : "s"}` : "Arm Alerts"}
    </button>
  );
}
