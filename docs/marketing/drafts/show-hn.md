# Show HN 草稿

**前提**：v0.1.0 已发布（英文界面、XMP 边车）；README 第一屏换好；Releases 页有安装说明和截图。
**时间**：美国太平洋时间工作日早上 7–9 点发；发完两小时内守着回复（HN 规则要求作者在场，见 `../channels.md`）。
**链接**：标题链接指向 GitHub 仓库（不是下载包）。HN 要求能直接试用，不要求注册：满足。
**不要**：不要叫朋友去投票（HN 明令禁止，会被降权）；不要在正文里放下载直链以外的推广链接。

---

**Title**（80 字符内）:

> Show HN: GuanYu – cull bird photos on your Mac, with species ID by place and season

（备选：`Show HN: I built an offline bird-photo culler for my own burst shooting`）

**URL**: https://github.com/lincleejun/BirdCM

**Text**（作为第一条评论贴，Show HN 的正文也可以直接填）:

> I photograph birds around the south end of San Francisco Bay with a Sony A7 IV. A morning out is 1,500–2,000 burst frames. Before I open Lightroom I want to know which frames have a bird, what it is, whether the eye is sharp, and which frames belong to the same burst. I didn't want to upload 60 GB of RAW files to find that out, so I built a tool that does it on the Mac.
>
> What it does: finds the bird (OWLv2, int8), names it with the BioCLIP 2.5 image tower against 11,172 AviList species, reweights the candidates with the BirdNET+ geo model for where and in which month you shot, and runs two small heads on a BioCLIP layer for eye/beak visibility and flight. It groups bursts (≤ 2 s apart), gives 0–3 stars as a first pass, and keeps a life list, calendar and map. Exports: an eBird Record Format file, CSV/JSON, and XMP sidecars for Lightroom (stars and species keywords, written only after you confirm, undoable). The engine is Python on MPS; the UI is a local web page on 127.0.0.1 opened by a small menu-bar app.
>
> Numbers I measured (all in the repo, with how they were measured):
> - Species, first guess: 89.1% on 1,046 iNaturalist photos with their GPS; 91.4% if you count one spelling variant in the answer key as right; right species in the top five 94.7% (97.0% with that variant) (docs/eval.md). Those photos were also used to set thresholds, so there is no blind test yet.
> - Speed: 4.29 photos/s on a 300-frame run, M4 Max (64 GB), 33 MP Sony ARW; at that rate 1,947 photos take about 7.6 minutes (docs/perf.md). I haven't measured smaller Macs or 60 MP files.
>
> What it doesn't do well, or at all:
> - The stars. Against what I actually kept from two of my own shoots, picking the frame within a burst is still close to random. It's good at "no bird / blurred / which bursts matter", not at "this exact frame". Keys 0–3 fix it.
> - Sony ARW, Canon CR3 / CR2, Nikon NEF, Fujifilm RAF, Panasonic RW2, Olympus ORF, DNG and JPG; I've used it mostly on Sony, the other brands only on public sample files (no focus point for Panasonic / Olympus).
> - Apple Silicon and macOS 15+ only. Not notarized (no paid developer account), so Gatekeeper blocks the first launch; the release notes say how to open it.
> - The aesthetic-score model isn't published yet while I sort out its licence, so the public build's stars have no aesthetic score. The rarity table it ships uses only CC0 / CC BY GBIF records.
> - Code is MIT, but the eye/beak and flight heads are non-commercial (trained on CUB-200 and CC BY-NC photos), so it's not "free for any use".
>
> Network: a one-time ~0.8 GB model download from GitHub Releases (sha256-checked), map tiles when you open the map, place names with coordinates rounded to ~1 km, Wikipedia text on species pages. The model download is required once; the rest can be turned off; an update check exists and is off by default. Photos and paths are never sent.
>
> There's also an iPhone app for identifying one photo offline, as an unsigned ipa you'd sideload.
>
> I'd especially like to hear from people who shoot Canon or Nikon and could share a burst of sample files, and from anyone who culls bird or wildlife photos differently from how I do.

---

## 准备好回答的问题（HN 上大概率会问）

| 问题 | 答案要点 |
|---|---|
| 为什么不是原生 Swift 应用？ | 引擎要用 PyTorch / MPS 和现成模型；界面是本机网页，菜单栏应用只负责启动。iPhone 版是原生 SwiftUI + Core ML。 |
| 为什么不公证？ | 没有付费开发者账号（每年 99 美元）。代码公开、GitHub Actions 构建、附 sha256。公证计划见 plan.md。 |
| 和 Lightroom 的 AI 选片比？ | Lightroom 不认鸟种、不做 eBird；观羽不调色。观羽写 XMP，结果进 Lightroom。 |
| 模型从哪来 / 你训练了什么？ | BioCLIP 2.5（MIT）、OWLv2（Apache-2.0）、BirdNET geo（许可有冲突，见 NOTICE）；作者只训练了小的头（眼/喙、飞行、清楚的鸟、美学）。 |
| 0.8 GB 太大 | 是。BioCLIP 塔 0.63 GB（`docs/prd-desktop.md` 第 91 行）；更小的塔在本仓库里没有测过，不要承诺。 |
| 星级不准为什么还要做？ | 真正省时间的是去掉没鸟和糊片、按连拍和鸟种折叠；挑最后那张仍然要人看。 |
