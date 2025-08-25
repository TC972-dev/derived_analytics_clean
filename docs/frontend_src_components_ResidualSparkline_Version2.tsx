import React from "react";

interface Row {
  residual: number;
  residual_z: number | null;
}

export const ResidualSparkline: React.FC<{ rows: Row[] }> = ({ rows }) => {
  if (!rows.length) return null;
  const zs = rows.map(r => r.residual_z ?? 0);
  const maxAbs = Math.max(1, ...zs.map(z => Math.abs(z)));
  const w = 220;
  const h = 50;
  const pts = zs.map((z,i) => {
    const x = (i / (zs.length - 1)) * (w - 10) + 5;
    const y = h/2 - (z / maxAbs) * (h/2 - 6);
    return [x,y];
  });
  const path = pts.map((p,i)=> (i===0?`M${p[0]},${p[1]}`:`L${p[0]},${p[1]}`)).join(" ");
  return (
    <div style={{ marginTop:12 }}>
      <svg width={w} height={h} style={{ border:"1px solid #e2e8f0", background:"#fff" }}>
        <line x1={0} y1={h/2} x2={w} y2={h/2} stroke="#94a3b8" strokeDasharray="4 4"/>
        <path d={path} fill="none" stroke="#2563eb" strokeWidth={1.5}/>
        {pts.map((p,i)=><circle key={i} cx={p[0]} cy={p[1]} r={2} fill="#2563eb"/>)}
      </svg>
      <div style={{ fontSize:10, color:"#64748b" }}>Residual z sparkline (scaled by max |z|={maxAbs.toFixed(2)})</div>
    </div>
  );
};