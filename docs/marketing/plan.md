# 观羽 BirdCM 推广计划

2026-12-20，草稿，给主人审。所有对外的东西都是草稿，主人看过、自己发。
现状：GitHub 0 star、0 issue；已发布 v0.0.2（2026-11-19，只有中文界面）的 dmg 被下载过一次；v0.1.0（英文界面、XMP 边车、按鸟种复制）已经在 `impl` 上，还没发。
事实以 `impl` 的 `acd29ec` 为准，数字后面写了出处（文件和行号）。

## 1. 定位

### 一句话

- 中文：**观羽：拍鸟回来几千张连拍，在你自己的 Mac 上找鸟、认种、看眼睛清不清楚，照片不上传。**
- English: **GuanYu goes through a day of bird bursts on your own Mac: it finds the bird, names the species for where and when you shot it, and checks the eye. Nothing is uploaded.**

### 一段话

- 中文：观羽是一个在旧金山南湾拍鸟的人给自己写的选片工具，免费、开源。一次外拍回来一两千张 RAW，它在本机给每张找鸟、认种（全球 11,172 种，按拍摄地点和月份修正），
  看眼睛和嘴清不清楚、是不是飞版，把连拍分组，先给 0–3 星作初筛；再记下你拍过哪些鸟，导出 eBird 文件，把星级和鸟名写进 Lightroom。
  它现在认索尼 ARW、佳能 CR3 / CR2、尼康 NEF、富士 RAF、松下 RW2、奥林巴斯 ORF、DNG、JPG（非索尼的 RAW 只用公开样片验证过），只在 M 系列芯片的 Mac 上跑，还没有苹果公证；连拍里最后留哪一张，仍然要你自己挑。
- English: GuanYu is a free, open-source culling tool written by a bird photographer in the South Bay for their own shoots. Point it at a folder of 1,500–2,000 frames and,
  on your Mac, it finds the bird in each, names the species (11,172 species, reweighted by where and in which month you shot), checks eye and beak sharpness and whether the bird is in flight,
  groups bursts and gives 0–3 stars as a first pass. It keeps a life list, writes eBird import files, and puts stars and species keywords into Lightroom through XMP sidecars.
  Today it reads Sony ARW, Canon CR3 / CR2, Nikon NEF, Fujifilm RAF, Panasonic RW2, Olympus ORF, DNG and JPG (non-Sony RAW checked on public samples only), runs only on Apple Silicon, is not notarized, and still leaves the final pick within a burst to you.

### 为什么这样定位

- 对手里已经有**免费的、鸟专用的**：慧眼选鸟（Mac App Store 免费，也有 Windows）和 Project Kestrel（免费开源、本地，Windows 和 macOS），见 `comparison.md`。
  所以不能用「免费」或「第一个」做卖点，只能用组合：**本地 + 按地点和月份认种 + 鸟种清单 / eBird 导出 + 双语鸟名**。单看「按地点」不独特（慧眼选鸟有按地区的 eBird 鸟种列表），在读过的公开页里，只有「按月份」和「eBird 导出文件」别人没写。
- 观羽在「挑出最好的那一张」上没有优势（`docs/stars.md` 第 235–237 行），所以定位放在「找鸟、认种、整理、记录」，星级只说是初筛。
- 现有宣传片结尾的「挑出值得细看的那一张」（`docs/promo/promo.html` 第 62 行）有过度承诺的意思，建议改成「找鸟 · 认种 · 整理」。

## 2. 先找哪几群人

1. **南湾 / 湾区用索尼、用 M 系列 Mac 的拍鸟的人。** 主人就在这个圈子里，还办着南湾稀有鸟讯站，能当面帮人装（未公证这一步最需要人帮），
   能当面听哪里不好用。人少，但每一个都能给真实反馈，也最可能变成第一批 issue 和样片提供者。
2. **用 Mac 的中文拍鸟人。** v0.0.2 已经是中文界面，11,113 种有中文名（`NOTICE.md` 第 21 行）；慧眼选鸟已经证明这群人存在、愿意试新工具。
   风险是会被直接拿来和慧眼选鸟比，而且慧眼选鸟装起来更容易。
