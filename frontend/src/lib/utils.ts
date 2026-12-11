import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export type DisplayCurrency = "INR" | "USD";

const INR_TO_USD_RATE = 84.0;

/**
 * Format monetary values in Indian Rupees (en-IN grouping: ₹1,00,000) by default.
 * Supports lakh / crore compact notation while preserving exact sign and accuracy.
 */
export function formatINR(value: number | null | undefined, maximumFractionDigits = 0): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "Insufficient data";
  }
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits,
  }).format(value);
}

export function formatINRCompact(value: number | null | undefined, shortUnits = false): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "Insufficient data";
  }
  const sign = value < 0 ? "-" : "";
  const abs = Math.abs(value);

  if (abs >= 1_00_00_000) {
    const crores = abs / 1_00_00_000;
    const formatted = Number.isInteger(crores) ? crores.toFixed(0) : crores.toFixed(2).replace(/\.00$/, "");
    return `${sign}₹${formatted} ${shortUnits ? "Cr" : "crore"}`;
  }
  if (abs >= 1_00_000) {
    const lakhs = abs / 1_00_000;
    const formatted = Number.isInteger(lakhs) ? lakhs.toFixed(0) : lakhs.toFixed(2).replace(/\.00$/, "");
    return `${sign}₹${formatted} ${shortUnits ? "L" : "lakh"}`;
  }
  return formatINR(value, 0);
}

export function formatCurrency(
  value: number | null | undefined,
  compact = false,
  currency: DisplayCurrency = "INR"
): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "Insufficient data";
  }
  if (currency === "USD") {
    const usdVal = value / INR_TO_USD_RATE;
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      notation: compact ? "compact" : "standard",
      maximumFractionDigits: compact ? 1 : 0,
    }).format(usdVal);
  }
  return compact ? formatINRCompact(value, true) : formatINR(value, 0);
}

export function formatNumber(value: number | null | undefined, decimals = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "—";
  }
  return new Intl.NumberFormat("en-IN", {
    maximumFractionDigits: decimals,
  }).format(value);
}
