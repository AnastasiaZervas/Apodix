// The Apodix API (backend/app/api/main.py), typed. Every call carries the bearer token.

export type FieldConfidence = { score: number; reasons: string[] };

export type Receipt = {
  id: string;
  created_at: string;
  status: "needs_review" | "approved";
  needs_review: boolean;
  review_fields: string[];
  warnings: string[];
  fields: Record<string, unknown> | null;
  read: Record<string, unknown> | null;
  confidence: Record<string, FieldConfidence>;
  error: string | null;
  timings: Record<string, number>;
};

export type ReceiptSummary = {
  id: string;
  created_at: string;
  status: Receipt["status"];
  merchant_name: string | null;
  issue_date: string | null;
  total: number | null;
};

export type Connection = { baseUrl: string; token: string };

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

// fetch has no timeout of its own: without one, an unreachable server leaves a spinner turning forever.
const TIMEOUT_S = 15;
const UPLOAD_TIMEOUT_S = 120; // reading one receipt takes 2–5 s; the first after a server start loads the OCR

async function call<T>(c: Connection, path: string, init: RequestInit = {}, timeoutS = TIMEOUT_S): Promise<T> {
  const abort = new AbortController();
  const timer = setTimeout(() => abort.abort(), timeoutS * 1000);
  let res: Response;
  try {
    res = await fetch(`${c.baseUrl.replace(/\/+$/, "")}${path}`, {
      ...init,
      signal: abort.signal,
      headers: { Authorization: `Bearer ${c.token}`, ...(init.headers ?? {}) },
    });
  } catch (e) {
    if (abort.signal.aborted) {
      throw new ApiError(0, `ο server δεν απάντησε σε ${timeoutS} s (WireGuard αναμμένο; σωστή διεύθυνση;)`);
    }
    throw e;
  } finally {
    clearTimeout(timer);
  }
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      // not JSON: keep the status text
    }
    throw new ApiError(res.status, detail);
  }
  return (res.status === 204 ? undefined : await res.json()) as T;
}

export const api = {
  health: (c: Connection) => call<{ status: string; pipeline: Record<string, unknown> }>(c, "/health"),

  upload(c: Connection, photoUri: string): Promise<Receipt> {
    const form = new FormData();
    // React Native's FormData takes a file as { uri, name, type }.
    form.append("photo", { uri: photoUri, name: "receipt.jpg", type: "image/jpeg" } as unknown as Blob);
    return call<Receipt>(c, "/v1/receipts", { method: "POST", body: form }, UPLOAD_TIMEOUT_S);
  },

  list: (c: Connection) => call<ReceiptSummary[]>(c, "/v1/receipts"),
  get: (c: Connection, id: string) => call<Receipt>(c, `/v1/receipts/${id}`),

  correct: (c: Connection, id: string, fields: Record<string, unknown>, approve = false) =>
    call<Receipt>(c, `/v1/receipts/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ fields, approve }),
    }),

  remove: (c: Connection, id: string) => call<void>(c, `/v1/receipts/${id}`, { method: "DELETE" }),

  // For <Image source={...}>: the photo needs the token too.
  photo: (c: Connection, id: string) => ({
    uri: `${c.baseUrl.replace(/\/+$/, "")}/v1/receipts/${id}/photo`,
    headers: { Authorization: `Bearer ${c.token}` },
  }),
};
