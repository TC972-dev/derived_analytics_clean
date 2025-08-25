// (Add EnsembleComparePanel to diagnostics or own tab)
import React, { useState } from "react";
import { RichnessTabs } from "./RichnessTabs";
import { BasisPanel } from "./BasisPanel";
import { CMSPanel } from "./CMSPanel";
import { DiagnosticsScorecards } from "./DiagnosticsScorecards";
import { EnsemblePanel } from "./EnsemblePanel";
import { EnsembleComparePanel } from "./EnsembleComparePanel";

type TabKey = "richness" | "basis" | "cms" | "diagnostics" | "ensemble" | "ensemble-compare";

export const DashboardTabs: React.FC = () => {
  const [tab, setTab] = useState<TabKey>("richness");
  const [ccy, setCcy] = useState<"EUR"|"GBP"|"USD">("EUR");
  const [expiry, setExpiry] = useState("1M");
  const [tenor, setTenor] = useState("5Y");

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap:"wrap" }}>
        {(["richness","basis","cms","diagnostics","ensemble","ensemble-compare"] as TabKey[]).map(t => (
          <button
            key={t}
            className="tab"
            style={{ background: tab === t ? "#e2e8f0" : "#f8fafc" }}
            onClick={() => setTab(t)}
          >
            {t==="richness"?"Richness":
             t==="basis"?"Basis":
             t==="cms"?"CMS Proxy":
             t==="diagnostics"?"Diagnostics":
             t==="ensemble"?"Ensemble":
             "Ensemble Compare"}
          </button>
        ))}
        <div style={{ marginLeft:"auto", display:"flex", gap:4 }}>
          {(["EUR","GBP","USD"] as const).map(c => (
            <button
              key={c}
              className="ccy"
              style={{ background: ccy === c ? "#e2e8f0" : "#f8fafc" }}
              onClick={() => setCcy(c)}
            >{c}</button>
          ))}
        </div>
        {tab==="ensemble-compare" && (
          <div style={{ display:"flex", gap:6 }}>
            <input
              style={{ padding:"4px 6px", width:70 }}
              value={expiry}
              onChange={e=>setExpiry(e.target.value)}
              placeholder="Expiry"
            />
            <input
              style={{ padding:"4px 6px", width:70 }}
              value={tenor}
              onChange={e=>setTenor(e.target.value)}
              placeholder="Tenor"
            />
          </div>
        )}
      </div>
      {tab === "richness" && <RichnessTabs currency={ccy} />}
      {tab === "basis" && <BasisPanel ccy={ccy} />}
      {tab === "cms" && <CMSPanel ccy={ccy} />}
      {tab === "diagnostics" && <DiagnosticsScorecards />}
      {tab === "ensemble" && <EnsemblePanel />}
      {tab === "ensemble-compare" && <EnsembleComparePanel ccy={ccy} expiry={expiry} tenor={tenor} />}
    </div>
  );
};