# 观羽 · BirdCM

**本地、私密的鸟类摄影助手。** 照片不离开你的设备。

A local, private assistant for bird photographers. Your photos never leave your device.

![观羽 BirdCM](docs/promo/promo.gif)

<sub>高清版：[promo.mp4](docs/promo/promo.mp4)</sub>

## 能做什么

**Mac 版**（网页界面，在本机运行）：一次拍了上千张 RAW，帮你筛片。

- 找鸟、认种（全球 11,000+ 种，按拍摄地点和季节修正），看眼睛和嘴是否清晰、是不是在飞、头部锐度，打星
- 连拍取一致结果；IUCN 受威胁等级；当地稀有度（数据表暂未发布，见下方许可）
- 鸟种清单、统计、日历、地图；导出 CSV / JSON、[eBird 文件](docs/ebird.md)，以及给 Lightroom 的 XMP 边车（星级、鸟种关键字）
- 不改原片、不上传；只有你在导出框里点了「写 XMP 边车」，才在 RAW 旁写同名 `.xmp`，可撤回
- 按鸟种复制原片：导出框里把选中的原片（连同 `.xmp` 边车和 Lightroom 生成的 DNG）复制到「目标文件夹/鸟种英文名/」；只复制不移动，目标里已有的文件不覆盖
- 整理到文件夹：首页把几次扫描（两天、几张卡）合在一起，只复制好片够数的鸟种（默认 1 星以上、同种至少 5 张），先看按鸟种的统计表再确认
- 出片（可选）：配置了出片脚本（环境变量 `BIRDCM_PIPELINE`，或 `~/Library/Application Support/BirdCM/pipeline`）时，结果页多一个「出片」按钮、首页多一个「扫描完自动出片」：把 1 星以上的照片交给这个脚本（比如 DxO 降噪 + Lightroom 调整 + 按鸟种导出），选成片目录和裁切比例；没有配置就不显示

**iPhone 版**（iOS 17+）：单张照片离线识别。

- 拍照或从相册选图，识别鸟种并给出当地稀有度
- 记录、鸟种、统计、探索；维基百科简介与参考图（可在设置里关掉）

名称统一两行显示：中文名在上，英文名 · *学名* 在下。

**界面语言 / Language**：简体中文或英文，默认跟随浏览器语言，可点顶部栏的「English / 中文」切换（记在本浏览器里）；星级理由和引擎的提示跟着界面语言。命令行（`birdcm …`）按 `LANG` 或 `BIRDCM_LANG=en|zh`。The web UI is in Simplified Chinese or English: it follows the browser's language, and the “English / 中文” button in the top bar switches it; the CLI follows `LANG` or `BIRDCM_LANG`.

## 下载

[GitHub Releases](https://github.com/lincleejun/BirdCM/releases)：

- **Mac**：`GuanYu-<版本>-arm64.dmg`，需要 Apple Silicon 和 macOS 15 或更高版本。安装包没有经过 Apple 公证，第一次打开的方法见发布说明。模型在第一次使用时下载，约 0.8 GB。
- **iPhone**：`GuanYu-<版本>-iOS-unsigned.ipa`，没有签名，要用 AltStore 或 Sideloadly 以你自己的 Apple ID 签名后安装。模型已经打包在里面。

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

## 联网

只有下面几种情况会联网，都可以关掉：

- 打开地图时加载 OpenStreetMap 图块
- 用 Nominatim 显示地名，只发送取整到约 1 km 的坐标
- 物种页的维基百科资料，只发送物种的条目名
- iOS 列表里的物种缩略图（iNaturalist 默认照片），只发送物种的 iNaturalist 分类编号
- 检查更新（网页「物种参考」里的「检查更新（GitHub）」；iOS「设置 → 更新」里的同名开关）：**默认关闭**。打开后每天最多一次向 GitHub 公开接口 GET 最新正式版的版本号，什么都不发送（不带 cookie、安装编号、当前版本号或设备信息，GitHub 只看到 IP）；有新版时网页在顶部、iOS 在设置页给出 Releases 页的链接，不自动下载、不自动安装

照片、路径和你输入的文字从不上传。

## 许可

代码使用 MIT 许可。模型和数据各有自己的许可，见 [NOTICE.md](NOTICE.md)：

- 眼/喙模型头和飞行模型头**仅限非商业用途**。
- IUCN 受威胁等级表（`engine/birdcm/data/iucn.csv`）**不属于 MIT**，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode) 使用和再分发：来源 IUCN 红色名录 2026-1（经 GBIF 发布，doi:10.15468/0qnb58），我们只保留鸟类的全球等级代码并按学名匹配到 AviList，详见同目录的 [iucn-LICENSE.md](engine/birdcm/data/iucn-LICENSE.md)。
- 清晰度门槛、美学模型头和稀有度表的数据许可还在确认，暂未发布。
