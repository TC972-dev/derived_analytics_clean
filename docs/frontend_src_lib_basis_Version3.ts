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
    c
