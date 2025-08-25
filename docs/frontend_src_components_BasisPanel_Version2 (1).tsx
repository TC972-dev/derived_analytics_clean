import React, { useEffect, useState } from "react";
import { BasisDetailModal } from "./BasisDetailModal";

interface BasisRow {
  ts: string;
  ccy: string;
  expiry: string;
  tenor: string;
  basis_type: "swaption_capfloor" | "swaption_futures";
  swaption_vol: number;
  replicated_vol: number | null;
  basis_bp: number | null;
  zscore: number | null;
  inputs_json: string;
  quality_flag: string | null;
}

type BasisType = "swaption_capfloor" | "swaption_futures";

export const BasisPanel: React.FC<{ ccy: string }> = ({ ccy }) => {
  const [basisType, setBasisType] = useState<BasisType>("swaption_capfloor");
  const [rows, setRows] = useState<BasisRow[]>([]);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [selected, setSelected] = useState<BasisRow | null>(null);

  async function load() {
    setLoading(true);
    try {
      const r = await fetch(`/api/basis/latest?ccy=${ccy}&basis_type=${basisType}`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const j = await r.json();
      setRows(j.rows);
      setErr(null);
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    const id = setInterval(load, 30000);
    return () => clearInterval(id);
  }, [ccy, basisType]);

  return (
    <div>
      <h3>Basis Analytics ({basisType})</h3>
      <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
        <select value={basisType} onChange={e => setBasisType(e.target.value as BasisType)}>
          <option value="swaption_capfloor">Swaption vs Cap/Floor</option>
          <option value="swaption_futures">Swaption vs Futures-Hedged</option>
        </select>
        {loading && <span style={{ fontSize: 12 }}>Loading…</span>}
        {err && <span style={{ color: "#b91c1c" }}>{err}</span>}
      </div>
      <div style={{ maxHeight: 340, overflow: "auto", border: "1px solid #e2e8f0", borderRadius: 6 }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
          <thead>
            <tr style={{ background: "#f1f5f9" }}>
              <th style={th}>TS</th>
              <th style={th}>Bucket</th>
              <th style={th}>Swaption nvol</th>
              <th style={th}>Rep nvol</th>
              <th style={th}>Basis bp</th>
              <th style={th}>Z</th>
              <th style={th}>Quality</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0,50).map((r,i) => {
              const qColor = colorQuality(r.quality_flag);
              return (
                <tr key={i} style={{ borderBottom: "1px solid #e2e8f0", cursor:"pointer" }}
                    onClick={() => setSelected(r)}>
                  <td style={td}>{r.ts.split("T").pop()}</td>
                  <td style={td}>{r.expiry}x{r.tenor}</td>
                  <td style={td}>{(r.swaption_vol*100).toFixed(2)}</td>
                  <td style={td}>{r.replicated_vol ? (r.replicated_vol*100).toFixed(2) : "—"}</td>
                  <td style={td}>{r.basis_bp?.toFixed(1) ?? "—"}</td>
                  <td style={td}>{r.zscore?.toFixed(2) ?? "—"}</td>
                  <td style={{ ...td, color: qColor }}>{r.quality_flag ?? "ok"}</td>
                </tr>
              );
            })}
            {!rows.length && !loading && <tr><td style={td} colSpan={7}>No data</td></tr>}
          </tbody>
        </table>
      </div>
      <p style={{ fontSize: 11, color: "#475569", marginTop: 6 }}>
        Click a row for replication / conversion details.
      </p>
      {selected && (
        <BasisDetailModal row={selected} onClose={() => setSelected(null)} />
      )}
    </div>
  );
};

const th: React.CSSProperties = { padding: "6px 8px", textAlign: "left" };
const td: React.CSSProperties = { padding: "4px 8px", verticalAlign: "middle" };

function colorQuality(q?: string | null) {
  switch(q) {
    case "sparse": return "#d97706";
    case "invalid": return "#b91c1c";
    default: return "#0f766e";
  }
}