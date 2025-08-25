import React, { useEffect, useState } from "react";

interface EnsembleRow {
  run_ts: string;
  ccy: string;
  expiry: string;
  tenor: string;
  blended_atm: number;
  blended_skew: number;
  blended_curvature: number;
  weights_json: string;
  dispersion_json: string;
  confidence: string;
}

export const EnsemblePanel: React.FC = () => {
  const [rows,setRows]=useState<EnsembleRow[]>([]);
  const [loading,setLoading]=useState(false);
  const [err,setErr]=useState<string|null>(null);

  async function load(){
    setLoading(true);
    try{
      const r=await fetch("/api/diagnostics?include_ensemble=true");
      if(!r.ok) throw new Error(`HTTP ${r.status}`);
      const j=await r.json();
      setRows(j.ensemble||[]);
      setErr(null);
    }catch(e:any){
      setErr(e.message);
    }finally{
      setLoading(false);
    }
  }
  useEffect(()=>{ load(); const id=setInterval(load,45000); return ()=>clearInterval(id);},[]);
  return (
    <div>
      <h3>Ensemble Blends</h3>
      {loading && <span style={{ fontSize:12 }}>Loading…</span>}
      {err && <span style={{ color:"#b91c1c" }}>{err}</span>}
      <table style={{ width:"100%", borderCollapse:"collapse", fontSize:12, marginTop:8 }}>
        <thead>
          <tr style={{ background:"#f1f5f9" }}>
            <th style={th}>Run</th><th style={th}>Bucket</th><th style={th}>ATM</th><th style={th}>Skew</th><th style={th}>Curv</th><th style={th}>Weights</th><th style={th}>Disp(ATM)</th><th style={th}>Conf</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0,60).map((r,i)=>{
            let w:any={}, d:any={};
            try{ w=JSON.parse(r.weights_json);}catch{}
            try{ d=JSON.parse(r.dispersion_json);}catch{}
            return (
              <tr key={i} style={{ borderBottom:"1px solid #e2e8f0" }}>
                <td style={td}>{r.run_ts.split("T").pop()}</td>
                <td style={td}>{r.ccy} {r.expiry}x{r.tenor}</td>
                <td style={td}>{r.blended_atm.toFixed(4)}</td>
                <td style={td}>{r.blended_skew.toFixed(4)}</td>
                <td style={td}>{r.blended_curvature.toFixed(4)}</td>
                <td style={td}>{Object.entries(w).map(([k,v])=>`${k}:${(v as number*100).toFixed(0)}%`).join(" ")}</td>
                <td style={td}>{d.atm?.toFixed(4) ?? "—"}</td>
                <td style={td}>{r.confidence}</td>
              </tr>
            );
          })}
          {!rows.length && !loading && <tr><td style={td} colSpan={8}>No blends yet</td></tr>}
        </tbody>
      </table>
    </div>
  );
};
const th:React.CSSProperties={padding:"4px 6px",textAlign:"left"};
const td:React.CSSProperties={padding:"4px 6px"};