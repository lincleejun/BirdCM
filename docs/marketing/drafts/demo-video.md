# 60 秒演示视频：脚本和分镜

**前提**：v0.1.0 界面（英文版和中文版各录一遍，或者录中文、字幕双语）。
**素材**：一次真实的连拍扫描。现有 `docs/promo/` 用的是 4 张 CC0 示例照片，演示不出「上千张连拍」。
用不用主人自己的照片，由主人决定（plan.md「待定」）。如果不用自己的，就要找一批有许可的连拍样片，这比较难。
**原则**：画面里出现的数字都要是那次录制时屏幕上真实出现的；加速的片段角上标「画面加速 ×N」。不配音，靠字幕（小红书、B 站、Reddit 都常静音播放）；配一段无版权的轻音乐或自然声。
**输出**：16:9 1920×1080（README、YouTube、Reddit、HN）和 9:16 1080×1920（小红书、B 站竖屏、Shorts）两版。9:16 版把屏幕录像裁到结果列表那一块。

| 时间 | 画面 | 字幕（中 / 英） |
|---|---|---|
| 0–4 s | Finder 里一个文件夹，选中全部，状态栏显示「1,9xx 项」，全是 `.ARW` | 一早上的连拍：1,9xx 张 RAW / One morning: 1,9xx RAW frames |
| 4–9 s | 观羽首页：选这个文件夹；地点在地图上点一下湾边；点「开始」 | 选文件夹，点一下拍摄地点 / Pick the folder, tap where you shot |
| 9–18 s | 结果页：照片一行行出现，顶部状态「已扫描 n / 1,9xx」（加速 ×20，角标） | 全在这台 Mac 上算，照片不上传 / All on this Mac. Nothing is uploaded |
| 18–21 s | 扫描完成时的状态条，停一下 | 1,9xx 张用了 X 分钟（M4 Max）/ 1,9xx frames in X min (M4 Max) |
| 21–30 s | 点开一张：鸟的框、眼睛位置、两行鸟名（中文 / English · 学名）、前 5 候选 | 认出鸟种，按地点和月份修正 / Names the species for this place and month |
| 30–38 s | 「连拍折叠」：每组一行；展开一组；按键 2 把一张改成 2★，界面显示「算出来是 …」 | 连拍分组，星级是初筛，按 0–3 自己改 / Bursts grouped. Stars are a first pass; change them with 0–3 |
| 38–45 s | 鸟种清单 → 日历 → 地图（地图图块要联网，录制时允许） | 鸟种清单、日历、地图 / Life list, calendar, map |
| 45–53 s | 导出框：勾「写 XMP 边车」→ 确认框显示「新增 N 个」；切到 Lightroom，同一张照片带着星级和鸟名关键字 | 星级和鸟名写进 Lightroom，可撤回 / Stars and species into Lightroom, undoable |
| 53–56 s | 导出 eBird 文件；ebird.org 导入页一闪（只拍导入页，不拍账号） | 导出 eBird 文件 / eBird import file |
| 56–60 s | 结束卡：图标、名字、一行限制、仓库地址 | 免费开源 · Apple Silicon · macOS 15+ · 现支持 Sony ARW / DNG / JPG · github.com/lincleejun/BirdCM |

## 不要出现在画面里

- 「出片」按钮、DxO、成片目录（主人的个人脚本，不是产品功能）。录制前不要设置 `BIRDCM_PIPELINE`，确认首页没有「扫描完自动出片」。
- 「当地少见 / 罕见」标签：主人本机有稀有度表，公开版没有。录制时用发布版配置（只用 `birdcm models fetch` 拿得到的 6 个文件，`docs/eval.md` 第 11–12 行），否则画面会多出用户拿不到的功能。
- 主人的路径、用户名、邮箱、eBird 账号；照片 GPS 如果是主人家附近，要换地点或打码。
- 「找出最好的那一张」这类说法。

## 拍完检查

- 每条字幕对照屏幕上的数字；「X 分钟」用录制当次的真实时间，不用 7.6 分钟。
- 9:16 版字幕不被小红书 / B 站的界面挡住（底部留 15%）。
- 画面检查交给子代理看，主会话不读图（主人的工作习惯）。
