# 观羽 · BirdCM

**拍了一千张鸟，帮你挑出值得留的那些，并告诉你拍到的是什么鸟。全程在你自己的 Mac 上完成，照片不上传。**

**Shot a thousand bird photos? GuanYu picks the ones worth keeping and tells you which birds you got, on your own Mac. Your photos are never uploaded.**

![观羽 BirdCM](docs/promo/promo.gif)

- 选一个文件夹，它找出每张照片里的鸟，认出鸟种（全球 11,000 多种，按拍摄地点和季节修正）。
- 它给每张打 0–3 星或「淘汰」，并用一句话说明理由。你可以随时改，你改的星级永远优先。
- 连拍里差不多的帧，它通常只给最好的一两张星。相机里打过星的照片一定保留。
- 星级和鸟名可以写给 Lightroom（XMP 边车），也可以导出 eBird 文件。原片不改动。

**[下载 Mac 版和 iPhone 版（GitHub Releases）](https://github.com/lincleejun/BirdCM/releases)** · Apple Silicon Mac，macOS 15 或更高 · 免费，开源

[English](#english) · [星级是什么意思](docs/stars-guide.md) · [联网与隐私](#联网与隐私)

<sub>高清视频：[promo.mp4](docs/promo/promo.mp4)</sub>

---

## 能做什么

**Mac 版**（在本机运行，界面在浏览器里打开）：一次拍了上千张，帮你筛片。

- 找鸟、认种（全球 11,000+ 种，按拍摄地点和季节修正）。看眼睛和嘴是否清晰、是不是在飞、头部锐度，然后打星。认不准时只报到属。
- 星级怎么来的，见 [星级是什么意思](docs/stars-guide.md)。
- 留片比例可以选：宽松 30%、标准 25%（默认）、严格 20%、更严 10%，或自己填。改了立刻重算，不用重扫。
- 手动设星：结果页按数字键 0–3 设星，X 淘汰，U 撤回到算出来的星级。手动的星级优先，重新扫描后仍然保留。
- 相机里打过星的照片（文件里的 Rating）至少保留 1 星。
- 鸟身上大面积过曝或死黑时，星级略降，不会给 3 星。
- 看大图：点一下或按 Z 在「适应窗口」和 100% 之间切换，滚轮缩放，拖动，E 跳到眼睛。
- 并排对比：按 C 和同一连拍组的相邻一张对比，两边一起缩放。
- 多选：Command（或 Ctrl）加点击多选，Shift 加点击选一段，然后一次设星或改鸟种。
- 改正鸟种：认错了可以搜中文名、英文名或学名改正。改正按文件记住，重新扫描后仍然有效。
- 单张识别：顶部「认一张」（这是什么鸟），选一张照片或拖进来，在本机识别，结果记进历史。支持 RAW（ARW、CR3、CR2、NEF、RAF、RW2、ORF、DNG）、JPG、PNG。
- 连拍取一致结果；IUCN 受威胁等级；当地稀有度（按 GBIF 里 CC0 / CC BY 的观察记录，见下方许可）。
- 鸟种清单、统计、日历、地图。
- 导出 CSV / JSON、[eBird 文件](docs/ebird.md)。导出时可以只导出有星的照片。
- 给 Lightroom 的 XMP 边车（星级、鸟种关键字）：只有你在导出框里点了「写 XMP 边车」，才在 RAW 旁写同名 `.xmp`，可撤回。不改原片。
- 按鸟种复制原片：导出框里把选中的原片（连同 `.xmp` 边车和 Lightroom 生成的 DNG）复制到「目标文件夹/鸟种英文名/」。只复制不移动，目标里已有的文件不覆盖。
- 整理到文件夹：首页把几次扫描（两天、几张卡）合在一起，只复制好片够数的鸟种（默认 1 星以上、同种至少 5 张）。先看按鸟种的统计表再确认。
- 记录备份：记录页「数据」里可以做完整备份或导出一段时间（`.birdcm` 文件，含原图，不加密）。导入前先预览，冲突时你选保留哪边。
- 出片（可选）：配置了出片脚本（环境变量 `BIRDCM_PIPELINE`，或 `~/Library/Application Support/BirdCM/pipeline`）时，结果页多一个「出片」按钮、首页多一个「扫描完自动出片」：把 1 星以上的照片交给这个脚本（比如 DxO 降噪 + Lightroom 调整 + 按鸟种导出），选成片目录和裁切比例；没有配置就不显示。

**iPhone 版**（iOS 17+）：单张照片离线识别。

- 拍照或从相册选图，识别鸟种并给出当地稀有度和 Bird Value（1–10 分，这只鸟在当地当月有多难得）。
- 记录、鸟种、统计、探索；维基百科简介与参考图（可在设置里关掉）。
- 统计页可以导出 eBird 文件。设置里「备份与恢复」可以导出和导入 `.birdcm` 备份。

名称统一两行显示：中文名在上，英文名 · *学名* 在下。

**界面语言**：简体中文或英文。网页默认跟随浏览器语言，顶部栏「English / 中文」可以切换；Mac 菜单栏和 iPhone 版跟随系统语言。星级理由和提示跟着界面语言。命令行（`birdcm …`）按 `LANG` 或 `BIRDCM_LANG=en|zh`。

## 支持的相机和文件

- 扫描文件夹时读 **索尼 ARW、佳能 CR3 / CR2、尼康 NEF、富士 RAF、松下 RW2、奥林巴斯 ORF、DNG、JPG**（`.arw` `.cr3` `.cr2` `.nef` `.raf` `.rw2` `.orf` `.dng` `.jpg` `.jpeg`）。别的文件会被跳过，扫描结果里会列出跳过了哪些类型。
- 主要在索尼 ARW 上用过。其他品牌的 RAW 用公开样片验证过解码和对焦点，没有大量实拍。
- 相机记录的对焦点读索尼、佳能、尼康、富士的 RAW；相机直出的 JPG 和转换出的 DNG 不读。手动对焦没有对焦点。
- 限制：松下、奥林巴斯只解码，不读对焦点；尼康单反用取景器对焦时文件里没有对焦点坐标，所以没有对焦点（实时取景和无反有）；尼康和富士的对焦点只做了部分验证（尼康竖拍、富士横拍没能完全区分方向）。没有对焦点时照样识别和打星，只是不用对焦点。

## 需要什么

- Apple Silicon 的 Mac（M1 或更新），macOS 15 或更高。不支持 Intel Mac。
- 磁盘空间约 2 GB：应用装好约 1.2 GB，第一次使用下载模型约 0.88 GB。还要留一些给缩略图和预览。
- 第一次下载模型需要联网。之后识别不需要网络。
- iPhone 版：iOS 17 或更高。

## 安装（Mac）

1. 到 [Releases](https://github.com/lincleejun/BirdCM/releases) 下载 `GuanYu-<版本>-arm64.dmg`。
2. 双击打开 dmg，把「观羽」拖进「应用程序」文件夹。
3. 双击打开观羽。
4. 如果 macOS 提示无法打开（安装包没有经过 Apple 公证时会这样）：
   1. 先关掉这个提示。
   2. 打开「系统设置」→「隐私与安全性」，往下滚到「安全性」。
   3. 那里会写观羽被拦下了，点「仍要打开」。这个按钮在你试着打开后大约一小时内有效。
   4. 按提示输入你的登录密码，确认打开。以后就可以正常双击打开。

   熟悉终端的话，也可以运行：`xattr -dr com.apple.quarantine /Applications/观羽.app`

名字：中文名是「观羽」。英文里，Mac 菜单栏、iPhone 版和安装包叫 GuanYu，网页界面和引擎的提示叫 BirdCM，是同一个应用。

观羽没有 Dock 图标。它在屏幕顶部的菜单栏里显示一只小鸟，界面在浏览器里打开。

## 第一次使用

1. 第一次打开会出现欢迎窗口，写着要下载多少模型和文件放在哪里。
2. 点「开始使用」。它从 GitHub 下载模型，逐个校验，然后启动并打开浏览器。
3. 美学分模型还没公开（训练图片的许可在确认），会显示「尚未发布」；另外两份未经许可筛选的稀有度表也不发布，已有公开稀有度表时显示「已有替代」。没有美学分也能扫描，影响见 [星级是什么意思](docs/stars-guide.md)。
4. 在浏览器里选一个照片文件夹，给拍摄地点（可以不给），选留片比例，开始。结果一张一张出来，全部扫完后给星级。

之后再打开观羽，或点菜单栏小鸟里的「打开观羽」，都会打开这个网页。

## 安装（iPhone）

下载 `GuanYu-<版本>-iOS-unsigned.ipa`。它没有签名，要用 AltStore 或 Sideloadly 以你自己的 Apple ID 签名后安装。模型已经打包在里面，不用另外下载。

## 联网与隐私

观羽在本机运行。识别、打星、导出都不需要网络。网页界面只连本机的服务（`127.0.0.1`），只有地图图块例外：打开地图时，浏览器直接向 OpenStreetMap 请求图块（见下表）。

**我们在代码里确认过的：** 观羽自己发出的网络请求里，没有照片、照片文件名或文件路径。没有使用统计，没有广告，没有账号。

但下面这些功能会联网。所有请求都会让对方看到你的 IP 地址。

### Mac 版

| 发出什么 | 发给谁 | 什么时候 | 默认 | 怎么关 |
|---|---|---|---|---|
| 下载模型文件（请求里没有你的信息） | GitHub（lincleejun/bioclip-bird、lincleejun/bioclip-bird-heads、birdnet-team/geomodel 的发布页） | 第一次点「开始使用」，或点「下载缺少的模型」 | 需要你点 | 不点就不下载，但没有模型不能识别 |
| 查询缺少的模型文件是否已发布（HEAD 请求） | GitHub | 菜单栏程序刷新状态时（启动、打开欢迎或设置窗口），只查还缺的、已发布的文件 | 开 | 没有开关；模型下齐后就不再查 |
| 照片或所选地点的坐标，取整到 0.01°（约 1 公里），用来换地名 | OpenStreetMap Nominatim | 显示带 GPS 的照片或你选的地点时，每个约 1 公里的格子问一次，结果存在本机 | **开** | 鸟种页「物种参考」一行，取消「用网络显示地名（OpenStreetMap）」。关掉后显示离线的国家 · 州/省 |
| 你输入的地名搜索词 | OpenStreetMap Nominatim | 在地图选点框里输入地名并发起在线搜索时 | 只在你搜索时 | 没有开关；不在线搜索就不发。离线的国家 / 地区列表不联网 |
| 地图图块请求（图块编号就是你在看的位置和缩放） | OpenStreetMap 图块服务器（tile.openstreetmap.org），由浏览器直接请求 | 打开地图选点框，或记录里的地图时 | 只在打开地图时 | 没有开关；不打开地图就不请求 |
| 「用我的位置」 | 你的浏览器所用的定位服务（由浏览器决定是谁；观羽不经手） | 你点这个按钮并允许时 | 只在你点时 | 不点即可；得到的点按上面换地名那一行处理 |
| 鸟种的 Wikipedia 条目名、Commons 文件名 | Wikipedia / Wikimedia（zh/en.wikipedia.org、commons.wikimedia.org、upload/thumb.wikimedia.org） | 打开一个鸟种页时（已缓存且够新就不再问） | **开** | 鸟种页「物种参考」一行，取消「在线资料（Wikipedia / Wikimedia）」 |
| 检查更新：一个不带任何信息的请求（不带 cookie、安装编号、当前版本号） | GitHub（api.github.com） | 每天最多一次 | 关 | 鸟种页「物种参考」一行，「检查更新（GitHub）」 |
| 鸟种页的 eBird、Wikipedia 等链接（含学名） | 对应网站 | 只在你点链接时，由浏览器打开 | — | 不点即可 |
| 结果页稀有度一栏的「数据来源」链接（稀有度表的发布页：许可和数据发布者名单） | GitHub（github.com），由浏览器打开 | 只在你点链接时 | — | 不点即可 |
| 「报告问题…」：GitHub 新建问题页，预填观羽版本和 macOS 版本（没有路径、日志或别的信息） | GitHub（github.com），由浏览器打开 | 只在你点菜单栏里的「报告问题…」时 | — | 不点即可；版本号在网址里，页面一打开 GitHub 就收到它们；问题内容不提交就不会发出 |

「物种参考」这一行在记录里任一鸟种的页面上，三个开关都在这里，旁边还有「删除网络缓存」。

出片脚本是你自己配置的程序，它做什么由脚本决定，不在上表里。

### iPhone 版

| 发出什么 | 发给谁 | 什么时候 | 默认 | 怎么关 |
|---|---|---|---|---|
| 照片的拍摄坐标（**不取整，是精确坐标**），用来换地名 | Apple（系统的地理编码服务） | 显示带位置的记录时；同一个约 1 公里的格子只问一次（问的是格子里第一张照片的精确坐标），结果存在本机 | **开** | 设置 →「地点」→「用网络显示地名」 |
| 地图区域（照片位置附近，或你的记录所在的范围） | Apple 地图 | 显示带位置的识别结果、鸟种记录里的拍摄位置、统计页的地图、地图选点时 | 开 | 没有开关 |
| 你输入的地点搜索词 | Apple 地图 | 在地图选点里搜索时 | 只在你搜索时 | 没有开关；不搜索就不发 |
| 当前位置 | iOS 定位服务（观羽不经手） | 你选「当前位置」并允许时 | 只在你选时 | 不选即可 |
| 鸟种的 Wikipedia 条目名、Wikidata 编号、Commons 文件名 | Wikipedia / Wikimedia | 打开鸟种页时 | **开** | 设置 →「物种参考」→「在线物种资料」 |
| 鸟种的 iNaturalist 分类编号（列表缩略图） | iNaturalist（api.inaturalist.org），图片来自它在 Amazon 上的存储（inaturalist-open-data.s3.amazonaws.com） | 列表里出现鸟种时，在你看过一次在线资料说明之后 | **开** | 同上一个开关 |
| 检查更新：不带任何信息的请求 | GitHub（api.github.com） | 每天最多一次 | 关 | 设置 →「更新」→「检查更新（GitHub）」 |

iPhone 版的模型打包在应用里，不需要下载。识别过的照片副本存在应用里，会跟着 iPhone 的系统备份（例如 iCloud 云备份，如果你开了）一起备份。你自己导出的 `.birdcm` 备份文件，放在哪里由你决定。

## 卸载（Mac）

1. 在菜单栏小鸟里先关掉「登录时启动」，再点「退出观羽」。
2. 删除下面这些：

| 什么 | 在哪里 |
|---|---|
| 应用 | `/Applications/观羽.app` |
| 设置、日志、数据库 | `~/Library/Application Support/BirdCM` |
| 模型、缩略图、预览 | `~/Library/Caches/BirdCM` |
| 如果在「设置」里改过位置 | 你选的那个位置（写在 `config.toml` 里） |
| 应用偏好（是否看过欢迎窗口） | 终端运行 `defaults delete io.github.lincleejun.birdcm` |

观羽从不写入你的照片。如果你点过「写 XMP 边车」，RAW 旁的 `.xmp` 会留下；卸载前可以在导出框里点「撤回上次写入」。

iPhone 版：像其他应用一样长按图标删除。

## 报告问题

到 [GitHub Issues](https://github.com/lincleejun/BirdCM/issues) 新建一个问题。请写上：

- 观羽版本、Mac 型号和 macOS 版本（或 iPhone 型号和 iOS 版本）；
- 你做了什么，期望看到什么，实际看到什么；
- Mac：菜单栏小鸟 →「查看日志」，把相关的几行贴上来。

请不要上传你不想公开的照片。Issues 是公开的。

## 许可

用大白话说：

- 观羽的代码是 MIT 许可，可以自由使用、修改、再分发，保留版权声明即可。
- 模型和数据不全是 MIT，各有自己的许可，见 [NOTICE.md](NOTICE.md)。
- 眼/喙模型头和飞行模型头**仅限非商业用途**。说明草稿见 [模型许可问答](docs/faq-model-licences.md)。
- IUCN 受威胁等级表（`engine/birdcm/data/iucn.csv`）**不属于 MIT**，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode) 使用和再分发：来源 IUCN 红色名录 2026-1（经 GBIF 发布，doi:10.15468/0qnb58），我们只保留鸟类的全球等级代码并按学名匹配到 AviList，详见同目录的 [iucn-LICENSE.md](engine/birdcm/data/iucn-LICENSE.md)。
- 「是否清楚的鸟」判断只用 CC BY / CC0 照片训练，训练照片和署名列在 `clear-training-photos.csv`，和模型一起发布。
- 稀有度表只用 GBIF 上许可为 CC0 或 CC BY 4.0 的观察记录，署名是 GBIF.org 和 `gbif-sources.csv` 里列出的数据发布者，条款见 [DATA-LICENSE](docs/data-licenses/rarity-global-open-DATA-LICENSE.md)。
- 美学模型头的训练图片许可还在确认，暂未发布。

## 从源码运行（Mac）

需要 macOS、[uv](https://docs.astral.sh/uv/)、Node 20+ 和 `exiftool`（`brew install exiftool`）。

```sh
cd web && npm install && npm run build && cd ..
cd engine
uv run birdcm models fetch   # 下载并校验模型
uv run birdcm serve          # http://127.0.0.1:8765/
uv run pytest
```

iOS 的构建与测试见 [ios/README.md](ios/README.md)；如何发版见 [docs/release.md](docs/release.md)。推送和 PR 时 CI 跑引擎测试和网页类型检查、构建（`.github/workflows/ci.yml`）。设计文档在 [docs/design.md](docs/design.md)。

---

<a id="english"></a>

# GuanYu · BirdCM (English)

**Shot a thousand bird photos? GuanYu picks the ones worth keeping and tells you what bird is in each one. It all runs on your own Mac. Your photos are never uploaded.**

- Choose a folder. It finds the bird in every photo and names the species (over 11,000 species worldwide, adjusted for where and when you shot).
- Every photo gets 0–3 stars or "rejected", with a one-line reason. You can change any of them, and your stars always win.
- Near-identical frames in a burst: it usually stars only the best one or two. Photos you starred in the camera are always kept.
- Stars and species can go to Lightroom (XMP sidecars) or to an eBird file. Your originals are not changed.

**[Download for Mac and iPhone (GitHub Releases)](https://github.com/lincleejun/BirdCM/releases)** · Apple Silicon Mac, macOS 15 or later · free and open source

[What the stars mean](docs/stars-guide.md#english) · [Network and privacy](#network-and-privacy)

## What it does

**Mac** (runs on your Mac; the interface opens in your browser): culls a shoot of a thousand photos or more.

- Finds the bird and names the species (11,000+ species, corrected by place and season). Checks whether the eye and beak are clear, whether the bird is flying, and how sharp the head is, then gives stars. When it is not sure of the species it names only the genus.
- How stars are given: [What the stars mean](docs/stars-guide.md#english).
- Keep ratio: Loose 30%, Standard 25% (default), Strict 20%, Stricter 10%, or your own number. Changing it re-rates at once, no re-scan.
- Set stars by hand: number keys 0–3 on the results page, X rejects, U goes back to the computed stars. Your stars win and survive a re-scan.
- Photos starred in the camera (the Rating in the file) keep at least one star.
- Large blown highlights or crushed shadows on the bird lower the score a little and rule out three stars.
- Large view: click or press Z to switch between fit and 100%, scroll to zoom, drag to pan, E jumps to the eye.
- Side-by-side compare: C compares with the next photo of the same burst; both sides zoom together.
- Multi-select: Command (or Ctrl) click adds photos, Shift click selects a range; then set stars or the species for all of them.
- Correct a species: search by Chinese, English or Latin name. The correction is remembered per file and survives a re-scan.
- Single photo: "One photo" in the top bar (What bird is this) identifies one photo on this computer (RAW: ARW, CR3, CR2, NEF, RAF, RW2, ORF, DNG; JPG, PNG) and keeps it in the history.
- One answer per burst; IUCN Red List category; local rarity (from CC0 / CC BY GBIF records, see Licence).
- Species list, statistics, calendar, map.
- Export CSV / JSON and an [eBird file](docs/ebird.md); optionally only the starred photos.
- XMP sidecars for Lightroom (stars, species keywords): written beside the RAWs only when you click "Write XMP sidecars…" in the export dialog, and undoable. Originals are not changed.
- Copy originals by species into "destination/<English species name>/", with their `.xmp` and Lightroom DNGs. Copy only, never move, never overwrite.
- Collect into folders: the home page merges several scans and copies only species with enough good photos (by default 1 star or more, at least 5 photos of the species), after showing you the counts.
- Backup of your records: under Data in the records view, a full backup or one period as a `.birdcm` file (originals included, not encrypted). An import is previewed first; on a conflict you choose which side to keep.
- Develop (optional): with a develop script configured (`BIRDCM_PIPELINE`, or `~/Library/Application Support/BirdCM/pipeline`), the results page gets a "Develop" button and the home page an "auto-develop after scan" option that hand the photos with 1 star or more to that script (DxO denoise + Lightroom + export by species, say). Hidden when not configured.

**iPhone** (iOS 17+): identifies one photo at a time, offline.

- Take a photo or pick one from your library; it names the species and shows local rarity and Bird Value (1–10: how notable this bird is here this month).
- Records, species, statistics, explore; Wikipedia summaries and reference images (can be turned off in Settings).
- Export an eBird file from Statistics. Settings → Backup and restore exports and imports `.birdcm` backups.

Interface language: Simplified Chinese or English. The web page follows the browser language and has an "English / 中文" switch in the top bar; the Mac menu and the iPhone app follow the system language.

## Cameras and files

- A folder scan reads **Sony ARW, Canon CR3 / CR2, Nikon NEF, Fujifilm RAF, Panasonic RW2, Olympus ORF, DNG and JPG** (`.arw` `.cr3` `.cr2` `.nef` `.raf` `.rw2` `.orf` `.dng` `.jpg` `.jpeg`). Other files are skipped, and the results say which types were skipped.
- Used mostly with Sony ARW. The other brands' RAWs were checked on public sample files (decoding and focus point), not on large real shoots.
- The camera's focus point is read from Sony, Canon, Nikon and Fujifilm RAWs; not from in-camera JPGs or converted DNGs. Manual focus has no focus point.
- Limits: Panasonic and Olympus are decoded only, without the focus point; a Nikon DSLR focusing through the viewfinder records no focus coordinates, so there is none (live view and mirrorless bodies do); Nikon and Fujifilm focus points were only partly verified (Nikon portrait and Fujifilm landscape samples could not tell every direction apart). Without a focus point photos are still identified and rated.

## Requirements

- A Mac with Apple Silicon (M1 or newer), macOS 15 or later. Intel Macs are not supported.
- About 2 GB of disk: about 1.2 GB for the installed app and about 0.88 GB of models downloaded on first use, plus room for thumbnails and previews.
- Internet for the first model download. Identification needs no network after that.
- iPhone: iOS 17 or later.

## Install (Mac)

1. Download `GuanYu-<version>-arm64.dmg` from [Releases](https://github.com/lincleejun/BirdCM/releases).
2. Open the dmg and drag GuanYu (观羽) into Applications.
3. Double-click GuanYu.
4. If macOS says it cannot be opened (this happens when the download is not notarised by Apple):
   1. Close the message.
   2. Open System Settings → Privacy & Security and scroll down to Security.
   3. It says GuanYu was blocked. Click "Open Anyway". The button is there for about an hour after you tried to open the app.
   4. Enter your login password when asked and confirm. From then on it opens normally.

   If you use Terminal: `xattr -dr com.apple.quarantine /Applications/观羽.app`

About the name: 观羽 in Chinese. In English the Mac menu bar, the iPhone app and the download files say GuanYu, while the web interface and engine messages say BirdCM. They are the same app.

GuanYu has no Dock icon. It shows a small bird in the menu bar at the top of the screen, and its interface opens in your browser.

## First run

1. A welcome window shows how much will be downloaded and where files are kept.
2. Click "Get started". It downloads the models from GitHub, checks each one, starts, and opens your browser.
3. The aesthetic-score model is not public yet (the licence of its training images is being checked) and shows as "not released"; two rarity tables collected without the licence filter are not published either, and show as "Replaced" once the open rarity table is installed. Scans run without the aesthetic score; what changes is in [What the stars mean](docs/stars-guide.md#english).
4. In the browser, choose a photo folder, give the place (optional), choose a keep ratio, and start. Results appear one by one; stars come once the whole folder is scanned.

## Install (iPhone)

Download `GuanYu-<version>-iOS-unsigned.ipa`. It is not signed: sign it with your own Apple ID using AltStore or Sideloadly, then install. The models are inside.

<a id="network-and-privacy"></a>

## Network and privacy

GuanYu runs on your device. Identifying, rating and exporting need no network. The web page talks only to the local service (`127.0.0.1`), with one exception: when a map is open, your browser fetches map tiles directly from OpenStreetMap (see the table).

**What we checked in the code:** GuanYu's own network requests never contain your photos, photo file names or file paths. There are no usage statistics, no ads and no account.

These features do use the network. Every request shows your IP address to the server.

### Mac

| What is sent | To whom | When | Default | How to turn it off |
|---|---|---|---|---|
| Model file downloads (nothing about you) | GitHub (releases of lincleejun/bioclip-bird, lincleejun/bioclip-bird-heads, birdnet-team/geomodel) | When you click "Get started" or "Download missing models" | Only when you click | Don't click; without models nothing is identified |
| Whether missing model files are published (HEAD requests) | GitHub | When the menu-bar app refreshes (start, welcome or settings window), only for files still missing and released | On | No switch; stops once all models are present |
| Coordinates of a photo or chosen place, rounded to 0.01° (about 1 km), for a place name | OpenStreetMap Nominatim | When a photo with GPS or a chosen point is shown; once per ~1 km cell, cached on your Mac | **On** | On any species page, in the Species reference row, untick "Show place names from the network (OpenStreetMap)"; offline country / state names are shown instead |
| The place name you type | OpenStreetMap Nominatim | When you search online in the map dialog | Only when you search | No switch; the offline country / region list uses no network |
| Map tile requests (the tile numbers are the area and zoom you look at) | OpenStreetMap tile servers (tile.openstreetmap.org), requested by your browser | When the map dialog or the records map is open | Only with a map open | No switch; don't open the map |
| "Use my location" | The location service your browser uses (the browser decides which; GuanYu is not involved) | When you click it and allow it | Only when you click | Don't click; the point is then treated as in the place-name row |
| The species' Wikipedia article title and Commons file name | Wikipedia / Wikimedia (zh/en.wikipedia.org, commons.wikimedia.org, upload/thumb.wikimedia.org) | When you open a species page (not again while the cache is fresh) | **On** | Species reference row: untick "Online reference (Wikipedia / Wikimedia)" |
| Update check: a request carrying nothing (no cookie, install id or current version) | GitHub (api.github.com) | At most once a day | Off | Species reference row: "Check for updates (GitHub)" |
| eBird, Wikipedia and other links on a species page (with the scientific name) | That website | Only when you click, in your browser | — | Don't click |
| The "Data" link under local rarity on the results page (the rarity table's release page: licence and publisher list) | GitHub (github.com), opened in your browser | Only when you click | — | Don't click |
| "Report a problem…": a new GitHub issue page prefilled with the GuanYu and macOS versions (no paths, log or anything else) | GitHub (github.com), opened in your browser | Only when you click "Report a problem…" in the menu | — | Don't click; the versions are in the URL, so GitHub receives them when the page opens; the issue text is sent only if you submit it |

The Species reference row is on every species page in your records; all three switches and "Delete network cache" are there.

A develop script is your own program; what it does is up to the script and is not in this table.

### iPhone

| What is sent | To whom | When | Default | How to turn it off |
|---|---|---|---|---|
| The photo's coordinates (**exact, not rounded**), for a place name | Apple (the system geocoder) | When a record with a place is shown; asked once per ~1 km cell (with the exact coordinates of the first photo in that cell), cached | **On** | Settings → Place → "Place names from the network" |
| The map area around a photo's place, or around your records | Apple Maps | When a result with a place, a species' places, the Stats map or the map picker is shown | On | No switch |
| The place you type | Apple Maps | When you search in the map picker | Only when you search | No switch; don't search |
| Your current location | iOS Location Services (GuanYu is not involved) | When you choose "current location" and allow it | Only when you choose | Don't choose it |
| The species' Wikipedia title, Wikidata id and Commons file name | Wikipedia / Wikimedia | When you open a species page | **On** | Settings → Species references → "Online species references" |
| The species' iNaturalist taxon id (list thumbnails) | iNaturalist (api.inaturalist.org); images from its storage on Amazon (inaturalist-open-data.s3.amazonaws.com) | When species appear in a list, after you have seen the online-reference notice once | **On** | Same switch as above |
| Update check: a request carrying nothing | GitHub (api.github.com) | At most once a day | Off | Settings → Updates → "Check for updates (GitHub)" |

The iPhone models are inside the app; nothing is downloaded. The photo copies you identify are kept in the app and are included in the iPhone's system backup (iCloud Backup, if you have it on). Where your own `.birdcm` backups go is up to you.

## Uninstall (Mac)

1. In the menu-bar bird, turn off "Open at login", then choose "Quit GuanYu".
2. Delete:

| What | Where |
|---|---|
| The app | `/Applications/观羽.app` |
| Settings, log, database | `~/Library/Application Support/BirdCM` |
| Models, thumbnails, previews | `~/Library/Caches/BirdCM` |
| If you moved them in Settings | the folder you chose (recorded in `config.toml`) |
| App preferences (welcome seen) | in Terminal: `defaults delete io.github.lincleejun.birdcm` |

GuanYu never writes to your photos. If you wrote XMP sidecars, the `.xmp` files beside your RAWs stay; "Undo last write" in the export dialog takes back the last write.

iPhone: delete the app like any other.

## Report a bug

Open an issue on [GitHub Issues](https://github.com/lincleejun/BirdCM/issues) with:

- the GuanYu version, your Mac model and macOS version (or iPhone model and iOS version);
- what you did, what you expected, what happened;
- Mac: menu-bar bird → "View log", and paste the lines around the problem.

Issues are public: do not attach photos you do not want to share.

## Licence

In plain words:

- GuanYu's code is under the MIT licence: use, change and share it freely, keeping the copyright notice.
- The models and data are not all MIT; each has its own terms, listed in [NOTICE.md](NOTICE.md).
- The eye/beak and flight model heads are for **non-commercial use only**. A draft explanation: [Model licences FAQ](docs/faq-model-licences.md).
- The IUCN Red List category table (`engine/birdcm/data/iucn.csv`) is **not MIT**; it is used and shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode). Details: [iucn-LICENSE.md](engine/birdcm/data/iucn-LICENSE.md).
- The clear-bird gate is trained only on CC BY and CC0 photos; the photos and their attributions are listed in `clear-training-photos.csv`, published with the weights.
- The rarity table uses only GBIF records licensed CC0 or CC BY 4.0. Attribution: GBIF.org and the data publishers listed in `gbif-sources.csv`; terms in [DATA-LICENSE](docs/data-licenses/rarity-global-open-DATA-LICENSE.md).
- The aesthetic head is not released yet while the licence of its training images is checked.

## Run from source (Mac)

See the Chinese section [从源码运行](#从源码运行mac) above: the commands are the same.