3. **英文的业余拍鸟人，用 eBird 和 Lightroom 的**（Reddit 的拍鸟和野生动物摄影版）。他们最在意「本地」「eBird」「Lightroom」，正是观羽的长处；要等 v0.1.0 的英文界面和 XMP。

Hacker News / 开源圈不是用户，是放大器：带来 star 和技术反馈（公证、打包、模型许可），只在第 2 周发一次。

## 3. 按产品进度排的发布顺序

### 现在就能说的（v0.0.2 / v0.1.0 原样）

可以说：本地、不上传；找鸟、认种（按地点和月份）、眼嘴、飞版、连拍分组、初筛星级；鸟种清单、日历、地图；eBird、CSV；免费开源；实测速度和认种数字（带机器和口径）。
v0.1.0 起再加：英文界面、Lightroom XMP 边车、按鸟种复制原片。
必须同时说：非索尼的 RAW 只用公开样片验证过（松下、奥林巴斯不读对焦点）；只支持 Apple Silicon + macOS 15+；未公证；公开版没有美学分；部分模型仅限非商业。
不说：「出片」、DxO、Lightroom 自动调色（主人的个人脚本）；当地稀有度的精确数字（公开版的表只用 CC0 / CC BY 记录，和作者本机的表不完全一样）；「挑出最好的那张」「省 N 小时」；「最准」「唯一」；任何用户数、评价。

### 要等的

- **等 Canon / Nikon 支持发布**：大的英文论坛（Fred Miranda、BirdForum、DPReview 一类）、YouTube 评测作者、r/photography。这些地方的多数人用佳能、尼康，现在去只会收到「不支持我的相机」。
- **等公证**：Product Hunt、少数派长文、任何需要「下载就能用」的地方。未公证在陌生人眼里像恶意软件，要先解决。
- ~~等那四个文件的许可定下来~~：「清楚的鸟」判断和开放的稀有度表已发布，可以说「当地稀有度」；美学分仍未发布。

### 时间表

| 时间 | 做什么 | 依赖 |
|---|---|---|
| 第 0 周（发帖前） | 发 v0.1.0；拍 4 张真实截图放进 `docs/screenshots/`；换 README 第一屏；仓库加描述和 topics；录 60 秒视频；在一台干净的 Mac 上从下载走一遍安装（记下每一步截图，放进发布说明）；开一个「Canon / Nikon 样片」置顶 issue | 主人：发版、用不用自己的照片 |
| 第 1 周 | 南湾：找三位索尼测试者（SBB 的 Discord / Facebook 群、当面；**不发 SBB 邮件组**，见 `channels.md`；`drafts/south-bay.md`）；中文：小红书一篇 + V2EX 分享创造一篇（`drafts/xiaohongshu.md`、`drafts/v2ex.md`） | v0.1.0 |
| 第 1 周末 | 按测试者的反馈修最痛的一处（多半是安装或第一次下载模型），发 v0.1.1 | 测试反馈 |
| 第 2 周 | Reddit 两篇，隔开几天（`drafts/reddit-*.md`）；Show HN 一篇（`drafts/show-hn.md`）；每篇发完守两小时回复 | v0.1.x |
| 第 2 周末 | 看数字，按第 5 节决定继续还是换做法 | |
| Canon / Nikon 发布后 | 第二轮：Fred Miranda、BirdForum、给 2–3 个做选片评测的 YouTube 作者写信、B 站视频、r/photography | RAW 支持 |
| 公证后 | Product Hunt、少数派、Homebrew cask | 开发者账号 |

## 4. 最少要准备的东西

