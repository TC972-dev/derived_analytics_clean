import React from "react";
import { createRoot } from "react-dom/client";
import { DashboardTabs } from "./components/DashboardTabs";
import "./styles/heatmap.css";

const Root: React.FC = () => (
  <div style={{ padding: 16, fontFamily: "Inter, system-ui, Arial, sans-serif" }}>
    <h2>Broker Vol Analytics Demo</h2>
    <p style={{ color: "#475569" }}>
      Multi-module demo: Richness (ATM / Skew / Curvature), Basis, CMS Proxy — mock data only.
    </p>
    <DashboardTabs />
  </div>
);

createRoot(document.getElementById("root")!).render(<Root />);