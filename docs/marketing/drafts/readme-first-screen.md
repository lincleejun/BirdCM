# 建议的 README 第一屏 / Suggested README first screen

给正在 `requires/docs2` 改 README 的人参考，本分支不改 README.md。
写法依据：小型开源 Mac 应用的首屏（见 `../comparison.md` 末尾「首屏怎么做」）：图标和一句话、一张动图、能做什么、限制、下载和安装第一步，都在第一屏里。
按 v0.1.0 写（英文界面、XMP 边车）；v0.1.0 发布前不要换上。
**不写「出片」**：那是主人自己的脚本，不是产品功能。截图 `docs/screenshots/*.png` 现在还没有（`screenshots/` 是空的），要先拍。

---

## 中文版

```markdown
<p align="center"><img src="ios/BirdCM/Assets.xcassets/AppIcon.appiconset/icon.png" width="96" alt=""></p>

# 观羽 BirdCM

**拍鸟回来几千张连拍，在你自己的 Mac 上找鸟、认种、看眼睛清不清楚，按鸟种分好。照片不上传。**

免费、开源（代码 MIT，模型许可见 [NOTICE.md](NOTICE.md)）。Apple Silicon · macOS 15+ · 索尼 / 佳能 / 尼康 / 富士 / 松下 / 奥林巴斯 RAW、DNG、JPG。

![观羽：一次扫描的结果页](docs/promo/promo.gif)

- **找鸟、认种**：全球 11,172 种（AviList 2026），按拍摄地点和月份修正；分不清时只报到属。
- **看片**：眼睛和嘴是否清晰、是不是在飞、头部锐度；连拍自动分组，给 0–3 星作为初筛，键盘 0–3 自己改。
- **记录**：鸟种清单、日历、地图；导出 eBird 文件、CSV，给 Lightroom 写 XMP 边车（星级、鸟种关键字）；按鸟种复制原片。
- **不动原片**：扫描只读；只有你确认了才在 RAW 旁写 `.xmp`，可撤回。

**下载**：[Releases](https://github.com/lincleejun/BirdCM/releases) 里的 `GuanYu-<版本>-arm64.dmg`。第一次使用下载约 0.8 GB 模型。

> **现在的限制**
> - 主要在 Sony ARW 上用过；佳能、尼康、富士、松下、奥林巴斯的 RAW 只用公开样片验证过，松下、奥林巴斯不读对焦点。
> - 没有经过 Apple 公证：第一次打开会被拦下，到「系统设置 → 隐私与安全性」点「仍要打开」（[为什么](docs/marketing/drafts/faq.md)）。
> - 公开版少了美学分模型（许可还在确认），星级里没有美学分。
> - 眼/喙和飞行模型头仅限非商业用途。

iPhone 版（iOS 17+，单张离线识别）是未签名的 ipa，需要自己签名安装，见下文。
```

---

## English

```markdown
<p align="center"><img src="ios/BirdCM/Assets.xcassets/AppIcon.appiconset/icon.png" width="96" alt=""></p>

# GuanYu (观羽 BirdCM)

**Back from a shoot with thousands of bird bursts? GuanYu goes through them on your own Mac: finds the bird, names the species, checks the eye, sorts by species. Nothing is uploaded.**

Free and open source (code MIT; model licences in [NOTICE.md](NOTICE.md)). Apple Silicon · macOS 15+ · Sony / Canon / Nikon / Fujifilm / Panasonic / Olympus RAW, DNG, JPG.

![GuanYu: the results of one scan](docs/promo/promo.gif)

- **Find and name**: 11,172 species (AviList 2026), corrected by where and in which month you shot; genus only when it can't tell.
- **Judge**: eye and beak sharpness, in flight or not, head sharpness; bursts grouped; 0–3 stars as a first pass that you change with the 0–3 keys.
- **Keep records**: life list, calendar, map; export eBird files and CSV, XMP sidecars for Lightroom (stars, species keywords); copy originals into folders by species.
- **Originals untouched**: scanning only reads; a `.xmp` is written beside a RAW only after you confirm, and can be undone.

**Download**: `GuanYu-<version>-arm64.dmg` from [Releases](https://github.com/lincleejun/BirdCM/releases). First use downloads about 0.8 GB of models.

> **Limits today**
> - Used mostly with Sony ARW; Canon, Nikon, Fujifilm, Panasonic and Olympus RAW are checked on public sample files only, and Panasonic / Olympus give no focus point.
> - Not notarized by Apple: macOS blocks the first launch; use System Settings → Privacy & Security → "Open Anyway" ([why](docs/marketing/drafts/faq.md)).
> - The public build lacks the aesthetic-score model (licence under review), so its stars have no aesthetic score.
> - The eye/beak and flight model heads are for non-commercial use only.

The iPhone app (iOS 17+, one photo at a time, offline) is an unsigned ipa you sign yourself; see below.
```

---

注意：
- 动图 `docs/promo/promo.gif` 用的是 4 张 CC0 示例照片，第 4 幕字幕写了「local rarity」（Mac 公开版现在有当地稀有度，这句可以留）。换一版在真实连拍上录的动图（见 `demo-video.md`），或者至少改掉那句字幕。
- 未发布的只剩美学分模型（`models.toml`），对用户的影响写成一件事：星级里没有美学分。
- FAQ 链接指向草稿位置，正式放时改到 `docs/faq.md`。