1. **v0.1.0 发布**，发布说明里有：系统要求、未公证的打开步骤（带截图）、0.8 GB 模型下载、已知限制。
2. **4 张真实截图**（`screenshots/` 现在是空的）：结果列表（连拍折叠）、单张详情（框、眼睛、两行鸟名、星级理由）、鸟种清单或日历、导出框（eBird + XMP）。用发布版配置截，免得出现用户没有的稀有度标签。
3. **60 秒视频**（`drafts/demo-video.md`）：横版给 README / Reddit / HN，竖版给小红书 / B 站。现有 `docs/promo/promo.gif` 用的是 4 张 CC0 示例，第 4 幕字幕写了「local rarity」，要改。
4. **README 第一屏**（`drafts/readme-first-screen.md`），交给改 README 的人。
5. **FAQ**（`drafts/faq.md`），放进 `docs/faq.md`，所有帖子的评论区都从这里抄答案。
6. **仓库元数据**：描述改短（现在 200 多字符），topics：`bird-photography`、`birding`、`photo-culling`、`macos`、`apple-silicon`、`ebird`、`lightroom`、`offline`、`bioclip`。
7. **一个置顶 issue**：「Canon / Nikon 样片」，写清楚要什么（一组连拍、原始文件、可以不公开）。

不需要：官网、域名、Logo 重做、Product Hunt 页、Twitter 账号。等有人用了再说。

## 5. 量什么，两周后怎么判断

量法（主人自己跑，需要仓库的 push 权限）：

```sh
gh api repos/lincleejun/BirdCM/releases --jq '.[] | .tag_name as $t | .assets[] | "\($t) \(.name) \(.download_count)"'
gh api repos/lincleejun/BirdCM --jq '.stargazers_count, .open_issues_count'
gh api repos/lincleejun/BirdCM/traffic/views     # 只保留 14 天，第 7 天和第 14 天各记一次
gh api repos/lincleejun/BirdCM/traffic/popular/referrers
```

每篇帖子另记：赞 / 回复数、回复里有几个人说自己装上了、有几个人说「不支持我的相机」、有几个人问安装。

| 指标（两周，从 0 开始） | 继续 | 换做法 |
|---|---|---|
| v0.1.x dmg 下载 | ≥ 40 | < 10 |
| 说自己跑完了一次扫描的人（issue、回复、私信） | ≥ 5 | 0–1 |
| 外部的 issue（bug 或请求） | ≥ 3 | 0 |
| 愿意给佳能 / 尼康样片的人 | ≥ 2 | 0 |
| star | 只看趋势，不设门槛（HN 的 star 不等于用户） | |

这些门槛是估计，不是行业数字：小工具第一次发帖，几十次下载、几个真实用户就算有回应。

怎么读：
- **下载多、跑完的人少** → 问题在安装和第一次使用（未公证、0.8 GB 下载、第一次扫描）。停止发新帖，先修安装路径，考虑公证。
- **回复多是「不支持我的相机」** → 需求是真的，但现在的人群选错了。暂停英文推广，先做 Canon / Nikon。
- **下载少、回复少** → 说法或地方不对。换标题、换截图（用一张有说服力的结果图），换到下一个渠道；不要在同一个地方重发。
- **南湾三位测试者都用了第二次** → 最强的信号，比任何 star 数都重要。

## 6. 风险

- **许可的说法**：眼/喙和飞行模型头仅限非商业，BirdNET 地理模型的许可说法冲突（`NOTICE.md` 第 10、13 行）。任何地方都不写「免费商用」「任何用途免费」。
  职业摄影师问「能不能用于商业工作」时，只引用 NOTICE，不下结论。这一点要主人定一个统一回答。
- **未公证的安装**：在 Reddit 和论坛上，「去系统设置里放行」「运行 xattr」会被当成恶意软件的信号，也可能让帖子被删。
  要在帖子里先说出来、说明原因、给出 sha256 和 GitHub Actions 构建；能公证就尽早公证（每年 99 美元的 Apple 开发者账号）。
- **过度承诺**：星级、认种准确率、速度。认种数字来自 iNaturalist 照片、没有盲测集（`docs/eval.md` 第 106 行）；速度只在 M4 Max 上测过（`docs/perf.md` 第 5 行）。
  每次引用都带口径。远处小鸟会认错近似种（`docs/eval.md` 第 80–94 行），会有人截图来说，事先在 FAQ 里承认。
- **和慧眼选鸟比**：内部测量里观羽的留片命中低于慧眼选鸟（`docs/stars.md` 第 231 行）。这个数字不要出现在任何公开帖子里，也不要说观羽更准；
  有人问就说「它们的方法我没研究，各自试试」。中文圈很多人是慧眼选鸟的用户，踩别人会招来反感。
