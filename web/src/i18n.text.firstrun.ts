// Part of the page's text (i18n.text.ts): the first run (requires/firstrun): models still downloading, files a scan skipped,
// the species reference waiting for the disclosure.
import type { Msg } from "./i18n";

export const FIRSTRUN = {
  "first.downloading": ["正在下载识别模型：{done} / {total} MB（{pct}%）{file}。下载完这里会自己继续，不用刷新。",
    "Downloading the identification models: {done} / {total} MB ({pct}%){file}. This page carries on by itself when it is done."],
  "first.downloading_file": [" · {f}", " · {f}"],
  "first.not_downloaded": ["识别模型还没下载（{names}，{total} MB）。", "The identification models are not downloaded yet ({names}, {total} MB). "],
  "first.not_downloaded_after": ["下载完这里会自己继续，不用刷新。", " This page carries on by itself once they are here."],
  "first.badge_downloading": ["模型下载中…", "Downloading models…"],
  "first.badge_missing": ["等待模型下载", "Waiting for the models"],
  "first.badge_title": ["识别要等模型下载完；页面可以照常使用，这时开始的扫描会排队", "Identification waits for the model download; the page works as usual and scans started now wait in the queue"],
  "first.skipped": ["有些文件没有扫描：{note}", "Some files were not scanned: {note}"],
  "first.ref_undisclosed": ["确认上面的联网说明后才会去取", "Fetched once you have read the note above about going online"],
} as const satisfies Record<string, readonly [Msg, Msg]>;
