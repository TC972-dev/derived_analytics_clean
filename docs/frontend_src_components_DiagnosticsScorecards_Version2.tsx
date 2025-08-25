import React, { useEffect, useState } from "react";

interface Scorecard {
  ccy: string;
  expiry: string;
  tenor: string;
  champion: { model: string; rmse: number; arb: number; jump: number; composite: number };
  challenger?: { model: string; rmse: number; arb: number; jump: number; composite: number };
  score_gap?: number;
}

export const DiagnosticsScorecards: React.FC = () => {
  const [cards, setCards] = useState<Scorecard[]>([]);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    try {
      const r = await fetch("/api/diagnostics?include_scorecards=true");
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const j = await r.json();
      setCards(j.scorecards || []);
      setErr(null);
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setLoading(false);
    }
  }
  useEffect(()=>{ load(); const id=setInterval(load,60000); return ()=>clearInterval(id); },[]);

  return (
    <div>
      <h3>Champion / Challenger Scorecards</h3>
      {loading && <span style={{ fontSize:12 }}>Loading…</span>}
      {err && <span style={{ color:"#b91c1c" }}>{err}</span>}
      <table style={{ borderCollapse:"collapse", fontSize:12, marginTop:8, width:"100%" }}>
        <thead>
          <tr style={{ background:"#f1f5f9" }}>
            <th style={th}>Bucket</th>
            <th style={th}>Champion (model)</th>
            <th style={th}>Cham Comp</th>
            <th style={th}>Chall (model)</th>
            <th style={th}>Chall Comp</th>
            <th style={th}>Gap</th>
            <th style={th}>RMSE Δ</th>
          </tr>
        </thead>
        <tbody>
          {cards.slice(0,200).map((c,i)=>{
            const gap = c.score_gap?.toFixed(4) ?? "—";
            const rmseDelta = c.challenger ? (c.challenger.rmse - c.champion.rmse).toFixed(4) : "—";
            return (
              <tr key={i} style={{ borderBottom:"1px solid #e2e8f0" }}>
                <td style={td}>{c.ccy} {c.expiry}x{c.tenor}</td>
                <td style={td}>{c.champion.model}</td>
                <td style={td}>{c.champion.composite.toFixed(4)}</td>
                <td style={td}>{c.challenger?.model ?? "—"}</td>
                <td style={td}>{c.challenger ? c.challenger.composite.toFixed(4) : "—"}</td>
                <td style={td}>{gap}</td>
                <td style={td}>{rmseDelta}</td>
              </tr>
            );
          })}
          {!cards.length && !loading && <tr><td style={td} colSpan={7}>No scorecards yet</td></tr>}
        </tbody>
      </table>
    </div>
  );
};

const th: React.CSSProperties = { padding:"4px 6px", textAlign:"left" };
const td: React.CSSProperties = { padding:"4px 6px" };