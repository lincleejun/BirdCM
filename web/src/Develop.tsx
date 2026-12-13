import { useEffect, useState } from "react";
import { get, post } from "./api";
import { t } from "./i18n";

type Status = { running: boolean; exit: number | null; log: string[] };

export const developAvailable = () => get<{ available: boolean }>("/api/develop").then((r) => r.available).catch(() => false);
const DEST_KEY = "developDest", CROP_KEY = "developCrop";
const CROPS = ["16:9", "3:2", "4:3", "4:5", "1:1", "auto", "none"] as const;   // 16:9 first: the default
export const developDest = () => localStorage.getItem(DEST_KEY) || "/Volumes/Media/bird-processed";
const developCrop = () => localStorage.getItem(CROP_KEY) || CROPS[0];
export const startDevelop = (scanId: number) =>
  post<{ started: boolean }>(`/api/scans/${scanId}/develop`, { dest: developDest(), crop: developCrop() });

/** Where the developed JPEGs go (by species, <dest>/<English name>/): shown, picked, remembered in this browser. */
export function DevelopDest() {
  const [dest, setDest] = useState(developDest);
  const [crop, setCrop] = useState(developCrop);
  const pick = async () => {
    const r = await post<{ folder: string | null }>("/api/pick-folder").catch(() => ({ folder: null }));
    if (r.folder) { localStorage.setItem(DEST_KEY, r.folder); setDest(r.folder); }
  };
  return (
    <span className="hint develop-dest" title={t("develop.dest_hint")}>
      {t("develop.dest")} <code>{dest}</code> <button type="button" className="btn slim link" onClick={pick}>{t("develop.pick")}</button>
      {" "}<label title={t("develop.crop_hint")}>{t("develop.crop")}{" "}
        <select value={crop} onChange={(e) => { localStorage.setItem(CROP_KEY, e.target.value); setCrop(e.target.value); }}>
          {CROPS.map((c) => <option key={c} value={c}>{t(`develop.crop_${c.replace(":", "x")}` as Parameters<typeof t>[0])}</option>)}
        </select>
      </label>
    </span>
  );
}

/** The configured develop script (DxO + Lightroom, say) for this scan's starred photos: a button, then its last log line. */
export default function Develop({ scanId }: { scanId: number }) {
  const [available, setAvailable] = useState(false);
  const [s, setS] = useState<Status | null>(null);
  const [err, setErr] = useState("");
  useEffect(() => { developAvailable().then(setAvailable); }, []);
  useEffect(() => {
    if (!available) return;
    let stop = false, timer = 0;
    const poll = () => get<Status>(`/api/scans/${scanId}/develop`).then((r) => {
      if (stop) return;
      setS(r);
      if (r.running) timer = window.setTimeout(poll, 3000);
    }).catch(() => {});
    poll();
    return () => { stop = true; clearTimeout(timer); };
  }, [available, scanId, s?.running]);
  if (!available) return null;
  const log = s?.log ?? [];
  const last = log[log.length - 1] ?? "";   // the script's own words; it ends with where the JPEGs are, or why it stopped
  const go = async () => {
    setErr("");
    try { await startDevelop(scanId); setS({ running: true, exit: null, log: [] }); } catch (e) { setErr(String((e as Error).message)); }
  };
  const cancel = async () => {
    try { await post(`/api/scans/${scanId}/develop/stop`, {}); setS(await get<Status>(`/api/scans/${scanId}/develop`)); } catch (e) { setErr(String((e as Error).message)); }
  };
  return (
    <>
      <DevelopDest />
      <button className="btn slim" disabled={s?.running} onClick={go} title={t("develop.hint")}>{s?.running ? t("develop.running") : t("develop.start")}</button>
      {s?.running && <button className="btn slim" onClick={cancel}>{t("develop.cancel")}</button>}
      {(last || err) && <span className={`hint${s?.exit || err ? " error" : ""}`} role="status" title={s?.log.join("\n")}
        style={{ maxWidth: "28ch", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", direction: "rtl" }}>{err || last}</span>}
    </>
  );
}
