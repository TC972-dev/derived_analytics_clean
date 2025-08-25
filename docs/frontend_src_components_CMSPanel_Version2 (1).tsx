import React, { useEffect, useState } from "react";
import { ResidualSparkline } from "./ResidualSparkline";

interface CMSRow {
  ts: string;
  ccy: string;
  cms_tenor: string;
  expiry: string;
  dependent_vol: number;
  betas_json: string;
  residual: number;
  residual_z: number | null;
  r2: number | null;
  status: string | null;
}

export const CMSPanel: React.FC<{ ccy?: string }> = ({ ccy="EUR" }) => {
  const [rows, setRows] = useState<CMSRow[]>([]);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    try {
      const r = await fetch(`/api/cms/proxy?ccy=${ccy}&cms_tenor=10y-2y&expiry=3M`);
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
    const id = setInterval(load, 45000);
    return () => clearInterval(id);
  }, [ccy]);

  const latest = rows[0];

  return (
    <div>
      <h3>CMS Proxy (EUR 10y-2y)</h3>
      {loading && <span style={{ fontSize: 12 }}>Loading…</span>}
      {err && <span style={{ color: "#b91c1c" }}>{err}</span>}
      {!loading && latest && (
        <div style={{ marginTop: 8 }}>
          <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
            <Stat label="Latest ts" value={latest.ts.split("T").pop() || latest.ts} />
            <Stat label="Value (mock)" value={latest.dependent_vol.toFixed(4)} />
            <Stat label="Residual" value={latest.residual.toFixed(4)} />
            <Stat label="Residual z" value={latest.residual_z?.toFixed(2) ?? "—"} />
            <Stat label="R²" value={latest.r2?.toFixed(3) ?? "—"} />
            <Stat label="Status" value={latest.status ?? "—"} />
          </div>
          <ResidualSparkline rows={rows.slice(0,40)} />
          <BetaTable row={latest} />
        </div>
      )}
      {!loading && !latest && <div style={{ fontSize: 12 }}>No CMS data yet.</div>}
      <p style={{ fontSize: 11, color: "#475569", marginTop: 6 }}>
        Residual sparkline: last 40 points (latest on right). Demo data.
      </p>
    </div>
  );
};

const Stat: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div style={{ minWidth: 120 }}>
    <div style={{ fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, color: "#64748b" }}>{label}</div>
    <div style={{ fontWeight: 600 }}>{value}</div>
  </div>
);

const BetaTable: React.FC<{ row: CMSRow }> = ({ row }) => {
  let betas: { tenors: string[]; betas: number[] } | null = null;
  try {
    betas = JSON.parse(row.betas_json);
  } catch {
    betas = null;
  }
  if (!betas) return null;
  return (
    <div style={{ marginTop: 16 }}>
      <h4 style={{ margin: 0, fontSize: 13 }}>Regression Betas</h4>
      <table style={{ marginTop: 4, borderCollapse: "collapse", fontSize: 12 }}>
        <thead>
          <tr style={{ background: "#f1f5f9" }}>
            <th style={bt}>Tenor</th>
            <th style={bt}>Beta</th>
          </tr>
        </thead>
        <tbody>
          {betas.tenors.map((t,i) => (
            <tr key={t} style={{ borderBottom: "1px solid #e2e8f0" }}>
              <td style={bd}>{t}</td>
              <td style={bd}>{betas!.betas[i].toFixed(4)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const bt: React.CSSProperties = { padding: "4px 8px", textAlign: "left" };
const bd: React.CSSProperties = { padding: "4px 8px" };