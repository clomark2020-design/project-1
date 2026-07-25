import type { Candidate } from "@/lib/api";

export function Funnel({ candidates }: { candidates: Candidate[] }) {
  const scored = candidates.length;
  const signals = candidates.filter((candidate) => candidate.composite_score >= 65).length;
  const stages = [
    { label: "Universe", value: scored },
    { label: "Scored", value: scored },
    { label: "Ranked", value: scored },
    { label: "Signals", value: signals, good: true }
  ];

  return (
    <div className="funnel">
      {stages.map((stage) => (
        <div className={`funnel-stage ${stage.good ? "good" : ""}`} key={stage.label}>
          <strong>{stage.value}</strong>
          <span>{stage.label}</span>
        </div>
      ))}
    </div>
  );
}
