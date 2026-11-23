// 整理到文件夹: the good photos of several scans (two days, several cards) copied by species into one folder. A bird is
// taken when it has enough good photos; the table by bird comes first, the copy only after the confirmation.
import { useEffect, useRef, useState } from "react";
import { post } from "./api";
import type { Scan } from "./types";
import { t } from "./i18n";

interface Row { name: string | null; shot: number; good: number; bytes: number; take: boolean }
interface Answer { files: number; bytes: number; folders: number; there: number; skipped: Record<string, number>; conflicts: string[]; copied?: number; species: Row[] }
const DEST = "birdcm.copy_dest";            // shared with the export dialog
const gb = (b: number) => (b / 1e9).toFixed(1);

export default function CollectDialog({ scans, onClose }: { scans: Scan[]; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { ref.current?.showModal(); }, []);
  const [sel, setSel] = useState<Set<number>>(new Set());
  const [minStars, setMinStars] = useState(1);
  const [minPhotos, setMinPhotos] = useState(5);
  const [dest, setDest] = useState(() => { try { return localStorage.getItem(DEST) ?? ""; } catch { return ""; } });
  const [plan, setPlan] = useState<Answer | null>(null);
  const [done, setDone] = useState<Answer | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const key = [...sel].join(",") + `|${minStars}|${minPhotos}|${dest}`;
  useEffect(() => { setPlan(null); setDone(null); }, [key]);
  const body = () => ({ scans: [...sel], min_stars: minStars, min_photos: minPhotos, dest: dest.trim() });
  const ask = async (dry: boolean) => {
    setErr(""); setBusy(true);
    try {
      const r = await post<Answer>("/api/collect", { ...body(), dry });
      try { localStorage.setItem(DEST, dest.trim()); } catch { /* private window */ }
      if (dry) { setPlan(r); setDone(null); } else { setDone(r); setPlan(null); }
    } catch (e) { setErr(String((e as Error).message)); }
    setBusy(false);
  };
  const pick = async () => {
    setErr("");
    try { const r = await post<{ folder: string | null }>("/api/pick-folder"); if (r.folder) setDest(r.folder); } catch (e) { setErr(String((e as Error).message)); }
  };
  const tail = (r: Answer) => (Object.keys(r.skipped).length ? t("export.skipped", { why: Object.entries(r.skipped).map(([why, n]) => t("export.skip_item", { n, why })).join(t("export.skip_sep")) }) : "")
    + (r.conflicts.length ? t("export.copy_conflicts", { list: r.conflicts.join(t("export.skip_sep")) }) : "");
  const shown = plan ?? done;
  const taken = shown?.species.filter((r) => r.take) ?? [];
  const left = shown?.species.filter((r) => !r.take && r.good > 0) ?? [];
  return (
    <dialog ref={ref} onClose={onClose} aria-labelledby="co-title" style={{ maxWidth: 760 }}>
      <div className="dlg-head"><h3 id="co-title">{t("collect.title")}</h3><button className="btn" onClick={() => ref.current?.close()}>{t("viewer.close")}</button></div>
      <div className="dlg-body export">
        <p className="hint">{t("collect.hint")}</p>
        <fieldset className="exp-species">
          <legend>{t("collect.which_scans")}</legend>
          <ul className="exp-sp-list" style={{ columns: 1 }}>
            {scans.map((s) => (
              <li key={s.id}><label><input type="checkbox" checked={sel.has(s.id)} onChange={(e) => { const n = new Set(sel); if (e.target.checked) n.add(s.id); else n.delete(s.id); setSel(n); }} />
                {t("collect.scan_row", { folder: s.folder, n: s.counts.total })}</label></li>
            ))}
          </ul>
        </fieldset>
        <div className="row" style={{ margin: "10px 0" }}>
          <label>{t("collect.good_is")} <select value={minStars} onChange={(e) => setMinStars(Number(e.target.value))}>
            {[1, 2, 3].map((n) => <option key={n} value={n}>{t("collect.stars_n", { n })}</option>)}</select></label>
          <label>{t("collect.at_least")} <input className="eb-n" type="number" min={1} aria-label={t("export.min_n")} value={minPhotos} onChange={(e) => setMinPhotos(Math.max(1, Number(e.target.value) || 1))} /> {t("collect.per_bird")}</label>
        </div>
        <div className="row">
          <input className="map-search" style={{ flex: 1 }} aria-label={t("export.copy_dest")} placeholder={t("export.copy_dest")} value={dest} onChange={(e) => setDest(e.target.value)} />
          <button className="btn" disabled={busy} onClick={pick}>{t("export.copy_pick")}</button>
          <button className="btn" disabled={busy || !sel.size || !dest.trim()} onClick={() => ask(true)}>{t("collect.count")}</button>
        </div>
        {busy && <p className="hint">{plan ? t("export.copying") : t("export.busy")}</p>}
        {err && <p className="error-text" role="alert">{err}</p>}
        {shown && (
          <>
            <p className="exp-summary" role="status"><b>{done
              ? t("export.copy_done", { copied: done.copied ?? 0, there: done.there }) + tail(done)
              : t("export.copy_confirm", { files: shown.files, gb: gb(shown.bytes), dest: dest.trim(), folders: shown.folders, there: shown.there }) + tail(shown)}</b></p>
            {plan && plan.files > 0 && (
              <div className="row">
                <button className="btn primary" disabled={busy} onClick={() => ask(false)}>{t("export.copy_n", { n: plan.files })}</button>
              </div>
            )}
            <table className="eb-table"><thead><tr><th>{t("collect.th_bird")}</th><th>{t("collect.th_shot")}</th><th>{t("collect.th_good")}</th><th>{t("collect.th_gb")}</th></tr></thead><tbody>
              {taken.map((r) => <tr key={r.name}><td>{r.name}</td><td>{r.shot}</td><td>{r.good}</td><td>{gb(r.bytes)}</td></tr>)}
            </tbody></table>
            {left.length > 0 && <p className="hint">{t("collect.left", { n: left.length, photos: left.reduce((a, r) => a + r.good, 0) })}
              {left.map((r) => `${r.name ?? t("export.no_species")} ${r.good}`).join(t("export.skip_sep"))}</p>}
          </>
        )}
      </div>
    </dialog>
  );
}
