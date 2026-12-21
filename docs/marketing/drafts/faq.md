# FAQ 草稿 / FAQ draft

给陌生人问的问题准备的答案。中英两份，内容相同。数字和事实以 `acd29ec`（`impl`）为准，出处写在括号里。
发布前要按当时的版本再核一遍：v0.0.2 只有中文界面、没有 XMP 导出；下面按 v0.1.0 写，v0.1.0 之前的差别单独注明。

---

## 中文

**真的离线吗？**
识别、打星、分组都在你的 Mac 上算，照片、路径和你输入的文字从不上传（README「联网」一节）。
第一次使用时必须下载一次约 0.8 GB 模型（从 GitHub Releases，逐个做 sha256 校验）。另外几处会联网，都能关：打开地图时加载 OpenStreetMap 图块；
显示地名时向 Nominatim 发送取整到约 1 km 的坐标；物种页的维基百科简介只发送条目名；检查更新默认关闭。
模型下好以后，断网也能扫描和认种。

**支持哪些相机？**
现在是索尼 ARW、佳能 CR3 / CR2、尼康 NEF、富士 RAF、松下 RW2、奥林巴斯 ORF、DNG、JPG。作者主要用索尼；其他品牌只用公开样片验证过，松下、奥林巴斯不读对焦点，尼康单反取景器对焦没有对焦点。
如果你用别的品牌，愿意给几张样片（一组连拍就够），请开一个 issue。
在 Lightroom 里转出的 DNG 可以用，但比 ARW 慢（DNG 没有内嵌大图时要去马赛克，`docs/perf.md` 第 38 行：3.22 张/秒）。

**我的 Mac 能用吗？**
需要 Apple Silicon（M 系列）和 macOS 15 或更高。Intel Mac 和 Windows 不支持。
速度只在 M4 Max（64 GB）上量过：Sony 3300 万像素 ARW 300 张实测每秒 4.29 张，按这个速度 1,947 张约 7.6 分钟（整批没单独计时），峰值内存约 4.5 GB（`docs/perf.md` 第 37、40 行）。
更小的 Mac 和 6000 万像素的文件还没有量过。

**为什么 macOS 不让我打开？**
安装包没有经过 Apple 公证：公证需要每年付费的开发者账号，作者还没有。macOS 会拦下第一次打开。
处理方法：把 观羽.app 拖进「应用程序」，打开一次，到 系统设置 → 隐私与安全性 → 点「仍要打开」；
或者在终端运行 `xattr -dr com.apple.quarantine /Applications/观羽.app`。
这一步意味着你在信任一个没有经过 Apple 检查的程序。代码全部公开，安装包由 GitHub Actions 从公开的代码构建（`docs/release.md`），附 sha256。
如果你不想这样做，可以等公证版本，或从源码运行。

**iPhone 版怎么装？**
是一个没有签名的 ipa，需要用 AltStore 或 Sideloadly 以你自己的 Apple ID 签名后装。它只做单张识别，不做批量选片。

**它会改我的原片吗？**
不会。扫描只读。v0.1.0 起，只有你在导出框里点了「写 XMP 边车」并确认，才会在每张 ARW 旁边写同名 `.xmp`（星级、鸟种关键字），可以撤回。
「按鸟种复制」只复制、不移动，目标里已有的文件不覆盖。

**认种准吗？**
在 1,046 张带坐标的 iNaturalist 鸟类照片上，发布版第一名对 89.1%（把清单里一个拼写变体算对后 91.4%），前五名 94.7%（同样算上那个变体是 97.0%）（`docs/eval.md` 第 29、31 行）。
这批照片也被用来定过阈值，没有另外的盲测集（`docs/eval.md` 第 106 行），所以真实照片上的数字可能更低。
很远、很小的鸟会认错近似种，比如远处的加州凤头燕鸥被认成皇家燕鸥（`docs/eval.md` 第 80–94 行）。可以手动改。

**星级能替我挑片吗？**
不能完全替。星级是初筛：先去掉没鸟、太糊的，按连拍组和鸟种分配星。
作者拿自己两次拍摄的实际留片对比过，同一组连拍里挑哪一张仍然接近随机（`docs/stars.md` 第 237 行）。
用键盘 0–3 改星，X 淘汰；手动星级在重新扫描后仍然保留。

**为什么有些不是鸟的照片也被当成鸟？**
「框里有没有清楚的鸟」的判断现在随公开版发布了。旧的公开版没有它时，525 张兽类照片里有 24.6% 被当成鸟留下，作者本机的完整版是 5.1%（`docs/eval.md` 第五轮）；新的公开版还没测。
当地稀有度表也发布了（只用 GBIF 上 CC0 / CC BY 的记录）。还没发布的是美学模型头，所以星级里少了美学分。

**免费吗？能用于商业工作吗？**
免费，代码是 MIT。但模型各有许可（见 `NOTICE.md`）：眼/喙和飞行两个模型头**仅限非商业用途**；
地理模型（BirdNET）有两份互相冲突的说法（Apache-2.0 和 CC BY-NC-SA 4.0），作者还没有定论。
所以现在不能说「任何用途都免费」。如果你靠拍照收入，请先读 `NOTICE.md` 再决定；作者不提供法律意见。

