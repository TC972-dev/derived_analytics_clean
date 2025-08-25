import React, { useMemo } from "react";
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
} from "@mui/material";
import { BarChart } from "@mui/x-charts/BarChart";
import { Gauge } from "@mui/x-charts/Gauge";
import ContentCopyIcon from "@mui/icons-material/ContentCopy";
import { BasisRow, fmtZ, parseExpiryYears, parseInputs } from "../../../lib/basis";
import { sendTalkTrack } from "../../../lib/mcp";

type Props = {
  row: BasisRow; // calendar_forward row (keyed on long expiry)
  tenor: string;
};

export const CalendarForwardCard: React.FC<Props> = ({ row, tenor }) => {
  const impL = row.swaption_vol;
  const fwd = row.replicated_vol ?? 0;
  const z = row.zscore ?? null;
  const basis = row.basis_bp;
  const inp = parseInputs<{ short_expiry?: string; long_expiry?: string; sigma_S?: number; sigma_L?: number; realized_fwd?: number }>(row);

  const hedgeRatio = useMemo(() => {
    if (!inp?.sigma_S || !inp?.sigma_L || !inp?.short_expiry || !inp?.long_expiry) return null;
    const S = parseExpiryYears(inp.short_expiry);
    const L = parseExpiryYears(inp.long_expiry);
    if (!(S > 0 && L > 0)) return null;
    return (inp.sigma_S / inp.sigma_L) * Math.sqrt(L / S);
  }, [inp]);

  const actionText = basis > 0 ? `Sell forward (${fmtZ(z)})` : `Buy forward (${fmtZ(z)})`;
  const talk = `${row.ccy} ${inp.long_expiry ?? row.expiry}→${tenor} forward ~${fwd.toFixed(
    1
  )} nvol vs realized forecast ${(inp.realized_fwd ?? 0).toFixed(1)} → ${basis >= 0 ? "+" : ""}${basis.toFixed(
    2
  )} nvol (${fmtZ(z)}). Hedge ~ Long 1× ${inp.long_expiry ?? "L"} ${tenor} vs Short ${(hedgeRatio ?? 0).toFixed(
    2
  )}× ${inp.short_expiry ?? "S"} ${tenor} by vega.`;

  return (
    <Card variant="outlined" sx={{ width: 720 }}>
      <CardHeader
        title={`${row.ccy} ${row.expiry}x${tenor} — Calendar Forward`}
        subheader={`S→L: ${inp.short_expiry ?? "?"}→${inp.long_expiry ?? "?"} • Quality: ${row.quality_flag ?? "n/a"}`}
        action={<Chip size="small" color="primary" label="Carry/Roll" />}
      />
      <CardContent>
        <Stack direction="row" spacing={2} alignItems="stretch">
          <Box sx={{ flex: 1 }}>
            <BarChart
              height={200}
              series={[
                { data: [impL], label: `Long implied (${inp.long_expiry ?? "L"})`, color: "#60a5fa" },
                { data: [fwd], label: `Implied forward (${inp.short_expiry ?? "S"}→${inp.long_expiry ?? "L"})`, color: "#34d399" },
                ...(inp.realized_fwd !== undefined ? [{ data: [inp.realized_fwd], label: "Realized forecast", color: "#f59e0b" }] : []),
              ]}
              xAxis={[{ data: ["nvol"], scaleType: "band" }]}
              yAxis={[{ label: "nvol" }]}
              margin={{ left: 40, right: 10, top: 10, bottom: 10 }}
            />
          </Box>
          <Box sx={{ width: 260, display: "flex", flexDirection: "column", gap: 1, alignItems: "center", justifyContent: "center" }}>
            <Gauge
              width={200}
              height={140}
              value={Math.max(-3, Math.min(3, z ?? 0)) + 3}
              valueMin={0}
              valueMax={6}
              startAngle={-110}
              endAngle={110}
              text={({ value }) => `${fmtZ((value as number) - 3)}`}
            />
            <Stack direction="row" spacing={1}>
              <Chip label={`Basis: ${basis >= 0 ? "+" : ""}${basis.toFixed(2)} nvol`} color={basis >= 0 ? "warning" : "success"} variant="outlined" />
              {hedgeRatio !== null && <Chip label={`Hedge: 1 : ${hedgeRatio.toFixed(2)} vega (L:S)`} />}
            </Stack>
          </Box>
        </Stack>
        {row.quality_flag === "invalid" && (
          <Alert sx={{ mt: 1 }} severity="warning">
            Negative forward variance detected. Calendar no-arb pressure likely; expect re-centering (L too low or S too high).
          </Alert>
        )}
      </CardContent>
      <Divider />
      <CardActions sx={{ justifyContent: "space-between" }}>
        <Stack direction="row" spacing={1}>
          <Chip label={`Implied L: ${impL.toFixed(1)} nvol`} />
          <Chip label={`Forward: ${fwd.toFixed(1)} nvol`} />
          <Chip label={`Z: ${fmtZ(z)}`} />
        </Stack>
        <Stack direction="row" spacing={1}>
          <Button variant="contained" color={basis > 0 ? "warning" : "success"} onClick={() => sendTalkTrack(actionText, { row })}>
            {actionText}
          </Button>
          <Button
            variant="outlined"
            startIcon={<ContentCopyIcon />}
            onClick={() => sendTalkTrack(talk, { row })}
          >
            Copy
          </Button>
        </Stack>
      </CardActions>
    </Card>
  );
};