# Reddit r/BirdPhotography 草稿

**前提**：v0.1.0 已发布（英文界面、XMP）。
**规则**（Wayback 2026-11-28 的侧栏，见 `../channels.md`）：只列了三条：原创照片、不人身攻击、发照片时尽量写出鸟种。没有列自我推广规则，但版里主要是照片，纯工具帖容易被当广告。
所以**先放一张自己的鸟片**（写清鸟种、地点、相机），工具放第二。发之前到版里看一眼置顶和侧栏有没有更新。
**形式**：图片帖（gallery）：第 1 张是成片，第 2 张是那次连拍在观羽里的结果截图。正文作为第一条评论或帖子正文。
**注意**：用自己的话改写一遍。多个版明确禁止 AI 生成的文字（r/opensource、r/photography），被看出来会被删。

---

**Title**:

> Elegant Tern, [地点], from a 1,9xx-frame morning. I wrote a free Mac tool to sort the bursts, here's what it got right and wrong

（地点、张数换成真实的。如果用别的鸟，选一只观羽认对了的。）

**Body**:

> Sony A7 IV + [镜头], [日期], [地点].
>
> I usually come home with 1,500–2,000 frames, and the slow part for me is the first pass: which frames have a bird, what species, is the eye sharp. So I wrote a Mac app that does that pass on my own machine (nothing is uploaded) and lets me start Lightroom with the obvious misses gone.
>
> What it does: finds the bird in each frame, names the species with the location and month taken into account (it knows what's likely around the Bay in [月份]), checks eye/beak sharpness and whether the bird is in flight, groups bursts, and gives 0–3 stars as a first pass. It keeps a life list and can write an eBird import file and XMP sidecars so the stars and species show up in Lightroom.
>
> What it gets wrong, honestly:
> - Distant small terns: it called some far-off Elegant Terns Royal Terns. On close birds it was fine. I fix those by hand.
> - Picking *the* frame inside a burst. When I compared its stars with what I actually kept, it was close to random at that. It's useful for throwing out empty and blurred frames and folding bursts; the final pick is still mine.
> - Reads Sony ARW, Canon CR3 / CR2, Nikon NEF, Fujifilm RAF, Panasonic RW2, Olympus ORF, DNG and JPG; I shoot Sony, so the other brands are tested on public sample files only.
> - Apple Silicon Macs, macOS 15+, and it isn't notarized yet, so macOS asks you to allow it the first time.
>
> It's free and open source: https://github.com/lincleejun/BirdCM
> If you shoot Canon or Nikon and could share one burst of sample files, I'd be grateful.

---

## 回复时用

- 「是不是广告？」→ 「No, it's a personal project, MIT code, no paid plan. I shot the photo; the tool is how I sorted the morning.」
- 「准不准？」→ 抄 `faq.md` 的 accuracy 一段，带上「iNaturalist photos, no blind test」。
- 「为什么 macOS 拦？」→ 抄 `faq.md` 的 Gatekeeper 一段。
- 不跟人争「哪个工具更好」。
