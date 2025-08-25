import React from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardActions,
  CardContent,
  CardHeader,
  Chip,
  Divider,
  Stack,
  Tooltip,
  Typography,
} from "@mui/material";
import { BarChart } from "@mui/x-charts/BarChart";
import { Gauge } from "@mui/x-charts/Gauge";
import InfoOutlinedIcon from "@mui/icons-material/InfoOutlined";
import ContentCopyIcon from "@mui/icons-material/ContentCopy";
import { BasisRow, fmtZ, parseInputs } from "../../../lib/basis";

type Props = {
  row: BasisRow;
  onCopyTalk?: (text: string) => void;
};

export const EventPremiumCard: React.FC<Props> = ({ row, onCopyTalk }) => {
  const bg = row.replicated_vol ?? 0;
  const imp = row.swaption_vol;
  const premium = row.basis_bp;
  const z = row.zscore ?? null;
  const inp = parseInputs<{ expiry_years?: number; event_variance?: number; sigma_bg?: number }>(row);

  const actionText =
    premium > 0
      ? `Sell event premium (${fmtZ(z)})`
      : `Own the date / buy premium (${fmtZ(z)})`;

  const talk = `${row.ccy} ${row.expiry}x${row.tenor} at ${imp.toFixed(
    1
  )} nvol; background ~${bg.toFixed(1)} → event premium ${premium >= 0 ? "+" : ""}${premium.toFixed(
    2
  )} nvol (${fmtZ(z)}). Structure around the date if you don’t need the event.`;

  return (
    <Card variant="outlined" sx={{ width: 520 }}>
      <CardHeader
        title={`${row.ccy} ${row.expiry}x${row.tenor} — Event Premium`}
        subheader={`Quality: ${row.quality_flag ?? "n/a"} • ${new Date(row.ts).toLocaleTimeString()}`}
        action={<Chip size="small" color="default" label="Event" />}
      />
      <CardContent>
        <Stack direction="row" spacing={2} alignItems="center">
          <Box sx={{ flex: 1 }}>
            <BarChart
              height={180}
              series={[
                { data: [imp], label: "Implied (σ_imp)", color: "#60a5fa" },
                { data: [bg], label: "Background (σ_bg)", color: "#34d399" },
              ]}
              xAxis={[{ data: ["Vol"], scaleType: "band" }]}
              margin={{ left: 40, right: 10, top: 10, bottom: 10 }}
              yAxis={[{ label: "nvol" }]}
            />
          </Box>
          <Box sx={{ width: 180, display: "flex", flexDirection: "column", alignItems: "center", gap: 1 }}>
            <Gauge
              width={160}
              height={120}
              value={Math.max(-3, Math.min(3, z ?? 0)) + 3} // shift to 0..6
              valueMin={0}
              valueMax={6}
              startAngle={-110}
              endAngle={110}
              text={({ value }) => `${fmtZ((value as number) - 3)}`}
            />
            <Chip
              color={premium >= 0 ? "warning" : "success"}
              label={`Premium: ${premium >= 0 ? "+" : ""}${premium.toFixed(2)} nvol`}
              variant="outlined"
              sx={{ fontWeight: 700 }}
            />
            <Tooltip title="σ_imp^2·T = σ_bg^2·T + ΣV_event (variance additivity)">
              <Stack direction="row" spacing={0.5} alignItems="center">
                <InfoOutlinedIcon fontSize="small" />
                <Typography variant="caption">Event variance: {inp?.event_variance ?? "n/a"}</Typography>
              </Stack>
            </Tooltip>
          </Box>
        </Stack>
        {row.quality_flag === "invalid" && (
          <Alert sx={{ mt: 1 }} severity="warning">
            Background variance clipped (event variance >= implied variance). Treat as fully event-driven.
          </Alert>
        )}
      </CardContent>
      <Divider />
      <CardActions sx={{ justifyContent: "space-between" }}>
        <Stack direction="row" spacing={1}>
          <Chip label={`Implied: ${imp.toFixed(1)} nvol`} />
          <Chip label={`Background: ${bg.toFixed(1)} nvol`} />
          <Chip label={`Z: ${fmtZ(z)}`} />
        </Stack>
        <Stack direction="row" spacing={1}>
          <Button
            variant="contained"
            color={premium > 0 ? "warning" : "success"}
            onClick={() => onCopyTalk?.(actionText)}
          >
            {actionText}
          </Button>
          <Tooltip title="Copy talk track">
            <Button
              variant="outlined"
              startIcon={<ContentCopyIcon />}
              onClick={() => navigator.clipboard.writeText(talk)}
            >
              Copy
            </Button>
          </Tooltip>
        </Stack>
      </CardActions>
    </Card>
  );
};