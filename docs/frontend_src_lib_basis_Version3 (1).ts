export type BasisType = "event_premium" | "calendar_forward";

export interface BasisRow {
  id?: number;
  ts: string;
  ccy: "EUR" | "GBP" | "USD";
  expiry: string;      // for calendar_forward, this is the long expiry
  tenor: string;       // e.g., "10Y"
  basis_type: BasisType;
  swaption_vol: number;
  replicated_vol?: number | null;   // background (event) or forward (calendar)
  basis_bp: number;                 // nvol difference
  zscore?: number | null;
  inputs_json: string;
  quality_flag?: "ok" | "sparse" | "invalid" | null;
}

export async function getEventPremium(params: {
  ccy: "EUR" | "GBP" | "USD";
  expiry: string;
  tenor: string;
  event_variance: number; // nvol^2·years
}): Promise<BasisRow> {
  const q = new URLSearchParams({
    ccy: params.ccy,
    expiry: params.expiry,
    tenor: params.tenor,
    event_variance: String(params.event_variance),
  });
  const res = await fetch(`/api/basis/event_premium?${q.toString()}`);
  if (!res.ok) throw new Error(`event_premium HTTP ${res.status}`);
  return (await res.json()) as BasisRow;
}

export async function getCalendarForward(params: {
  ccy: "EUR" | "GBP" | "USD";
  tenor: string;
  short: string;
  long: string;
  realized_fwd?: number;
}): Promise<BasisRow> {
  const q = new URLSearchParams({
    ccy: params.ccy,
    tenor: params.tenor,
    short: params.short,
    long: params.long,
  });
  if (params.realized_fwd !== undefined) q.set("realized_fwd", String(params.realized_fwd));
  const res = await fetch(`/api/basis/calendar_forward?${q.toString()}`);
  if (!res.ok) throw new Error(`calendar_forward HTTP ${res.status}`);
  return (await res.json()) as BasisRow;
}

export function parseInputs<T = any>(row: BasisRow): T {
  try {
    return JSON.parse(row.inputs_json) as T;
  } catch {
    return {} as T;
  }
}

export function fmtZ(z?: number | null): string {
  if (z === null || z === undefined) return "n/a";
  const sign = z >= 0 ? "+" : "";
  return `${sign}${z.toFixed(1)}σ`;
}

export function parseExpiryYears(exp: string): number {
  const e = exp.trim().toUpperCase();
  if (e.endsWith("M")) return parseInt(e.slice(0, -1), 10) / 12;
  if (e.endsWith("Y")) return parseFloat(e.slice(0, -1));
  return NaN;
}