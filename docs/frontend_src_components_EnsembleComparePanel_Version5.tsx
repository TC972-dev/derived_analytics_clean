import React, { useEffect, useState } from "react";

interface Ensemble {
  run_ts: string;
  blended_atm: number;
  blended_skew: number;
  blended_curvature: number;
  weights_json: string;
  dispersion_json: string;
  confidence: string;
  rationale_json: string;
}

interface EnsembleNode {
  node_key: string;
  vol: number;
  dispersion: number;
  constituents_json: string;
}

interface Props {
  ccy: string;
  expiry: string;
  tenor: string;
}

export const EnsembleComparePanel: React.FC<Props> = ({ ccy, expiry, tenor }) => {
  const [data,setData]=useState<null | { ensemble: Ensemble; nodes: EnsembleNode[] }>(null);
  const [loading,setLoading]=useState(false);
  const [err,setErr]=useState<string|null>(null);

  async function load() {
    setLoading(true);
    try {
      const r=await fetch(`/api/ensemble/bucket?ccy=${ccy}&expiry=${expiry}&tenor=${tenor}`);
      if(!r.ok) throw new Error(`HTTP ${r.status}`);
      const j=await r.json();
      setData(j); setErr(null);
    } catch(e:any) {
      setErr(e.message);
    } finally {
      setLoading(false);
    }
  }
  useEffect(()=>{ load(); const id=setInterval(load,45000); return ()=>clearInterval(id);},[ccy,expiry,tenor]);

  const weights = data ? safeJSON(data.ensemble.weights_json) : {};
  const dispersion = data ? safeJSON(data.ensemble.dispersion_json) : {};
  return (
    <div style={{ border:"1px solid #e2e8f0", borderRadius:6, padding:12 }}>
      <h4 style={{ margin:"0 0 8px"}}>Ensemble vs Models • {ccy} {expiry}x{tenor}</h4>
      <div style={{ fontSize:12, display:"flex", gap:24, flexWrap:"wrap" }}>
        {loading && <span>Loading…</span>}
        {err && <span style={{ color:"#b91c1c" }}>{err}</span>}
        {data && <>
          <Stat label="Run" value={data.ensemble.run_ts.split("T").pop()}/>
          <Stat label="ATM" value={fmt4(data.ensemble.blended_atm)}/>
            <Stat label="Skew" value={fmt4(data.ensemble.blended_skew)}/>
            <Stat label="Curvature" value={fmt4(data.ensemble.blended_curvature)}/>
            <Stat label="Disp ATM" value={fmt4(dispersion.atm)}/>
            <Stat label="Confidence" value={data.ensemble.confidence}/>
        </>}
      </div>
      {data && (
        <>
          <div style={{ marginTop:12 }}>
            <h5 style={{ margin:"0 0 4px" }}>Model Weights</h5>
            <div style={{ fontSize:12 }}>
              {Object.entries(weights).map(([m,w])=>(
                <div key={m}>{m}: {(w as number*100).toFixed(1)}%</div>
              ))}
            </div>
          </div>
          <div style={{ marginTop:12 }}>
            <h5 style={{ margin:"0 0 4px" }}>Delta Nodes (Blended)</h5>
            <table style={{ width:"100%", borderCollapse:"collapse", fontSize:12 }}>
              <thead>
                <tr style={{ background:"#f1f5f9" }}>
                  <th style={th}>Node</th>
                  <th style={th}>Vol</th>
                  <th style={th}>Disp</th>
                  <th style={th}>Constituents</th>
                </tr>
              </thead>
              <tbody>
                {data.nodes.map((n,i)=>{
                  const constituents = safeJSON(n.constituents_json) as Array<{model:string; vol:number}>;
                  return (
                    <tr key={i} style={{ borderBottom:"1px solid #e2e8f0" }}>
                      <td style={td}>{n.node_key}</td>
                      <td style={td}>{fmt4(n.vol)}</td>
                      <td style={td}>{n.dispersion?.toFixed(4)}</td>
                      <td style={td}>
                        {constituents.map(c=>`${c.model}:${fmt4(c.vol)}`).join(" ")}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </>
      )}
      <p style={{ fontSize:11, color:"#475569", marginTop:8 }}>
        Skew/curvature derived from blended node vols (25D/75D/50D). Dispersion = weighted std across model node vols.
      </p>
    </div>
  );
};

const Stat: React.FC<{label:string; value:string}> = ({label,value}) => (
  <div>
    <div style={{ fontSize:10, textTransform:"uppercase", color:"#64748b" }}>{label}</div>
    <div style={{ fontWeight:600 }}>{value}</div>
  </div>
);

function fmt4(v:any){ return typeof v === "number" ? v.toFixed(4) : "—"; }
function safeJSON(s:string){
  try { return JSON.parse(s); } catch { return {}; }
}
const th:React.CSSProperties={ padding:"4px 6px", textAlign:"left" };
const td:React.CSSProperties={ padding:"4px 6px", verticalAlign:"middle" };