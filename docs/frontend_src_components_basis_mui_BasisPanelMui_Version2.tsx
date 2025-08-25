import React, { useEffect, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Container,
  FormControl,
  Grid2 as Grid,
  InputAdornment,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { CalendarForwardCard } from "./CalendarForwardCard";
import { EventPremiumCard } from "./EventPremiumCard";
import { BasisRow, getCalendarForward, getEventPremium } from "../../../lib/basis";

type Ccy = "EUR" | "GBP" | "USD";

export const BasisPanelMui: React.FC = () => {
  const [ccy, setCcy] = useState<Ccy>("EUR");
  const [tenor, setTenor] = useState("10Y");

  // Event Premium controls
  const [epExpiry, setEpExpiry] = useState("1M");
  const [eventVar, setEventVar] = useState<number>(40);

  // Calendar Forward controls
  const [calShort, setCalShort] = useState("3M");
  const [calLong, setCalLong] = useState("6M");
  const [realFwd, setRealFwd] = useState<number>(38.5);

  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [eventRow, setEventRow] = useState<BasisRow | null>(null);
  const [calRow, setCalRow] = useState<BasisRow | null>(null);

  async function load() {
    setLoading(true);
    setErr(null);
    try {
      const [ep, cf] = await Promise.all([
        getEventPremium({ ccy, expiry: epExpiry, tenor, event_variance: eventVar }),
        getCalendarForward({ ccy, tenor, short: calShort, long: calLong, realized_fwd: realFwd }),
      ]);
      setEventRow(ep);
      setCalRow(cf);
    } catch (e: any) {
      setErr(e.message ?? "Failed to load basis monitors");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ccy, tenor, epExpiry, eventVar, calShort, calLong, realFwd]);

  return (
    <Container maxWidth="lg" sx={{ p: 0 }}>
      <Paper variant="outlined" sx={{ p: 2, mb: 2 }}>
        <Stack direction="row" spacing={2} alignItems="center" flexWrap="wrap">
          <FormControl size="small" sx={{ minWidth: 100 }}>
            <InputLabel>CCY</InputLabel>
            <Select label="CCY" value={ccy} onChange={(e) => setCcy(e.target.value as Ccy)}>
              <MenuItem value="EUR">EUR</MenuItem>
              <MenuItem value="GBP">GBP</MenuItem>
              <MenuItem value="USD">USD</MenuItem>
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Tenor</InputLabel>
            <Select label="Tenor" value={tenor} onChange={(e) => setTenor(e.target.value)}>
              {["2Y", "5Y", "10Y", "30Y"].map((t) => (
                <MenuItem key={t} value={t}>
                  {t}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          <Box sx={{ flexGrow: 1 }} />

          <Typography variant="subtitle2" sx={{ color: "text.secondary" }}>
            Event Premium
          </Typography>
          <FormControl size="small" sx={{ minWidth: 110 }}>
            <InputLabel>Expiry</InputLabel>
            <Select label="Expiry" value={epExpiry} onChange={(e) => setEpExpiry(e.target.value)}>
              {["1M", "3M", "6M", "1Y"].map((x) => (
                <MenuItem key={x} value={x}>
                  {x}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <TextField
            size="small"
            label="Event Variance"
            type="number"
            value={eventVar}
            onChange={(e) => setEventVar(Number(e.target.value))}
            InputProps={{ endAdornment: <InputAdornment position="end">nvol²·yr</InputAdornment> }}
            sx={{ width: 180 }}
          />

          <Box sx={{ width: 16 }} />

          <Typography variant="subtitle2" sx={{ color: "text.secondary" }}>
            Calendar Forward
          </Typography>
          <FormControl size="small" sx={{ minWidth: 110 }}>
            <InputLabel>Short</InputLabel>
            <Select label="Short" value={calShort} onChange={(e) => setCalShort(e.target.value)}>
              {["1M", "3M", "6M"].map((x) => (
                <MenuItem key={x} value={x}>
                  {x}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 110 }}>
            <InputLabel>Long</InputLabel>
            <Select label="Long" value={calLong} onChange={(e) => setCalLong(e.target.value)}>
              {["3M", "6M", "1Y"].map((x) => (
                <MenuItem key={x} value={x}>
                  {x}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <TextField
            size="small"
            label="Realized fwd"
            type="number"
            value={realFwd}
            onChange={(e) => setRealFwd(Number(e.target.value))}
            InputProps={{ endAdornment: <InputAdornment position="end">nvol</InputAdornment> }}
            sx={{ width: 160 }}
          />

          <Button variant="contained" onClick={load} disabled={loading}>
            {loading ? "Loading…" : "Refresh"}
          </Button>
        </Stack>
      </Paper>

      {err && <Alert severity="error" sx={{ mb: 2 }}>{err}</Alert>}

      <Grid container spacing={2}>
        <Grid size={{ xs: 12, md: 6 }}>
          {eventRow && (
            <EventPremiumCard
              row={eventRow}
              onCopyTalk={(text) => navigator.clipboard.writeText(text)}
            />
          )}
        </Grid>
        <Grid size={{ xs: 12, md: 6 }}>
          {calRow && (
            <CalendarForwardCard
              row={calRow}
              tenor={tenor}
              onCopyTalk={(text) => navigator.clipboard.writeText(text)}
            />
          )}
        </Grid>
      </Grid>
    </Container>
  );
};