# Reddit r/macapps 草稿

**前提**：v0.1.0 已发布（英文界面）。
**规则**（Wayback 2026-08-23 的规则页，见 `../channels.md`）：开发者自我推广允许但「not more than once per developer in 30 days」；必须「ALWAYS disclose your relationship」；
要有本版「10pt LOCAL Karma」；开源的标题加「[OS]」。达不到信任要求的开发者只能发在每月的 megathread。版里有发帖模板，发之前照模板填。
所以：先在本版正常参与，攒够本版 karma；发之前重读一次规则页（这里读的是 8 月的存档）。
**注意**：用自己的话改写一遍，不要原样贴 AI 起草的文字。

---

**Title**:

> [OS] [Free] GuanYu – offline bird-photo culling for Apple Silicon (species ID, eye sharpness, eBird and Lightroom export)

**Body**:

> **Disclosure: I'm the developer.** It's a personal project; code is MIT, no paid plan, no account.
>
> **What it is**: a Mac app for bird photographers. You point it at a folder of RAW files from a shoot and, on your Mac, it finds the bird in each frame, names the species (11,172 species, reweighted by where and in which month you shot), checks eye and beak sharpness and whether the bird is in flight, groups bursts and gives 0–3 stars as a first pass. It keeps a life list, calendar and map, and exports eBird import files, CSV, and XMP sidecars for Lightroom.
>
> **How it runs**: a menu-bar app starts a local engine and opens the UI in your browser at 127.0.0.1. Photos and paths are never uploaded. The network is used for a one-time ~0.8 GB model download, map tiles, place names (coordinates rounded to ~1 km) and Wikipedia text on species pages. The model download is required once; the rest can be turned off, and the update check is off by default.
>
> **Speed** (my measurement, M4 Max 64 GB, 33 MP Sony ARW): 4.29 photos/s on a 300-frame run, so about 7.6 minutes for 1,947 photos at that rate. Not measured on smaller Macs yet; peak memory was about 4.5 GB.
>
> **Requirements and limits**
> - Apple Silicon, macOS 15 or later
> - Sony ARW, Canon CR3 / CR2, Nikon NEF, Fujifilm RAF, Panasonic RW2, Olympus ORF, DNG, JPG (non-Sony tested on public samples only)
> - **Not notarized** (no paid developer account yet). macOS blocks the first launch; open it from System Settings → Privacy & Security → Open Anyway. The dmg is built from the public repo by GitHub Actions and ships with a sha256.
> - Two model heads (eye/beak, flight) are non-commercial only; see NOTICE.md
> - Stars are a first pass. Choosing the single best frame in a burst is still up to you.
>
> **Download**: https://github.com/lincleejun/BirdCM/releases (official source; this is the only place I publish it)
>
> There's also an iPhone app that identifies one photo offline, distributed as an unsigned ipa for sideloading.
>
> Feedback welcome, especially on the first-run experience.

---

## 回复时用

- 「为什么不上 App Store / 为什么不公证？」→ 「No paid developer account yet. If people use it, notarization is the next thing I'll pay for.」（主人确认这个说法再用。）
- 「为什么是浏览器界面？」→ 「The engine is Python + PyTorch on MPS; the browser UI was the fastest way to build a good results grid. The iPhone app is native SwiftUI.」
- 「Intel / Windows？」→ 「No plans right now.」（主人确认。）