- **非鸟照片误报**：旧公开版 525 张兽类里 24.6% 被当成鸟（没有「清楚的鸟」判断时，`docs/eval.md` 第五轮）；这一判断现在已发布，新公开版还没测。
- **名字**：观羽 / GuanYu / BirdCM 三个名字。GuanYu 在英文里会被看成「关羽」，搜索也会撞；BirdCM 不好记、不说明是什么。见第 7 节。
- **隐私宣称和联网功能**：说「照片不上传」可以；说「完全不联网」不行（模型下载、地图、地名、维基）。
- **自我推广被删或封号**：Reddit 各版对自我推广有规则（见 `channels.md`），同一个帖子不要跨版重发，账号要有正常的参与记录。
- **AI 起草的文字**：V2EX、r/opensource、r/photography 明确禁止 AI 生成的内容，HN 要求「deeply personal」。这里的草稿是骨架，主人用自己的话改写后再发，否则可能被删、被封。
- **支持负担**：一个人维护。帖子里写清楚「这是我自己用的工具，问题请开 issue」，不承诺修复时间。
- **个人信息**：署名、地点（常去的鸟点）、照片 GPS。录视频和截图前检查。

## 7. 要主人决定的事

1. **名字**：对外用哪个？建议中文「观羽」，英文「GuanYu」还是改一个说明用途的英文名（例如 BirdCM 写全，或者干脆另起）。决定前不要发英文帖。
2. **哪些说法可以用**：认种数字用严格口径（89.1%）还是规范口径（91.4%），建议两个一起写；速度只写 M4 Max；星级只说「初筛」。
3. **商业用途怎么回答**（第 6 节）。
4. **视频和截图用不用自己的照片**。不用的话，要另找有许可的连拍样片。
5. **什么时候发**：v0.1.0 什么时候发版；英文推广要不要等 Canon / Nikon；是否为了公证买开发者账号。
6. **署名**：真名还是用户名；南湾帖子留什么联系方式。
7. **鸟讯站**（birding-hub）要不要放一个观羽的链接。它是主人的站，对南湾的人最自然；但会把两个项目绑在一起。

## 附：事实和版本（发帖前对照）

| 说法 | v0.0.2 | v0.1.0（`impl`） | 出处 |
|---|---|---|---|
| 本地，照片不上传 | 是 | 是 | README「联网」 |
| 11,172 种，按地点和月份修正 | 是 | 是 | `NOTICE.md` 第 8 行；`docs/prd-desktop.md` 第 3 节 |
| 眼 / 嘴、飞版、头部清晰度、0–3 星、连拍分组 | 是 | 是 | `docs/stars.md` 第 9–30 行 |
| 鸟种清单、日历、地图；eBird、CSV / JSON | 是 | 是 | README 第 17 行；`docs/ebird.md` |
| Lightroom XMP 边车 | **否** | 是 | `git diff release/v0.0.2..impl -- README.md` |
| 按鸟种复制原片 | **否** | 是 | 同上 |
| 英文界面 | **否** | 是 | 同上 |
| 手动星级 | 否 | 是 | `docs/stars.md` 第 31 行；合并 `069c0c9` 在 v0.0.2 之后 |
| 当地稀有度（Mac） | 是 | 是（开放表，CC0 / CC BY 记录） | `docs/eval.md` 第 11–13 行 |
| 认种第一名 89.10% 严格 / 91.40% 规范，前五 94.65% / 97.04%（发布版，照片坐标） | | | `docs/eval.md` 第 29、31 行 |
| 兽类被当成鸟：发布版 24.57%，完整版 5.14% | | | `docs/eval.md` 第 37 行 |
| 4.29 张/秒（300 张实测），按此推算 1,947 张约 7.6 分钟（整批没计时），峰值约 4.5 GB（M4 Max 64 GB，Sony 33 MP ARW）；旧流水线整批实测 1,500 张 282.5 秒（第 56 行） | | | `docs/perf.md` 第 5–6、37、40、56 行 |
| 首次下载模型约 0.8 GB | | | README 第 36 行 |
| 连拍里挑哪一张接近随机 | | | `docs/stars.md` 第 237 行 |
| 没有盲测集 | | | `docs/eval.md` 第 106 行 |
