import { useEffect, useState } from "react";
import { acceptLanguage } from "./i18n";
import type { ModelStatus } from "./types";

let token: Promise<string> | null = null;

// Every request names the page's language: the engine answers its messages (errors, star reasons) in it.
const lang = (h: Record<string, string> = {}) => ({ ...h, "Accept-Language": acceptLanguage() });

function session(fresh = false): Promise<string> {
  if (fresh) token = null;
  // a failed fetch must not stick: the next call asks again
  token ??= fetch("/api/session").then((r) => r.json()).then((j) => j.token as string).catch((e) => { token = null; throw e; });
  return token;
}

// A write carries the session token. The engine makes a new one each start, so a 403 (page opened before a restart)
// fetches the token again and retries once.
async function withToken(make: (tok: string) => Promise<Response>): Promise<Response> {
  let r = await make(await session());
  if (r.status === 403) r = await make(await session(true));
  return r;
}

async function fail(r: Response): Promise<never> {
  const t = await r.text().catch(() => r.statusText);
  let msg = t;
  try { msg = JSON.parse(t)?.detail ?? t; } catch { /* plain text */ }
  throw Object.assign(new Error(msg || r.statusText), { status: r.status });       // status: e.g. 409 = reload first
}

async function send<T>(method: string, url: string, body?: unknown): Promise<T> {
  const r = await withToken((tok) => {
    const headers: Record<string, string> = { "X-BirdCM-Token": tok };
    if (body !== undefined) headers["Content-Type"] = "application/json";
    return fetch(url, { method, headers: lang(headers), body: body === undefined ? undefined : JSON.stringify(body) });
  });
  if (!r.ok) return fail(r);
  return r.json();
}

export async function get<T>(url: string): Promise<T> {
  const r = await fetch(url, { headers: lang() });
  if (!r.ok) return fail(r);
  return r.json();
}
export const post = <T,>(url: string, body?: unknown) => send<T>("POST", url, body);
export const put = <T,>(url: string, body?: unknown) => send<T>("PUT", url, body);
export const del = <T,>(url: string) => send<T>("DELETE", url);

export async function upload<T>(url: string, form: FormData): Promise<T> {
  const r = await withToken((tok) => fetch(url, { method: "POST", headers: lang({ "X-BirdCM-Token": tok }), body: form }));
  if (!r.ok) return fail(r);
  return r.json();
}

// missing / downloading: the model files are not here yet (first run): not an error, the page waits for them
export interface EngineState { engine: "loading" | "ready" | "error" | "missing" | "downloading"; load_error: string | null; optional_missing?: ModelStatus["optional_missing"] }

/** The models load in the background after every start: polled every second until ready, then now and then (a restart
 *  of the engine shows up again as loading). */
export function useEngine(): EngineState | null {
  const [s, setS] = useState<EngineState | null>(null);
  useEffect(() => {
    let t = 0, live = true;
    const load = () => get<EngineState>("/api/models").catch(() => null).then((x) => {
      if (!live) return;
      if (x) setS({ engine: x.engine, load_error: x.load_error, optional_missing: x.optional_missing });
      t = window.setTimeout(load, x?.engine === "ready" ? 15000 : 1000);
    });
    load();
    return () => { live = false; clearTimeout(t); };
  }, []);
  return s;
}

/** A POST whose answer is text (a file to save), with the same token handling. */
export async function postText(url: string, body: unknown): Promise<string> {
  const r = await withToken((tok) => fetch(url, { method: "POST", headers: lang({ "X-BirdCM-Token": tok, "Content-Type": "application/json" }), body: JSON.stringify(body) }));
  if (!r.ok) return fail(r);
  return r.text();
}
