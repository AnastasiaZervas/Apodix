// How each receipt field is shown and edited.

export type FieldKind = "text" | "money" | "date" | "time" | "choice";

export const FIELDS: { key: string; label: string; kind: FieldKind; choices?: string[] }[] = [
  { key: "merchant_name", label: "Κατάστημα", kind: "text" },
  { key: "merchant_vat_id", label: "ΑΦΜ", kind: "text" },
  { key: "issue_date", label: "Ημερομηνία", kind: "date" },
  { key: "issue_time", label: "Ώρα", kind: "time" },
  { key: "total", label: "Σύνολο (€)", kind: "money" },
  { key: "net_total", label: "Καθαρό (€)", kind: "money" },
  { key: "vat_total", label: "ΦΠΑ (€)", kind: "money" },
  { key: "payment_method", label: "Πληρωμή", kind: "choice", choices: ["card", "cash", "other"] },
  { key: "mydata_mark", label: "ΜΑΡΚ", kind: "text" },
];

export const PAYMENT_LABELS: Record<string, string> = { card: "Κάρτα", cash: "Μετρητά", other: "Άλλο" };

export const APPROVE_THRESHOLD = 0.75; // app.pipeline.confidence.Weights.approve_threshold

/** Text in an input -> the value the API expects (null clears the field). */
export function parse(kind: FieldKind, text: string): unknown {
  const t = text.trim();
  if (!t) return null;
  if (kind === "money") {
    const n = Number(t.replace(/\s/g, "").replace(/\.(?=\d{3}(\D|$))/g, "").replace(",", "."));
    return Number.isFinite(n) ? Math.round(n * 100) / 100 : t; // a non-number goes through and the API says 422
  }
  return t;
}

export function show(kind: FieldKind, value: unknown): string {
  if (value === null || value === undefined) return "";
  if (kind === "money" && typeof value === "number") return value.toFixed(2).replace(".", ",");
  return String(value);
}
