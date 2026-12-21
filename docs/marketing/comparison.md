# 和别的工具比：老实的对比表

读取日期都是 2026-12-20，只读各家的公开网页和应用商店页，**没有读任何竞品的源代码**（包括慧眼选鸟 SuperPicky 的仓库和 Project Kestrel 的代码）。
网页打不开、只在搜索摘要里看到的，标「未核实」。价格会变，用之前重新看一遍。
观羽一栏以 `impl`（`acd29ec`，准备发 v0.1.0）为准；v0.0.2 没有 XMP 和英文界面。

## 1. 鸟专用的工具（真正的对手）

| | 观羽 BirdCM | 慧眼选鸟 SuperPicky | Project Kestrel | Merlin Photo ID | BirdCull |
|---|---|---|---|---|---|
| 来源 | 本仓库 | [superpicky.app](https://superpicky.app)，[Mac App Store](https://apps.apple.com/app/id6740507040) | [projectkestrel.org](https://projectkestrel.org)，[/culling](https://projectkestrel.org/culling) | [eBird 帮助页](https://support.ebird.org)、App Store（主站 403） | [App Store](https://apps.apple.com/app/id6817002564) |
| 价格 | 免费 | App Store：「Free」 | 「Free and open source」 | 「Free」 | 「Free」（内购未查） |
| 平台 | Mac（Apple Silicon，macOS 15+）；iPhone 单张识别 | 网站：Mac（Apple Silicon，macOS 14+）和 Windows 10/11；App Store 版 macOS 15.1+ | Windows、macOS；Linux 从源码 | iPhone（iOS 18+）；Android 未核实 | iPhone / iPad（iOS 18+） |
| 在哪算 | 本机；只有地图、地名、维基、更新检查（默认关）联网 | App Store 隐私标签「Data Not Collected」；网站没写是否本地 | 「Runs locally. Photos never leave your machine.」，另有可选的「Cloud Compute」和上传整次外拍的 Perch | 「models that run on mobile devices」 | 「Identification runs on your device.」 |
| 开源 | 是（代码 MIT，部分模型仅限非商业） | 未核实（只在搜索摘要里见到 AGPL） | 是 | 未核实 | 未核实 |
| 安装 | dmg **未公证**，首次打开要手动放行；iPhone 版未签名，要自己签 | App Store 一键装 | 网站下载（是否公证未核实） | App Store | App Store |
| 相机 / 格式 | **Sony ARW、Canon CR3 / CR2、Nikon NEF、Fuji RAF、松下 RW2、奥林巴斯 ORF、DNG、JPG**（非索尼只用公开样片验证过） | 未核实 | 未核实 | 未核实 | 未核实 |
| 认种 | 11,172 种（AviList 2026），按地点和月份修正；只到属时会说 | 「10,000+ species with 97%+ accuracy」（他们自己的说法，口径不明）；按地区的 eBird 鸟种列表 | 「identifies the species」；是否按地点季节未写 | 「over 6,900 species」，用地点和日期 | 用地点帮助认种 |
| 眼睛 / 清晰度 | 眼、嘴可见；头部清晰度；飞行 | 「SuperEyes bird eye localization」；飞版；读相机对焦点 | 「sharpest to blurriest」排序；眼睛未写 | 无 | 清晰度、头被挡、枝条挡住、眼神光 |
| 打星 / 连拍 | 0–3 星初筛，连拍分组，手动改 | 1–3 星，连拍分组 | 按场景分组并排序 | 无 | Pick / Flag / Reject |
| 鸟种清单、日历、地图 | 有 | 公开页没看到 | 公开页没看到 | 未核实 | 「lifers」 |
| eBird | 导出 eBird Record Format 文件 | 按地区的 eBird 鸟种列表（用于认种，不是导出） | 公开页没看到 | 同属 Cornell，导出未核实 | 未核实 |
| Lightroom | 写 XMP 边车（星级、鸟名关键字），可撤回（v0.1.0） | 写 EXIF / IPTC、「inside RAW files」；Lightroom 插件未核实 | 「written to your photo editor」 | 无 | 无 |
| 稀有度 | IUCN；当地稀有度（GBIF 里 CC0 / CC BY 的记录） | 「Global Rarity Index」（GBIF） | 未写 | 无 | 未写 |
| 中文 | 中文界面，11,113 种有中文名（`NOTICE.md` 第 21 行） | 未核实（中文名「慧眼选鸟」，中文视频教程） | 未核实 | 未核实 | 未核实 |

## 2. 通用选片工具（不认鸟，但用户多）

| | 价格（原文） | 平台 | 在哪算（原文） | 鸟专用 | 他们怎么说自己 | 来源 |
|---|---|---|---|---|---|---|
| Photo Mechanic | 「$14.99 … every month」「$149.00 … every year」，买断「$299.00」 | macOS、Windows | 没读到 | 否；功能描述未读 | 「the workflow tool used by professionals worldwide to hit their crucial deadlines」 | [camerabits.com](https://home.camerabits.com/get-photomechanic) |
| FastRawViewer | 「FastRawViewer V2 $23.99」 | macOS 10.13+、Windows | 本机 | 否，峰值对焦，不用 AI | 「The Only Real WYSIWYG Raw Viewer」 | [fastrawviewer.com](https://www.fastrawviewer.com) |
| Narrative Select | 「Lite $10/mo」（年付）到「Ultra $60/mo」 | macOS、Windows | 「Your photos stay on your computer」；训练 AI 预设会「uploads your edited images」 | 否，人脸和眼睛 | 「Fast culling for high-volume photographers」 | [narrative.so/select](https://narrative.so/select) |
| Aftershoot | 「Starts at $10/month」（年付） | macOS、Windows | 「100% offline. Images never leave your machine.」，导入时可「opt out」 | 否，人的闭眼和模糊 | 「AI Photo Culling Software that Learns Your Eye」 | [aftershoot.com](https://aftershoot.com/selects) |
| FilterPixel | 「$14.99 /mo Billed annually」起 | macOS、Windows | 「uploads a small preview of each one, about 800 pixels wide」 | 否，体育、活动、婚礼 | 「Cull and edit in minutes.」 | [filterpixel.com](https://filterpixel.com/pricing) |
| Lightroom 辅助选片 | 未核实（Adobe 页面 403） | 未核实 | 未核实 | 搜索摘要：人的眼睛清晰、睁眼，「early access」 | 未核实 | 未核实 |
| Excire Foto / Search | 「One-time payment, no subscription」；价格未核实 | macOS 12+、Windows 11；Search 是 Lightroom Classic 插件 | 「our AI analyzes your photos on your computer. We do not use a cloud solution.」 | 否，人的睁眼、对焦 | 「Supercharge Your Lightroom Classic Experience With AI-Powered Search, Culling & Organization」 | [excire.com](https://excire.com/en/excire-search) |
| OptiCull | 免费 + 内购，「Pro Lifetime $79.99」 | macOS 11+ | 「AI processing happens 100% on-device.」，要登录 | 否 | 「Fast Photo Culling」 | [App Store](https://apps.apple.com/app/id6448657895) |
| BurstPick | 未核实 | 未核实 | 未核实 | 搜索时见到：Capterra 上列为野生动物连拍选片工具 | 未核实 | 未读 |
| Tack | 未核实 | 未核实 | 搜索摘要：本地，写 XMP | 搜索摘要：「built for wildlife and bird photography」 | 未核实 | 网站 404，未核实 |

## 3. 观羽赢在哪里

- **比通用选片工具**：它们都是给人像、婚礼、活动做的，看的是人的眼睛和闭眼。观羽看鸟的眼和嘴、是不是飞版，并且给每张照片认出鸟种。
  通用工具多数按月收费（$10–60/月）；观羽免费。
- **按地点和月份认种**：用 BirdNET 地理模型按拍摄地点和月份重排候选（`docs/prd-desktop.md` 第 3 节第 5 步）。按地点不独特：慧眼选鸟有按地区的 eBird 鸟种列表，Merlin 用地点和日期但不选片；按月份在选片工具的公开页里没见到。
- **记录这一层**：鸟种清单、日历、地图和 eBird 导入文件。在读过的公开页里，没有别的选片工具写了 eBird 导出。
- **全在本机，可以查**：代码公开，联网的几处都列在 README，除了第一次下载模型都能关（FilterPixel 明说上传预览；Kestrel 有可选的云端）。
- **中英双语鸟名**：中文名覆盖 11,113 / 11,172 种。

## 4. 观羽输在哪里（营销不能躲开这些）

- **安装**：未公证的 dmg、未签名的 ipa。慧眼选鸟在 Mac App Store 上一键安装；这是对陌生人来说最大的差距。
- **相机**：佳能、尼康、富士、松下、奥林巴斯的 RAW 能扫描了，但只用公开样片验证过；松下、奥林巴斯不读对焦点，尼康单反取景器对焦没有对焦点。
- **平台**：只有 Apple Silicon + macOS 15+。慧眼选鸟和 Kestrel 都有 Windows。
- **挑片本身**：作者拿自己两次拍摄的实际留片对比，有星照片里的留片只比随机多 0–40%，连拍里挑哪一张接近随机（`docs/stars.md` 第 235–237 行）。
  同一份测量里，观羽的命中数**低于**之前测过的慧眼选鸟和作者的旧工具（`docs/stars.md` 第 231 行，一次内部对比，样本两批，不对外引用；见 plan.md 风险）。
- **公开版缺东西**：只缺美学分模型（许可未定）。「清楚的鸟」判断和当地稀有度现在都发布了；旧公开版没有它们时，非鸟照片被当成鸟的比例是 24.6%（完整版 5.1%，`docs/eval.md` 第五轮），新公开版还没测。
- **新、没人用过**：0 star、0 issue；别的工具有用户、有评测、有教程视频。
- **许可**：眼/喙和飞行模型头仅限非商业，BirdNET 地理模型许可说法冲突。通用付费工具没有这种问题。

## 5. 对外说法的边界

- 可以说：「本地、开源、按地点和季节认种、有鸟种清单和 eBird 导出」。
- 不能说：「唯一免费的本地鸟类选片工具」（Kestrel 也免费开源、本地）、「比慧眼选鸟准」（没有可公开的同口径对比，内部那次还更差）、「帮你挑出最好的那张」。
- 提到慧眼选鸟时：说它是什么、观羽哪里不同，不评价它的好坏。很多中文用户是它的用户。

## 首屏怎么做（三个开源 Mac 应用的样子）

读了 Ice（30,273 star）、Rectangle（30,544）、Stats（44,152）的 README 和网站（GitHub API，2026-12-20）：

- 第一屏都是：图标 + 名字 + 一句大白话 + 一张真实截图或短视频 + 一个明显的下载入口（多数还有 `brew install --cask`）+ 系统要求紧挨着下载按钮。
- Rectangle 和 Stats 把「Free and Open Source」放在下载按钮下面；Stats 的网站有下载数和 star 数作为信任信号。
- Maccy 开头就提醒「当心仿冒的下载网站」，说明只认一个官方地址。
- 这几个都没有写「没公证怎么打开」。观羽要自己写，而且要放在下载旁边，不能藏在发布说明里。
- 建议观羽首屏见 `drafts/readme-first-screen.md`。以后可以加 Homebrew cask，但未公证的应用进官方 cask 有门槛（未核实，届时再查）。