**和慧眼选鸟 / Lightroom 的 AI 选片 / Narrative Select 有什么不同？**
见 `docs/marketing/comparison.md`。简单说：观羽是鸟专用的，认种并按地点和季节修正，有鸟种清单和 eBird 导出，开源、全在本机；
它目前相机支持少、没有公证，而且挑片本身不比别的工具强。

**谁在做？**
一个在旧金山南湾拍鸟的人，给自己做的。没有公司，没有收费计划。问题和建议请开 GitHub issue。

---

## English

**Is it really offline?**
Detection, species ID, star rating and burst grouping run on your Mac. Photos, paths and anything you type are never uploaded (README, "联网" section).
First use needs a one-time model download of about 0.8 GB from GitHub Releases (sha256-checked). A few other things use the network, and each can be turned off:
OpenStreetMap tiles when you open the map; place names from Nominatim, sent coordinates rounded to about 1 km; Wikipedia summaries on a species page (sends only the article title);
an update check that is off by default. After the models are downloaded, scanning and identification work with no network.

**Which cameras?**
Sony ARW, Canon CR3 / CR2, Nikon NEF, Fujifilm RAF, Panasonic RW2, Olympus ORF, DNG and JPG today. I use Sony; the other brands are checked on public sample files only, Panasonic / Olympus give no focus point and a Nikon DSLR focusing through the viewfinder records none.
If you shoot another brand and can share a few sample frames (one burst is enough), please open an issue.
DNGs exported from Lightroom work but are slower (no large embedded preview, so they are demosaiced: 3.22 photos/s, `docs/perf.md` line 38).

**Will it run on my Mac?**
Apple Silicon (M-series) and macOS 15 or later. No Intel Macs, no Windows.
Speed has only been measured on an M4 Max with 64 GB: 4.29 photos/s on a 300-frame run with 33 MP Sony ARW, so about 7.6 minutes for 1,947 photos at that rate (the whole batch was not timed), peak memory about 4.5 GB (`docs/perf.md` lines 37, 40).
Smaller Macs and 60 MP files have not been measured.

**Why does macOS block it?**
The app is not notarized by Apple; that needs a paid developer account, which I don't have yet. macOS blocks the first launch.
To open it: drag 观羽.app to Applications, open it once, then System Settings → Privacy & Security → "Open Anyway";
or run `xattr -dr com.apple.quarantine /Applications/观羽.app` in Terminal.
Doing this means trusting a program Apple has not checked. The code is public, the dmg is built from it by GitHub Actions (`docs/release.md`), and a sha256 file is published with it.
If you would rather not, wait for a notarized build or run from source.

**How do I install the iPhone app?**
It is an unsigned ipa: sign it with your own Apple ID through AltStore or Sideloadly. It identifies one photo at a time; it does not cull batches.

**Does it change my originals?**
No. Scanning only reads. From v0.1.0, only if you click "Write XMP sidecars" in the export dialog and confirm, it writes a `.xmp` with the same name next to each ARW (stars and species keywords), and you can undo it.
"Copy by species" copies, never moves, and never overwrites a file already in the destination.

**How accurate is the species ID?**
On 1,046 iNaturalist bird photos with their coordinates, the public build's first guess is right 89.1% of the time (91.4% after counting one spelling variant in the list as correct), and the right species is in the top five 94.7% of the time (97.0% with that variant) (`docs/eval.md` lines 29, 31).
Those photos were also used to set thresholds and there is no separate blind test (`docs/eval.md` line 106), so expect lower on your own photos.
Distant, small birds get confused with look-alikes; distant Elegant Terns read as Royal Terns, for example (`docs/eval.md` lines 80–94). You can correct a species by hand.

**Will the stars pick my keepers?**
Not on their own. Stars are a first pass: they drop frames with no bird or a blurred one, and spread stars across bursts and species.
I compared them with what I actually kept from two of my own shoots: which frame inside a burst gets the star is still close to random (`docs/stars.md` line 237).
Keys 0–3 set stars and X rejects; your own stars survive a rescan.

**Why are some non-bird photos kept as birds?**
The "is there a clear bird in the box" check now ships with the public build. Without it, the old public build kept 24.6% of 525 mammal photos as birds; the full build on my machine keeps 5.1% (`docs/eval.md`, round 5); the new public build has not been measured yet.
The local rarity table ships too (CC0 / CC BY GBIF records only). The aesthetic head is still unpublished, so the stars have no aesthetic score.

**Is it free? Can I use it for commercial work?**
It costs nothing and the code is MIT. The models have their own licences (`NOTICE.md`): the eye/beak and flight heads are **non-commercial use only**,
and the BirdNET geo model has two conflicting licence statements (Apache-2.0 and CC BY-NC-SA 4.0) that are not resolved.
So it is not "free for any use". If you earn money from your photos, read `NOTICE.md` first and decide for yourself; this is not legal advice.

**How is it different from SuperPicky, Lightroom's assisted culling or Narrative Select?**
See `docs/marketing/comparison.md`. In short: GuanYu is bird-specific, names the species corrected by place and season, keeps a life list and exports eBird files, is open source and runs entirely on your machine.
It supports few cameras today, is not notarized, and does not pick the best frame better than other tools.

**Who makes it?**
One bird photographer in the South Bay (San Francisco Bay Area), for their own shoots. No company, no paid plan. Please use GitHub issues for bugs and ideas.
