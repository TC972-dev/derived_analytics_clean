import React from "react";

interface Props {
  row: {
    ts: string;
    ccy: string;
    expiry: string;
    tenor: string;
    basis_type: string;
    swaption_vol: number;
    replicated_vol: number | null;
    basis_bp: number | null;
    zscore: number | null;
    inputs_json: string;
    quality_flag: string | null;
  };
  onClose: () => void;
}

export const BasisDetailModal: React.FC<Props> = ({ row, onClose }) => {
  let inputs: any = {};
  try {
    inputs = JSON.parse(row.inputs_json);
  } catch {
    inputs = {};
  }
  const isFutures = row.basis_type === "swaption_futures";
  const coverage = isFutures ? (inputs.coverage ?? inputs.coverage_pct) : null;

  return (
    <div style={backdrop}>
      <div style={modal}>
        <div style={{ display:"flex", justifyContent:"space-between", alignItems:"center" }}>
          <h4 style={{ margin:0 }}>
            Basis Detail • {row.ccy} {row.expiry}x{row.tenor} • {row.basis_type}
          </h4>
          <button onClick={onClose} style={closeBtn}>×</button>
        </div>
        <div style={{ fontSize:12, marginTop:8 }}>
          <strong>Snapshot:</strong><br/>
          Swaption vol: {(row.swaption_vol*100).toFixed(3)} nvol<br/>
          Rep vol: {row.replicated_vol ? (row.replicated_vol*100).toFixed(3) : "—"}<br/>
          Basis: {row.basis_bp?.toFixed(2) ?? "—"} bp ({row.zscore?.toFixed(2) ?? "—"}σ)<br/>
          Quality: {row.quality_flag ?? "ok"}<br/>
          Timestamp: {row.ts}
        </div>
        <hr style={{ margin:"12px 0" }}/>
        <div style={{ fontSize:12 }}>
          <strong>Inputs JSON Parsed:</strong>
          <pre style={pre}>{JSON.stringify(inputs,null,2)}</pre>
          {isFutures && coverage !== null && (
            <CoverageBar coverage={coverage} />
          )}
        </div>
        <p style={{ fontSize:11, color:"#475569" }}>
          Demo only. Conversion / replication logic is synthetic; real implementation will map to actual curve & futures basket.
        </p>
      </div>
    </div>
  );
};

const CoverageBar: React.FC<{coverage:number}> = ({ coverage }) => {
  const pct = (coverage*100).toFixed(1);
  return (
    <div style={{ marginTop:8 }}>
      <div style={{ fontSize:11 }}>Hedge Coverage: {pct}%</div>
      <div style={{ position:"relative", background:"#f1f5f9", height:10, borderRadius:4, width:220 }}>
        <div style={{
          position:"absolute",
          top:0,left:0,height:"100%",
          width:`${Math.min(100, Math.max(0, coverage*100))}%`,
          background: coverage < 50 ? "#b91c1c" : coverage < 70 ? "#d97706" : "#0f766e",
          borderRadius:4
        }}/>
      </div>
    </div>
  );
};

const backdrop: React.CSSProperties = {
  position:"fixed", inset:0, background:"rgba(0,0,0,0.35)",
  display:"flex", justifyContent:"center", alignItems:"flex-start",
  paddingTop:60, zIndex:1000
};
const modal: React.CSSProperties = {
  width:520, background:"#fff", borderRadius:8, padding:20,
  boxShadow:"0 8px 32px rgba(0,0,0,0.15)", maxHeight:"80vh", overflowY:"auto"
};
const closeBtn: React.CSSProperties = {
  border:"none", background:"transparent", fontSize:20, cursor:"pointer", lineHeight:1
};
const pre: React.CSSProperties = {
  background:"#f8fafc", padding:8, borderRadius:6, maxHeight:140, overflow:"auto"
};