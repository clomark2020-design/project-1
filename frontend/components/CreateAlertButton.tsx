"use client";

import { useState, useTransition } from "react";
import { Activity, Check } from "lucide-react";
import { createAlertAction } from "@/lib/actions";

export function CreateAlertButton({ symbol, lastClose }: { symbol: string; lastClose: number }) {
  const [created, setCreated] = useState(false);
  const [isPending, startTransition] = useTransition();

  function handleClick() {
    startTransition(async () => {
      await createAlertAction(symbol, lastClose);
      setCreated(true);
      setTimeout(() => setCreated(false), 3000);
    });
  }

  return (
    <button className="button primary" disabled={isPending} onClick={handleClick} type="button">
      {created ? <Check size={16} /> : <Activity size={16} />}
      {isPending ? "Creating..." : created ? "Alert Created" : "Create Alert"}
    </button>
  );
}
