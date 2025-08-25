import React from "react";
import { Box, Container, Divider, Typography } from "@mui/material";
import { RichnessTabs } from "./components/RichnessTabs";
import { BasisPanelMui } from "./components/basis/mui/BasisPanelMui";

export const App: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 2 }}>
      <Typography variant="h5" fontWeight={700} gutterBottom>
        Broker Vol Richness Workbench
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Heatmap of richness by bucket • Tabs: ATM • Skew • Curvature
      </Typography>
      <RichnessTabs />
      <Divider sx={{ my: 2 }} />
      <Box>
        <Typography variant="h6" fontWeight={700} gutterBottom>
          Monitors (MUI X)
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: -0.5, mb: 1.5 }}>
          Event Premium and Calendar Forward with action cues and hedge ratios.
        </Typography>
        <BasisPanelMui />
      </Box>
    </Container>
  );
};