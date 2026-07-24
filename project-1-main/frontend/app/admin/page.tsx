import { ShieldCheck } from "lucide-react";

export default function AdminPage() {
  return (
    <>
      <div className="topbar">
        <div className="title">
          <h1>Admin</h1>
          <p>Data pipelines, scan configuration, alert providers, and audit logs.</p>
        </div>
        <button className="button primary"><ShieldCheck size={16} />Validate</button>
      </div>
      <section className="grid">
        <div className="card">
          <div className="card-header">
            <h2>Configuration</h2>
            <span className="badge">Versioned</span>
          </div>
          <div className="list">
            <div className="list-row"><span>Trend template</span><strong>Enabled</strong></div>
            <div className="list-row"><span>RS windows</span><strong>3M / 6M / 12M</strong></div>
            <div className="list-row"><span>Alert channels</span><strong>Email, Telegram, Webhook</strong></div>
            <div className="list-row"><span>Backups</span><strong>Daily</strong></div>
          </div>
        </div>
        <div className="card">
          <div className="card-header">
            <h2>Audit Log</h2>
            <span className="badge">Immutable</span>
          </div>
          <table>
            <thead><tr><th>At</th><th>Actor</th><th>Action</th></tr></thead>
            <tbody><tr><td>2026-01-23 09:15</td><td>system</td><td>scan.replay</td></tr></tbody>
          </table>
        </div>
      </section>
    </>
  );
}
