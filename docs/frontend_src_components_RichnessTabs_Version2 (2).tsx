import React, { useEffect, useState } from "react";
import { Snapshot } from "../lib/richness";
import { Heatmap } from "./Heatmap";

type Metric = "atm" | "skew" | "curvature";
type Currency = "EUR" | "GBP" | "USD";

export const RichnessTabs: React.FC<{ currency?: Currency }> = ({ currency="EUR" }) => {
  const [metric, setMetric] = useState<Metric>("atm");
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      setError(null);
      const res = await fetch(`/api/richness?metric=${metric}&ccy=${currency}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = (await res.json()) as Snapshot;
      setSnapshot(json);
    } catch (e: any) {
      setError(e.message || "Failed to load");
    }
  }

  useEffect(() => {
    load();
    const id = setInterval(load, 10_000);
    return () => clearInterval(id);
  }, [metric, currency]);

  return (
    <div className="dashboard">
      <div className="toolbar">
        <div className="tabs">
          {(["atm", "skew", "curvature"] as Metric[]).map((m) => (
            <button
              key={m}
              className={`tab ${metric === m ? "active" : ""}`}
              onClick={() => setMetric(m)}
            >
              {m.toUpperCase()}
            </button>
          ))}
        </div>
        <span style={{ fontSize: 12, color: "#64748b" }}>Currency: {currency}</span>
      </div>
      {error && <div className="error">Error: {error}</div>}
      {!snapshot && !error && <div className="loading">Loading…</div>}
      {snapshot && <Heatmap snapshot={snapshot} onCellClick={onCellClick} />}
    </div>
  );
};

function onCellClick(cell: any) {
  alert(`${cell.expiry}x${cell.tenor} • ${cell.value.toFixed(2)}σ\n${cell.why ?? ""}`);
}