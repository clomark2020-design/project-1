import { CreateAlertButton } from "@/components/CreateAlertButton";
import { ScorePanel } from "@/components/ScorePanel";
import { fallbackCandidates, safeGet, type Candidate, type PriceBar } from "@/lib/api";

type StockDetail = {
  symbol: string;
  bars: PriceBar[];
  candidate: Candidate | null;
  vcp: { pivot: number | null; score: number; detected: boolean; notes: string[] };
};

export default async function StockDetailPage({ params }: { params: { symbol: string } }) {
  const fallback = {
    symbol: params.symbol,
    bars: [],
    candidate: fallbackCandidates()[0],
    vcp: { pivot: 1840, score: 0.82, detected: true, notes: [] }
  };
  const detail = await safeGet<StockDetail>(`/stocks/${params.symbol}`, fallback);
  const candidate = detail.candidate || fallback.candidate;

  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>{detail.symbol}</h1>
          <p>Chart overlays, pivots, contractions, RS history, fundamentals, ownership, and notes.</p>
        </div>
        <CreateAlertButton symbol={detail.symbol} lastClose={candidate?.last_close ?? 0} />
      </div>
      <section className="grid">
        <div className="card">
          <div className="card-header">
            <h2>Price And Volume</h2>
            <span className="badge">120 bars</span>
          </div>
          <div className="chart">
            <table>
              <thead>
                <tr><th>Date</th><th>Close</th><th>Volume</th></tr>
              </thead>
              <tbody>
                {(detail.bars || []).slice(-8).map((bar) => (
                  <tr key={bar.date}>
                    <td>{bar.date}</td>
                    <td>{bar.close.toFixed(2)}</td>
                    <td>{bar.volume.toLocaleString("en-IN")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <ScorePanel candidate={candidate} />
      </section>
    </>
  );
}
