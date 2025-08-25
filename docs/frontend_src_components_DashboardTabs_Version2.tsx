import React, { useState } from "react";
import { RichnessTabs } from "./RichnessTabs";
import { BasisPanel } from "./BasisPanel";
import { CMSPanel } from "./CMSPanel";

type TabKey = "richness" | "basis" | "cms";

export const DashboardTabs: React.FC = () => {
  const [tab, setTab] = useState<TabKey>("richness");
  const [ccy, setCcy] = useState<"EUR"|"GBP"|"USD">("EUR");

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
        {(["richness","basis","cms"] as TabKey[]).map(t => (
          <button
            key={t}
            className="tab"
            style={{ background: tab === t ? "#e2e8f0" : "#f8fafc" }}
            onClick={() => setTab(t)}
          >
            {t === "richness" ? "Richness" : t === "basis" ? "Basis" : "CMS Proxy"}
          </button>
        ))}
        <div style={{ marginLeft: "auto", display: "flex", gap: 4 }}>
            {(["EUR","GBP","USD"] as const).map(c => (
              <button
                key={c}
                className="ccy"
                style={{ background: ccy === c ? "#e2e8f0" : "#f8fafc" }}
                onClick={() => setCcy(c)}
              >{c}</button>
            ))}
        </div>
      </div>
      {tab === "richness" && <RichnessTabs currency={ccy} />}
      {tab === "basis" && <BasisPanel ccy={ccy} />}
      {tab === "cms" && <CMSPanel ccy={ccy} />}
    </div>
  );
};